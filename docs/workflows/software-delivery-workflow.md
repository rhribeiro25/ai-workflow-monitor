# Software Delivery Workflow Configuration

## Purpose

This repository operationalizes the hybrid workflow architecture through a version-controlled definition at `.ai-workflow/workflow.toml`. Codex uses the project skill and custom agents to interpret the definition; a deterministic validator prevents policy and dependency drift.

## Activation

Start a new trusted Codex session, then use one of the documented triggers:

```text
create story for "docs/stories/<file-name>.md"
refine <reference>
implement <task-id> [additional-task-ids]
```

Invoke `$hybrid-workflow-orchestration` explicitly when you want the complete governed flow. Ordinary questions and small edits do not automatically start the delivery workflow.

## Configured flows

| Flow | Stages |
|---|---|
| `create_story` | Intake -> Product Owner discovery -> Business Analysis -> story publication |
| `refine` | Intake -> discovery/clarification as needed -> technical refinement -> architecture -> conditional OpenAPI |
| `implement` | Readiness -> work plan/worktree -> parallel RED tests -> Kotlin GREEN/refactor -> deterministic gates -> parallel Aria/Yuki/Sofia reviews -> correction/revalidation -> Product Owner acceptance/report -> PR readiness -> CI/CD |

Conditional stages are recorded as `NOT_APPLICABLE` with an evaluated reason. Missing mandatory evidence or tooling is `BLOCKED`.

## Fixed policies

- Maximum concurrent task executions: `3`.
- Maximum automated correction attempts: `10`.
- Minimum line coverage: `95%`.
- Reviewers: Aria for quality, Yuki for architecture, Sofia for security.
- Only the Product Owner can approve final acceptance.
- Modifying work items require dedicated branches/worktrees and exclusive ownership.
- Mandatory human approvals cover material architecture, breaking APIs, destructive data operations, production, security-sensitive changes, business ambiguity, scope expansion, and risk acceptance.

## Deterministic validation

```bash
python3 .ai-workflow/scripts/validate_workflow.py
python3 -m unittest discover -s .ai-workflow/tests -p 'test_*.py'
```

The validator checks agent/skill references, policy thresholds, triggers/flows, stage dependencies, cycles, parallel reviewer independence, Product Owner acceptance, state transitions, approvals, and gate contracts.

## Gate readiness

The workflow configures all required gates. Current Gradle task discovery shows:

| Gate | Command | Current readiness |
|---|---|---|
| Workflow configuration | `python3 .ai-workflow/scripts/validate_workflow.py` | Available |
| Build | `./gradlew assemble` | Available |
| Unit tests | `./gradlew test` | Available |
| Documentation | `git diff --check` | Available |
| Integration tests | `./gradlew integrationTest` | Blocks applicable delivery until configured |
| Architecture tests | `./gradlew archTest` | Blocks applicable delivery until configured |
| Coverage | `./gradlew koverVerify` | Blocks delivery until configured |
| Static analysis | `./gradlew detekt` | Blocks delivery until configured |
| Security | `./gradlew dependencyCheckAnalyze` | Blocks delivery until configured |
| OpenAPI | `./gradlew openapiValidate` | Blocks API-impacting delivery until configured |
| Database migration | `./gradlew migrationTest` | Blocks migration-impacting delivery until configured |

Configuration does not claim unavailable tools have passed. Adding the missing Gradle tasks is an implementation prerequisite for the first full `implement` workflow.

## Runtime artifacts

- Plans and evidence: `build/ai-workflow/<workflow-execution-id>/`
- Product stories: `docs/stories/`
- Technical refinements: `docs/refinement/`
- Contracts: `docs/contracts/`
- Architecture decisions: `docs/architecture/decisions/`
- Acceptance reports: `docs/reports/<task-id>/<workflow-execution-id>/acceptance-report.md`
- Reusable evidence templates: `.ai-workflow/templates/`

Runtime evidence must exclude credentials, environment values, raw prompt/response bodies, and unbounded tool output.

