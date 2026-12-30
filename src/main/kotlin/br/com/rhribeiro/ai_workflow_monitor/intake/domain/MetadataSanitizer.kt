package br.com.rhribeiro.ai_workflow_monitor.intake.domain

import java.time.Instant

private const val FILE_UPDATE = "FILE_UPDATE"

/** One permitted binding resolved by the caller for this invocation only. */
data class FileUpdateScope(
    val projectId: String,
    val executionId: String,
    val agentId: String,
    val fileRef: String,
)

sealed interface SanitizationResult

enum class Rejection : SanitizationResult { DENIED, INVALID_METADATA, SANITIZATION_FAILED }

enum class UpdateStatus(val summary: String) {
    FAILED("File update failed"),
    SUCCEEDED("File update succeeded"),
}

data class SanitizedFileUpdate(
    val projectId: String,
    val executionId: String,
    val agentId: String,
    val fileRef: String,
    val occurredAt: Instant,
    val status: UpdateStatus,
    val count: Long?,
) : SanitizationResult {
    val operation: String = FILE_UPDATE
    val summary: String = status.summary
}

object MetadataSanitizer {
    private val reference = Regex("[A-Za-z0-9][A-Za-z0-9_-]{0,63}")
    private val validTimes = Instant.parse("0001-01-01T00:00:00Z")..Instant.parse("9999-12-31T23:59:59.999999999Z")

    /**
     * Resolve scope afresh for every delivery, including replay. The decoder supplies a bounded,
     * case-sensitive snapshot or null for malformed encoding or duplicates detected before key collapse.
     * Only a SanitizedFileUpdate may leave intake. Never forward a decoder exception or its message.
     */
    fun sanitize(scope: FileUpdateScope?, decode: () -> Map<String, *>?): SanitizationResult {
        if (scope == null) return Rejection.DENIED
        return try {
            val fields = decode()
            when {
                fields == null -> Rejection.INVALID_METADATA
                scope.projectId != fields["projectId"] -> Rejection.DENIED
                !scope.matchesReferences(fields) -> Rejection.INVALID_METADATA
                else -> project(scope, fields)
            }
        } catch (_: InterruptedException) {
            Thread.currentThread().interrupt()
            Rejection.SANITIZATION_FAILED
        } catch (_: Exception) {
            Rejection.SANITIZATION_FAILED
        }
    }

    private fun FileUpdateScope.matchesReferences(fields: Map<String, *>): Boolean =
        listOf(projectId, executionId, agentId, fileRef).all(reference::matches) &&
            executionId == fields["executionId"] && agentId == fields["agentId"] && fileRef == fields["fileRef"]

    private fun project(scope: FileUpdateScope, fields: Map<String, *>): SanitizationResult {
        val time = (fields["occurredAt"] as? Instant)?.takeIf { it in validTimes }
        val label = fields["status"]
        val status = UpdateStatus.entries.find { it.name == label }
        if (time == null || status == null || FILE_UPDATE != fields["operation"]) {
            return Rejection.INVALID_METADATA
        }
        return SanitizedFileUpdate(
            scope.projectId,
            scope.executionId,
            scope.agentId,
            scope.fileRef,
            time,
            status,
            optionalCount(fields["count"]),
        )
    }

    private fun optionalCount(value: Any?): Long? = when (value) {
        is Int -> value.toLong()
        is Long -> value
        else -> null
    }?.takeIf { it >= 0 }
}
