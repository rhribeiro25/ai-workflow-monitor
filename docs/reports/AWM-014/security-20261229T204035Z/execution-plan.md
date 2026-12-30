# AWM-014 — Security correction

| Field | Value |
|---|---|
| Execution | `security-20261229T204035Z` · implement AWM-014 · attempt 2 |
| Scope | [Card and owner approval](../../../kanban/tasks/AWM-014.md) · [Acceptance criteria](../../../kanban/product-discovery-input-tasks.md#awm-014--configure-dependency-vulnerability-scanning) |
| Baseline | `task/AWM-014` · `2b58479` · `../ai-workflow-monitor-awm-014` |
| Intake | `workflow_manager` · `intake014` · sensitive security controls · requested `gpt-6.3-astra:high` · observed UNAVAILABLE |
| Execution | Coordinator owns Gradle wiring, the scanner wrapper and tests. Deterministic commands provide [gate evidence](gate-result.md). |

Resume the existing branch with its [previous failure](../scan-20261229T161723Z/gate-result.md) intact. Prove the missing secret report and scanner task, then verify positive, negative and unavailable-scanner behavior. Test the finalizer on a failing dependency scan. Compare the eight blocking IDs from the [combined foundation](../../AWM-013/detekt-20261229T163517Z/gate-result.md) with the actual resolved components and publisher advisories.

CORRECTION-014 permits repository-local Gitleaks and investigation only. Preserve CVSS ≥ 7.0. No production changes, global installation, hooks, suppressions or credential access. Require separate approval before dependency changes or exceptions. Independent reviews and Product Owner acceptance require all mandatory gates to pass.
