package br.com.rhribeiro.ai_workflow_monitor.intake.domain

import java.time.Instant
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFalse
import kotlin.test.assertTrue

class MetadataSanitizerTest {
    private val scope = FileUpdateScope("A", "E", "G", "F")
    private val time = Instant.parse("2026-12-29T12:00:00Z")
    private val input = mapOf<String, Any?>(
        "projectId" to "A",
        "executionId" to "E",
        "agentId" to "G",
        "fileRef" to "F",
        "operation" to "FILE_UPDATE",
        "status" to "FAILED",
        "occurredAt" to time,
        "count" to 0,
    )
    private val expected = SanitizedFileUpdate("A", "E", "G", "F", time, UpdateStatus.FAILED, 0L)

    @Test
    fun f01PreservesZeroAndBuildsOnlyTheApprovedRecord() {
        val fields = input + mapOf("extension" to listOf("CANARY_FIVE"), "summary" to "CANARY_FOUR")
        verify(expected) { fields }
        assertEquals(
            setOf(
                "projectId", "executionId", "agentId", "fileRef", "occurredAt",
                "status", "count", "operation", "summary",
            ),
            SanitizedFileUpdate::class.java.declaredFields.map { it.name }.toSet(),
        )
    }

    @Test
    fun f02OmitsNestedTokenAndUnsafeOptionalCounts() {
        val nested = listOf(mapOf("AcCeSs_ToKeN" to "CANARY_TWO"))
        for (invalid in listOf(nested, "CANARY_TWO", -1, -1L, 1.5, true, null)) {
            verify(expected.copy(count = null)) { input + mapOf("metadata" to nested, "count" to invalid) }
        }
    }

    @Test
    fun f03OmitsCredentialsRegardlessOfKeySpelling() {
        val keys = listOf("Authorization", "COOKIE", "password", "Api-Key", "api_key")
        verify(expected) { input + keys.associateWith { "CANARY_THREE" } }
    }

    @Test
    fun f04KeepsTheReferenceWithoutRetainingSourceContentOrPaths() {
        val fields = listOf("arguments", "environment", "toolOutput", "diff", "path", "command", "stackTrace")
        verify(expected) { input + fields.associateWith { "/private/CANARY_FOUR" } }
    }

    @Test
    fun f05NeverReadsAnUnknownExtension() {
        val extension = listOf("prompt", "response", "privateReasoning").associateWith { "CANARY_FIVE" }
        val fields = input + ("unknown" to listOf(extension))
        verify(expected) {
            object : Map<String, Any?> by fields {
                override val entries: Set<Map.Entry<String, Any?>> get() = error("Unexpected traversal")
                override fun get(key: String): Any? = input.getValue(key)
            }
        }
    }

    @Test
    fun f06RejectsUnboundIdentifiersAndUnsafeValuesEvenWhenTheyMatchTheScope() {
        for (key in listOf("executionId", "agentId", "fileRef")) {
            verify(Rejection.INVALID_METADATA) { input - key }
            verify(Rejection.INVALID_METADATA) { input + (key to "other") }
        }
        val invalid = listOf("", "x".repeat(65), "https://u:CANARY_SIX@invalid", "BEGIN KEY\nCANARY_SIX\nEND")
        for (id in invalid) {
            verify(Rejection.INVALID_METADATA, scope.copy(executionId = id)) { input + ("executionId" to id) }
        }
        verify(Rejection.INVALID_METADATA, scope.copy(fileRef = "../private")) { input + ("fileRef" to "../private") }
    }

    @Test
    fun f07RejectsDuplicateIdentityAndInvalidEncodingBeforeProjection() {
        val pairs = input.toList() + ("agentId" to "CANARY_SEVEN")
        verify(Rejection.INVALID_METADATA) {
            if (pairs.distinctBy { it.first }.size != pairs.size) null else pairs.toMap()
        }
        verify(Rejection.INVALID_METADATA) { null } // Decoder could not establish valid encoding.
    }

    @Test
    fun f07RejectsFailuresAndNeverRetriesOrReflectsExceptions() {
        var attempts = 0
        verify(Rejection.SANITIZATION_FAILED) {
            attempts++
            error("CANARY_SEVEN")
        }
        assertEquals(1, attempts)
        verify(Rejection.SANITIZATION_FAILED) {
            object : Map<String, Any?> by input {
                override fun get(key: String): Any? =
                    if (key == "count") throw IllegalArgumentException("CANARY_SEVEN") else input[key]
            }
        }
    }

    @Test
    fun f08DeniesMissingScopeMismatchAndRevokedReplayIndistinguishably() {
        verify(Rejection.DENIED) { input + ("projectId" to "B") }
        verify(Rejection.DENIED) { input - "projectId" }
        verify(Rejection.DENIED) { input + ("projectId" to listOf("A")) }
        verify(expected) { input }
        verify(Rejection.DENIED, null) { error("Revoked scope must not decode") }
    }

    @Test
    fun f09PreservesValidKeyIdentifiersAndDistinguishesAbsenceFromZero() {
        val id = "KEY-" + "x".repeat(60)
        val fields = input + mapOf("executionId" to id, "status" to "SUCCEEDED")
        val success = expected.copy(executionId = id, count = null, status = UpdateStatus.SUCCEEDED)
        verify(success, scope.copy(executionId = id)) { fields - "count" }
        verify(expected.copy(count = Long.MAX_VALUE)) { input + ("count" to Long.MAX_VALUE) }
    }

    @Test
    fun f10RevalidatesReplayAndWithholdsFailedExport() {
        val replay = input + ("signedLink" to "https://invalid/?signature=CANARY_TEN")
        verify(expected) { replay }
        verify(Rejection.INVALID_METADATA) { replay + ("operation" to "CANARY_TEN") }
        verify(Rejection.SANITIZATION_FAILED) { error("CANARY_TEN") }
    }

    @Test
    fun validatesTimeAndVocabularyWithoutCoercion() {
        for (field in listOf("operation", "occurredAt", "status")) {
            verify(Rejection.INVALID_METADATA) { input - field }
            verify(Rejection.INVALID_METADATA) { input + (field to "CANARY_SIX") }
        }
        for (instant in listOf(Instant.MIN, Instant.MAX)) {
            verify(Rejection.INVALID_METADATA) { input + ("occurredAt" to instant) }
        }
    }

    @Test
    fun readsEachAllowedValueOnceAndDoesNotRetainTheInput() {
        val mutable = (input + ("status" to "SUCCEEDED")).toMutableMap()
        val reads = mutableSetOf<String>()
        val snapshot = object : Map<String, Any?> by mutable {
            override fun get(key: String): Any? {
                check(reads.add(key))
                return mutable.getValue(key)
            }
        }
        val result = MetadataSanitizer.sanitize(scope) { snapshot }
        mutable.clear()
        assertEquals(input.keys, reads)
        assertEquals(expected.copy(status = UpdateStatus.SUCCEEDED), result)
    }

    @Test
    fun preservesInterruptionWhileWithholdingTheRecord() {
        try {
            verify(Rejection.SANITIZATION_FAILED) { throw InterruptedException("CANARY_SEVEN") }
            assertTrue(Thread.currentThread().isInterrupted)
        } finally {
            Thread.interrupted()
        }
    }

    private fun verify(
        wanted: SanitizationResult,
        access: FileUpdateScope? = scope,
        decode: () -> Map<String, *>?,
    ) {
        val result = MetadataSanitizer.sanitize(access, decode)
        assertFalse("CANARY_" in result.toString())
        assertEquals(wanted, result)
        if (result is SanitizedFileUpdate) {
            assertEquals("FILE_UPDATE", result.operation)
            val summary = if (result.status == UpdateStatus.FAILED) "File update failed" else "File update succeeded"
            assertEquals(summary, result.summary)
        }
    }
}
