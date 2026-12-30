package br.com.rhribeiro.ai_workflow_monitor.benchmark

import org.junit.jupiter.api.Test
import kotlin.test.assertEquals
import kotlin.test.assertContentEquals
import kotlin.test.assertFalse
import kotlin.test.assertTrue
import tools.jackson.databind.json.JsonMapper

class ReferenceWorkloadTest {
    @Test
    fun `each continuous trial schedules the whole approved workload`() {
        for (number in 1..3) {
            assertEquals(7_200, ReferenceWorkload(number).events.size)
        }
    }

    @Test
    fun `seed has equal projects and evidence for each completed execution`() {
        val history = ReferenceWorkload(1).seed()
        val counts = mutableMapOf<String, Int>()
        val ids = mutableSetOf<String>()
        val completed = mutableSetOf<String>()
        for (event in history) {
            assertTrue(ids.add(event.id))
            assertTrue(event.offsetMs in -86_400_000L until 0L)
            counts.merge(event.identity.projectId, 1, Int::plus)
            if (event.evidence != null) {
                assertEquals(100, event.position)
                assertTrue(completed.add(event.identity.workflowExecutionId))
            }
        }
        assertEquals(mapOf("A" to 50_000, "B" to 50_000), counts)
        assertEquals(1_000, completed.size)
        assertTrue(history.zip(ReferenceWorkload(3).seed()).all { (left, right) -> left == right })
    }

    @Test
    fun `burst replaces the steady rate with exact spacing and distinct live identities`() {
        val ids = mutableSetOf<String>()
        for (number in 1..3) {
            val events = ReferenceWorkload(number).events
            val runs = events.groupBy { it.identity }
            assertEquals(listOf("A", "A", "B"), runs.keys.map { it.projectId })
            assertEquals(listOf("AWM-001", "AWM-002", "AWM-003"), runs.keys.map { it.taskId })
            assertEquals(3, runs.keys.map { it.worktreeId }.distinct().size)
            assertEquals(3, runs.keys.map { it.branch }.distinct().size)
            assertEquals(3, runs.keys.map { it.agentRunId }.distinct().size)
            for (run in runs.values) {
                assertEquals((1..2_400).toList(), run.map { it.position })
                assertEquals(run.last(), run.single { it.evidence != null })
            }
            var expectedTime = 0L
            events.forEachIndexed { index, event ->
                assertTrue(ids.add(event.id))
                assertEquals(events[index % 3].identity, event.identity)
                assertEquals(expectedTime, event.offsetMs)
                expectedTime += if (expectedTime in 300_000L until 330_000L) 20 else 100
            }
            assertEquals(600_000L, expectedTime)
        }
    }

    @Test
    fun `each block of twenty has the specified UTF-8 byte mix and decodable identifiers`() {
        val mapper = JsonMapper.builder().build()
        val sizes = List(16) { 1_024 } + List(3) { 4_096 } + 16_384
        ReferenceWorkload(1).events.forEachIndexed { index, event ->
            val bytes = event.encode()
            assertEquals(sizes[index % 20], bytes.size)
            val json = mapper.readTree(bytes)
            assertEquals(event.id, json.get("id").asString())
            assertEquals(event.identity.workflowExecutionId, json.at("/data/identity/workflowExecutionId").asString())
        }
    }

    @Test
    fun `retry plan repeats exact bodies and presents one late event after completion`() {
        val trial = ReferenceWorkload(1, Scenario.RETRY)
        val sends = trial.submissions()
        assertEquals(7_272, sends.size)
        assertEquals(1, sends.count { it.ackLost })
        assertTrue(sends.zipWithNext().all { (a, b) -> a.atMs <= b.atMs })
        val byId = sends.groupBy { it.event.id }
        val duplicates = trial.events.filterIndexed { index, _ -> (index + 1) % 100 == 0 }
        assertEquals(duplicates.map { it.id }.toSet(), byId.filterValues { it.size == 2 }.keys)
        for (retry in duplicates) {
            val pair = byId.getValue(retry.id)
            assertContentEquals(pair.first().event.encode(), pair.last().event.encode())
        }
        val primary = sends.filterNot { it.retry }.map { it.event }
        assertEquals(trial.events.toSet(), primary.toSet())
        val firstRun = primary.filter { it.identity == primary.first().identity }
        assertEquals(listOf(2_400, 2_399), firstRun.takeLast(2).map { it.position })
    }

    @Test
    fun `outage buffers one stream for ten seconds and leaves the other two running`() {
        val trial = ReferenceWorkload(1, Scenario.PRODUCER_OUTAGE)
        val sends = trial.submissions()
        val offline = trial.events.first().identity
        val delayed = sends.filter { it.atMs != it.event.offsetMs }
        assertEquals(34, delayed.size)
        assertTrue(delayed.all { it.event.identity == offline && it.atMs == 130_000L })
        assertEquals(66, sends.count { it.atMs in 120_000L until 130_000L })
        assertEquals(2, sends.filter { it.atMs in 120_000L until 130_000L }.map { it.event.identity }.distinct().size)
        assertEquals(trial.events.size, sends.size)
        assertEquals(trial.events.toSet(), sends.map { it.event }.toSet())
    }

    @Test
    fun `subscriber five misses 100 IDs and recovery paths change only after 15 minutes`() {
        val plans = mapOf(
            Scenario.DISCONNECT to Recovery.REPLAY,
            Scenario.BEFORE_LIMIT to Recovery.REPLAY,
            Scenario.AT_LIMIT to Recovery.REPLAY,
            Scenario.AFTER_LIMIT to Recovery.HISTORY,
            Scenario.TWO_DAYS to Recovery.HISTORY,
            Scenario.REVOKED to Recovery.DENIED,
            Scenario.DELETED to Recovery.DENIED,
        )
        val distinct = mutableSetOf<String>()
        for ((scenario, expected) in plans) {
            val trial = ReferenceWorkload(1, scenario)
            assertTrue(distinct.add(trial.events.first().id))
            assertEquals(expected, trial.recovery)
            assertEquals(100, trial.missed.size)
            assertTrue(trial.missed.all { it.offsetMs in 120_000L until 130_000L })
            assertEquals(1..4, trial.continuousSubscribers)
            assertEquals(trial.events[1_199].id, trial.resumeAfterId)
        }
    }

    private fun ReferenceWorkload.synthetic(): Observations {
        val admissions = submissions().filterNot { it.retry }.associate {
            it.event.id to Admission(it.event.identity, it.atMs)
        }
        val visible = subscribers.flatMap { subscriber ->
            events.mapNotNull { event ->
                val accepted = admissions.getValue(event.id).acceptedMs
                val at = when {
                    subscriber == 5 && recovery == Recovery.DENIED && event.offsetMs >= 120_000L ->
                        return@mapNotNull null
                    subscriber == 5 && recovery != null && event.offsetMs in 120_000L until 130_000L -> 130_000L
                    else -> accepted + 50
                }
                Visibility(subscriber, event.id, event.identity, at)
            }
        }
        val positions = submissions().groupBy({ it.event.identity.workflowExecutionId }, { it.event.position })
            .mapValues { (_, received) -> received.runningReduce(::maxOf) }
        return Observations(admissions, visible, completions, recovery, positions)
    }

    @Test
    fun `reports distinguish three complete continuous trials and missing admissions`() {
        for (number in 1..3) {
            val trial = ReferenceWorkload(number)
            val actual = trial.synthetic()
            val report = trial.score(actual)
            assertTrue(report.passed)
            assertEquals(trial.trialId, report.trialId)
            assertEquals(1_003, actual.completed.size)
            assertEquals(36_000, actual.visible.size)
            assertEquals((1..5).associateWith { 7_200 }, report.timely)
            val omitted = trial.events.first().id
            val reduced = trial.score(actual.copy(
                admitted = actual.admitted - omitted,
                visible = actual.visible.filterNot { it.id == omitted },
            ))
            assertEquals(setOf(omitted), reduced.missingAdmissions)
            assertFalse(reduced.passed)
        }
    }

    @Test
    fun `two seconds is timely and 6840 is required for each subscriber separately`() {
        val trial = ReferenceWorkload(1)
        val actual = trial.synthetic()
        val boundary = actual.visible.drop(360).map { observation ->
            observation.copy(visibleMs = actual.admitted.getValue(observation.id).acceptedMs + 2_000)
        }
        val atLimit = trial.score(actual.copy(visible = boundary))
        assertEquals(6_840, atLimit.timely[1])
        assertEquals(360, atLimit.missingVisible.getValue(1).size)
        assertEquals(mapOf(2_000L to 6_840), atLimit.latencyHistogramMs[1])
        assertTrue(atLimit.passed)
        val late = boundary.first().copy(visibleMs = boundary.first().visibleMs + 1)
        assertFalse(trial.score(actual.copy(visible = listOf(late) + boundary.drop(1))).passed)
        val impossible = boundary.first().copy(visibleMs = -1)
        assertFalse(trial.score(actual.copy(visible = listOf(impossible) + boundary.drop(1))).passed)
    }

    @Test
    fun `correlation needs 7128 correct unique IDs and isolation failures always fail`() {
        val trial = ReferenceWorkload(2)
        val actual = trial.synthetic()
        fun withMismatches(count: Int): TrialReport {
            val changed = actual.admitted.toMutableMap()
            trial.events.take(count).forEach {
                val wrongAgent = it.identity.copy(agentRunId = "different-agent")
                changed[it.id] = changed.getValue(it.id).copy(identity = wrongAgent)
            }
            return trial.score(actual.copy(admitted = changed))
        }
        assertTrue(withMismatches(72).passed)
        assertFalse(withMismatches(73).passed)
        val first = actual.visible.first()
        val wrongIdentities = listOf(
            first.identity.copy(projectId = "B"),
            first.identity.copy(workflowExecutionId = "other"),
        )
        for (wrong in wrongIdentities) {
            val visible = listOf(first.copy(identity = wrong)) + actual.visible.drop(1)
            assertFalse(trial.score(actual.copy(visible = visible)).passed)
        }
    }

    @Test
    fun `the right number of completed executions cannot hide wrong evidence`() {
        val trial = ReferenceWorkload(3)
        val actual = trial.synthetic()
        val id = actual.completed.keys.first()
        assertFalse(trial.score(actual.copy(completed = actual.completed - id)).passed)
        val stale = actual.completed.getValue(id).copy(review = "wrong-review")
        assertFalse(trial.score(actual.copy(completed = actual.completed + (id to stale))).passed)
    }

    @Test
    fun `duplicate attempts must yield one visible activity and no projection regression`() {
        val trial = ReferenceWorkload(1, Scenario.RETRY)
        val actual = trial.synthetic()
        assertTrue(trial.score(actual).passed)
        assertFalse(trial.score(actual.copy(visible = actual.visible + actual.visible.first())).passed)
        val id = trial.events.first().identity.workflowExecutionId
        val regression = actual.projectionPositions + (id to listOf(2_400, 2_399, 2_400))
        assertFalse(trial.score(actual.copy(projectionPositions = regression)).passed)
    }

    @Test
    fun `missed events must be recovered exactly once by the correct path`() {
        for (scenario in listOf(Scenario.DISCONNECT, Scenario.AT_LIMIT, Scenario.AFTER_LIMIT, Scenario.TWO_DAYS)) {
            val trial = ReferenceWorkload(1, scenario)
            val actual = trial.synthetic()
            val missed = actual.visible.first { it.subscriber == 5 && it.id == trial.missed.first().id }
            assertTrue(trial.score(actual).passed)
            assertFalse(trial.score(actual.copy(visible = actual.visible - missed)).passed)
            assertFalse(trial.score(actual.copy(visible = actual.visible + missed)).passed)
            assertFalse(trial.score(actual.copy(recovery = null)).passed)
        }
    }

    @Test
    fun `no protected updates after revocation or deletion`() {
        for (scenario in listOf(Scenario.REVOKED, Scenario.DELETED)) {
            val trial = ReferenceWorkload(1, scenario)
            val actual = trial.synthetic()
            assertTrue(trial.score(actual).passed)
            val event = trial.missed.first()
            val leak = Visibility(5, event.id, event.identity, 130_000)
            assertFalse(trial.score(actual.copy(visible = actual.visible + leak)).passed)
        }
    }

    @Test
    fun `producer outage still requires the complete event set and uninterrupted peers`() {
        val trial = ReferenceWorkload(1, Scenario.PRODUCER_OUTAGE)
        val actual = trial.synthetic()
        assertTrue(trial.score(actual).passed)
        val lost = trial.events.first { it.offsetMs == 120_000L }
        assertFalse(trial.score(actual.copy(admitted = actual.admitted - lost.id)).passed)
        val stalled = actual.admitted.mapValues { (_, value) ->
            if (value.acceptedMs in 120_000L until 130_000L) value.copy(acceptedMs = 130_000) else value
        }
        val later = actual.visible.map { it.copy(visibleMs = stalled.getValue(it.id).acceptedMs + 50) }
        assertTrue("Stalled producer" in trial.score(actual.copy(admitted = stalled, visible = later)).failures)
    }

    @Test
    fun `revocation also prevents delayed disclosure of pre-gap records`() {
        val trial = ReferenceWorkload(1, Scenario.REVOKED)
        val actual = trial.synthetic()
        val early = actual.visible.first { it.subscriber == 5 }
        val delayed = actual.visible - early + early.copy(visibleMs = 130_001)
        assertFalse(trial.score(actual.copy(visible = delayed)).passed)
    }

    @Test
    fun `uninterrupted subscribers must keep receiving traffic during the outage`() {
        val trial = ReferenceWorkload(2, Scenario.DISCONNECT)
        val actual = trial.synthetic()
        val stalled = actual.visible.map {
            if (it.subscriber == 2 && it.visibleMs in 120_000L until 130_000L) it.copy(visibleMs = 130_000) else it
        }
        assertFalse(trial.score(actual.copy(visible = stalled)).passed)
    }

    @Test
    fun `a different trial or subscriber cannot fill an observation slot`() {
        val trial = ReferenceWorkload(1)
        val actual = trial.synthetic()
        val first = actual.visible.first()
        for (invalid in listOf(first.copy(subscriber = 6), first.copy(id = "unknown"))) {
            assertFalse(trial.score(actual.copy(visible = actual.visible.drop(1) + invalid)).passed)
        }
        assertFalse(ReferenceWorkload(2).score(actual).passed)
    }

    @Test
    fun `rejection of a retry is recorded separately even when its first admission succeeded`() {
        val trial = ReferenceWorkload(1, Scenario.RETRY)
        val rejected = trial.events[99].id
        val report = trial.score(trial.synthetic().copy(rejectedIds = setOf(rejected)))
        assertTrue(report.missingAdmissions.isEmpty())
        assertEquals(72, report.retries)
        assertEquals(setOf(rejected), report.rejectedIds)
        assertFalse(report.passed)
    }

    @Test
    fun `every scenario can encode its terminal events with reproducible evidence`() {
        val mapper = JsonMapper.builder().build()
        for (scenario in Scenario.entries) {
            val trial = ReferenceWorkload(3, scenario)
            val terminal = trial.events.takeLast(3)
            val repeated = ReferenceWorkload(3, scenario).events.takeLast(3)
            terminal.zip(repeated).forEach { (event, replay) ->
                val encoded = event.encode()
                assertContentEquals(encoded, replay.encode())
                val expected = trial.completions.getValue(event.identity.workflowExecutionId)
                assertEquals(expected.acceptance, mapper.readTree(encoded).at("/data/evidence/acceptance").asString())
            }
        }
    }

    @Test
    fun `fixture tracks all identity fields supplied by an observation`() {
        val trial = ReferenceWorkload(1)
        val actual = trial.synthetic()
        val first = actual.visible.first()
        val wrong = first.copy(identity = first.identity.copy(worktreeId = "wrong-tree"))
        val report = trial.score(actual.copy(visible = actual.visible.drop(1) + wrong))
        assertEquals(setOf(first.id), report.mismatched)
    }
}
