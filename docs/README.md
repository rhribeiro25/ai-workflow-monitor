# AI Workflow Monitor Documentation

## Product

- [Agent Watch — Product Discovery and MVP Backlog](stories/product-discovery-input.md)

## Architecture

- [Hybrid Multi-Agent Workflow Architecture](architecture/hybrid-multi-agent-workflow.md)

## Technical refinement

- [Agent Watch Product Discovery — Blocked Technical Refinement](refinement/product-discovery-input.md)

## Story task catalogs

- [Agent Watch Product Discovery — One-Hour AI Work Items](kanban/product-discovery-input.md)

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
├── refinement/                      # Technical refinements by story/task
├── kanban/
│   ├── README.md                    # Workflow, WIP, transition, and interaction policies
│   ├── board.md                     # Generated board projection
│   ├── <file-name>.md               # Story-level task/dependency catalog from refine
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
