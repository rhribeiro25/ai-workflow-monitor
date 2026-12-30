# ADR-004 — Hexagonal packages for the monitoring application

**Status** · Accepted target. Migration scheduled in [AWM-050](../../kanban/tasks/AWM-050.md).

## Context and decision

Organize the Kotlin monitoring application by bounded context under `com.agentmonitoring`. Each context owns its domain, application and infrastructure packages within the modular monolith. This decision defines the delivery layout. The [product context map](../../kanban/product-discovery-input.md#5-proposed-bounded-contexts) continues to define business ownership. Workflow orchestration retains its own [context map](../hybrid-multi-agent-workflow.md#42-bounded-contexts).

Use DDD to name concepts and protect invariants. Use SOLID principles to keep responsibilities focused and dependencies directed inward. Add design patterns when the workload calls for them. Ports and adapters provide isolation at integration boundaries. A mapper translates between models when they differ. Aggregates, factories, specifications and repositories require a concrete invariant or collaboration. Create packages as code needs them.

## Package structure

The tree shows the target shapes and permitted package names. Each context uses only the branches that serve its responsibilities.

```text
com.agentmonitoring
├── execution
│   ├── domain
│   │   ├── model
│   │   │   ├── aggregate
│   │   │   ├── entity
│   │   │   └── valueobject
│   │   ├── service
│   │   ├── event
│   │   ├── factory
│   │   ├── specification
│   │   └── exception
│   ├── application
│   │   ├── port
│   │   │   ├── input
│   │   │   └── output
│   │   ├── usecase
│   │   ├── command
│   │   ├── query
│   │   └── dto
│   └── infrastructure
│       ├── adapter
│       │   ├── input
│       │   │   ├── rest
│       │   │   │   ├── controller
│       │   │   │   ├── request
│       │   │   │   ├── response
│       │   │   │   └── mapper
│       │   │   ├── messaging
│       │   │   └── streaming
│       │   └── output
│       │       ├── persistence
│       │       │   ├── entity
│       │       │   ├── repository
│       │       │   └── mapper
│       │       ├── messaging
│       │       └── integration
│       └── configuration
├── project
├── worktree
├── agent
├── monitoring
├── analytics
├── sharedkernel
└── bootstrap
```

| Package | Ownership and collaboration |
|---|---|
| `execution` | Execution lifecycle and normalized execution history. Preserve Evidence and Assurance as a distinct business responsibility with published contracts for quality and review evidence. |
| `project` | Project, repository and task identity from Monitoring Catalog, plus the existing Access Governance policies for project grants, retention and deletion. |
| `worktree` | Branch and worktree associations used by monitoring. Keep Git operations with the workflow or workspace adapters that own them. |
| `agent` | Monitored agent and subagent identity. Execution owns each agent run's lifecycle. |
| `monitoring` | Event Intake and Monitoring Query remain distinct responsibilities. Use named intake and query subpackages where both are present. Keep the Codex translation and spool at the infrastructure boundary. |
| `analytics` | Derived historical analytics built from published facts. Lifecycle owners retain write authority. |
| `sharedkernel` | Small, framework-free domain types with shared semantics and shared ownership explicitly agreed by the participating contexts. |
| `bootstrap` | Application entry point and composition across contexts. Local infrastructure configuration can declare context bindings for bootstrap to assemble. |

## Dependency direction

```mermaid
flowchart LR
    subgraph Driving["Driving adapters"]
        REST[REST controller]
        HOOK[Codex hook adapter]
        MSG[Message consumer]
    end
    subgraph Core["One bounded context"]
        IP[Application input ports]
        UC[Application use cases]
        D[Domain model and policies]
        OP[Application output ports]
        IP --> UC
        UC --> D
        UC --> OP
    end
    subgraph Driven["Driven adapters"]
        PA[Persistence]
        EA[Event publishing]
        IA[External integration]
    end
    REST --> IP
    HOOK --> IP
    MSG --> IP
    PA -. implements .-> OP
    EA -. implements .-> OP
    IA -. implements .-> OP
    PA --> DB[(PostgreSQL)]
    EA --> MQ[Message broker]
    IA --> API[External API or MCP]
```

The diagram shows permitted seams. Broker and external API or MCP adapters require a separately approved use case. Codex remains the supported provider.

- **Application → domain.** Application owns its input and output ports, commands, queries and any framework-free DTOs. Use cases coordinate domain behavior and resource access through the ports.
- **Infrastructure → application and domain.** Adapters translate HTTP, persistence, streaming and provider models at the edge. Request, response and persistence DTOs stay with their adapters. Inbound and outbound adapters communicate through application ports.
- **Domain → Kotlin and framework-free JDK value types.** Keep frameworks, Reactor, I/O, Jackson, filesystem, HTTP, persistence and provider types outside domain code. A domain can use an approved shared-kernel type. The shared kernel has no dependencies on context internals.
- **Across contexts, use published APIs or events.** Keep implementation and persistence details private. Dependency cycles are forbidden. The composition root can wire public infrastructure configuration.
- **Enforce the rules with ArchUnit.** Inspect actual production classes, check exact package cycles and reject representative forbidden dependencies. Preserve meaningful import and package checks as contexts appear.

A Codex file-update adapter can translate input before calling the monitoring intake port. Intake can then apply the domain policy with trusted scope, and application code can send safe metadata through an output port. A rejected update ends before output. A test double can verify that the output port receives nothing on rejection when that use case is implemented.

## First implementation slice

| Current code under `br.com.rhribeiro.ai_workflow_monitor` | Target under `com.agentmonitoring` |
|---|---|
| Application entry point at the root | `bootstrap` |
| `access.domain` policies | `project.domain.access` |
| `intake.domain` sanitizer | `monitoring.domain.intake` |
| `query.domain` history and reconnect policies | `monitoring.domain.query` |
| `benchmark` workload tests | `monitoring.benchmark` in test sources |

Move matching tests, imports and class-path references with their production types. Verify Spring startup and component discovery after moving the entry point, including OpenAPI JSON and PostgreSQL connectivity. Update the ArchUnit import anchor and Detekt's package configuration. Replace the legacy root allowance with the normal package naming rule once the old namespace is gone. Preserve the existing gates, CVSS threshold, coverage threshold and security dispositions.

This slice is a package migration of existing code and boundary tests. Future stories introduce any missing business modules, ports, use cases or adapters when they deliver behavior.
