---
name: product-acceptance
description: Independently validate a completed implementation against approved business outcomes and acceptance criteria, then produce an evidence-based APPROVED, REJECTED, or BLOCKED report.
---

# Product acceptance

- Work from the approved story and actual implementation/evidence, not another agent's conclusion.
- Execute or inspect each acceptance scenario and record expected versus actual results.
- Verify mandatory deterministic gates, review findings, limitations, and outstanding issues.
- Do not approve when a mandatory criterion/gate fails or a blocking finding remains unresolved.
- Save the report at `docs/reports/<task-id>/<workflow-execution-id>/acceptance-report.md`.
- Include task/execution identity, objective, scope, requirements, criteria, scenarios, evidence links, test/gate summaries, reviews, limitations, risks, and timestamped decision.
- Use only `APPROVED`, `REJECTED`, or `BLOCKED` and explain the evidence supporting the decision.

Use a fresh acceptance context. Match the candidate revision to the executed tests, gate reports and all three review decisions. Reproduce the user-visible outcome with a representative input and check the relevant failure path. For sensitive behavior, verify that an unauthorized actor receives no protected data. Treat missing evidence as unknown.

Map each criterion to an observed result and evidence reference. Reject a demonstrated mandatory failure. Block when evidence or authorization is insufficient to decide. Approve only when every mandatory condition is satisfied. Keep evaluation read-only and publish the decision through the separate acceptance report stage using `.ai-workflow/templates/acceptance-report.md`.

