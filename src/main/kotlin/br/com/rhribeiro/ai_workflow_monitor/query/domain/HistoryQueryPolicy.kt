package br.com.rhribeiro.ai_workflow_monitor.query.domain

import java.time.Duration
import java.time.Instant

/** A trusted caller resolves the authenticated owner's current read grants for each page. */
data class HistoryAccess(val principalId: String, val projects: Set<String>)

data class HistoryAttempt(
    val projectId: String,
    val taskId: String,
    val executionId: String,
    val completedAt: Instant?,
    val status: String,
    val activityTypes: Set<String> = emptySet(),
    val reviewSeverities: Collection<String> = emptyList(),
    val deleted: Boolean = false,
)

data class HistoryFilter(
    val projects: Set<String> = emptySet(),
    val tasks: Set<String> = emptySet(),
    val executions: Set<String> = emptySet(),
    val statuses: Set<String> = emptySet(),
    val activityTypes: Set<String> = emptySet(),
    val reviewSeverities: Set<String> = emptySet(),
    val from: Instant? = null,
    val until: Instant? = null,
)

data class HistoryRow(
    val projectId: String,
    val taskId: String,
    val executionId: String,
    val completedAt: Instant,
    val status: String,
)

/** Only the issuing policy can interpret this in-memory handle. */
interface HistoryContinuation

sealed interface HistoryResult {
    data class Page(
        val rows: List<HistoryRow>,
        val filter: HistoryFilter,
        val next: HistoryContinuation?,
    ) : HistoryResult

    data object Denied : HistoryResult
    data object Restart : HistoryResult
    data object InvalidRange : HistoryResult
    data object InvalidPageSize : HistoryResult
}

object HistoryQueryPolicy {
    private val retention = Duration.ofDays(30)
    private val newestFirst = compareByDescending<HistoryRow> { it.completedAt }
        .thenBy { it.executionId }
        .thenBy { it.projectId }

    /**
     * The caller supplies a bounded, current set of sanitized attempts and owner grants.
     * The first page fixes the deadline and order. The handle never grants read access.
     */
    fun search(
        access: HistoryAccess?,
        attempts: Collection<HistoryAttempt>,
        filter: HistoryFilter,
        now: Instant,
        pageSize: Int,
        expiresAt: Instant,
        continuation: HistoryContinuation? = null,
    ): HistoryResult {
        val cursor = continuation as? Cursor
        return when {
            access == null || !access.permits(filter) -> HistoryResult.Denied
            pageSize <= 0 -> HistoryResult.InvalidPageSize
            !filter.hasValidRange() -> HistoryResult.InvalidRange
            continuation != null && cursor == null -> HistoryResult.Restart
            else -> searchPage(access, attempts, filter, now, pageSize, expiresAt, cursor)
        }
    }

    private fun HistoryFilter.hasValidRange(): Boolean = from == null || until == null || from < until

    private fun searchPage(
        access: HistoryAccess,
        attempts: Collection<HistoryAttempt>,
        filter: HistoryFilter,
        now: Instant,
        pageSize: Int,
        expiresAt: Instant,
        cursor: Cursor?,
    ): HistoryResult {
        val deadline = cursor?.expiresAt ?: expiresAt
        val rejection = cursor?.rejectionFor(access, filter) ?: HistoryResult.Restart.takeIf { now >= deadline }
        if (rejection != null) return rejection

        val selected = cursor?.filter ?: filter.frozen()
        val scope = selected.projects.ifEmpty { access.projects }
        val available = matchingRows(attempts, scope, selected, now)
        val current = cursor ?: Cursor(
            access.copy(projects = access.projects.toSet()),
            selected,
            deadline,
            available.values.sortedWith(newestFirst).map { AttemptKey(it.projectId, it.executionId) },
            position = 0,
        )
        return current.page(available, pageSize)
    }

    private fun Cursor.rejectionFor(access: HistoryAccess, filter: HistoryFilter): HistoryResult? = when {
        this.access.principalId != access.principalId -> HistoryResult.Restart
        !access.projects.containsAll(scope) -> HistoryResult.Denied
        this.access != access || this.filter != filter -> HistoryResult.Restart
        else -> null
    }

    private fun HistoryAccess.permits(filter: HistoryFilter): Boolean =
        principalId.isNotBlank() && projects.isNotEmpty() &&
            projects.none { it.isBlank() } && projects.containsAll(filter.projects)

    private data class AttemptKey(val project: String, val execution: String)

    private fun matchingRows(
        attempts: Collection<HistoryAttempt>,
        scope: Set<String>,
        filter: HistoryFilter,
        now: Instant,
    ): Map<AttemptKey, HistoryRow> {
        val rows = mutableMapOf<AttemptKey, HistoryRow>()
        val deleted = mutableSetOf<AttemptKey>()
        for (attempt in attempts) {
            if (attempt.projectId !in scope) continue
            val key = AttemptKey(attempt.projectId, attempt.executionId)
            // A deletion overrides every copy of this attempt, regardless of input order.
            if (attempt.deleted) {
                deleted.add(key)
                rows.remove(key)
            } else if (key !in deleted) {
                val row = attempt.matchingRow(filter, now)
                if (row != null) rows[key] = row
            }
        }
        return rows
    }

    private fun HistoryAttempt.matchingRow(filter: HistoryFilter, now: Instant): HistoryRow? {
        val completed = completedAt ?: return null
        return if (Duration.between(completed, now) < retention && filter.matches(this, completed)) {
            HistoryRow(projectId, taskId, executionId, completed, status)
        } else {
            null
        }
    }

    /** Retain only the ordered keys, never a cached page of potentially revoked records. */
    private class Cursor(
        val access: HistoryAccess,
        val filter: HistoryFilter,
        val expiresAt: Instant,
        private val order: List<AttemptKey>,
        private val position: Int,
    ) : HistoryContinuation {
        val scope: Set<String> get() = filter.projects.ifEmpty { access.projects }

        fun page(available: Map<AttemptKey, HistoryRow>, limit: Int): HistoryResult.Page {
            val rows = mutableListOf<HistoryRow>()
            for (index in position until order.size) {
                val row = available[order[index]] ?: continue
                if (rows.size == limit) {
                    val next = Cursor(access, filter, expiresAt, order, index)
                    return HistoryResult.Page(rows, filter, next)
                }
                rows.add(row)
            }
            return HistoryResult.Page(rows, filter, null)
        }
    }

    private fun HistoryFilter.frozen() = copy(
        projects = java.util.Set.copyOf(projects),
        tasks = java.util.Set.copyOf(tasks),
        executions = java.util.Set.copyOf(executions),
        statuses = java.util.Set.copyOf(statuses),
        activityTypes = java.util.Set.copyOf(activityTypes),
        reviewSeverities = java.util.Set.copyOf(reviewSeverities),
    )

    private fun HistoryFilter.matches(attempt: HistoryAttempt, completed: Instant): Boolean =
        (tasks.isEmpty() || attempt.taskId in tasks) &&
            (executions.isEmpty() || attempt.executionId in executions) &&
            (statuses.isEmpty() || attempt.status in statuses) &&
            (activityTypes.isEmpty() || attempt.activityTypes.any { it in activityTypes }) &&
            (reviewSeverities.isEmpty() || attempt.reviewSeverities.any { it in reviewSeverities }) &&
            (from == null || completed >= from) && (until == null || completed < until)
}
