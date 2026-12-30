# AWM-011 — Coverage validation

**Coverage PASSED. Delivery BLOCKED.** [Execution plan](execution-plan.md) · `coverage-20261229T161647Z` · AWM-011 · attempt 1 · `coverage-checks` · `task/AWM-011` at `b82c0e6`.

[The Kotlin team's Kover plugin](https://plugins.gradle.org/plugin/org.jetbrains.kotlinx.kover/0.9.11) enforces the 95% line minimum. Both report tasks run before verification, including on failure. The build adds no exclusions. The approved offline context test now starts through the real main function with the same three assertions and the offline connection factory. Production sources are unchanged.

Times are UTC on 2026-12-29. Commands used `--max-workers=2 --console=plain` in the isolated build.

| Time | Command or phase | Exit | Evidence |
|---|---|---:|---|
| 16:16:47–16:17:20 | `./gradlew test --tests '*AiWorkflowMonitorApplicationTests'` then `./gradlew check` | 0 | AWM-008 baseline passed. |
| 16:17:20–16:17:21 | `./gradlew koverVerify` | 1 | RED. No task on the baseline. |
| 16:18:06–16:18:48 | `./gradlew test koverVerify` | 1 | Unsupported `onCheck` setting. Replaced with explicit task dependencies. |
| 16:18:55–16:20:07 | `./gradlew test koverVerify` | 1 | The gate rejected one covered line out of two. The main entry point was untested. See `.kotlin/before-main/report.xml`. |
| 16:22:30–16:22:54 | `./gradlew test koverVerify` | 0 | GREEN after MAIN-011. Both lines covered. |
| 16:23:02–16:23:27 | `./gradlew assemble test check --rerun-tasks` | 0 | All 14 tasks executed, including verification and both reports. One test passed. |
| 16:23:13–16:23:58 | Combined coverage and scanner build | 0 | The configuration from `b534242` applied cleanly. The threshold fixture, assembly, test and coverage passed. |
| 16:24:14–16:25:26 | Combined policy build | 0 | All 95 tests passed without skips. Kover reported 238 covered production lines and zero missed across five source files. |
| 16:25:45–16:26:26 | Detekt preflight | 1 | Coverage passed. Detekt reported two package naming errors. |

## Reproduce the combined checks

Start with `b82c0e6` and apply the build and verification files from `git diff 32d1561 2b58479 -- build.gradle.kts gradle/verification` in a disposable copy. For the policy build only, apply the `src` changes relative to `95e6d48` from `915bb54`, `cc73a76`, `8cd7911`, `bfdde83` and `f5be24b`. Run `./gradlew --init-script gradle/verification/dependency-check.init.gradle assemble test check`. The offline threshold fixture does not run a live dependency scan.

For the separate preflight, use only the two build changes and the AWM-008/011 context test. Add `id("dev.detekt") version "2.0.0-alpha.8"` to the disposable plugin block and repeat the command with `--continue`. Both findings match [AWM-012](../../AWM-012/detekt-20261229T161647Z/compatibility.md).

The build directories under `.kotlin/` are `awm-011`, `combined-gates`, `all-policies` and `preflight`. Inspect `build/test-results/test`, `build/reports/kover/report.xml`, `build/reports/kover/html/index.html` and the preflight's `build/reports/detekt/detekt.xml`. Generated files remain local. The policy run checks compatibility only and grants no acceptance to other branches.

## Handoff

Resolve static analysis in AWM-013 and supply the [security evidence](../../AWM-014/scan-20261229T161723Z/gate-result.md) before reviews and Product Owner acceptance. Architecture, integration, OpenAPI and migration checks are not applicable to this build and test change.

After validation ended, the manager released the idle checkout and retained `task/AWM-011` at `b82c0e6`. Local build evidence remains under `.kotlin/retained-AWM-011-b82c0e6/.kotlin/` in the main checkout. GATE-011 stays open.
