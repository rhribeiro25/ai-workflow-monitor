# AWM-014 — Security gate rerun

**Secret scanning passed. Dependency scanning failed. Delivery remains blocked.** [Execution plan](execution-plan.md) · [Eight blocking IDs and recommended actions](triage.md).

| Field | Value |
|---|---|
| Execution | `security-20261229T204035Z` · AWM-014 · attempt 2 · `security-checks` |
| Candidate | `task/AWM-014` at `f9377e1` · `../ai-workflow-monitor-awm-014` |
| Tools | Gradle 9.9.4 · JDK 25 · Python 3.14.4 · Gitleaks 8.30.1 · Dependency-Check 13.1.0 |
| Secret evidence | [Task checkout](checkout-secret-scan.json) · [Combined foundation](combined-secret-scan.json) |
| Dependency evidence | `.kotlin/foundation/build/reports/dependency-check/dependency-check-report.json` and adjacent HTML. JSON SHA-256 `f153fc204f7401e30c9ba6478da3cbf0369b74c2650b7d8a33bd20bba915f44d`. |

## Running the gate

Run `./gradlew secretScan` independently or `./gradlew dependencyCheckAnalyze` for both checks. The Gradle finalizer runs Gitleaks even when a dependency finding fails the build. Inspect `build/reports/secret-scan/report.json`. The script exits 0 for PASSED, 1 for findings and 2 for BLOCKED. The Gradle task fails for either nonzero result.

The [Linux x64 release](https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1) is cached under `.kotlin/tools/` in this checkout. The wrapper verifies the [publisher's SHA-256](https://github.com/gitleaks/gitleaks/releases/download/v8.30.1/gitleaks_8.30.1_checksums.txt) of `551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb` before extracting the executable on each run. After the first download, `./gradlew --offline secretScan` requires the verified cache. No global installation, hook, API key or external scan service is used.

The file count measures selected worktree paths, including tracked and non-ignored new files. Gitleaks applies its built-in rules. History, ignored local files and other branches are outside this scan. Local configuration and inline allow comments cannot override the gate. The scanner uses temporary hard links and requires a Git checkout, Python 3 and a hard-link-capable Linux x64 filesystem. Unsupported entries such as symlinks block scanning. Evidence contains counts and status without matched content. Reports from different copies have different file counts because generated files and checkout contents differ.

## Execution evidence

Times are UTC on 2026-12-29. Gradle commands used `--max-workers=2 --console=plain`.

| Time | Validation | Exit | Result |
|---|---|---:|---|
| 20:40:35–20:40:41 | `./gradlew secretScan` on `2b58479` | 1 | RED. No secret scan task. |
| 20:41:31–20:41:32 | `python3 gradle/verification/test_secret_scan.py` | 1 | RED. Two tests failed and one errored before the wrapper existed. |
| 20:41:59–20:42:03 | Same tests with the pinned scanner | 0 | Three tests passed. |
| 20:42:14–20:42:19 | `./gradlew --offline secretScan` | 0 | Local scan passed using the verified archive. |
| 20:43:22–20:43:53 | Initial combined `./gradlew dependencyCheckAnalyze` | 1 | Eight CVE IDs blocked delivery. The finalizer produced separate passing evidence. |
| 20:44:24–20:44:35 | Refactored tests and `./gradlew --offline secretScan` | 0 | Three tests passed. The task checkout selected 358 files with zero findings. |
| 20:44:45–20:45:10 | Combined `assemble test check` with the CVSS fixture | 0 | Detekt passed. One Spring test passed. Both production lines were covered. All 15 tasks executed. |
| 20:44:55–20:45:10 | Disposable synthetic secret and `./gradlew --offline secretScan` | 1 | Expected failure. One finding. The synthetic value was absent from both output streams and the JSON report. |
| 20:45:10–20:45:27 | Standalone `assemble test check secretScan` after removing the fixture | 0 | All eight tasks executed. Clean report replaced the failed result. |
| 20:45:10–20:45:45 | Final combined `./gradlew dependencyCheckAnalyze` | 1 | 241 dependencies, 17 matches, 11 IDs and eight blocking IDs. The Gitleaks finalizer passed on 408 selected files. |

The tests check modified and new files, invalid local rules, inline allow comments, missing or tampered archives, stale reports and symlinks. The build commands use `--init-script gradle/verification/dependency-check.init.gradle --rerun-tasks` for the offline 6.9, 7.0 and 9.8 boundary checks. The live scan used the published NVD feeds. OSS Index lacked credentials and the .NET analyzer lacked its runtime. No credentials were accessed or analyzers manually disabled.

For the combined build, initialize a disposable Git fixture from `b82c0e6`, apply `git diff 32d1561 f9377e1 -- .gitignore build.gradle.kts gradle`, then `git diff -U1 a46e85d 1035f15 -- config build.gradle.kts`. Retain the AWM-011 main-entry context test, which already incorporates AWM-008. A direct branch merge would conflict on that test. The incremental Gradle changes apply cleanly. The fixture used the local wrapper JAR and isolated build outputs. No implementation branch was merged.

## Handoff

GATE-014-2 remains open. Address the [triage findings](triage.md) under the approved security policy before independent reviews and Product Owner acceptance. The 7.0 threshold is unchanged. No application, API, database or domain changes required integration, contract, migration or ArchUnit checks in this correction.

The manager archived generated files under `.kotlin/retained-AWM-014-f9377e1/` in the main checkout, then released the clean worktree. The retained task branch remains at `f9377e1`.
