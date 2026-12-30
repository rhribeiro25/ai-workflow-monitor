package br.com.rhribeiro.ai_workflow_monitor.query.domain

import java.time.Duration
import java.time.Instant

/** A trusted caller resolves the current authorized subscription independently on each check. */
data class RecoveryScope(
    val ownerId: String,
    val projectId: String,
    val streamId: String,
    val selectionId: String,
)

data class ScopedEventId(val scope: RecoveryScope, val eventId: String)

sealed interface RecoveryRecord {
    val scope: RecoveryScope
    val position: Long

    data class Event(
        override val scope: RecoveryScope,
        override val position: Long,
        val eventId: String,
        val occurredAt: Instant,
        val completedAt: Instant? = null,
    ) : RecoveryRecord

    /** The trusted history source has confirmed a permanent gap, for example after deletion. */
    data class Unavailable(override val scope: RecoveryScope, override val position: Long) : RecoveryRecord
}

/** In-process handle. Never accept a raw client position as a checkpoint. */
interface RecoveryCheckpoint

enum class RecoveryPath { REPLAY, HISTORY }

sealed interface RecoveryResult {
    data object Denied : RecoveryResult

    /** A history scan can be live again while still indicating a permanent gap. */
    class Progress internal constructor(
        internal val scope: RecoveryScope,
        val path: RecoveryPath,
        val position: Long,
        val highWater: Long,
        val checkpoint: RecoveryCheckpoint?,
        val historyIncomplete: Boolean = false,
        val retryRequired: Boolean = false,
    ) : RecoveryResult {
        val caughtUp: Boolean get() = position == highWater && !retryRequired
    }
}

object ReconnectRecoveryPolicy {
    private val replayWindow = Duration.ofMinutes(15)
    private val historyLifetime = Duration.ofDays(30)

    private class Applied(
        val scope: RecoveryScope,
        val position: Long,
        val recordedAt: Instant,
        val historyIncomplete: Boolean,
    ) : RecoveryCheckpoint

    /** Restore only server-verified, contiguous applied progress, never a transport receipt. */
    fun checkpoint(scope: RecoveryScope, position: Long, recordedAt: Instant): RecoveryCheckpoint {
        require(position >= 0)
        return Applied(scope, position, recordedAt, false)
    }

    fun resume(
        access: RecoveryScope?,
        checkpoint: RecoveryCheckpoint?,
        now: Instant,
        highWater: Long,
        overflowed: Boolean = false,
    ): RecoveryResult {
        if (access == null || !access.isValid() || highWater < 0) return RecoveryResult.Denied
        val saved = checkpoint as? Applied
        return when {
            checkpoint != null && saved == null -> RecoveryResult.Denied
            saved != null && !saved.canResume(access, now, highWater) -> RecoveryResult.Denied
            else -> startProgress(access, saved, now, highWater, overflowed)
        }
    }

    private fun Applied.canResume(access: RecoveryScope, now: Instant, highWater: Long): Boolean =
        scope == access && recordedAt <= now && position <= highWater

    private fun startProgress(
        access: RecoveryScope,
        saved: Applied?,
        now: Instant,
        highWater: Long,
        overflowed: Boolean,
    ): RecoveryResult.Progress {
        val incomplete = saved?.historyIncomplete ?: false
        if (saved == null || overflowed || Duration.between(saved.recordedAt, now) > replayWindow) {
            val fresh = if (highWater == 0L) Applied(access, 0, now, incomplete) else null
            return RecoveryResult.Progress(access, RecoveryPath.HISTORY, 0, highWater, fresh, incomplete)
        }

        // Only a check against the current durable boundary can refresh an idle checkpoint.
        val current = if (saved.position == highWater) Applied(access, highWater, now, incomplete) else saved
        return RecoveryResult.Progress(access, RecoveryPath.REPLAY, saved.position, highWater, current, incomplete)
    }

    private fun RecoveryScope.isValid() =
        ownerId.isNotBlank() && projectId.isNotBlank() && streamId.isNotBlank() && selectionId.isNotBlank()

    /**
     * Supply a bounded batch for one stream. The limit counts acceptance positions,
     * including duplicates and confirmed gaps. Source timestamps never determine order.
     * The caller tracks applied IDs per subscriber across pages and live delivery.
     * Return true from apply only after the client has applied the event.
     */
    fun applyPage(
        progress: RecoveryResult.Progress,
        currentScope: () -> RecoveryScope?,
        records: List<RecoveryRecord>,
        now: Instant,
        limit: Int,
        alreadyApplied: (ScopedEventId) -> Boolean,
        apply: (ScopedEventId) -> Boolean,
    ): RecoveryResult {
        if (currentScope() != progress.scope) return RecoveryResult.Denied
        require(limit > 0)
        return if (progress.caughtUp) {
            progress
        } else {
            val pending = indexPage(progress, records, limit)
            val boundary = progress.position + minOf(progress.highWater - progress.position, limit.toLong())
            pending?.let { scanPage(progress, it, boundary, now, currentScope, alreadyApplied, apply) }
                ?: RecoveryResult.Denied
        }
    }

    private enum class SlotResult { APPLIED, GAP, RETRY, DENIED }

    private fun scanPage(
        progress: RecoveryResult.Progress,
        pending: Map<Long, RecoveryRecord?>,
        boundary: Long,
        now: Instant,
        currentScope: () -> RecoveryScope?,
        alreadyApplied: (ScopedEventId) -> Boolean,
        apply: (ScopedEventId) -> Boolean,
    ): RecoveryResult {
        var position = progress.position
        var incomplete = progress.historyIncomplete
        val seen = mutableSetOf<ScopedEventId>()

        while (position < boundary) {
            val result = if (currentScope() != progress.scope) {
                SlotResult.DENIED
            } else {
                inspectSlot(pending[position + 1], now) { event ->
                    val id = ScopedEventId(progress.scope, event.eventId)
                    when {
                        !seen.add(id) || alreadyApplied(id) -> SlotResult.APPLIED
                        currentScope() != progress.scope -> SlotResult.DENIED
                        apply(id) -> SlotResult.APPLIED
                        else -> SlotResult.RETRY
                    }
                }
            }
            if (result == SlotResult.DENIED) return RecoveryResult.Denied
            if (result == SlotResult.RETRY) break
            if (result == SlotResult.GAP) incomplete = true
            position++
        }
        return if (currentScope() != progress.scope) {
            RecoveryResult.Denied
        } else {
            progress.advance(position, now, incomplete, retry = position < boundary)
        }
    }

    private fun inspectSlot(
        record: RecoveryRecord?,
        now: Instant,
        deliver: (RecoveryRecord.Event) -> SlotResult,
    ): SlotResult = when (record) {
        null -> SlotResult.RETRY
        is RecoveryRecord.Unavailable -> SlotResult.GAP
        is RecoveryRecord.Event -> when {
            record.eventId.isBlank() -> SlotResult.RETRY
            record.expiredAt(now) -> SlotResult.GAP
            else -> deliver(record)
        }
    }

    private fun RecoveryRecord.Event.expiredAt(now: Instant): Boolean =
        completedAt != null && Duration.between(completedAt, now) >= historyLifetime

    private fun RecoveryResult.Progress.advance(
        through: Long,
        now: Instant,
        incomplete: Boolean,
        retry: Boolean,
    ): RecoveryResult.Progress {
        val saved = when {
            through == highWater -> Applied(scope, through, now, incomplete)
            path == RecoveryPath.HISTORY -> null
            through == position -> checkpoint
            else -> Applied(scope, through, now, incomplete)
        }
        return RecoveryResult.Progress(scope, path, through, highWater, saved, incomplete, retry)
    }

    /** Reject a mixed scope before delivery. A conflicting slot is a retryable hole.
     * A confirmed deletion takes precedence over stale copies in either order. */
    private fun indexPage(
        progress: RecoveryResult.Progress,
        records: List<RecoveryRecord>,
        limit: Int,
    ): Map<Long, RecoveryRecord?>? {
        val pending = mutableMapOf<Long, RecoveryRecord?>()
        for (record in records) {
            if (record.scope != progress.scope) return null
            val slot = record.position
            if (slot <= progress.position || slot > progress.highWater || slot - progress.position > limit) continue
            val previous = pending[slot]
            pending[slot] = when {
                previous is RecoveryRecord.Unavailable -> previous
                record is RecoveryRecord.Unavailable -> record
                slot !in pending || previous == record -> record
                else -> null
            }
        }
        return pending
    }
}
