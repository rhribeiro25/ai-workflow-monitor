# AWM-009 — PostgreSQL integration test results

Candidate `ba4617616828d17a22a7ca03cac61ff2643f4556` on `task/AWM-009`. Execution `postgres-20261230T112031Z`, attempt 1. See the [execution plan](execution-plan.md) and [task card](../../../kanban/tasks/AWM-009.md).

The new `integrationTest` source set connects over R2DBC to a real PostgreSQL 16 Alpine container pinned by digest. The test verifies `current_database()` against the dedicated database name. It uses a dynamically mapped port and a ten-second query timeout. Both success and assertion failure led to container removal. Gradle reruns the integration task whenever requested. Regular unit tests do not compile or run this source set. Testcontainers PostgreSQL 2.0.5 resolves only on the integration runtime classpath. Neither Testcontainers nor the connectivity test is in the Boot JAR. AWM-017 owns aggregate lifecycle wiring.

## Verification

Times are UTC on 2026-12-30. Tests used JDK 25, Gradle 9.9.4 and Docker 29.8.2. Docker tests used `sg docker` with `--no-daemon`. Gradle used `--max-workers=2 --console=plain`.

| Input and command | Time | Exit | Result |
|---|---|---:|---|
| Baseline · `test --tests '*AiWorkflowMonitorApplicationTests'` and `check` | 11:22:47–11:23:00 | 0 each | Accepted AWM-008 test commit passed. |
| Baseline · `integrationTest` | 11:23:00–11:23:01 | 1 | Task absent. |
| RED · `integrationTest` | 11:23:25–11:23:49 | 1 | Real query returned the deliberately selected wrong database, `postgres`. Expected `monitor_integration`. |
| GREEN · `integrationTest` | 11:24:04–11:24:19 | 0 | Real query returned the intended database. |
| Refactor · `integrationTest` and `test integrationTest` | 11:25:07–11:26:00 | 0 each | Extracted connection setup and prevented up-to-date reuse. Both runs started and removed PostgreSQL. |
| Final · `test`, `integrationTest`, then `test integrationTest` | 11:26:34–11:27:42 | 0 each | Unit-only run produced no integration classes or report. Both subsequent integration invocations executed the test. |
| Final · `assemble` and `check` | 11:27:42–11:28:06 | 0 each | Build and configured standalone checks passed. |
| Final · `archTest`, `koverVerify`, `detekt`, `dependencyCheckAnalyze` | 11:28:06–11:28:11 | 1 each | Shared gate tasks are absent on the standalone branch. |
| Combined · `assemble test integrationTest archTest check --continue` | 11:26:26–11:27:38 | 0 | 20 tests passed, zero Detekt errors and 53/53 production lines covered. Kover excludes only the new test source set. |
| Combined · `dependencyCheckAnalyze` | 11:27:38–11:28:10 | 1 | 231 dependencies and the same three AWM-014 CVEs. Gitleaks found zero findings in 584 files. |
| Combined · `-I ../test-scan.gradle dependencyCheckAnalyze` | 14:56:29–14:57:13 | 1 | 299 dependencies including test groups. Gitleaks found zero findings in 586 files. |

The combined fixture overlays the candidate's integration suite and Gradle configuration on the [AWM-010 validation fixture](../../AWM-010/archunit-20261230T105732Z/gate-result.md). The first combined run counted integration test lines as production. The candidate corrects the coverage scope through Kover's source set configuration. No coverage threshold changed.

| Evidence | SHA-256 |
|---|---|
| Failed integration assertion XML | `b1a38b892a736f5dc54e8bc26810b2029bf17c2ba812e1c59a39172ee7055402` |
| Final standalone integration XML | `e19d11c208cfa846fb78bb453b0c1d28040d3942b25f0870b2e809f9f9c4cf3e` |
| Combined integration XML | `662e914575c52b2be76faae775327e40978c4461f939151c9185404c163fdb84` |
| Combined dependency JSON | `8b5c3aab8f756e4ba02440fa8d1e5ff034e04fedd1525383d925c0ce7aa30745` |

| Supplemental dependency JSON | `d8cf133d8dc6ebcea4c4c971c27d38bd89450c038d1493831dfea7a31a724ced` |

The supplemental scan enabled test groups in a disposable Gradle init script. It flagged CVE-2026-71290 (9.1) in shaded HttpClient 5.5.1 and CVE-2026-54399 and CVE-2026-54428 (7.5 each) in shaded HttpCore 5.3.6. All three matches were attributed to `docker-java-transport-zerodep-3.7.1.jar` on the integration test classpaths. Applicability and remediation remain open. No suppressions were introduced.

These matches and the [AWM-014 security findings](../../../kanban/tasks/AWM-014.md) prevent acceptance. Reviews, Product Owner acceptance and CI remain pending. Migration and OpenAPI checks are outside the changed boundary.

The clean checkout was released. Local fixture scripts and retained reports are under `.kotlin/retained-AWM-009-ba46176/.kotlin/`. The final disposable copies are `final` and `combined`.
