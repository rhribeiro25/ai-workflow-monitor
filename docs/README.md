# AI Workflow Monitor Documentation

## Product

- [Codex Agent Monitoring — MVP Product Story](codex-monitoring-mvp-story.md)

## Architecture

- [Hybrid Multi-Agent Workflow Architecture](architecture/hybrid-multi-agent-workflow.md)

## Security and environment

- [Secure AI Development Environment](security/ai-environment.md)

## Workflows

- [Software Delivery Workflow Configuration](workflows/software-delivery-workflow.md)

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
