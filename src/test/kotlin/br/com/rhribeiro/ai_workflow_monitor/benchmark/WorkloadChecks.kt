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
    val expected = events.associateBy { it.id }
    val plan = submissions()
    val measurements = DeliveryMeasurements(subscribers)
    val failures = measurements.failures
    if (expected.size != 7_200 || expected.keys != actual.admitted.keys) failures += "Admission"
    if (actual.rejectedIds.isNotEmpty()) failures += "Rejected submission"

    val evidenceMismatches = (actual.completed.keys + completions.keys)
        .filterTo(mutableSetOf()) { actual.completed[it] != completions[it] }
    if (evidenceMismatches.isNotEmpty() || completions.size != 1_003) failures += "SM-05"

    plan.filterNot { it.retry }.forEach { send ->
        actual.admitted[send.event.id]?.let { measurements.recordAdmission(send.event, it, send.atMs) }
    }
    actual.visible.forEach { update ->
        measurements.recordVisibility(update, expected[update.id], actual.admitted[update.id])
    }
    val timely = measurements.latency.mapValues { (_, histogram) ->
        histogram.filterKeys { it in 0L..2_000L }.values.sum()
    }
    val missingVisible = measurements.seen.mapValues { (subscriber, ids) ->
        requiredIds(subscriber, expected.keys) - ids
    }
    failures += scenarioFailures(actual, timely, missingVisible, measurements.mismatched.size)
    return TrialReport(
        trialId = trialId,
        timely = timely,
        latencyHistogramMs = measurements.latency,
        missingVisible = missingVisible,
        mismatched = measurements.mismatched,
        missingAdmissions = expected.keys - actual.admitted.keys,
        retries = plan.count { it.retry },
        evidenceMismatches = evidenceMismatches,
        failures = failures,
        rejectedIds = actual.rejectedIds,
    )
}

private class DeliveryMeasurements(subscribers: Iterable<Int>) {
    val failures = mutableSetOf<String>()
    val mismatched = mutableSetOf<String>()
    val seen = subscribers.associateWith { mutableSetOf<String>() }
    val latency = subscribers.associateWith { mutableMapOf<Long, Int>() }

    fun recordAdmission(event: FixtureEvent, admission: Admission, sentAt: Long) {
        correlate(event, admission.identity)
        if (admission.acceptedMs < sentAt) failures += "Invalid acceptance time"
    }

    fun recordVisibility(update: Visibility, event: FixtureEvent?, admission: Admission?) {
        val delivered = seen[update.subscriber]
        if (event == null || admission == null || delivered == null) {
            failures += "Unexpected delivery"
            return
        }
        correlate(event, update.identity)
        if (delivered.add(update.id)) {
            val elapsed = update.visibleMs - admission.acceptedMs
            if (elapsed < 0) failures += "Invalid visibility time"
            latency.getValue(update.subscriber).merge(elapsed, 1, Int::plus)
        } else {
            failures += "SM-02"
        }
    }

    private fun correlate(event: FixtureEvent, observed: Identity) {
        if (event.identity != observed) mismatched += event.id
        if (event.identity.projectId != observed.projectId ||
            event.identity.workflowExecutionId != observed.workflowExecutionId
        ) failures += "BR-006"
    }
}

private fun ReferenceWorkload.requiredIds(subscriber: Int, expectedIds: Set<String>): Set<String> =
    if (subscriber == 5 && recovery == Recovery.DENIED) {
        events.filter { it.offsetMs < 120_000L }.mapTo(mutableSetOf()) { it.id }
    } else {
        expectedIds
    }

private fun ReferenceWorkload.scenarioFailures(
    actual: Observations,
    timely: Map<Int, Int>,
    missingVisible: Map<Int, Set<String>>,
    mismatches: Int,
): Set<String> = buildSet {
    if (scenario == Scenario.CONTINUOUS && timely.values.any { it < 6_840 }) add("SM-01")
    if (mismatches > 72) add("SM-03")
    if (scenario != Scenario.CONTINUOUS && missingVisible.values.any { it.isNotEmpty() }) add("Missing activity")
    if (actual.recovery != recovery || !validRecovery(actual)) add("SM-04")
    if (scenario == Scenario.RETRY && !validProjections(actual)) add("BR-004")
    if (scenario == Scenario.PRODUCER_OUTAGE && !peersContinued(actual)) add("Stalled producer")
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
    val valid = actual.visible.all { update ->
        if (update.subscriber in continuousSubscribers) {
            if (update.visibleMs in interruption) continuing += update.subscriber
            true
        } else {
            update.visibleMs !in interruption &&
                (recovery != Recovery.DENIED || update.visibleMs < interruption.first)
        }
    }
    return valid && continuing.containsAll(continuousSubscribers.toList())
}
