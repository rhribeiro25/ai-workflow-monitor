package br.com.rhribeiro.ai_workflow_monitor.access.domain

import org.junit.jupiter.api.Test
import java.time.Instant
import kotlin.test.assertFailsWith
import kotlin.test.assertFalse
import kotlin.test.assertTrue

class RetentionPolicyTest {
    private val start = Instant.parse("2028-02-01T12:34:56.123456789Z")
    private val scope = HistoryScope("project-a", "execution-1")
    private val history = ExecutionHistory(scope, completedAt = start, deleted = false)
    private val cutoff = Instant.parse("2028-03-02T12:34:56.123456789Z")
    private val deletion = OwnerAuthorization(scope, HistoryOperation.DELETE)
    private val export = OwnerAuthorization(scope, HistoryOperation.EXPORT)
    private val otherScopes = listOf(
        scope.copy(projectId = "project-b"),
        scope.copy(executionId = "execution-2"),
    )

    @Test
    fun `completed history remains available one nanosecond before 30 days`() {
        assertTrue(RetentionPolicy.retainsHistory(history, cutoff.minusNanos(1)))
    }

    @Test
    fun `history expires exactly at the original 30 day cutoff even after repeated reads`() {
        assertTrue(RetentionPolicy.retainsHistory(history, start))
        assertFalse(RetentionPolicy.retainsHistory(history, cutoff))
        assertFalse(RetentionPolicy.retainsHistory(history, cutoff.plusNanos(1)))
    }

    @Test
    fun `active execution has no automatic expiry but can be explicitly deleted`() {
        val active = history.copy(completedAt = null)
        assertTrue(RetentionPolicy.retainsHistory(active, Instant.MAX))
        assertTrue(RetentionPolicy.canDelete(active, cutoff, deletion, scope))
        assertFalse(RetentionPolicy.retainsHistory(active.copy(deleted = true), cutoff))
    }

    @Test
    fun `audit survives history deletion and expires exactly 90 days after its own action`() {
        val action = start.plusSeconds(42)
        val auditCutoff = Instant.parse("2028-05-01T12:35:38.123456789Z")
        assertFalse(RetentionPolicy.retainsHistory(history.copy(deleted = true), action))
        assertTrue(RetentionPolicy.retainsAudit(action, auditCutoff.minusNanos(1)))
        assertFalse(RetentionPolicy.retainsAudit(action, auditCutoff))
        assertFalse(RetentionPolicy.retainsAudit(action, auditCutoff.plusNanos(1)))
    }

    @Test
    fun `unacknowledged spool expires exactly 24 hours after original enqueue`() {
        val expiry = Instant.parse("2028-02-02T12:34:56.123456789Z")
        fun retained(now: Instant) =
            RetentionPolicy.retainsSpoolEntry(start, now, acknowledged = false, scopeDeleted = false)

        assertTrue(retained(expiry.minusNanos(1)))
        assertFalse(retained(expiry))
        assertFalse(retained(expiry.plusNanos(1)))
    }

    @Test
    fun `acknowledgement or deletion immediately ends spooling`() {
        assertFalse(RetentionPolicy.retainsSpoolEntry(start, start, acknowledged = true, scopeDeleted = false))
        assertFalse(RetentionPolicy.retainsSpoolEntry(start, start, acknowledged = false, scopeDeleted = true))
    }

    @Test
    fun `deletion needs explicit confirmation of the exact scope`() {
        assertTrue(RetentionPolicy.canDelete(history, start, deletion, scope.copy()))
        assertFalse(RetentionPolicy.canDelete(history, start, deletion, confirmedScope = null))
        for (other in otherScopes) {
            assertFalse(RetentionPolicy.canDelete(history, start, deletion, other))
        }
    }

    @Test
    fun `only sanitized history is eligible for export`() {
        assertTrue(RetentionPolicy.canExport(history, cutoff.minusNanos(1), export, sanitized = true))
        assertFalse(RetentionPolicy.canExport(history, start, export, sanitized = false))
    }

    @Test
    fun `missing or wrong operation authorization denies both actions`() {
        assertFalse(RetentionPolicy.canDelete(history, start, null, scope))
        assertFalse(RetentionPolicy.canDelete(history, start, export, scope))
        assertFalse(RetentionPolicy.canExport(history, start, null, sanitized = true))
        assertFalse(RetentionPolicy.canExport(history, start, deletion, sanitized = true))
    }

    @Test
    fun `authorization for another project or execution cannot be reused`() {
        for (other in otherScopes) {
            assertFalse(RetentionPolicy.canDelete(history, start, deletion.copy(scope = other), scope))
            assertFalse(RetentionPolicy.canExport(history, start, export.copy(scope = other), sanitized = true))
        }
    }

    @Test
    fun `expired and already deleted history cannot be exported or deleted again`() {
        for ((record, now) in listOf(history to cutoff, history.copy(deleted = true) to start)) {
            assertFalse(RetentionPolicy.canDelete(record, now, deletion, scope))
            assertFalse(RetentionPolicy.canExport(record, now, export, sanitized = true))
        }
    }

    @Test
    fun `a history scope requires both identifiers`() {
        assertFailsWith<IllegalArgumentException> { scope.copy(projectId = " ") }
        assertFailsWith<IllegalArgumentException> { scope.copy(executionId = "") }
    }
}
