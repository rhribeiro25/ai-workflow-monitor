# AWM-014 — Remediation results

**The combined security gate still fails on three CVE IDs.** Of the [eight original blockers](../security-20261229T204035Z/gate-result.md), one left the application dependency graph and four have approved temporary exceptions. No exception was applied to the three remaining IDs.

| Field | Value |
|---|---|
| Execution | [remediation-20261229T204909Z](execution-plan.md) · AWM-014 · attempt 3 · `remediation-checks` |
| Candidate | `task/AWM-014` at `5a17e9a` · [approvals](../../../kanban/tasks/AWM-014.md) |
| Toolchain | Gradle 9.9.4 · Kotlin 2.4.21 · JDK 25 · Dependency-Check 13.1.0 · Gitleaks 8.30.1 |
| Threshold | CVSS ≥ 7.0, unchanged |
| Decision | BLOCKED at validation. Independent reviews and Product Owner acceptance have not started. |

## Disposition

| ID | Action and result |
|---|---|
| CVE-2026-144292 | Removed the affected bundle by switching to `springdoc-openapi-starter-webflux-api:3.2.1`. Both boot JARs contained the API starter and no Swagger UI or DOMPurify dependency. The OpenAPI document remains available. Interactive Swagger UI is unavailable until a patched version is approved. |
| CVE-2022-31691 | Approved editor-product mismatch for the exact DevTools 4.2.1 JAR. |
| CVE-2026-53914 | Approved product mismatch on three exact Kotlin 2.4.0 compatibility JARs. The project still uses the fixed Kotlin Gradle plugin 2.4.21. |
| CVE-2024-7254 | Approved for the verified Detekt copy of Kotlin's fixed Protobuf fork. |
| CVE-2023-26464 | Approved for the verified Detekt IntelliJ components on JDK 25. |
| CVE-2022-3171 | **Blocking.** The bundled Kotlin Protobuf fork still requires a verified fix. |
| CVE-2020-9493 and CVE-2022-23307 | **Blocking.** The bundled Chainsaw components require a verified fix. |

All four exceptions expire on **2027-01-28 at 00:00 UTC**. The two Detekt rules require the plugin, JDK 25, the configured Java 25 toolchain, both approved SHA-256 digests, absence of the two JAR names on the application runtime classpath and an exact nested POM path. The other rules use Dependency-Check's native artifact hash selector. Each rule names a single CVE. See [component verification](applicability.md) for vendor evidence and archive identity.

## Tests and gate evidence

Times are UTC on 2026-12-29. Gradle used `--max-workers=2 --console=plain`. Build fixtures were isolated under `.kotlin/` in the task checkout. The local wrapper and verified Gitleaks cache were reused.

| Time | Run | Exit | Evidence |
|---|---|---:|---|
| 20:54:25–20:54:39 | `red` · `./gradlew test --tests '*openApiRemainsAvailableWithoutSwaggerUi'` | 1 | Original UI returned 302 instead of the required 404. |
| 20:54:45–20:54:58 | `api` · same test with the API-only starter | 0 | OpenAPI JSON returned 200 with an OpenAPI version. The UI and bundle routes both returned 404. |
| 20:55:06 | `python3 gradle/verification/test_suppressions.py` | 1 | RED. Two tests reported missing policy files. |
| 20:55:37 | Same command after adding exact rules | 0 | Two tests passed. Changed names, versions, digest paths and inner POMs did not match. |
| 20:55:37–20:55:53 | Initial combined `./gradlew dependencyCheckAnalyze` | 1 | Three blocking IDs. Separate Gitleaks evidence passed. |
| 20:55:56–20:56:11 | Inspect selected files in JDK 21 and 25 builds | 0 | JDK 21 loaded only product rules. JDK 25 also loaded the Detekt rules. |
| 20:56:42–20:56:53 | Disposable `expired` scan with all cutoffs set to 2020-01-01 | 1 | No suppressions remained. All seven IDs still present after removing the UI blocked again. |
| 20:56:54 start | Isolated runtime-overlap test before extra controls | 1 | The initial rule selection still included Detekt for a simulated runtime match. |
| 20:57:15–20:57:32 | Final `guarded` combined `./gradlew dependencyCheckAnalyze` | 1 | 231 dependencies, three blocking IDs and two distinct medium IDs. Gitleaks passed. |
| 20:57:21–20:57:42 | Disposable runtime-file overlap after adding checks | 0 | Detekt exceptions were withheld. |
| 20:57:42–20:58:14 | Combined `./gradlew assemble test check --rerun-tasks` | 0 | Two Spring tests passed, zero Detekt errors, Kover 2/2 production lines. |
| 20:57:48–20:58:33 | Standalone `./gradlew assemble test check dependencyCheckAnalyze --continue` | 0 | Two Spring tests passed, 160 dependencies scanned, zero active findings. This branch excludes AWM-013's Detekt plugin. |
| 20:58:05 finish | `python3 -m unittest discover -s gradle/verification -p 'test_*.py'` | 0 | All five security regression tests passed. |
| 20:58:12–20:58:40 | Disposable changed expected SHA-256 | 0 | Detekt exceptions were withheld. |
| 20:58:40–20:58:41 | `python3 gradle/verification/secret_scan.py --offline` | 0 | The retained checkout selected 359 files and reported zero findings. |

An initial disposable runtime probe attempted to resolve a Gradle configuration outside a valid project lock. It failed before checking the policy. The replacement probe used a synthetic file collection and asserted the selected suppression files in a Gradle task. It did not change the project's dependencies.

## Reproduction and follow-up

Use the candidate for the standalone run. For the combined fixture, apply the AWM-011 build changes from `git diff -U1 43c9797 b82c0e6 -- build.gradle.kts`, retain the AWM-011 main-entry setting alongside both tests, and apply `git diff -U1 a46e85d 1035f15 -- config build.gradle.kts`. Initialize the disposable copy as a Git fixture for Gitleaks. Both build runs used `--init-script gradle/verification/dependency-check.init.gradle` for the threshold checks. The combined live scan ran separately. Neither run merged branches.

The local artifacts include `build/reports/dependency-check/dependency-check-report.json`, HTML, `build/reports/secret-scan/report.json`, JUnit XML and the combined Detekt and coverage reports. The [sanitized comparison](scan-summary.json) includes the raw dependency report checksums. The scanner environment previously lacked the optional OSS Index credentials and .NET runtime. No credentials were accessed or analyzers disabled in this correction.

Engineering must verify patched Kotlin analysis artifacts before requesting further dependency changes. Recheck all classpaths, the remaining findings and the expiring exceptions. Keep GATE-014-3 open until the combined scan passes. No application domain, persistence, migration or business API contract changed.

The manager archived local outputs in `.kotlin/retained-AWM-014-5a17e9a/` and released the clean checkout. The branch remains at `5a17e9a`. The combined reports are under `.kotlin/guarded/` within the archive.
