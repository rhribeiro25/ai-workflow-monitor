# AI Workflow Monitor Documentation

## Product

- [Codex Agent Monitoring — MVP Product Story](codex-monitoring-mvp-story.md)

## Architecture

- [Hybrid Multi-Agent Workflow Architecture](architecture/hybrid-multi-agent-workflow.md)

## Documentation structure

```text
docs/
├── README.md
├── codex-monitoring-mvp-story.md
├── stories/                         # Product discovery stories created by trigger
├── architecture/
│   ├── hybrid-multi-agent-workflow.md
│   └── decisions/                   # Architecture decision records
├── refinement/                      # Technical refinements by story/task
├── contracts/                       # API and event-contract documentation
└── reports/
    └── <task-id>/
        └── <workflow-execution-id>/
            └── acceptance-report.md
```

Directories shown above are created when their first authoritative artifact is produced. Generated reports must link to execution evidence rather than copying unverified summaries.
