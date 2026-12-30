# AWM-010 — Executable architecture checks

Execution `archunit-20261230T105732Z` began on 2026-12-30 at 10:57:32 UTC for `implement AWM-010`. Intake baseline `50c2c6e`. See the [card](../../../kanban/tasks/AWM-010.md), [catalog](../../../kanban/product-discovery-input-tasks.md#awm-010--add-executable-hexagonal-archunit-gate) and [boundary design](../../../kanban/product-discovery-input.md#7-hexagonal-boundaries).

## Entry and ownership

The repository owner accepted the AWM-008 context fix for this prerequisite under POLICY-010. The [verified context test](../../AWM-008/context-20261229T152218Z/gate-result.md) is the only prerequisite patch. Preserve all earlier validation results. ARCHUNIT-010 approves the test-only ArchUnit JUnit 6 module at 1.5.1.

The routing tool selected `workflow_manager` with `hybrid-workflow-orchestration` for `intake010run`. Sensitive intake covers approval boundaries and test dependency isolation. Requested `gpt-6.3-astra:high`, observed UNAVAILABLE. Keep a single writer in the allocated checkout. Ownership covers Gradle architecture test configuration and architecture tests only. No product behavior, HTTP API, persistence or integration boundary changes.

## Checks

1. Allocate `task/AWM-010` at `../ai-workflow-monitor-awm-010` and apply the accepted test commit if absent. Verify the isolated context test and full baseline check. Use private Gradle copies under `.kotlin/` to protect tracked outputs. No database or network service is required for architecture tests.
2. Run the missing task before implementation. Exercise forbidden dependencies and cycles with disposable production classes. Require real production imports, preserve the clean composition root and exclude test classes. Compare with the real AWM-004 domain separately.
3. Run focused and combined test commands. Verify the report, failure behavior, test separation and dependency isolation. Run all mandatory gates. No migration or OpenAPI validation applies to the change.
4. Only after all mandatory gates pass, run Aria, Yuki and Sofia reviews and independent Product Owner acceptance. Retain the branch, evidence and unresolved findings if the validation run ends blocked.
