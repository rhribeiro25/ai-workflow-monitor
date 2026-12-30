# AWM-014 — Dependency findings on 2026-12-29

Dependency-Check 13.1.0 reported 17 matches across 11 CVE IDs. Eight IDs failed the approved threshold. A match identifies an artifact for review. It does not establish that the affected behavior is reachable. All eight remain open. No suppressions were applied.

## Production runtime

**CVE-2026-144292 · high · application owner.** The two Swagger UI 5.35.1 bundles on `productionRuntimeClasspath` contain DOMPurify 3.4.17. The [maintainer advisory](https://github.com/cure53/DOMPurify/security/advisories/GHSA-hrxw-jjj6-2g2j) identifies the affected template sanitization mode and a fix in 3.5.0. The report uses a severity estimate. It provides no numeric CVSS vector for this match. The application's use of the affected mode is unconfirmed.

The [Springdoc 3.3.1 POM](https://repo.maven.apache.org/maven2/org/springdoc/springdoc-openapi/3.3.1/springdoc-openapi-3.3.1.pom) selects [Swagger UI 5.36.0](https://repo.maven.apache.org/maven2/org/webjars/swagger-ui/5.36.0/). Inspecting both bundles in that WebJar still showed version 3.4.17. An upgrade to this pair alone would leave the finding. Verify the embedded version in a patched distribution before requesting a production change. Confirm the UI still works and rescan the packaged application.

## Development and build tooling

| Scanner ID and score | Evidence and recommended action |
|---|---|
| CVE-2022-31691 · 9.8 | Likely product mismatch. The report maps development-only Spring Boot DevTools 4.2.1 to a [Spring advisory](https://spring.io/security/cve-2022-31691/) covering Eclipse and VS Code editor extensions. Have Security verify the product mapping. |
| CVE-2026-53914 · 9.8 | Investigate the component mapping. The [Kotlin advisory](https://github.com/advisories/GHSA-r937-wjx7-w2jp) names the Kotlin Gradle plugin. The project uses 2.4.21, after the [2.4.20 fix](https://blog.jetbrains.com/kotlin/2026/12/kotlin-ecosystem-security-digest-1-copy/). The three hits are build tools, CRI implementation and compiler runner 2.4.0 selected on `kotlinAbiValidationCompatClasspath`. Confirm whether those artifacts use the affected cache code before proposing a version change or disposition. |

## Detekt classpath

The [previous classpath check](../../AWM-013/detekt-20261229T163517Z/gate-result.md#security-and-acceptance) located both Kotlin analysis artifacts on `detekt` and neither on `productionRuntimeClasspath`. Build tooling still processes project inputs. Engineering owns remediation and Security owns applicability review.

| Scanner ID and score | Evidence and recommended action |
|---|---|
| [CVE-2024-7254](https://github.com/advisories/GHSA-735f-pc8j-v9w8) · 7.5 | The reported bundled Protobuf 2.6.1 falls within the affected range. Check whether the relocated parser processes untrusted inputs and verify a patched analysis artifact. |
| [CVE-2022-3171](https://github.com/protocolbuffers/protobuf/security/advisories/GHSA-h4h5-3hr4-j3g2) · 7.5 | The same bundled version predates the vendor fixes. An ordinary Gradle override for a standalone Protobuf dependency cannot replace embedded classes. Check vendor patches on the exact artifact. |
| [CVE-2020-9493](https://nvd.nist.gov/vuln/detail/CVE-2020-9493) · 9.8 | The advisory concerns Chainsaw. The JetBrains Log4j fork contains Chainsaw entries, so the different artifact name alone cannot clear the match. Verify fork patch provenance and actual use. |
| [CVE-2022-23307](https://nvd.nist.gov/vuln/detail/CVE-2022-23307) · 8.8 | This related Chainsaw finding also warrants fork-specific verification. The presence of packaged classes alone does not demonstrate invocation. |
| [CVE-2023-26464](https://nvd.nist.gov/vuln/detail/CVE-2023-26464) · 7.5 | The advisory requires a runtime older than Java 7. This run used JDK 25. Security should confirm all supported build environments before recording non-applicability. |

## Verification details

Downloaded the two [Kotlin analysis](https://repo.maven.apache.org/maven2/org/jetbrains/kotlin/kotlin-analysis-api-implementation/2.5.0/) and [IntelliJ component](https://repo.maven.apache.org/maven2/org/jetbrains/kotlin/kotlin-analysis-api-intellij-implementation-components/2.5.0/) JARs from Maven Central for in-memory archive inspection. Both SHA-256 values matched the scanned artifacts. The former contains Protobuf parser classes. The latter contains Chainsaw entries and no class named `SocketAppender.class`. No dependency was executed for this inventory.

Scanner CVSS v3.1 metric groups are listed below. Severity estimates have no fabricated numeric vector.

| Score | Metrics |
|---|---|
| 9.8 | `AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H` |
| 8.8 | `AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:H` |
| 7.5 | `AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:H` |

None of the eight IDs appeared in the [CISA Known Exploited Vulnerabilities catalog](https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json) snapshot 2026.12.29. This check grants no exception. The original findings and below-threshold matches remain in the local scanner reports. Recheck all classpaths after remediation.
