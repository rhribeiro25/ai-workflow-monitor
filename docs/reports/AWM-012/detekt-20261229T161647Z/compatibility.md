# AWM-012 — Detekt compatibility

**Recommend `id("dev.detekt") version "2.0.0-alpha.8"`** for [AWM-013](../../../kanban/tasks/AWM-013.md). This version ran on Kotlin 2.4.21 and JDK 25, produced four reports, and failed on two real findings. A positive control passed both analysis and the full build. The current source still fails the default `PackageNaming` rule in both Kotlin files. The repository's static analysis gate remains open.

| Evidence | Value |
|---|---|
| Task and work item | [AWM-012](../../../kanban/tasks/AWM-012.md) · [Compatibility spike](../../../kanban/product-discovery-input-tasks.md#awm-012--spike-detekt-compatibility-on-kotlin-2421jdk-25) |
| Execution and agent | `detekt-20261229T161647Z` · `detekt_spike` · attempt 1 |
| Checkout | `../ai-workflow-monitor-awm-012` · `task/AWM-012` · `43c9797553955c7881f7fe5f0f0261bd4b8e451b` |
| Baseline | [AWM-008](../../AWM-008/context-20261229T152218Z/gate-result.md) test patch from `d3a9e21` under POLICY-008 |
| Toolchain | Gradle 9.9.4 · Kotlin JVM and Spring plugins 2.4.21 · JetBrains JDK 25.0.5.1 for launcher, daemon and Java 25 toolchain |

## Version comparison

The Gradle Plugin Portal identifies [1.23.8](https://plugins.gradle.org/plugin/io.gitlab.arturbosch.detekt/1.23.8) as the stable release and [2.0.0-alpha.8](https://plugins.gradle.org/plugin/dev.detekt/2.0.0-alpha.8) as the latest 2.x candidate on 2026-12-29. The [upstream compatibility table](https://detekt.dev/docs/introduction/compatibility/) lists the Gradle and Kotlin versions used to build the plugin and the highest JDK tested. The actual analysis classpath also matters, as described in the [Detekt Gradle guide](https://detekt.dev/docs/gettingstarted/gradle/#gradle-runtime-dependencies).

| Copy | Plugin and version | Upstream Gradle / Kotlin / JDK | Observed result |
|---|---|---|---|
| `stable` | `io.gitlab.arturbosch.detekt` 1.23.8 | 8.12.1 / 2.0.21 / 21 | A resolution rule selected Kotlin compiler 2.4.21 in place of 2.0.21. Detekt refused to start. |
| `aligned` | `dev.detekt` 2.0.0-alpha.7 | 9.9.3 / 2.4.21 / 25 | Despite the plugin's Kotlin match, its analysis compiler required 2.4.10. Resolution selected 2.4.21 and Detekt refused to start. |
| `alpha` | `dev.detekt` 2.0.0-alpha.8 | 9.9.4 / 2.5.0 / 25 | Kotlin analysis API 2.5.0 resolved for Detekt. The project's Kotlin plugins remained at 2.4.21. Analysis ran and reported two errors. |

## Reproduction and evidence

Use fresh copies of `gradlew`, `gradle/`, `settings.gradle.kts`, `build.gradle.kts` and `src/` from the revision above under `.kotlin/awm-012-<copy>/`. Include the existing local wrapper JAR, which Git ignores. Its SHA-256 was `621008afc4f5d59357fcf06ffa644dd5aade5e091bdc363742710445f73cdaf8`. Select JDK 25 and confirm the launcher and daemon with `./gradlew --version`.

Leave `bare` unchanged. In each plugin copy insert only the corresponding plugin declaration first in the existing `plugins` block. Use the default rules and reports. For `control`, copy the alpha inputs and change only the final package segment from `ai_workflow_monitor` to `aiworkflowmonitor` in the main and test package declarations and corresponding directories. This disposable control preserves the test and every rule. No source or build change is retained in Git.

Times are UTC on 2026-12-29. Each command used `--console=plain`. Each cell lists start, finish and exit code.

| Phase and copy | `./gradlew help --task detekt` | `./gradlew detekt` | `./gradlew check` |
|---|---|---|---|
| RED · bare | — | 16:18:15–16:18:34 · 1 | 16:21:21–16:21:31 · 0 |
| Compare · stable | 16:18:34–16:18:56 · 0 | 16:18:56–16:19:13 · 1 | 16:19:13–16:19:24 · 1 |
| Compare · aligned | 16:18:42–16:19:35 · 0 | 16:19:35–16:19:52 · 1 | 16:19:52–16:19:59 · 1 |
| Negative control · alpha | 16:19:24–16:19:35 · 0 | 16:19:35–16:20:04 · 1 | 16:20:04–16:20:12 · 1 |
| GREEN · control | 16:20:27–16:20:29 · 0 | 16:20:29–16:20:32 · 0 | 16:20:32–16:20:56 · 0 |

- The bare build lacked a `detekt` task. Its Gradle diagnostic is under `build/reports/problems/problems-report.html`. Each plugin registered `:detekt` in the verification group.
- The analysis dependencies were confirmed with `./gradlew dependencies --configuration detekt` on stable (16:22:21–16:22:24), aligned (16:22:24–16:22:25) and alpha (16:22:25–16:22:28). Each command exited 0.
- Alpha and control both generated `build/reports/detekt/detekt.{xml,html,md,sarif}`. The alpha XML records two errors at line 1, column 1 of `AiWorkflowMonitorApplication.kt` and `AiWorkflowMonitorApplicationTests.kt`. Its SHA-256 is `65df3f35a1d4baa10867501083f130818e13761cb7c2bd952101d6ba69b668c9`. The control XML contains zero errors and its SHA-256 is `f491e274f0d208f81c3edbc7c1097c30db590a3822fcf579468ac814d9ccc62b`.
- Regression on control ran `./gradlew check --rerun-tasks` at 16:20:56–16:21:10, exit 0. All six tasks executed, including `:detekt` and `:test`. The JUnit XML under `build/test-results/test/` records one context test, no failures, errors or skips. All artifact paths are relative to the relevant copy.

## Handoff and rollback

AWM-013 should pin alpha.8, retain the default rules, and verify a deliberate violation and a clean run on the combined candidate. Resolve the package convention within approved scope before accepting the gate. The control rename is experimental only. No baseline, exclusions, ignored failures or dependency overrides were used. This evidence covers the default `detekt` task on the two source files. Recheck the prerelease on upgrades and before extending analysis to additional source sets or type resolution.

Rollback requires no tracked build change for this spike. If integration fails, restore the previous build configuration, keep static analysis blocked and repeat the comparison before selecting another version. Neither rejected candidate is a working fallback on this build.
