# AWM-013 — Detekt enforcement

| Field | Value |
|---|---|
| Execution | `detekt-20261229T163517Z` · implement AWM-013 · attempt 1 |
| References | [Task](../../../kanban/tasks/AWM-013.md) · [Scope](../../../kanban/product-discovery-input-tasks.md#awm-013--configure-the-selected-detekt-gate) · [Compatibility](../../AWM-012/detekt-20261229T161647Z/compatibility.md) |
| Checkout | `../ai-workflow-monitor-awm-013` · `task/AWM-013` · base `588725b` |
| Intake | `workflow_manager` · `intake013` · complex cross-branch gate dependencies · requested `gpt-6.3-astra:high` · observed UNAVAILABLE |
| Implementation | Coordinator owns Gradle and Detekt configuration only. No production or package changes. |
| Validation | Deterministic tooling · [Gate evidence](gate-result.md) |

Use the [POLICY-008 baseline](../../../kanban/product-discovery-input-tasks.md#foundation-gate-prerequisites), then confirm the missing task. Reproduce the package rule failure with disposable positive and negative controls. Check the narrow rule with the default rules enabled. Verify reports and failure propagation through `check`, then repeat on clean source inputs and the combined gate configuration. Run the independent policy compatibility check separately. Preserve all findings and require passing mandatory gates before independent reviews and Product Owner acceptance.
