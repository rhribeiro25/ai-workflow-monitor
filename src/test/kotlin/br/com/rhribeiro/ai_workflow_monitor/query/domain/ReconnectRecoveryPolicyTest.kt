package br.com.rhribeiro.ai_workflow_monitor.query.domain

import java.time.Duration
import java.time.Instant
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFalse
import kotlin.test.assertIs
import kotlin.test.assertNotNull
import kotlin.test.assertNull
import kotlin.test.assertTrue

class ReconnectRecoveryPolicyTest {
    private val now = Instant.parse("2026-12-29T12:00:00Z")
    private val scope = RecoveryScope("owner", "project", "stream", "selection")

    @Test
    fun replaysAtExactlyFifteenMinutes() {
        val checkpoint = ReconnectRecoveryPolicy.checkpoint(scope, 40L, now.minusSeconds(900))

        val result = ReconnectRecoveryPolicy.resume(scope, checkpoint, now, highWater = 42L)

        val progress = assertIs<RecoveryResult.Progress>(result)
        assertEquals(RecoveryPath.REPLAY, progress.path)
        assertEquals(40L, progress.position)
        assertFalse(progress.caughtUp)
    }

    @Test
    fun replaysOneMillisecondBeforeExpiry() {
        val checkpoint = ReconnectRecoveryPolicy.checkpoint(scope, 40L, now.minusMillis(899_999))

        val result = ReconnectRecoveryPolicy.resume(scope, checkpoint, now, highWater = 42L)

        val progress = assertIs<RecoveryResult.Progress>(result)
        assertEquals(RecoveryPath.REPLAY, progress.path)
        assertEquals(40L, progress.position)
        assertFalse(progress.caughtUp)
    }

    @Test
    fun startsHistoryOneMillisecondAfterExpiry() {
        assertStartsHistory(ReconnectRecoveryPolicy.checkpoint(scope, 40L, now.minusMillis(900_001)))
    }

    @Test
    fun startsHistoryAfterTwoDays() {
        assertStartsHistory(ReconnectRecoveryPolicy.checkpoint(scope, 40L, now.minus(Duration.ofDays(2))))
    }

    @Test
    fun startsHistoryWithoutACheckpoint() {
        assertStartsHistory(null)
    }

    @Test
    fun overflowDiscardsEvenAFreshLivePosition() {
        assertStartsHistory(ReconnectRecoveryPolicy.checkpoint(scope, 40L, now), overflowed = true)
    }

    private fun assertStartsHistory(checkpoint: RecoveryCheckpoint?, overflowed: Boolean = false) {
        val result = ReconnectRecoveryPolicy.resume(scope, checkpoint, now, highWater = 42L, overflowed = overflowed)

        val progress = assertIs<RecoveryResult.Progress>(result)
        assertEquals(RecoveryPath.HISTORY, progress.path)
        assertEquals(0L, progress.position)
        assertFalse(progress.caughtUp)
        assertFalse(progress.historyIncomplete)
        assertFalse(progress.retryRequired)
    }

    @Test
    fun rejectsAnUnknownCheckpoint() {
        assertDenied(scope, object : RecoveryCheckpoint {})
    }

    @Test
    fun rejectsChangesToAnyPartOfTheAuthorizedScope() {
        val checkpoint = ReconnectRecoveryPolicy.checkpoint(scope, 40L, now)

        assertDenied(scope.copy(ownerId = "other-owner"), checkpoint)
        assertDenied(scope.copy(projectId = "other-project"), checkpoint)
        assertDenied(scope.copy(streamId = "other-stream"), checkpoint)
        assertDenied(scope.copy(selectionId = "other-selection"), checkpoint)
    }

    @Test
    fun revokedAccessPreventsBothReplayAndHistory() {
        assertDenied(null, ReconnectRecoveryPolicy.checkpoint(scope, 40L, now))
        assertDenied(null, null)
    }

    @Test
    fun rejectsAFutureCheckpoint() {
        assertDenied(scope, ReconnectRecoveryPolicy.checkpoint(scope, 40L, now.plusMillis(1)))
    }

    @Test
    fun rejectsAPositionBeyondTheHighWaterMark() {
        assertDenied(scope, ReconnectRecoveryPolicy.checkpoint(scope, 43L, now))
    }

    private fun assertDenied(access: RecoveryScope?, checkpoint: RecoveryCheckpoint?) {
        for (overflowed in listOf(false, true)) {
            val result = ReconnectRecoveryPolicy.resume(
                access, checkpoint, now, highWater = 42L, overflowed = overflowed,
            )
            assertEquals(RecoveryResult.Denied, result, "overflowed=$overflowed")
        }
    }

    private val policy = ReconnectRecoveryPolicy
    private val visible = mutableListOf<ScopedEventId>()

    private fun event(position: Long, id: String = "E$position", stream: RecoveryScope = scope) =
        RecoveryRecord.Event(stream, position, id, now.minusSeconds(position))

    private fun start(
        through: Long = 42,
        saved: RecoveryCheckpoint? = policy.checkpoint(scope, 40, now),
        overflowed: Boolean = false,
    ) = assertIs<RecoveryResult.Progress>(policy.resume(scope, saved, now, through, overflowed))

    private fun page(
        progress: RecoveryResult.Progress,
        records: List<RecoveryRecord>,
        limit: Int = 10,
        at: Instant = now,
        apply: (ScopedEventId) -> Boolean = visible::add,
    ) = assertIs<RecoveryResult.Progress>(
        policy.applyPage(progress, { scope }, records, at, limit, visible::contains, apply),
    )

    @Test
    fun appliesContiguousPositionsInAcceptanceOrderAndDefersNewerEvents() {
        val records = listOf(event(42), event(43), event(41), event(41))
        val first = page(start(), records)
        assertTrue(first.caughtUp)
        assertEquals(42L, first.position)
        assertEquals(listOf("E41", "E42"), visible.map { it.eventId })

        val next = start(43, assertNotNull(first.checkpoint))
        assertTrue(page(next, records).caughtUp)
        assertEquals(listOf("E41", "E42", "E43"), visible.map { it.eventId })
    }

    @Test
    fun missingPositionRequiresRetryAndCannotRenewTheCheckpoint() {
        val saved = policy.checkpoint(scope, 40, now.minusSeconds(900))
        val gap = page(start(saved = saved), listOf(event(42)))
        assertTrue(gap.retryRequired)
        assertEquals(40L, gap.position)
        assertTrue(visible.isEmpty())
        val later = policy.resume(scope, gap.checkpoint, now.plusMillis(1), 42)
        assertEquals(RecoveryPath.HISTORY, assertIs<RecoveryResult.Progress>(later).path)
        assertTrue(page(gap, listOf(event(41), event(42))).caughtUp)
    }

    @Test
    fun interruptedApplicationResumesAfterLastSuccessfulPosition() {
        val records = listOf(event(41), event(42))
        val failed = page(start(), records) { it.eventId == "E41" && visible.add(it) }
        assertTrue(failed.retryRequired)
        assertEquals(41L, failed.position)
        val retry = start(saved = assertNotNull(failed.checkpoint))
        assertTrue(page(retry, records).caughtUp)
        assertEquals(listOf("E41", "E42"), visible.map { it.eventId })
    }

    @Test
    fun refreshesOnlyAnIdleFullyAppliedPosition() {
        val saved = policy.checkpoint(scope, 40, now.minusSeconds(900))
        val idle = start(40, saved)
        assertTrue(idle.caughtUp)
        val later = policy.resume(scope, idle.checkpoint, now.plusSeconds(1), 42)
        assertEquals(RecoveryPath.REPLAY, assertIs<RecoveryResult.Progress>(later).path)
        val pending = start(42, saved)
        val stale = policy.resume(scope, pending.checkpoint, now.plusSeconds(1), 42)
        assertEquals(RecoveryPath.HISTORY, assertIs<RecoveryResult.Progress>(stale).path)
    }

    @Test
    fun overflowReconcilesInBoundedPagesWithoutDuplicatingLiveOverlap() {
        val records = listOf(event(1), event(2), event(3, "E2"), event(4))
        visible.add(ScopedEventId(scope, "E1"))
        val overflow = start(4, policy.checkpoint(scope, 1, now), overflowed = true)
        val first = page(overflow, records, limit = 2)
        assertEquals(2L, first.position)
        assertFalse(first.caughtUp)
        assertFalse(first.retryRequired)
        assertNull(first.checkpoint)
        val last = page(first, records, limit = 2)
        assertTrue(last.caughtUp)
        assertNotNull(last.checkpoint)
        assertEquals(listOf("E1", "E2", "E4"), visible.map { it.eventId })
    }

    @Test
    fun distinguishesPermanentLossFromRetryAndRetainsTheGapWhenLive() {
        val cutoff = now.minus(Duration.ofDays(30))
        val records = listOf(
            event(1), event(2).copy(completedAt = cutoff.plusNanos(1)),
            event(3).copy(completedAt = cutoff), RecoveryRecord.Unavailable(scope, 4), event(5),
        )
        val resolved = page(start(5, null), records)
        assertEquals(listOf("E1", "E2", "E5"), visible.map { it.eventId })
        assertTrue(resolved.caughtUp)
        assertTrue(resolved.historyIncomplete)
        assertFalse(resolved.retryRequired)
        val live = start(6, assertNotNull(resolved.checkpoint))
        assertTrue(page(live, listOf(event(6))).historyIncomplete)
    }

    @Test
    fun reauthorizesBeforeEachDeliveryAndRejectsMismatchedStreams() {
        val other = scope.copy(streamId = "other")
        val wrong = policy.applyPage(
            start(), { scope }, listOf(event(41, stream = other)), now, 1, { false }, visible::add,
        )
        assertEquals(RecoveryResult.Denied, wrong)
        assertTrue(visible.isEmpty())
        val revoked = policy.applyPage(
            start(), { scope.takeIf { visible.isEmpty() } }, listOf(event(41), event(42)), now, 2,
            visible::contains, visible::add,
        )
        assertEquals(RecoveryResult.Denied, revoked)
        assertEquals(listOf("E41"), visible.map { it.eventId })
    }

    @Test
    fun subscriberFiveRecoversOneHundredAcrossThreeIndependentStreams() {
        val expected = mutableListOf<ScopedEventId>()
        for ((index, count) in listOf(34L, 33L, 33L).withIndex()) {
            val stream = scope.copy(projectId = if (index == 2) "B" else "A", streamId = "stream-$index")
            val before = 400L
            val highWater = before + count
            val checkpoint = policy.checkpoint(stream, before, now.minusSeconds(10))
            val missed = (before + 1..highWater).map { event(it, stream = stream) }
            val arriving = event(highWater + 1, stream = stream)
            expected += missed.map { ScopedEventId(stream, it.eventId) }
            val peers = List(4) { policy.checkpoint(stream, highWater + 1, now) }
            var progress = assertIs<RecoveryResult.Progress>(policy.resume(stream, checkpoint, now, highWater))
            while (!progress.caughtUp) {
                val previous = progress.position
                val batch = missed.filter { it.position > previous }.take(7) + arriving
                progress = assertIs<RecoveryResult.Progress>(
                    policy.applyPage(progress, { stream }, batch.reversed(), now, 7, visible::contains, visible::add),
                )
                assertTrue(progress.position in (previous + 1)..(previous + 7))
                assertFalse(progress.retryRequired)
            }
            for (peer in peers) {
                val live = policy.resume(stream, peer, now, highWater + 1)
                assertTrue(assertIs<RecoveryResult.Progress>(live).caughtUp)
            }
        }
        assertEquals(100, visible.distinct().size)
        assertEquals(expected, visible)
    }

    @Test
    fun emptyHistoryIssuesAFreshCheckpoint() {
        val history = start(0, null)
        assertTrue(history.caughtUp)
        val fresh = assertNotNull(history.checkpoint)
        assertEquals(RecoveryPath.REPLAY, start(1, fresh).path)
    }

    @Test
    fun deletionWinsAgainstStaleEventsRegardlessOfOrder() {
        val gone = RecoveryRecord.Unavailable(scope, 41)
        for (records in listOf(listOf(gone, event(41)), listOf(event(41), gone))) {
            visible.clear()
            val progress = page(start(), records + event(42))
            assertTrue(progress.historyIncomplete)
            assertEquals(listOf("E42"), visible.map { it.eventId })
        }
    }

    @Test
    fun conflictingIdentitiesAtOnePositionRequireRetryWithoutDisclosure() {
        val records = listOf(event(41), event(41, "different"), event(42))
        val progress = page(start(), records)
        assertTrue(progress.retryRequired)
        assertEquals(40L, progress.position)
        assertTrue(visible.isEmpty())
    }

    @Test
    fun revokedDuringDuplicateCheckCannotDeliver() {
        var access: RecoveryScope? = scope
        val result = policy.applyPage(
            start(), { access }, listOf(event(41)), now, 1,
            alreadyApplied = { access = null; false },
            apply = visible::add,
        )
        assertEquals(RecoveryResult.Denied, result)
        assertTrue(visible.isEmpty())
    }

    @Test
    fun rejectsBlankScopeEvenOnHistoryFallback() {
        assertDenied(scope.copy(ownerId = " "), null)
        assertDenied(scope.copy(projectId = ""), null)
        assertDenied(scope.copy(streamId = " "), null)
        assertDenied(scope.copy(selectionId = ""), null)
    }

    @Test
    fun overlappingPagesDoNotDuplicateAnIdentityWithANewPosition() {
        val records = listOf(event(41), event(42, "E41"), event(43))
        val first = page(start(43), records, limit = 1)
        val next = page(first, records)
        assertTrue(next.caughtUp)
        assertEquals(listOf("E41", "E43"), visible.map { it.eventId })
    }

    @Test
    fun overflowAndExpiryRecoverActiveAndRetainedAttempts() {
        val records = listOf(event(1), event(2).copy(completedAt = now.minus(Duration.ofDays(3))))
        val saved = policy.checkpoint(scope, 1, now.minus(Duration.ofDays(2)))
        for (overflowed in listOf(false, true)) {
            visible.clear()
            val history = start(2, saved, overflowed)
            val completed = page(history, records)
            assertTrue(completed.caughtUp)
            assertFalse(completed.historyIncomplete)
            assertEquals(listOf("E1", "E2"), visible.map { it.eventId })
        }
    }

    @Test
    fun completedBatchCannotRenewWithoutAFreshHighWaterCheck() {
        val completed = page(start(), listOf(event(41), event(42)))
        val later = now.plusSeconds(901)
        val stale = page(completed, listOf(event(43)), at = later)
        val resumed = policy.resume(scope, stale.checkpoint, later, 43)
        assertEquals(RecoveryPath.HISTORY, assertIs<RecoveryResult.Progress>(resumed).path)
        assertEquals(listOf("E41", "E42"), visible.map { it.eventId })
    }

    @Test
    fun malformedIdentityStopsBeforeAnyLaterPosition() {
        val failed = page(start(), listOf(event(41, " "), event(42)))
        assertTrue(failed.retryRequired)
        assertEquals(40L, failed.position)
        assertTrue(visible.isEmpty())
    }

    @Test
    fun interruptedFirstEventRetriesFromFortyEvenAfterReceipt() {
        val failed = page(start(), listOf(event(41), event(42))) { false }
        assertEquals(40L, failed.position)
        assertTrue(failed.retryRequired)
        val retry = start(saved = assertNotNull(failed.checkpoint))
        assertTrue(page(retry, listOf(event(41), event(41), event(42))).caughtUp)
        assertEquals(listOf("E41", "E42"), visible.map { it.eventId })
    }

    @Test
    fun historyFailureKeepsVerifiedProgressWithoutIssuingALiveCheckpoint() {
        val failed = page(start(3, null), listOf(event(1), event(3)))
        assertTrue(failed.retryRequired)
        assertNull(failed.checkpoint)
        assertEquals(1L, failed.position)
        val later = page(failed, listOf(event(2), event(3)))
        assertTrue(later.caughtUp)
        assertNotNull(later.checkpoint)
        assertEquals(listOf("E1", "E2", "E3"), visible.map { it.eventId })
    }

    @Test
    fun verifiesAccessAgainOnEachPageAndAfterDelivery() {
        val progress = page(start(), listOf(event(41)), limit = 1)
        val next = listOf(event(42))
        for (access in listOf(null, scope.copy(selectionId = "different"))) {
            val result = policy.applyPage(progress, { access }, next, now, 1, visible::contains, visible::add)
            assertEquals(RecoveryResult.Denied, result)
        }
        assertEquals(listOf("E41"), visible.map { it.eventId })
        var authorized = true
        val last = policy.applyPage(progress, { scope.takeIf { authorized } }, next, now, 1, visible::contains) {
            authorized = false
            true
        }
        assertEquals(RecoveryResult.Denied, last)
    }

    @Test
    fun rejectsInvalidBoundsAndHandlesTheLastRepresentablePosition() {
        assertEquals(RecoveryResult.Denied, policy.resume(scope, null, now, -1))
        kotlin.test.assertFailsWith<IllegalArgumentException> { policy.checkpoint(scope, -1, now) }
        kotlin.test.assertFailsWith<IllegalArgumentException> { page(start(), emptyList(), limit = 0) }
        val checkpoint = policy.checkpoint(scope, Long.MAX_VALUE - 1, now)
        val last = event(1).copy(position = Long.MAX_VALUE)
        val progress = page(start(Long.MAX_VALUE, checkpoint), listOf(last))
        assertTrue(progress.caughtUp)
        assertEquals(Long.MAX_VALUE, progress.position)
    }
}
