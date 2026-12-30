# AI Workflow Monitor Documentation

All files under `docs/` must be written in English. The executable policy is defined in `.ai-workflow/workflow.toml` and enforced by `.ai-workflow/scripts/validate_docs.py`.

## Product

- [Agent Watch — Product Discovery and MVP Backlog](stories/product-discovery-input.md)
- [Agentic Engineering Evolution — Proposed Story](stories/agentic-engineering-improvements.md)

## Architecture

- [Hybrid Multi-Agent Workflow Architecture](architecture/hybrid-multi-agent-workflow.md)
- [ADR-004 — Hexagonal packages for the monitoring application](architecture/decisions/ADR-004-hexagonal-package-structure.md)
- [ADR-001 — Context, Artifact, and Checkpoint Boundary](architecture/decisions/ADR-001-context-artifacts-and-checkpoints.md)
- [ADR-002 — Governed Memory and Consolidation](architecture/decisions/ADR-002-governed-memory-and-consolidation.md)
- [ADR-003 — Versioned Skill Lifecycle and Independent Evaluation](architecture/decisions/ADR-003-versioned-skill-lifecycle.md)
- [AWM-001 — Access model](architecture/decisions/AWM-001-access-model.md)
- [AWM-002 — Retention and deletion](architecture/decisions/AWM-002-retention.md)
- [AWM-003 — Reference workload](architecture/decisions/AWM-003-reference-workload.md)
- [AWM-004 — Sensitive data and fixtures](architecture/decisions/AWM-004-sensitive-data.md)
- [AWM-005 — Historical filters](architecture/decisions/AWM-005-historical-filters.md)
- [AWM-006 — Reconnect recovery](architecture/decisions/AWM-006-reconnect-recovery.md)

## Technical dossier

- [Agent Watch Product Discovery — Blocked Technical Dossier](kanban/product-discovery-input.md)
- [Agentic Engineering Evolution — Proposed Technical Plan](kanban/agentic-engineering-improvements.md)

## Contracts

- [Agentic Execution Artifact Contract](contracts/agentic-execution-artifacts.md)

## Story task catalogs

- [Agent Watch Product Discovery — One-Hour AI Work Items](kanban/product-discovery-input-tasks.md)
- [Agentic Engineering P0 — One-Hour AI Work Items](kanban/agentic-engineering-improvements-tasks.md)

## Security and environment

- [Secure AI Development Environment](security/ai-environment.md)

## Workflows

- [Software Delivery Workflow Configuration](workflows/software-delivery-workflow.md)

## Kanban

- [Repository Kanban Method](kanban/README.md)
- [Current Kanban Board](kanban/board.md)

## Documentation structure

```text
docs/
├── README.md
├── specification/                   # Input documents consumed by create story
├── stories/                         # Product discovery stories created by trigger
├── architecture/
│   ├── hybrid-multi-agent-workflow.md
│   └── decisions/                   # Architecture decision records
├── kanban/
│   ├── README.md                    # Workflow, WIP, transition, and interaction policies
│   ├── board.md                     # Generated board projection
│   ├── <file-name>.md               # Technical dossier produced by refine
│   ├── <file-name>-tasks.md         # Story-level task/dependency catalog
│   └── tasks/                       # Authoritative AWM-NNN task cards
├── contracts/                       # API and event-contract documentation
├── security/
│   └── ai-environment.md            # AI extension provenance and setup policy
├── workflows/
│   └── software-delivery-workflow.md
└── reports/
    └── <task-id>/
        └── <workflow-execution-id>/
            └── acceptance-report.md
```

Directories shown above are created when their first authoritative artifact is produced. Generated reports must link to execution evidence rather than copying unverified summaries.
