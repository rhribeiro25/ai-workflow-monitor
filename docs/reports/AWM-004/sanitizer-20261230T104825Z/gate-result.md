# AWM-004 — File update metadata validation

**Implementation tested. Delivery blocked.** The [execution plan](execution-plan.md) covers the isolated Event Intake policy. The [card](../../../kanban/tasks/AWM-004.md) retains the candidate on `task/AWM-004` at `ceab7674ee9b6de2687529770518c3ef7ccc5429`. Base `03c63284ff15d0295164c7fa751634f8c5f57c6f`. Attempt 1, check execution `sanitizer-20261230T104825Z`, JDK 25 and Gradle 9.9.4. All times are UTC on 2026-12-30.

## Behavior and limits

The caller supplies current authority for a single project, execution, agent and file reference on every invocation. Missing scope and project mismatch return the same denial. The decoder must signal ambiguous or malformed data with null before keys collapse. Exceptions yield a fixed failure without exception details. Only a successful projection can be forwarded. The sanitizer holds no input between calls.

Local conventions for this bounded policy are ASCII references of 1–64 characters starting with a letter or digit and continuing with letters, digits, hyphens or underscores. Timestamps are typed instants in UTC years 1–9999. The operation is `FILE_UPDATE` with `FAILED` or `SUCCEEDED`. Optional nonnegative Int and Long counts become Long. Invalid counts are omitted. These are implementation choices for the synthetic scope. No public wire format was defined.

| [Fixtures](../../../architecture/decisions/AWM-004-sensitive-data.md#synthetic-fixture-catalog) | Observed in the final suite |
|---|---|
| F01, F09 | Exact projection and field names, both fixed summaries, zero and absence distinguished, valid KEY identifier retained. |
| F02–F05 | Credentials, nested extensions, paths, arbitrary text and invalid optional counts omitted. The traversal guard passed. |
| F06, F07 | Invalid, unbound and oversized identifiers rejected. Simulated duplicate and decoding failures returned no record. A thrown failure was not retried. |
| F08, F10 | Mismatch and revoked replay denied. Signed link omitted, changed operation rejected and export-source exception withheld. |
| Additional controls | Invalid times, missing fields and unsupported labels rejected. Each input read once, snapshot independent of the source map and interrupt flag preserved. |

All 14 tests passed with no skips. No synthetic marker appeared in checked result strings. Synthetic tests cover returned values only. Live decoding, duplicate detection in a real parser, authorization services, logs, storage, transport and export sinks remain unverified.

## Test-first evidence

The focused command was `./gradlew test --tests '*MetadataSanitizerTest'`. Gradle invocations used `--max-workers=2 --console=plain`.

| Time | Exit | Observation |
|---|---:|---|
| 10:49:54–10:50:11 | 1 | The first test could not resolve the missing domain types. |
| 10:50:20–10:50:25 | 1 | With a rejection-only shell F01 failed the expected successful projection. |
| 10:50:43–10:50:46 | 0 | Minimal allow-list passed F01. |
| 10:51:24–10:51:27 | 1 | Seven of eleven failed on scope, optional count, validation, replay and exception handling. |
| 10:51:45–10:51:48 | 0 | All eleven passed. |
| 10:52:07–10:52:10 | 1 | Two of fourteen failed on repeated status lookup and lost interruption. |
| 10:52:15–10:52:19 | 0 | Both corrections passed. |
| 10:52:38–10:52:41 | 0 | Extracted reference, projection and count checks. All fourteen passed. |
| 10:53:55–10:54:18 | 0 | Final focused run after Detekt corrections passed all fourteen. |

## Task branch and combined checks

The allocator reserved `../ai-workflow-monitor-awm-004`. Use a fresh copy of the candidate's `src`, Gradle files and wrapper under `.kotlin/focused/` to keep tracked build outputs unchanged. The local wrapper JAR SHA-256 was `621008afc4f5d59357fcf06ffa644dd5aade5e091bdc363742710445f73cdaf8`. Reproduce the separate [combined fixture](../../AWM-014/remediation-20261229T204909Z/gate-result.md#reproduction-and-follow-up) from `5a17e9a` with AWM-011 and AWM-013 and copy the two new files into it. Both inputs matched the candidate files byte for byte. No build changes were merged.

| Input and command | Time | Exit | Evidence |
|---|---|---:|---|
| Task · `./gradlew assemble` | 10:54:18–10:54:22 | 0 | PASSED |
| Task · `./gradlew test`, then `./gradlew check` | 10:54:22–10:54:39 | 1 each | FAILED. Only the existing application context test failed on missing R2DBC connection configuration. See [AWM-008](../../../kanban/tasks/AWM-008.md). |
| Task · `./gradlew archTest`, `koverVerify`, `detekt`, `dependencyCheckAnalyze` separately | 10:54:39–10:54:45 | 1 each | BLOCKED. All four Gradle tasks are absent on the branch. |
| Combined · `./gradlew assemble test check --continue --rerun-tasks` | 10:52:57–10:53:24 | 1 | Detekt flagged a four-part condition and a long test line. Moved the time range check to conversion and wrapped the field list. |
| Combined · same checks after correction | 10:53:45–10:54:09 | 0 | PASSED. 16 tests, zero Detekt errors and Kover 53/53 production lines including 51/51 sanitizer lines. |
| Combined · `./gradlew dependencyCheckAnalyze` | 10:54:09–10:55:00 | 1 | FAILED. 231 dependencies, three blocking IDs. The Gitleaks 8.30.1 finalizer passed with 450 files and zero findings. |

The combined dependency JSON SHA-256 was `041b2e5fd3a499524b7a341934ce7959aeb16e381ce25a7b9d889801195dbafb`. CVE-2020-9493 (9.8), CVE-2022-23307 (8.8) and CVE-2022-3171 (7.5) remain above the inclusive 7.0 threshold. Preserve [AWM-014](../../../kanban/tasks/AWM-014.md). JDK dependency inspection of the domain classes listed only Java and Kotlin references. The required [ArchUnit gate](../../../kanban/tasks/AWM-010.md) remains unavailable.

The combined checks provide diagnostic evidence only. Independent reviews, Product Owner acceptance, PR readiness and CI remain pending. Revalidate the retained revision against the integrated foundation when the missing gates and blockers are resolved. The clean checkout was released. Local evidence under `.kotlin/retained-AWM-004-ceab767/.kotlin/` includes JUnit XML in each copy's `build/test-results/test/` and combined reports under `build/reports/{kover,detekt,dependency-check,secret-scan}/`.
