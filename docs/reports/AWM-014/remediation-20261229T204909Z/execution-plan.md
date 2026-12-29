# AWM-014 — Remediation plan

| Field | Value |
|---|---|
| Execution | `remediation-20261229T204909Z` · implement AWM-014 · attempt 3 |
| Scope | [Card and approvals](../../../kanban/tasks/AWM-014.md) · [Task catalog](../../../kanban/product-discovery-input-tasks.md#awm-014--configure-dependency-vulnerability-scanning) |
| Baseline | `task/AWM-014` at `f9377e1` · `../ai-workflow-monitor-awm-014` |
| Intake | `workflow_manager` · `intake014fix` · sensitive security and dependency decisions · requested `gpt-6.3-astra:high` · observed UNAVAILABLE |
| Execution | Coordinator owns the approved Gradle configuration, regression tests and evidence. Deterministic [gate results](gate-result.md) control progression. |

Verify each [component match](applicability.md) before changing any dependency or security control. Apply the owner-approved API-only change and the four specific exception decisions recorded under REMEDIATE-014. Keep the 7.0 threshold, Gitleaks and all other controls in force.

Prove the old UI route is present, then test OpenAPI availability and UI removal. Check the packaged libraries, approved selectors, unsupported runtime, changed archive digest, application classpath overlap and expiry. Compare the standalone and combined dependency scans. Keep three unpatched findings blocking until verified upstream fixes are available. No further dependency changes or exceptions are authorized.
