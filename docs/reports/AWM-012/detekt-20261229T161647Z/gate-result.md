# AWM-012 — Compatibility validation

**Version selection PASSED. Static analysis FAILED. Delivery BLOCKED.** [Execution plan](execution-plan.md) · `detekt-20261229T161647Z` · AWM-012 · attempt 1 · `detekt_spike` · `task/AWM-012` at `b46cc0a`.

The [comparison report](compatibility.md) records exact commands, versions, revision, timestamps, exit codes, findings and rollback. AWM-013 can use `dev.detekt` version `2.0.0-alpha.8`. It must resolve the two `PackageNaming` findings on the existing sources. No plugin or package change from the spike is retained.

[Combined preflight](../../AWM-011/coverage-20261229T161647Z/gate-result.md) on 2026-12-29 from 16:25:45 to 16:26:26 UTC reproduced both findings with the coverage and scanner plugins present. Assembly, tests and Kover passed. No architecture, integration, HTTP or migration boundary changed. The [security gate](../../AWM-014/scan-20261229T161723Z/gate-result.md), static analysis, independent reviews and Product Owner acceptance remain open.

After validation ended, the manager released the idle checkout and retained `task/AWM-012` at `b46cc0a`. Local build evidence remains under `.kotlin/retained-AWM-012-b46cc0a/.kotlin/` in the main checkout. GATE-012 stays open.
