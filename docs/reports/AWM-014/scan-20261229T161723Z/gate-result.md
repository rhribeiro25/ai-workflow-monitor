# AWM-014 — Dependency scan

**Threshold tests PASSED. Security gate FAILED. Delivery BLOCKED.** [Execution plan](execution-plan.md) · `scan-20261229T161723Z` · AWM-014 · attempt 1 · `scan-checks` · `task/AWM-014` at `2b58479`.

The owner approved an inclusive CVSS threshold of 7.0. [OWASP Dependency-Check 13.1.0](https://plugins.gradle.org/plugin/org.owasp.dependencycheck/13.1.0) produced JSON and HTML for 170 dependencies. Eight matches across six files represent four distinct CVE IDs. Three IDs triggered build failure. The [combined policy build](../../AWM-011/coverage-20261229T161647Z/gate-result.md) scanned 171 dependencies with the same results. No suppression, dependency upgrade or policy exception was applied.

## Findings to investigate

| Scanner ID | Observed scope | Disposition |
|---|---|---|
| CVE-2026-144292 | DOMPurify 3.4.17 in both Swagger UI 5.35.1 bundles, production runtime | Blocking. The scanner used high severity without a numeric score. Check the bundled sanitizer and affected configuration against the [upstream release](https://github.com/cure53/DOMPurify/releases/tag/3.5.0). |
| CVE-2026-140391 | Same two bundles | Medium severity. Reported below the failure threshold. See the [DOMPurify advisory](https://github.com/cure53/DOMPurify/security/advisories/GHSA-qm7q-q8h9-jg8q). |
| CVE-2026-53914 | Kotlin 2.4.0 build tools, CRI implementation and compiler runner | Blocking, scanner score 9.8. Gradle confirmed a strict 2.4.0 dependency on `kotlinAbiValidationCompatClasspath` despite the project's 2.4.21 plugin. Investigate build-tool exposure separately from application runtime. |
| CVE-2022-31691 | Spring Boot DevTools 4.2.1, development only | Blocking, scanner score 9.8. Possible product mismatch. The [Spring advisory](https://spring.io/security/cve-2022-31691/) covers editor extensions. Require validation before any disposition. |

These are scanner matches. Applicability and exploitability remain unconfirmed. Dependency-Check uses a severity estimate for unscored results. The .NET assembly analyzer lacked a runtime and the optional OSS Index analyzer lacked credentials. Neither was manually disabled. No credentials were accessed. The workflow also requires a separate secret-scan report, which is unavailable.

## Reproduction and evidence

Run `./gradlew dependencyCheckAnalyze` in the candidate checkout with the wrapper JAR available. Inspect `build/reports/dependency-check/dependency-check-report.json` and the adjacent HTML report from the same run. JSON SHA-256 for the standalone scan was `23034c4d376a91b009d0e48070f042aff48e44baeda29daecb5f2417a8592282`. Keep full reports local. Report contents include dependency metadata and local paths.

The plugin uses the [official NVD JSON feeds supported by OWASP](https://dependency-check.github.io/DependencyCheck/data/mirrornvd.html) and its local Gradle user cache. Serialize updates to a shared cache. The initial download requires network access and no API key. Verify freshness before relying on cached results. Treat failed updates, incomplete reports and analysis errors as BLOCKED. A nonzero exit caused by threshold findings is FAILED.

For a reproducible offline threshold check after plugin resolution, run `./gradlew --offline --init-script gradle/verification/dependency-check.init.gradle help --task dependencyCheckAnalyze`. The opt-in fixture loads the pinned plugin, constructs synthetic CVSS v3 ratings and calls its own decision logic. It checks JSON output selection, error handling and the inclusive boundary. No global initialization script is installed.

Times are UTC on 2026-12-29. Gradle runs used at most two workers.

| Time | Run | Exit | Observation |
|---|---|---:|---|
| 16:17:23–16:17:37 | Focused Spring test and `./gradlew check` | 0 | AWM-008 test baseline passed. |
| 16:17:37–16:17:38 | `./gradlew dependencyCheckAnalyze` | 1 | RED. Missing task. |
| 16:18:06–16:18:38 | `./gradlew help --task dependencyCheckAnalyze` | 0 | Plugin registered the task. |
| 16:18:43–16:23:16 | `./gradlew dependencyCheckAnalyze` with the default API | 1 | BLOCKED. Repeated NVD API failures. No usable report. |
| 16:21:34–16:21:38 | Offline threshold fixture in a disposable copy | 0 | 6.9 allowed. 7.0 and 9.8 rejected. |
| 16:21:49–16:22:04 | `./gradlew assemble test check` | 0 | Application test and build passed. |
| 16:22:16–16:22:23 | Disposable empty database with updates unavailable | 1 | Analysis failed. No clean result was reported. |
| 16:24:05–16:27:34 | `./gradlew dependencyCheckAnalyze` with the NVD feeds | 1 | Both reports generated. Three blocking IDs. |
| 16:27:53–16:27:58 | Threshold fixture with `assemble test check` | 0 | Final scanner configuration passed the boundary assertions. |
| 16:28:11–16:28:32 | Combined `./gradlew dependencyCheckAnalyze` | 1 | Reproduced all four IDs, including the three blocking IDs. |
| 16:28:24–16:28:37 | Offline `dependencyInsight` on Kotlin build tools and Swagger UI | 0 | Confirmed Kotlin compatibility classpath and Springdoc 3.2.1 dependency on Swagger UI. |

## Handoff

Resolve or formally disposition the findings, obtain separate secret-scan evidence and revalidate with AWM-013 before independent reviews and Product Owner acceptance. Any suppression requires justification, expiry and explicit security approval. No domain, integration, OpenAPI or migration changes were made.

After validation ended, the manager released the idle checkout and retained `task/AWM-014` at `2b58479`. Local build evidence remains under `.kotlin/retained-AWM-014-2b58479/.kotlin/` in the main checkout. GATE-014 stays open.
