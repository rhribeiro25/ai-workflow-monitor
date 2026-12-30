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
        if (checkpoint != null && saved == null) return RecoveryResult.Denied
        if (saved != null && (saved.scope != access || saved.recordedAt > now || saved.position > highWater)) {
            return RecoveryResult.Denied
        }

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
        if (progress.caughtUp) return progress

        val pending = indexPage(progress, records, limit) ?: return RecoveryResult.Denied
        val count = minOf(progress.highWater - progress.position, limit.toLong())
        val boundary = progress.position + count
        var position = progress.position
        var incomplete = progress.historyIncomplete
        val seen = mutableSetOf<ScopedEventId>()

        while (position < boundary) {
            if (currentScope() != progress.scope) return RecoveryResult.Denied
            when (val record = pending[position + 1]) {
                null -> break
                is RecoveryRecord.Unavailable -> incomplete = true
                is RecoveryRecord.Event -> {
                    if (record.eventId.isBlank()) break
                    if (record.expiredAt(now)) {
                        incomplete = true
                    } else {
                        val id = ScopedEventId(progress.scope, record.eventId)
                        if (seen.add(id) && !alreadyApplied(id)) {
                            if (currentScope() != progress.scope) return RecoveryResult.Denied
                            if (!apply(id)) break
                        }
                    }
                }
            }
            position++
        }
        if (currentScope() != progress.scope) return RecoveryResult.Denied
        return progress.advance(position, now, incomplete, retry = position < boundary)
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
