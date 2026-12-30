package br.com.rhribeiro.ai_workflow_monitor.benchmark

import tools.jackson.databind.json.JsonMapper

internal data class Identity(
    val projectId: String,
    val taskId: String,
    val workflowExecutionId: String,
    val agentRunId: String,
    val repositoryId: String = "repo-$projectId",
    val branch: String = "task/$taskId",
    val worktreeId: String = "wt-$taskId",
    val revision: String = "6c1b2e400e2c274312e001efe19fc779c7ec22da",
    val sessionId: String = "session-$workflowExecutionId",
    val attemptId: String = "attempt-01",
)

internal data class Evidence(val gate: String, val review: String, val acceptance: String)

internal data class FixtureEvent(
    val id: String,
    val identity: Identity,
    val position: Int,
    val offsetMs: Long,
    val sizeBytes: Int,
    val evidence: Evidence?,
) {
    // Private fixture envelope. No dependency on an unpublished ingestion schema.
    fun encode(): ByteArray {
        val data = mutableMapOf<String, Any>(
            "identity" to identity,
            "position" to position,
            "offsetMs" to offsetMs,
            "padding" to "",
        )
        if (evidence != null) data["evidence"] = evidence
        val envelope = mapOf(
            "specversion" to "1.0",
            "source" to "urn:awm:fixture",
            "id" to id,
            "type" to if (evidence == null) "fixture.activity" else "fixture.completed",
            "data" to data,
        )
        val remaining = sizeBytes - mapper.writeValueAsBytes(envelope).size
        require(remaining >= 0)
        data["padding"] = "x".repeat(remaining)
        return mapper.writeValueAsBytes(envelope)
    }

    private companion object {
        val mapper = JsonMapper.builder().build()
    }
}

internal enum class Scenario(val gapMs: Long? = null) {
    CONTINUOUS, RETRY, PRODUCER_OUTAGE, DISCONNECT(10_000), BEFORE_LIMIT(899_999),
    AT_LIMIT(900_000), AFTER_LIMIT(900_001), TWO_DAYS(172_800_000), REVOKED(172_800_000), DELETED(172_800_000),
}

internal enum class Recovery { REPLAY, HISTORY, DENIED }

internal data class Submission(
    val event: FixtureEvent,
    val atMs: Long,
    val retry: Boolean = false,
    val ackLost: Boolean = false,
)

internal class ReferenceWorkload(val number: Int, val scenario: Scenario = Scenario.CONTINUOUS) {
    init {
        require(number in 1..3)
    }

    val trialId = "trial-$number-${scenario.name}"
    val subscribers = 1..5
    val recovery = when {
        scenario.gapMs == null -> null
        scenario == Scenario.REVOKED || scenario == Scenario.DELETED -> Recovery.DENIED
        scenario.gapMs <= 900_000 -> Recovery.REPLAY
        else -> Recovery.HISTORY
    }
    val continuousSubscribers = if (recovery == null) subscribers else 1..4
    val interruption = 120_000L until 130_000L

    // Long-gap variants advance the checkpoint clock over the same disconnected batch.
    val missed by lazy { if (recovery == null) emptyList() else events.filter { it.offsetMs in interruption } }
    val resumeAfterId by lazy {
        if (recovery == null) null else events.last { it.offsetMs < interruption.first }.id
    }

    fun submissions(): List<Submission> = when (scenario) {
        Scenario.RETRY -> retries()
        Scenario.PRODUCER_OUTAGE -> events.map { event ->
            val queued = event.identity == live.first() && event.offsetMs in interruption
            Submission(event, if (queued) 130_000L else event.offsetMs)
        }.sortedBy { it.atMs }
        else -> events.map { Submission(it, it.offsetMs) }
    }

    private fun retries(): List<Submission> = buildList {
        // Swap only the final two positions of execution one, preserving the original send slots.
        val terminal = events.indexOfLast { it.identity == live.first() }
        val previous = terminal - live.size
        events.forEachIndexed { index, slot ->
            val source = when (index) {
                terminal -> previous
                previous -> terminal
                else -> index
            }
            val event = events[source]
            add(Submission(event, slot.offsetMs, ackLost = source == 99))
            if ((source + 1) % 100 == 0) add(Submission(event, slot.offsetMs + 1, retry = true))
        }
    }

    private val taskIds = listOf("AWM-001", "AWM-002", "AWM-003")
    private val live = listOf("A", "A", "B").mapIndexed { index, project ->
        identity(project, "$trialId-live-$index", index)
    }

    private val seedRuns = List(1_000) { run ->
        val slot = if (run % 2 == 0) run / 2 % 2 else 2
        identity(live[slot].projectId, "seed-$run", slot)
    }

    fun seed(): Sequence<FixtureEvent> = sequence {
        seedRuns.forEachIndexed { run, owner ->
            for (position in 1..100) {
                val offset = -100_000L + run * 100 + position - 1
                val outcome = if (position == 100) evidence(owner) else null
                yield(FixtureEvent("seed-$run-$position", owner, position, offset, 1_024, outcome))
            }
        }
    }

    val events: List<FixtureEvent> by lazy {
        buildList {
            repeat(600) { second ->
                val rate = if (second in 300..329) 50 else 10
                repeat(rate) { slot ->
                    val index = size
                    val owner = live[index % 3]
                    val position = index / 3 + 1
                    val bytes = when (index % 20) {
                        in 0..15 -> 1_024
                        in 16..18 -> 4_096
                        else -> 16_384
                    }
                    val offset = second * 1_000L + slot * (1_000 / rate)
                    val outcome = if (position == 2_400) evidence(owner) else null
                    add(FixtureEvent("$trialId-${index + 1}", owner, position, offset, bytes, outcome))
                }
            }
        }
    }

    val completions = (seedRuns + live).associate { it.workflowExecutionId to evidence(it) }

    private fun identity(project: String, execution: String, slot: Int) =
        Identity(project, taskIds[slot], execution, "agent-$execution")

    private fun evidence(owner: Identity): Evidence {
        val id = owner.workflowExecutionId
        return Evidence("gate-$id", "review-$id", "acceptance-$id")
    }
}
