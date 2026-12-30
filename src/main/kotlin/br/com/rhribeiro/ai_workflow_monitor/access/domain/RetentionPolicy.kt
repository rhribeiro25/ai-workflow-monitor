package br.com.rhribeiro.ai_workflow_monitor.access.domain

import java.time.Duration
import java.time.Instant

data class HistoryScope(val projectId: String, val executionId: String) {
    init {
        require(projectId.isNotBlank() && executionId.isNotBlank())
    }
}

/** A null completion time means the execution is still active. Retries preserve the original completion time. */
data class ExecutionHistory(val scope: HistoryScope, val completedAt: Instant?, val deleted: Boolean)

enum class HistoryOperation { DELETE, EXPORT }

/** Current owner permission supplied by a trusted caller for this action only. */
data class OwnerAuthorization(val scope: HistoryScope, val operation: HistoryOperation)

object RetentionPolicy {
    private val historyLifetime = Duration.ofDays(30)
    private val auditLifetime = Duration.ofDays(90)
    private val spoolLifetime = Duration.ofHours(24)

    fun retainsHistory(history: ExecutionHistory, now: Instant): Boolean {
        if (history.deleted) return false
        val completedAt = history.completedAt ?: return true
        return withinLifetime(completedAt, now, historyLifetime)
    }

    fun retainsAudit(actionAt: Instant, now: Instant): Boolean =
        withinLifetime(actionAt, now, auditLifetime)

    fun retainsSpoolEntry(
        enqueuedAt: Instant,
        now: Instant,
        acknowledged: Boolean,
        scopeDeleted: Boolean,
    ): Boolean = !acknowledged && !scopeDeleted && withinLifetime(enqueuedAt, now, spoolLifetime)

    fun canDelete(
        history: ExecutionHistory,
        now: Instant,
        authorization: OwnerAuthorization?,
        confirmedScope: HistoryScope?,
    ): Boolean = confirmedScope == history.scope &&
        permits(history, now, authorization, HistoryOperation.DELETE)

    fun canExport(
        history: ExecutionHistory,
        now: Instant,
        authorization: OwnerAuthorization?,
        sanitized: Boolean,
    ): Boolean = sanitized && permits(history, now, authorization, HistoryOperation.EXPORT)

    private fun permits(
        history: ExecutionHistory,
        now: Instant,
        authorization: OwnerAuthorization?,
        operation: HistoryOperation,
    ): Boolean = authorization?.operation == operation &&
        authorization.scope == history.scope &&
        retainsHistory(history, now)

    private fun withinLifetime(start: Instant, now: Instant, lifetime: Duration): Boolean =
        Duration.between(start, now) < lifetime
}
