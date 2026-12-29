# AWM-014 — Component verification

The [previous scan](../security-20261229T204035Z/gate-result.md) failed on eight IDs. Its combined JSON SHA-256 is `f153fc204f7401e30c9ba6478da3cbf0369b74c2650b7d8a33bd20bba915f44d`. The table records the evidence for proposed remediation before any change. An applicability assessment alone does not clear a finding.

| CVE | Component verification |
|---|---|
| CVE-2026-144292 | [DOMPurify's advisory](https://github.com/cure53/DOMPurify/security/advisories/GHSA-hrxw-jjj6-2g2j) specifies 3.5.0 as fixed. Both Swagger UI 5.35.1 and the latest [WebJar 5.36.0](https://repo.maven.apache.org/maven2/org/webjars/swagger-ui/) bundle 3.4.17. Switching to [Springdoc WebFlux API](https://springdoc.org/) would remove the UI and retain the OpenAPI document. |
| CVE-2022-31691 | The [vendor advisory](https://spring.io/security/cve-2022-31691/) covers editor extensions. The matched artifact is Spring Boot DevTools 4.2.1, a different product. |
| CVE-2026-53914 | The [affected artifact](https://github.com/advisories/GHSA-r937-wjx7-w2jp) is the Kotlin Gradle plugin. The project pins 2.4.21. The [vendor fix](https://github.com/JetBrains/kotlin/commit/bf51df665b458fda7c3eaf436c4d88dc119d7ec6) concerns KAPT cache handling. The three matched 2.4.0 compatibility JARs lack the affected KAPT classes and Gradle plugin implementation. |
| CVE-2024-7254 | The [Kotlin security FAQ](https://kotlinlang.org/docs/security.html) and [KT-80597](https://youtrack.jetbrains.com/issue/KT-80597) confirm the fix in Kotlin 2.3. The scanner read a 2.6.1 POM inside Kotlin 2.5.0. The archive contains Kotlin's relocated Protobuf implementation. |
| CVE-2022-3171 | The same [Kotlin FAQ](https://kotlinlang.org/docs/security.html) confirms a remaining denial-of-service risk when the classpath contains attacker-controlled classes. A temporary risk decision must distinguish this from a false positive. |
| CVE-2020-9493 and CVE-2022-23307 | [Chainsaw](https://nvd.nist.gov/vuln/detail/CVE-2020-9493) and [Log4j 1.x](https://nvd.nist.gov/vuln/detail/CVE-2022-23307) findings need component-specific treatment. The Kotlin 2.5.0 IntelliJ artifact contains 20 Chainsaw classes, including a receiver with networking and deserialization references. No evidence shows that Detekt invokes this receiver. A generic assertion about a fork is insufficient. |
| CVE-2023-26464 | The [runtime prerequisite](https://nvd.nist.gov/vuln/detail/CVE-2023-26464) is Java older than 7. The supported toolchain is JDK 25. |

## Artifact identity

The Maven Central archives below matched the SHA-256 values in the retained scan. Checks used in-memory archive inventory without running the downloaded code.

| Kotlin artifact | SHA-256 |
|---|---|
| kotlin-build-tools-cri-impl 2.4.0 | `5168b866945f6ac1ffcb6d4c88cf582497249469c2e4a4eafc0bcd35b5a264a9` |
| kotlin-build-tools-impl 2.4.0 | `076c0a7f84d303f1e390774410c8678b8b584faa3f642435f93d2e4e81dabe7c` |
| kotlin-compiler-runner 2.4.0 | `ad9608152740e92d94a278b4ff2ca82c4bf5ff8ef219220e3c07aeb554638cee` |
| kotlin-analysis-api-implementation 2.5.0 | `d59c1b37e453d0af0e03a368c2dc7270556d6ac84b30e5d98f7ce6b814254c36` |
| kotlin-analysis-api-intellij-implementation-components 2.5.0 | `dfd5f80781ca38acab93bf5a69a6d551e3e490ee5855cdd2e5cb6d7b1b0031d1` |

For the embedded libraries the scanner assigns hashes to the inner Maven POM. An exception scoped only by that hash could match an unrelated containing JAR. Any approved rule must also identify the containing artifact and its version.
