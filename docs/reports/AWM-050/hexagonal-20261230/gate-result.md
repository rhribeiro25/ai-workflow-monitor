# AWM-050 — Hexagonal package migration verification

The migration at `96a0fcc` was verified against `main` at `f602cf7` on 2026-12-30. [ADR-004](../../../architecture/decisions/ADR-004-hexagonal-package-structure.md) defines the target. The workflow manager intake confirmed the existing task scope and integrated ArchUnit and Detekt prerequisites.

| Check | Result |
|---|---|
| Target namespace RED | ArchUnit failed on legacy production packages. |
| Negative controls | Disposable classes caused the application-to-adapter, domain-to-framework and sibling package-cycle checks to fail. |
| Standalone candidate | 110 unit and Spring tests, five ArchUnit tests and one PostgreSQL test passed. The Boot JAR includes the new bootstrap class and has no legacy application classes. Kover covered 289/289 production lines. Detekt reported the same 22 violations as the baseline. |
| Candidate with PR #13 | Applying only the source corrections from `2316322` in a disposable copy yielded zero Detekt findings. `assemble test archTest integrationTest detekt check koverVerify` passed. All 116 Gradle tests passed and Kover covered 309/309 production lines. |
| Security scan | Gitleaks scanned 385 files with zero findings. Dependency-Check failed on CVE-2022-3171, CVE-2020-9493 and CVE-2022-23307. AWM-014 retains those findings. |
| Workflow | The validator rejected an invalid PR policy before implementation. All 53 workflow tests passed on the candidate. |

The tests exercise the real Spring entry point, OpenAPI JSON and PostgreSQL connectivity. The combined fixture is diagnostic evidence. The branch does not include PR #13's source changes. The implementation PR policy requires a PR targeting `main` and records its URL before completion. A verified blocked candidate is published as a draft. Independent reviews and Product Owner acceptance remain pending.

## Merge and current gate status

GitHub [PR #14](https://github.com/rhribeiro25/ai-workflow-monitor/pull/14) merged into `main` on 2026-12-30 at 15:48:59 UTC as `9d220db`. Its tree matches the verified PR head `b9c035f`. That verification ran against `7b674a1`, which already includes PR #13. The subsequent tip `f3db55a` has the same code, build and workflow configuration.

The merged revision passed all 116 Gradle tests and 53 workflow tests, with zero Detekt findings and 309/309 production lines covered. Gitleaks found zero secrets. The dependency scan of that revision still failed on CVE-2022-3171, CVE-2020-9493 and CVE-2022-23307. Track the remaining security validation and final acceptance on AWM-050.
