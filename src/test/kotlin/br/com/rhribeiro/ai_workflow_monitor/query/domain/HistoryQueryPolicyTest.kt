package br.com.rhribeiro.ai_workflow_monitor.query.domain

import java.time.Duration
import java.time.Instant
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertIs
import kotlin.test.assertNotNull
import kotlin.test.assertNull

class HistoryQueryPolicyTest {
    private val noon = Instant.parse("2026-12-01T12:00:00Z")
    private val now = noon.plusSeconds(600)
    private val expiresAt = now.plusSeconds(60)
    private val owner = HistoryAccess("owner", setOf("A"))
    private val e01 = HistoryAttempt(
        "A", "T1", "E01", noon, "FAILED", setOf("File update"), listOf("HIGH", "HIGH"),
    )
    private val e02 = HistoryAttempt("A", "T1", "E02", noon, "FAILED", setOf("Tool call"))
    private val e03 = HistoryAttempt(
        "A", "T2", "E03", noon.plusSeconds(300), "SUCCEEDED", setOf("File update"), setOf("LOW"),
    )
    private val e04 = HistoryAttempt(
        "B", "T1", "E04", noon.plusSeconds(360), "FAILED", setOf("File update"), setOf("HIGH"),
    )
    private val attempts = listOf(e02, e04, e01, e03)

    @Test
    fun matchesCombinedFiltersOnce() {
        val filter = HistoryFilter(
            projects = setOf("A"),
            tasks = setOf("T1"),
            statuses = setOf("FAILED"),
            activityTypes = setOf("File update"),
            reviewSeverities = setOf("HIGH"),
        )

        val result = HistoryQueryPolicy.search(owner, attempts, filter, now, 10, expiresAt)

        assertEquals(listOf("E01"), assertIs<HistoryResult.Page>(result).rows.map { it.executionId })
    }

    @Test
    fun selectsEachIdAndCategoryIndependently() {
        val both = HistoryAccess("owner", setOf("A", "B"))
        assertEquals(listOf("E04"), search(HistoryFilter(projects = setOf("B")), access = both).page().ids)
        assertEquals(listOf("E03"), search(HistoryFilter(tasks = setOf("T2"))).page().ids)
        assertEquals(listOf("E02"), search(HistoryFilter(executions = setOf("E02"))).page().ids)
        assertEquals(listOf("E01", "E02"), search(HistoryFilter(statuses = setOf("FAILED"))).page().ids)
        assertEquals(listOf("E02"), search(HistoryFilter(activityTypes = setOf("Tool call"))).page().ids)
        assertEquals(listOf("E01"), search(HistoryFilter(reviewSeverities = setOf("HIGH"))).page().ids)
    }

    @Test
    fun matchesOnlyExactValues() {
        val filters = listOf(
            HistoryFilter(tasks = setOf("T")),
            HistoryFilter(executions = setOf("E0")),
            HistoryFilter(statuses = setOf("failed")),
            HistoryFilter(activityTypes = setOf("File")),
            HistoryFilter(reviewSeverities = setOf("high")),
        )
        for (filter in filters) {
            assertEquals(emptyList(), search(filter).page().ids, filter.toString())
        }
    }

    @Test
    fun acceptsAlternativesWithinEachSelection() {
        val filter = HistoryFilter(
            projects = setOf("A", "B"),
            tasks = setOf("T1", "T2"),
            executions = setOf("E03", "E04"),
            statuses = setOf("FAILED", "SUCCEEDED"),
            activityTypes = setOf("Tool call", "File update"),
            reviewSeverities = setOf("LOW", "HIGH"),
        )
        val both = HistoryAccess("owner", setOf("A", "B"))

        assertEquals(listOf("E04", "E03"), search(filter, access = both).page().ids)
    }

    @Test
    fun requiresActivityAndReviewOnTheSameAttempt() {
        val filter = HistoryFilter(activityTypes = setOf("Tool call"), reviewSeverities = setOf("HIGH"))
        assertEquals(emptyList(), search(filter).page().ids)

        val matching = e01.copy(
            activityTypes = setOf("File update", "Tool call"),
            reviewSeverities = listOf("LOW", "HIGH"),
        )
        assertEquals(listOf("E01"), search(filter, listOf(matching)).page().ids)
    }

    @Test
    fun retainsSelectionsOnAnEmptyResultAndClearsToAuthorizedRetriesInOrder() {
        val filter = HistoryFilter(
            projects = setOf("A"),
            statuses = setOf("SUCCEEDED"),
            reviewSeverities = setOf("HIGH"),
        )
        val empty = search(filter).page()
        assertEquals(emptyList(), empty.rows)
        assertEquals(filter, empty.filter)
        assertNull(empty.next)

        val cleared = search(pageSize = 3).page()
        assertEquals(listOf("E03", "E01", "E02"), cleared.ids)
        assertNull(cleared.next)
    }

    @Test
    fun acceptsOpenBoundsAndExcludesTheEnd() {
        assertEquals(listOf("E03"), search(HistoryFilter(from = noon.plusNanos(1))).page().ids)
        assertEquals(listOf("E01", "E02"), search(HistoryFilter(until = noon.plusNanos(1))).page().ids)
        assertEquals(emptyList(), search(HistoryFilter(until = noon)).page().ids)
    }

    @Test
    fun rejectsEmptyAndReversedIntervals() {
        assertEquals(HistoryResult.InvalidRange, search(HistoryFilter(from = noon, until = noon)))
        assertEquals(HistoryResult.InvalidRange, search(HistoryFilter(from = noon, until = noon.minusNanos(1))))
    }

    @Test
    fun requiresPositivePageSize() {
        assertEquals(HistoryResult.InvalidPageSize, search(pageSize = 0))
        assertEquals(HistoryResult.InvalidPageSize, search(pageSize = -1))
    }

    @Test
    fun freezesTiedCompletionsUntilRefreshAndAllowsReplayingTheSamePage() {
        val range = HistoryFilter(from = noon, until = noon.plusSeconds(300))
        val current = (attempts + e01).toMutableList()
        val first = search(range, current, pageSize = 1).page()
        assertEquals(listOf("E01"), first.ids)
        val next = assertNotNull(first.next)

        current.add(e01.copy(executionId = "E05", completedAt = noon.plusSeconds(180)))
        val second = search(range, current, pageSize = 1, continuation = next).page()
        assertEquals(listOf("E02"), second.ids)
        assertNull(second.next)
        assertEquals(second, search(range, current, pageSize = 1, continuation = next))
        assertEquals(listOf("E05", "E01", "E02"), search(range, current).page().ids)
    }

    @Test
    fun excludesActiveDeletedAndExpiredAttemptsBeforePaging() {
        val cutoff = now.minus(Duration.ofDays(30))
        val records = listOf(
            e01.copy(completedAt = null),
            e02.copy(deleted = true),
            e03.copy(completedAt = cutoff),
            e01.copy(executionId = "E05", completedAt = cutoff.minusNanos(1)),
            e02.copy(executionId = "E06", completedAt = cutoff.plusNanos(1)),
        )
        val page = search(attempts = records, pageSize = 1).page()
        assertEquals(listOf("E06"), page.ids)
        assertNull(page.next)
    }

    @Test
    fun skipsDeletedAndAbsentAttemptsWithoutLosingSurvivors() {
        val older = e01.copy(executionId = "E05", completedAt = noon.minusSeconds(1))
        val first = search(attempts = attempts + older, pageSize = 1).page()
        assertEquals(listOf("E03"), first.ids)
        val current = listOf(e03, e02.copy(deleted = true), older)

        val second = search(attempts = current, pageSize = 1, continuation = assertNotNull(first.next)).page()
        assertEquals(listOf("E05"), second.ids)
        assertNull(second.next)
    }

    @Test
    fun rechecksRetentionAtExactlyThirtyDaysOnContinuation() {
        val cutoff = noon.plus(Duration.ofDays(30))
        val before = cutoff.minusNanos(1)
        val deadline = cutoff.plusSeconds(1)
        val first = search(now = before, pageSize = 2, expiresAt = deadline).page()
        assertEquals(listOf("E03", "E01"), first.ids)
        val next = assertNotNull(first.next)
        val stillRetained = search(now = before, pageSize = 2, expiresAt = deadline, continuation = next).page()
        assertEquals(listOf("E02"), stillRetained.ids)

        val expired = search(now = cutoff, pageSize = 2, expiresAt = deadline, continuation = next).page()
        assertEquals(emptyList(), expired.rows)
        assertNull(expired.next)
    }

    @Test
    fun deniesUnauthorizedScopeBeforeCheckingTheContinuation() {
        val invalid = object : HistoryContinuation {}
        val mixed = HistoryFilter(projects = setOf("A", "B"))
        assertEquals(HistoryResult.Denied, search(mixed))
        assertEquals(HistoryResult.Denied, search(mixed, continuation = invalid))
        assertEquals(HistoryResult.Denied, search(access = null, continuation = invalid))
        assertEquals(HistoryResult.Denied, search(access = HistoryAccess("owner", emptySet()), continuation = invalid))

        val filter = HistoryFilter(projects = setOf("A"))
        val next = assertNotNull(search(filter, pageSize = 1).page().next)
        val revoked = HistoryAccess("owner", setOf("B"))
        assertEquals(HistoryResult.Denied, search(filter, access = revoked, pageSize = 1, continuation = next))
    }

    @Test
    fun restartsForUnknownContinuationOrDifferentPrincipalScopeOrQuery() {
        val unknown = object : HistoryContinuation {}
        assertEquals(HistoryResult.Restart, search(continuation = unknown))

        val next = assertNotNull(search(pageSize = 1).page().next)
        val another = HistoryAccess("another", setOf("A"))
        val expanded = HistoryAccess("owner", setOf("A", "B"))
        val changed = HistoryFilter(tasks = setOf("T1"))
        assertEquals(HistoryResult.Restart, search(access = another, pageSize = 1, continuation = next))
        assertEquals(HistoryResult.Restart, search(access = expanded, pageSize = 1, continuation = next))
        assertEquals(HistoryResult.Restart, search(changed, pageSize = 1, continuation = next))
    }

    @Test
    fun cannotExtendTheOriginalDeadlineOnLaterPages() {
        val next = assertNotNull(search(pageSize = 1).page().next)
        val later = expiresAt.plusSeconds(60)
        val second = search(now = expiresAt.minusNanos(1), pageSize = 1, expiresAt = later, continuation = next).page()
        assertEquals(listOf("E01"), second.ids)
        val last = assertNotNull(second.next)
        val result = search(now = expiresAt, pageSize = 1, expiresAt = later, continuation = last)
        assertEquals(HistoryResult.Restart, result)
    }

    @Test
    fun snapshotsMutableFilterAndGrantInputs() {
        val tasks = mutableSetOf("T1")
        val grants = mutableSetOf("A")
        val filter = HistoryFilter(tasks = tasks)
        val access = HistoryAccess("owner", grants)
        val first = search(filter, access = access, pageSize = 1).page()
        val next = assertNotNull(first.next)
        tasks.add("T2")
        grants.add("B")

        val original = HistoryFilter(tasks = setOf("T1"))
        assertEquals(original, first.filter)
        assertEquals(HistoryResult.Restart, search(filter, pageSize = 1, continuation = next))
        assertEquals(HistoryResult.Restart, search(original, access = access, pageSize = 1, continuation = next))
        assertEquals(listOf("E02"), search(original, pageSize = 1, continuation = next).page().ids)
    }

    @Test
    fun deniesImplicitScopeWhenOneOfSeveralGrantsIsRevoked() {
        val both = owner.copy(projects = setOf("A", "B"))
        val next = assertNotNull(search(access = both, pageSize = 1).page().next)

        assertEquals(HistoryResult.Denied, search(access = owner, continuation = next))
        assertEquals(HistoryResult.Denied, search(access = owner.copy(principalId = " ")))
        assertEquals(HistoryResult.Denied, search(access = owner.copy(projects = setOf(""))))
    }

    @Test
    fun deletionWinsOverStaleCopiesOnlyWithinTheAffectedProject() {
        val both = owner.copy(projects = setOf("A", "B"))
        val deleted = e01.copy(deleted = true)
        val other = e01.copy(projectId = "B")
        for (records in listOf(listOf(deleted, e01, other), listOf(other, e01, deleted))) {
            val page = search(attempts = records, access = both, pageSize = 1).page()
            assertEquals(listOf("B"), page.rows.map { it.projectId })
            assertNull(page.next)
        }
    }

    @Test
    fun doesNotOfferContinuationForOnlyUnavailableRows() {
        val next = assertNotNull(search(pageSize = 1).page().next)
        val current = listOf(e01, e02.copy(deleted = true), e03)
        val page = search(attempts = current, pageSize = 1, continuation = next).page()
        assertEquals(listOf("E01"), page.ids)
        assertNull(page.next)
    }

    private fun search(
        filter: HistoryFilter = HistoryFilter(),
        attempts: Collection<HistoryAttempt> = this.attempts,
        access: HistoryAccess? = owner,
        now: Instant = this.now,
        pageSize: Int = 10,
        expiresAt: Instant = this.expiresAt,
        continuation: HistoryContinuation? = null,
    ) = HistoryQueryPolicy.search(access, attempts, filter, now, pageSize, expiresAt, continuation)

    private fun HistoryResult.page() = assertIs<HistoryResult.Page>(this)

    private val HistoryResult.Page.ids get() = rows.map { it.executionId }
}
