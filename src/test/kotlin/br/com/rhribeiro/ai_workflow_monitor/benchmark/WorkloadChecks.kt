package br.com.rhribeiro.ai_workflow_monitor.benchmark

internal data class Admission(val identity: Identity, val acceptedMs: Long)

internal data class Visibility(
    val subscriber: Int,
    val id: String,
    val identity: Identity,
    val visibleMs: Long,
)

internal data class Observations(
    val admitted: Map<String, Admission>,
    val visible: List<Visibility>,
    val completed: Map<String, Evidence>,
    val recovery: Recovery? = null,
    val projectionPositions: Map<String, List<Int>> = emptyMap(),
    val rejectedIds: Set<String> = emptySet(),
)

internal data class TrialReport(
    val trialId: String,
    val timely: Map<Int, Int>,
    val latencyHistogramMs: Map<Int, Map<Long, Int>>,
    val missingVisible: Map<Int, Set<String>>,
    val mismatched: Set<String>,
    val missingAdmissions: Set<String>,
    val retries: Int,
    val evidenceMismatches: Set<String>,
    val failures: Set<String>,
    val rejectedIds: Set<String> = emptySet(),
) {
    val passed get() = failures.isEmpty()
}

internal fun ReferenceWorkload.score(actual: Observations): TrialReport {
    val failures = mutableSetOf<String>()
    val expected = events.associateBy { it.id }
    val missing = expected.keys - actual.admitted.keys
    val mismatched = mutableSetOf<String>()
    if (expected.size != 7_200 || expected.keys != actual.admitted.keys) failures += "Admission"
    if (actual.rejectedIds.isNotEmpty()) failures += "Rejected submission"
    val evidenceMismatches = (actual.completed.keys + completions.keys)
        .filterTo(mutableSetOf()) { actual.completed[it] != completions[it] }
    if (evidenceMismatches.isNotEmpty() || completions.size != 1_003) failures += "SM-05"

    fun correlate(event: FixtureEvent, observed: Identity) {
        if (event.identity != observed) mismatched += event.id
        if (event.identity.projectId != observed.projectId ||
            event.identity.workflowExecutionId != observed.workflowExecutionId
        ) failures += "BR-006"
    }

    val plan = submissions()
    for (send in plan) {
        if (send.retry) continue
        val admission = actual.admitted[send.event.id] ?: continue
        correlate(send.event, admission.identity)
        if (admission.acceptedMs < send.atMs) failures += "Invalid acceptance time"
    }
    val seen = subscribers.associateWith { mutableSetOf<String>() }
    val latency = subscribers.associateWith { mutableMapOf<Long, Int>() }
    for (update in actual.visible) {
        val event = expected[update.id]
        val admission = actual.admitted[update.id]
        if (event == null || admission == null || update.subscriber !in subscribers) {
            failures += "Unexpected delivery"
            continue
        }
        correlate(event, update.identity)
        if (!seen.getValue(update.subscriber).add(update.id)) {
            failures += "SM-02"
            continue
        }
        val elapsed = update.visibleMs - admission.acceptedMs
        if (elapsed < 0) failures += "Invalid visibility time"
        latency.getValue(update.subscriber).merge(elapsed, 1, Int::plus)
    }
    val timely = latency.mapValues { (_, histogram) -> histogram.filterKeys { it in 0L..2_000L }.values.sum() }
    val missingVisible = seen.mapValues { (subscriber, ids) ->
        val required = if (subscriber == 5 && recovery == Recovery.DENIED) {
            events.filter { it.offsetMs < 120_000L }.mapTo(mutableSetOf()) { it.id }
        } else expected.keys
        required - ids
    }
    if (scenario == Scenario.CONTINUOUS && timely.values.any { it < 6_840 }) failures += "SM-01"
    if (mismatched.size > 72) failures += "SM-03"
    if (scenario != Scenario.CONTINUOUS && missingVisible.values.any { it.isNotEmpty() }) failures += "Missing activity"
    if (actual.recovery != recovery || !validRecovery(actual)) failures += "SM-04"
    if (scenario == Scenario.RETRY && !validProjections(actual)) failures += "BR-004"
    if (scenario == Scenario.PRODUCER_OUTAGE && !peersContinued(actual)) failures += "Stalled producer"
    return TrialReport(
        trialId = trialId,
        timely = timely,
        latencyHistogramMs = latency,
        missingVisible = missingVisible,
        mismatched = mismatched,
        missingAdmissions = missing,
        retries = plan.count { it.retry },
        evidenceMismatches = evidenceMismatches,
        failures = failures,
        rejectedIds = actual.rejectedIds,
    )
}

private fun ReferenceWorkload.validProjections(actual: Observations): Boolean =
    events.filter { it.evidence != null }.all { terminal ->
        val positions = actual.projectionPositions[terminal.identity.workflowExecutionId].orEmpty()
        positions.lastOrNull() == terminal.position && positions.zipWithNext().all { (a, b) -> a <= b }
    }

private fun ReferenceWorkload.peersContinued(actual: Observations): Boolean =
    events.filter { it.offsetMs in interruption && it.identity != events.first().identity }
        .groupBy { it.identity }
        .values.all { peer -> peer.any { actual.admitted[it.id]?.acceptedMs in interruption } }

private fun ReferenceWorkload.validRecovery(actual: Observations): Boolean {
    if (recovery == null) return true
    val continuing = mutableSetOf<Int>()
    for (update in actual.visible) {
        if (update.subscriber in continuousSubscribers) {
            if (update.visibleMs in interruption) continuing += update.subscriber
        } else if (update.visibleMs in interruption ||
            (recovery == Recovery.DENIED && update.visibleMs >= interruption.first)
        ) {
            return false
        }
    }
    return continuing.containsAll(continuousSubscribers.toList())
}
