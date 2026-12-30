# AWM-014 — What would clear the three remaining findings?

**GATE-014-3 failed. GATE-014-4 retains the blocker.** On 2026-12-29, no published Detekt upgrade provided a verified fix. Keep the existing rules and CVSS threshold. Recheck when JetBrains publishes a parser fix or removes Chainsaw, then select a compatible Detekt release. Both changes are necessary to clear all three findings.

## What needs to change

| Finding | Required fix | Verification |
|---|---|---|
| CVE-2022-3171 | Use a Kotlin toolchain and reflection library with a fixed or replaced metadata parser. | Check the vendor fix and the actual embedded copies in analysis, compiler, build tools and the packaged application. Track [KT-80594](https://youtrack.jetbrains.com/issue/KT-80594) and [KT-80595](https://youtrack.jetbrains.com/issue/KT-80595). Both were open at inspection. |
| CVE-2020-9493 and CVE-2022-23307 | Use a Kotlin Analysis API distribution that removes or fixes the legacy Chainsaw receiver bundled with Log4j 1.x. | Check for the receiver and its implementation in the IntelliJ component. The [Log4j advisory](https://github.com/advisories/GHSA-f7vh-qwp3-x37m) explains how the two IDs relate. No evidence established that Detekt starts the receiver. |

[JetBrains](https://kotlinlang.org/docs/security.html) confirms that attacker-controlled classes can cause a denial of service during metadata parsing. Restricting classpath inputs to trusted dependencies reduces exposure while waiting. It does not repair the parser. Updating ordinary Gradle dependencies on Protobuf or Log4j cannot replace classes inside another JAR.

## Archive checks

The [combined scan](scan-summary.json) for [candidate 5a17e9a](gate-result.md) identified two parent JARs. The [latest Detekt plugin](https://plugins.gradle.org/plugin/dev.detekt) was [2.0.0-alpha.8](https://github.com/detekt/detekt/releases/tag/v2.0.0-alpha.8), which uses Kotlin Analysis API 2.5.0. Maven Central listed 2.5.20-Beta1 as the newest candidate for both artifacts.

Python 3.14.4 compared the [verified 2.5.0 archives](applicability.md#artifact-identity) with the beta in memory at 21:08:40–21:08:42 UTC. No candidate code ran. For each package, select all matching `.class` entries, reject duplicate paths, and compare the maps of entry paths to uncompressed bytes. Both comparisons returned equality.

| Maven Central artifact | Entries compared | Beta JAR SHA-256 |
|---|---|---|
| [kotlin-analysis-api-implementation](https://repo.maven.apache.org/maven2/org/jetbrains/kotlin/kotlin-analysis-api-implementation/2.5.20-Beta1/) | 276 containing `/protobuf/` | `1da170f92b9c71de089d88a91323a624cdcbc6b57995271f09377f287420db20` |
| [kotlin-analysis-api-intellij-implementation-components](https://repo.maven.apache.org/maven2/org/jetbrains/kotlin/kotlin-analysis-api-intellij-implementation-components/2.5.20-Beta1/) | 20 containing `/log4j/chainsaw/` | `d7fba8d89493b22a4813181b3db3342c47fb5fafcea25a00214d7276079783c0` |

The [older Detekt candidates](../../AWM-012/detekt-20261229T161647Z/compatibility.md#version-comparison) failed the repository's compatibility checks. The [compiler used by alpha.7](https://repo.maven.apache.org/maven2/dev/detekt/detekt-core/2.0.0-alpha.7/detekt-core-2.0.0-alpha.7.pom) also contains Kotlin's relocated Protobuf parser.

### Application exposure

At 21:08 UTC, inspection of all 112 nested libraries in the combined Spring Boot JAR found no `chainsaw/LoggingReceiver.class`. Only `kotlin-reflect-2.4.21.jar` contained `protobuf/CodedInputStream.class` and `protobuf/GeneratedMessageLite.class`. The presence of those classes warrants a runtime dependency check even though the [standalone scan](scan-summary.json) had zero blocking IDs. The inspection did not establish a path for external callers to introduce classes.

| Retained input | SHA-256 |
|---|---|
| Combined Boot JAR | `16f55e221ffee2507d31827dd5d9c2c8625465d187999a3572e7235a1f0fe97c` |
| Nested Kotlin reflection JAR | `7c9e8bda3cafa85b65692065acd22578b2843292b4e4baa8361bdc9175746e88` |

## Can another analyzer clear the findings?

**No candidate met both conditions for a switch.** Removing Detekt could remove the two Chainsaw matches from the analysis classpath. The application would still ship the same Kotlin reflection JAR. A clean scanner result after moving analysis to another process would leave this question open.

On 2026-12-29, Python inspected the following Maven Central artifacts in memory without installing them or running their code. The comparison matched class paths starting at `org/jetbrains/kotlin/protobuf/` irrespective of packaging prefix, then compared SHA-256 digests of the uncompressed classes with the two retained Kotlin archives. Matching class files establish shared code. They do not prove that a particular tool executes a vulnerable path.

| Candidate | Observed dependency evidence | Quality assessment |
|---|---|---|
| [Sonar Kotlin 3.14.0.11245](https://repo.maven.apache.org/maven2/org/sonarsource/kotlin/sonar-kotlin-plugin/3.14.0.11245/) | 79 of 80 Protobuf classes matched Kotlin compiler 2.4.21. The plugin also includes the reflection parser. | Supports Kotlin analysis. No verified fix or equivalent blocking profile was established. |
| [ktlint CLI 1.8.0](https://repo.maven.apache.org/maven2/com/pinterest/ktlint/ktlint-cli/1.8.0/) | The all-in-one JAR includes both parsers. 156 of 276 classes matched Kotlin Analysis API 2.5.0. | [Formatting checks](https://kotlinlang.org/docs/jvm-code-analysis.html) alone leave complexity and control-flow checks uncovered. |
| [PMD Kotlin 7.31.0](https://repo.maven.apache.org/maven2/net/sourceforge/pmd/pmd-kotlin/7.31.0/pmd-kotlin-7.31.0.pom) | Its [type mapper 0.9.0](https://repo.maven.apache.org/maven2/nl/stokpop/typemapper/kotlin-type-mapper-analyzer/0.9.0/) bundled 276 of 276 matching compiler 2.4.21 classes under `ktm-engine/`. | Its four built-in Kotlin rules cover short names, parameter shadowing, loose coupling and paired equality and hash-code overrides. They do not cover the existing failure cases. |
| [DiKTat 2.0.0](https://repo.maven.apache.org/maven2/com/saveourtool/diktat/diktat-rules/2.0.0/diktat-rules-2.0.0.pom) | Its declared compiler 1.9.21 dependency includes the parser. 156 of 276 classes matched Kotlin Analysis API 2.5.0. | No evidence of equivalent checks on this Kotlin and JDK baseline. |
| [Semgrep Community Edition](https://docs.semgrep.dev/semgrep-ce-languages) | The [December 30 experiment](#reflection-and-semgrep-experiment) used the local CE engine. No full vulnerability scan of its distribution was performed. | The prototype handled naming and line length. The application parser would remain. |

### Quality criteria for any future switch

The retained Detekt 2.0.0-alpha.8 configuration enables 129 rules across nine groups with active rules. Some require type information. The count describes configuration only. The [AWM-013 evidence](../../AWM-013/detekt-20261229T163517Z/gate-result.md) provides concrete regression inputs.

1. Map each applicable rule to an equivalent check, including the package-root allowance. Verify both the clean foundation and the two valid package examples in AWM-013.
2. Reject all four invalid packages and the invalid class. Separately reproduce the 22 findings on the recorded policy revisions. Match the affected code and behavior for six return-count, five line-length, four complexity, four loop-jump, one complex-condition, one nesting and one method-length finding. An equal total alone is insufficient.
3. Keep analysis mandatory in `check`, fail when the analyzer fails, and retain machine-readable evidence. Scan the actual analyzer distribution and its dependencies even if it runs outside Gradle. Verify the packaged application independently.

These are migration criteria. The original gate result stands.

## Reflection and Semgrep experiment

**2026-12-30 · Keep both dependencies.** The experiment used an isolated copy of the combined build. No project dependency, mandatory gate or exception changed. [Spring Boot requires reflection for Kotlin](https://docs.spring.io/spring-boot/4.2/reference/features/kotlin.html). Gradle's `dependencyInsight --configuration runtimeClasspath --dependency org.jetbrains.kotlin:kotlin-reflect` also showed a second path through Jackson Kotlin 3.1.9. Removing the direct declaration alone would leave 2.4.21 in the build.

### Runtime test

Run the two existing tests and a diagnostic using the Spring-managed Jackson mapper with the offline connection factory. Deserialize a Kotlin data class with a required string and an integer default of 42. Supply only the string and assert that the integer retains its default. Filter just `kotlin-reflect-2.4.21.jar` from the test runtime after Gradle project evaluation, then restore it. Verify the removed file set on each invocation.

| UTC | Test classpath | Existing tests | JSON default | Gradle exit |
|---|---|---|---|---|
| 02:16:23–02:16:38 | 165 entries | 2 passed | Passed | 0 |
| 02:16:38–02:16:50 | 164 entries | 2 passed | Failed with missing `kotlin.reflect.full.KClasses` | 1 |
| 02:16:50–02:17:04 | 165 entries | 2 passed | Passed | 0 |

Two preliminary filters ran before Gradle populated the test classpath and failed to launch JUnit. The corrected probe also checked that the JUnit launcher remained present. Local evidence is under `.kotlin/awm-014-feasibility-mwu6BjAa/` in `filtered.init.gradle`, `diagnostic/` and the three `json*` result directories.

At 02:17:08–02:17:27 UTC, `./gradlew --offline --max-workers=2 --console=plain check --rerun-tasks` passed on the unchanged combined build without the diagnostic init script. Detekt, tests and Kover ran. The separate dependency scan was not repeated.

### Semgrep CE test

At 02:16:28–02:16:33 UTC, the [1.190.0 Linux x86-64 wheel](https://pypi.org/project/semgrep/1.190.0/#files) supplied the local CE engine. Wheel SHA-256 was `6a93bd55b979c9bbb9297bc30d6df287e38ddb77fc4102ea03247075d751cadb`. The engine required its bundled libraries in the adjacent `libs/` directory and one target per invocation. Run `./semgrep-core -j 1 -lang kotlin -rules probe.yml -json_nodots FILE` for each Kotlin file. Count findings and check the JSON errors array for every file.

| AWM-013 inputs | Files | Observed findings |
|---|---:|---|
| Clean foundation | 2 | 0 |
| Naming probes | 9 | All four bad packages and one invalid class |
| Policy branches | 13 | All five long lines at the same locations, 5 of 22 findings overall |

All 24 scans returned zero errors. The first class pattern missed classes without a body. The final prototype accepts both syntactic forms. Its three rules leave 17 known findings across six other rule categories uncovered. This measures the prototype only. Even full rule coverage would leave the Kotlin compiler and application parser unchanged.

<details>
<summary>Diagnostic probe.yml, excluded from the build</summary>

```yaml
rules:
- id: package-naming
  languages: [kotlin]
  message: Invalid Kotlin package.
  severity: ERROR
  pattern-regex: '(?m)^\s*package\s+(?!(?:[a-z]+|br\.com\.rhribeiro\.ai_workflow_monitor)(?:\.[a-z][A-Za-z0-9]*)*\s*(?:$|;|//))\S+'
- id: class-naming
  languages: [kotlin]
  message: Invalid class name.
  severity: ERROR
  patterns:
    - pattern-either:
      - pattern: class $NAME
      - pattern: class $NAME { ... }
    - metavariable-regex:
        metavariable: $NAME
        regex: '^(?![A-Z][a-zA-Z0-9]*$).+'
- id: max-line-length
  languages: [kotlin]
  message: Line exceeds 120 characters.
  severity: ERROR
  pattern-regex: '(?m)^(?![ \t]*(?:package|import)\s).{121,}$'
```

</details>

## Local remediation option

**PATCH-014 · Declined on December 30.** The owner chose to retain the current toolchain and keep AWM-014 blocked. No replacement trial was run. The comparison below records pre-decision research only. The scanner detected the known failures and enforced the threshold. This verifies scanner behavior only. Keep the combined security result failed until a corrected build passes. AWM-004 has no dependency on this result and is eligible for separate development under its own gates.

### Chainsaw

[Reload4j](https://reload4j.qos.ch/) documents fixes for both Chainsaw IDs. Static inspection of [1.2.27](https://repo.maven.apache.org/maven2/ch/qos/reload4j/reload4j/1.2.27/) found the two directly referenced Log4j types, `Level` and `Appender`, used by the inspected Kotlin analysis classes. Its JAR SHA-256 is `1caff35eed8ae949034b8723543b34c96e1785041d1096ab8dfc3b43fd63503d`. The library targets upstream Log4j 1.2.17. The embedded JetBrains fork contains 298 Log4j classes, including 102 paths absent from reload4j. Static references alone cannot establish compatibility.

For an approved trial, replace the entire embedded component in an isolated copy. Keep the original unchanged. Record source and output digests, component provenance and the exact transformation. Fail on unexpected inputs, residual old classes or duplicate providers. Preserve unrelated metadata and scan the exact classpath Detekt runs. The parent digest change will withhold both existing Detekt exceptions. Report any returning findings. Reject any result that depends on transferring exceptions, deleting identification metadata alone or omitting the new artifact from the scan.

### Protobuf

The [Protobuf advisory](https://github.com/protocolbuffers/protobuf/security/advisories/GHSA-h4h5-3hr4-j3g2) calls for changes to the runtime and generated code. The [Kotlin fork](https://kotlinlang.org/docs/security.html) requires separate verification. The combined report references six archives containing both parser classes and generated metadata classes. They are the analysis implementation 2.5.0, build tools implementations 2.4.0 and 2.4.21, compiler embeddable 2.4.21, KLIB commonizer embeddable 2.4.21 and reflection 2.4.21. Class presence alone does not establish exposure in every artifact.

No verified drop-in fix was identified. A local backport would require a maintained source build with reproducible inputs, corresponding regenerated metadata, compatibility and resource-use regression tests, an inventory of affected copies, independent review and a fresh combined scan. Keep the JSON default-value check and the original Detekt controls. Stop before adopting any fork without approval. A clean tool-only scan cannot establish that the packaged runtime has been remediated.

## Recheck procedure

1. Verify the vendor fix and inspect the new archives. A changed checksum or missing Maven metadata alone proves nothing about the fix. Request approval for the exact dependency changes before editing the build.
2. Repeat the [combined build](gate-result.md#reproduction-and-follow-up) with AWM-011, AWM-013 and AWM-014 on JDK 25. Verify Detekt still catches a known rule violation and the unchanged 95% coverage gate passes on the clean fixture.
3. Run `./gradlew assemble test check dependencyCheckAnalyze --continue` and inspect fresh Dependency-Check and Gitleaks reports. Confirm full tool and application coverage, zero findings at CVSS 7.0 or above and no suppressions for these three IDs. Inspect the new Boot JAR separately.
4. Reassess the four existing exceptions before 2027-01-28 UTC. The current Detekt rules stop applying when parent digests change. Never transfer an exception to a new artifact automatically. Keep [AWM-014](../../../kanban/tasks/AWM-014.md) blocked until the combined gate passes.
