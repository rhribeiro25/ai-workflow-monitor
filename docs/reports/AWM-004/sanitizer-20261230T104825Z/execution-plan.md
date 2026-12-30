# AWM-004 — File update sanitizer

Execution `sanitizer-20261230T104825Z` started 2026-12-30T10:48:25Z for `implement AWM-004`. The [existing card](../../../kanban/tasks/AWM-004.md) is READY. Planning baseline `c8b7ee61` has no active worktree allocations.

## Scope and routing

The [decision](../../../architecture/decisions/AWM-004-sensitive-data.md), [fixture criteria](../../../kanban/product-discovery-input-tasks.md#awm-004--sanitize-file-update-metadata) and [technical design](../../../kanban/product-discovery-input.md#29-separately-authorized-metadata-sanitizer) supply approved discovery, analysis, architecture and refinement. The standalone policy compares synthetic metadata against current trusted references. No new dependencies, storage or transport. OpenAPI, integration, migration and new architecture-rule tests do not apply. Domain isolation verification still applies.

Sensitive intake concerns data disclosure. The orchestration router selected `workflow_manager` with `hybrid-workflow-orchestration` and requested `gpt-6.3-astra:high` for `intake004run`. Observed pair UNAVAILABLE. The coordinator owns sequential local tests and implementation. No concurrent writers.

## Execution

1. Allocate `task/AWM-004` in `../ai-workflow-monitor-awm-004`. Use a private Gradle copy under its ignored `.kotlin/` to protect tracked build outputs. No ports, databases or containers.
2. Write the first failing projection test, then alternate tests and behavior for F01–F10. Own only the two MetadataSanitizer Kotlin files in Event Intake. Refactor and rerun.
3. Run the catalog checks on the task revision. Check the combined foundation separately where available. Keep all unavailable or failing mandatory checks open, including ArchUnit, 95% line coverage, Detekt and security. No changes to the AWM-014 toolchain.
4. Only after mandatory gates pass, request independent Aria, Yuki and Sofia reviews followed by Product Owner acceptance. Preserve the revision, reports and unresolved checks when releasing an ended blocked run.
