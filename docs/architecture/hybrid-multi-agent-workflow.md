# Hybrid Multi-Agent Workflow Architecture

## Agentic Software Engineering Platform

| Field | Value |
|---|---|
| Status | Proposed |
| Scope | Automated software-engineering workflow and monitoring integration |
| Initial agent provider | OpenAI Codex |
| Architecture style | Hybrid orchestration, event-driven integration, hexagonal boundaries |
| Audience | Product, architecture, engineering, quality, security, and platform teams |
| Last updated | 2026-12-25 |

## 1. Purpose

This document defines a hybrid multi-agent architecture for planning, implementing, validating, reviewing, and accepting software changes. It combines orchestration patterns according to the needs of each workflow stage instead of routing every interaction through a central manager.

The architecture is intended to provide:

- high software quality and evidence-based acceptance;
- parallel execution with explicit dependencies and isolation;
- maintainable and resilient workflows;
- bounded context and token consumption;
- deterministic quality assurance;
- end-to-end traceability and observability;
- clear responsibility, ownership, and escalation paths;
- support for multiple projects, branches, worktrees, and executions.

The workflow orchestrator and AI Agent Monitoring Platform are separate systems. They integrate through versioned, structured events rather than shared internal models or direct database access.

## 2. Scope

### 2.1 In scope

- `implement` and `refine` workflow triggers;
- product discovery, business analysis, and technical refinement;
- architecture-first and contract-first work when applicable;
- TDD-based implementation;
- deterministic build and quality gates;
- independent architecture, code, and QA reviews;
- direct responsibility handoffs;
- Product Owner acceptance and reporting;
- isolated Git branch and worktree execution;
- event publication to the monitoring platform;
- human approval for critical decisions.

### 2.2 Out of scope

- replacing CI/CD with LLM judgment;
- allowing autonomous production deployment without authorization;
- requiring every logical specialization to be a permanently running agent;
- routing every message through the Manager Agent;
- provider-specific monitoring implementation details, which must be defined by technical refinement of the approved product stories;
- implementing non-Codex agent providers in the initial release.

## 3. Architecture principles

1. **Use the simplest valid orchestration pattern.** Coordination is hierarchical, dependencies are sequential, independent work is parallel, responsibility transfers use handoff, and mechanical validation is deterministic.
2. **LLMs propose and assess; tools prove.** Builds, tests, coverage, linting, contract checks, and security scans rely on executable tools.
3. **The Manager coordinates outcomes, not every conversation.** Specialized agents may communicate or hand off directly when ownership and traceability remain clear.
4. **Logical roles are capabilities.** Small tasks may combine compatible implementation roles in one agent context. Independence-sensitive review and acceptance roles use separate contexts.
5. **Context is least-privilege.** Each agent receives only the artifacts, repository paths, tools, and history needed for its assignment.
6. **Parallel work requires isolation.** File ownership, worktrees, branches, runtime ports, databases, containers, and build outputs must not conflict.
7. **Quality gates fail closed.** Missing or failed mandatory evidence blocks progression.
8. **Human authority is preserved.** Critical, destructive, security-sensitive, production, and scope-changing actions require explicit approval.
9. **Observability is contractual.** Workflow components publish versioned events without coupling to the monitoring platform’s internal model.
10. **Patterns solve concrete problems.** No agent, abstraction, or GoF pattern is introduced only to satisfy a checklist.

## 4. System context and boundaries

```text
                              Human / User
                                  |
                        triggers and approvals
                                  |
                                  v
                    +---------------------------+
                    | Workflow Orchestrator     |
                    | Manager + execution core  |
                    +------------+--------------+
                                 |
              assignments, artifacts, gates, workflow events
                                 |
          +----------------------+----------------------+
          |                      |                      |
          v                      v                      v
  Specialized Agents    Deterministic Tooling    Git / CI / Platforms
          |                      |                      |
          +----------------------+----------------------+
                                 |
                       structured event adapter
                                 |
                                 v
                    +---------------------------+
                    | AI Agent Monitoring       |
                    | Platform                  |
                    +---------------------------+
```

### 4.1 Dependency rules

- The orchestration domain owns workflow policy and its ports.
- Agent SDKs, Codex, Git, worktrees, Jira, OpenAPI tooling, CI/CD, and event transport are adapters.
- No provider DTO, transport envelope, framework type, or monitoring persistence model enters the orchestration domain.
- The monitoring platform does not command or mutate workflow execution in the initial architecture.
- Monitoring failure must not corrupt workflow state. Event delivery may retry or reconcile from an outbox.

### 4.2 Bounded contexts

| Bounded context | Responsibility |
|---|---|
| Product Definition | Product outcomes, scope, stories, acceptance criteria, priorities, and acceptance decisions. |
| Workflow Orchestration | Execution plans, dependencies, state transitions, assignments, retries, handoffs, and approvals. |
| Engineering Execution | Isolated implementation tasks, source changes, tests, and generated artifacts. |
| Quality Assurance | Deterministic gate evidence, independent findings, dispositions, and review decisions. |
| Developer Workspace | Projects, repositories, branches, worktrees, files, local resources, and Git operations. |
| Workflow Observability | Monitoring projections, live status, history, metrics, and reports. |

### 4.3 Context map

The monitoring application follows the [hexagonal package decision](decisions/ADR-004-hexagonal-package-structure.md). That decision governs delivery packages for the monitoring application. The orchestration context map below governs workflow authority and collaboration.

- Product Definition supplies accepted requirements to Workflow Orchestration through a published artifact contract.
- Workflow Orchestration assigns work to Engineering Execution and consumes immutable execution results.
- Quality Assurance consumes requirements, changes, and execution evidence independently; it publishes findings and gate decisions.
- Developer Workspace is accessed through Git and environment ports owned by Workflow Orchestration or Engineering Execution.
- Workflow Observability consumes a published event language through an anticorruption layer. It does not share aggregates with Workflow Orchestration.

## 5. Ubiquitous language

| Term | Definition |
|---|---|
| **Workflow** | A versioned process definition for delivering a requested outcome. |
| **Workflow execution** | One run of a workflow with a unique identity and lifecycle. |
| **Task** | A unit of requested business or engineering value. |
| **Work item** | An executable unit derived from a task, with ownership, dependencies, inputs, and exit criteria. |
| **Task ID** | A repository-global, monotonically allocated `AWM-NNN` identity that is never reused. |
| **Kanban card** | The authoritative version-controlled task-flow record containing state, blocker, ownership, decisions, timestamps, and transition history. |
| **Stage** | A meaningful workflow phase such as refinement, implementation, review, or acceptance. |
| **Agent role** | A logical capability and responsibility contract, not necessarily a dedicated process. |
| **Agent execution** | One role assignment performed in an isolated agent context. |
| **Assignment** | The bounded instructions, inputs, permissions, owned files, and expected outputs given to an agent execution. |
| **Handoff** | A direct, traceable transfer of responsibility and relevant context from one role to another. |
| **Artifact** | A versioned output such as a story, specification, source change, test result, review, or report. |
| **Finding** | An independently reported issue with severity, evidence, owner, and disposition. |
| **Quality gate** | A deterministic pass/fail rule evaluated from tool evidence. |
| **Review decision** | An independent human- or agent-produced assessment based on requirements, changes, and evidence. |
| **Approval request** | A paused decision requiring an authorized human response. |
| **Execution evidence** | Immutable or content-addressed proof of commands, results, timestamps, and relevant artifacts. |
| **Retry attempt** | A new attempt linked to an earlier failed attempt; it never erases prior evidence. |

## 6. Orchestration decision model

### 6.1 Pattern selection matrix

| Situation | Pattern | Rule |
|---|---|---|
| Overall workflow coordination, dependency resolution, exception policy | Hierarchical | Manager owns plan and state, but delegates execution and direct handoffs. |
| A stage requires an artifact from another stage | Sequential | The dependent stage starts only after its entry conditions pass. |
| Work items have no unsafe dependency or resource collision | Parallel | Run concurrently within configured capacity and isolation limits. |
| A finding or artifact requires another specialization | Handoff | Transfer directly to the responsible role with bounded context and ownership. |
| Outcome can be established by a command, parser, or rule | Deterministic | Use executable tooling; an LLM may explain but cannot override the result. |
| Ambiguous, destructive, production, security-sensitive, or scope-changing decision | Human-in-the-loop | Pause the affected branch and request approval. |

### 6.2 Hierarchical orchestration

The Manager Agent:

- creates and updates the execution plan;
- resolves dependencies and selects role capabilities;
- enforces capacity, isolation, permissions, and mandatory gates;
- handles timeouts, retry policy, cancellation, and exceptions;
- tracks progress and artifact completeness;
- resolves ownership conflicts;
- pauses and escalates critical decisions.

The Manager must not:

- proxy routine reviewer-to-implementer feedback;
- duplicate specialist analysis;
- perform mandatory independent review or final Product Owner acceptance;
- reinterpret a failed deterministic gate as passing;
- inject the full workflow history into every assignment.

### 6.3 Sequential orchestration

Default dependent path:

```text
Product discovery
  -> Business analysis
  -> Technical refinement
  -> Architecture decisions
  -> API contract, when applicable
  -> TDD implementation
  -> Deterministic gates
  -> Independent reviews
  -> Corrections and revalidation, when required
  -> Product Owner acceptance
  -> Final report
  -> Pull request readiness
  -> CI/CD
```

A stage begins when its declared entry conditions are met, not merely when the previous agent says it is finished.

### 6.4 Parallel orchestration

Parallel execution is allowed only when:

- dependency analysis shows no required predecessor relationship;
- file and component ownership is explicit;
- each work item has a dedicated branch and worktree when it modifies code;
- runtime resources are uniquely allocated or safely shared;
- review independence is not compromised;
- integration and merge order are defined;
- capacity limits and cancellation behavior are known.

Good candidates include independent work items, test categories, security scans, static analysis, and the Aria/Yuki/Sofia review set.

### 6.5 Handoff orchestration

A handoff contains:

- source and target role;
- workflow, task, work item, and execution identifiers;
- reason for transfer;
- concise context summary;
- relevant artifact references and evidence;
- findings or decisions requiring action;
- file or component ownership;
- expected output and exit criteria;
- deadline or timeout, when applicable.

Example paths:

- Business Analyst -> Product Owner for scope or priority decisions;
- OpenAPI role -> Kotlin role for contract implementation;
- Yuki -> responsible implementation role for an architecture violation;
- Aria -> test or implementation role according to quality-finding ownership;
- Sofia -> responsible implementation or platform-security role for a security finding;
- Checkers -> responsible implementation role with exact failed command evidence.

The Manager intervenes only for conflicts, blocked dependencies, policy violations, exhausted retries, or required escalation.

### 6.6 Deterministic workflow

The following are executed by tools or scripts with captured exit status and artifacts:

- build and compilation;
- formatting and linting;
- static analysis;
- unit, integration, end-to-end, and architecture tests;
- coverage calculation and threshold enforcement;
- dependency and security scanning;
- OpenAPI linting, validation, compatibility, and implementation checks;
- database migration verification;
- packaging and CI/CD pipeline execution.

An LLM must not invent, simulate, or paraphrase an execution result as evidence. If a tool cannot run, the gate is `BLOCKED`, not assumed to pass.

## 7. End-to-end workflow

```text
USER TRIGGER
     |
     v
MANAGER: parse request, identify tasks, build dependency graph
     |
     v
PRODUCT OWNER -> BUSINESS ANALYST -> TECHNICAL REFINEMENT
     |
     v
ARCHITECTURE / CONTRACT DEFINITION (as applicable)
     |
     v
WORK-ITEM PLAN + WORKTREE / RESOURCE ALLOCATION
     |
     v
TDD IMPLEMENTATION: RED -> GREEN -> REFACTOR
     |
     +-------------------+-------------------+
     |                   |                   |
     v                   v                   v
UNIT TESTS        INTEGRATION TESTS     ARCHUNIT TESTS
     |                   |                   |
     +-------------------+-------------------+
                         |
                         v
             DETERMINISTIC QUALITY GATES
                         |
          +--------------+---------------+
          |              |               |
          v              v               v
       ARIA           YUKI            SOFIA
     Quality      Architecture       Security
      review          review           review
          +--------------+---------------+
                         |
                 blocking findings?
                    /           \
                  yes            no
                   |              |
           direct handoff         |
           to finding owner       |
                   |              |
            correction + gates    |
                   +--------------+
                         |
                         v
              PRODUCT OWNER ACCEPTANCE
                         |
                 approve / reject / block
                         |
                         v
               FINAL MARKDOWN REPORT
                         |
                         v
                PULL REQUEST READINESS
                         |
                         v
                        CI/CD
```

## 8. Workflow state model

### 8.1 Workflow execution states

```text
RECEIVED -> PLANNING -> READY -> RUNNING -> VALIDATING -> REVIEWING -> ACCEPTING
    |          |          |        |            |            |           |
    +----------+----------+--------+------------+------------+-----------+
                                   |                        |
                                BLOCKED <-------------------+
                                   |
                              approval/fix
                                   |
                                   v
                                RUNNING

ACCEPTING -> COMPLETED
ACCEPTING -> REJECTED
Any non-terminal state -> CANCELLED
Unrecoverable policy/system failure -> FAILED
```

### 8.2 State rules

- State transitions are explicit, validated, timestamped, and emitted as events.
- `COMPLETED`, `REJECTED`, `CANCELLED`, and `FAILED` are terminal.
- A failed work item does not fail unrelated parallel work automatically.
- `BLOCKED` records the blocker type, owner, and required resolution.
- Retry creates a new attempt identity and preserves the previous result.
- Product Owner approval is the only transition from `ACCEPTING` to `COMPLETED` for an implementation workflow.

### 8.3 Task Kanban states

```text
BACKLOG -> READY -> IN_PROGRESS -> VALIDATION -> REVIEW -> ACCEPTANCE -> DONE
Any non-terminal state -> CANCELLED
```

`BLOCKED` is orthogonal task metadata rather than a Kanban column. While execution is active, the card stays in the affected stage and cannot advance. Ending a blocked validation run returns the card to the backlog with its blocker and decision owner intact. IN_PROGRESS, VALIDATION, and REVIEW each have WIP limit `3`; ACCEPTANCE has WIP limit `1`. All transitions are executed by the deterministic repository Kanban command and appended to the card history.

## 9. Role catalog

### 9.1 Role allocation rules

- A role is a responsibility contract with required inputs, outputs, permissions, and independence rules.
- Compatible planning or implementation roles may share one agent execution for small tasks when context remains coherent.
- Aria, Yuki, Sofia, and the Product Owner acceptance execution must be independent of the implementation context they assess.
- The Checkers role executes commands and collects evidence; it does not rewrite product code or weaken tests.
- Role names do not dictate implementation class names or require a microservice per role.

Repository installation:

| Responsibility | Custom agent | Primary project skill |
|---|---|---|
| Workflow coordination | `workflow_manager` | `$hybrid-workflow-orchestration` |
| Product discovery and acceptance | `product_owner` | `$product-discovery`, `$product-acceptance` |
| Business analysis | `business_analyst` | `$business-analysis` |
| Technical refinement | `technical_refiner` | `$technical-refinement` |
| API contract | `openapi_designer` | `$contract-first-openapi` |
| Hexagonal/DDD/SOLID/pattern architecture | `architecture_agent` | `$architecture-governance` |
| Kotlin implementation | `kotlin_developer` | `$kotlin-tdd-implementation` |
| Unit testing | `unit_test_engineer` | `$test-engineering` |
| Integration/contract testing | `integration_test_engineer` | `$test-engineering` |
| Architecture testing | `architecture_test_engineer` | `$test-engineering` |
| Deterministic checkers | `checkers` | `$deterministic-quality-gates` |
| Quality review | `aria` | `$independent-review` in Aria mode |
| Architecture review | `yuki` | `$independent-review` in Yuki mode |
| Security review | `sofia` | `$independent-review` in Sofia mode |

Project skills are stored in `.agents/skills/`; custom agent profiles are stored in `.codex/agents/`. Agent profiles inherit the parent session’s sandbox and approvals, so read-only reviewer behavior is a workflow policy and not a separate filesystem sandbox.

The manager applies [per-task model selection](../workflows/software-delivery-workflow.md#choosing-a-model-for-each-task) at dispatch. The workflow stage owns the role, skill and access rules. Workload and client capabilities determine the requested Codex model and effort. Deterministic stages bypass model selection. Each independent review receives the same candidate revision and its own context.

### 9.2 Manager Agent

**Accountable for:** workflow coordination and policy enforcement.

**Inputs:** trigger, task references, configuration, available capabilities, current execution state.
**Outputs:** execution plan, assignments, dependency graph, escalations, workflow state changes.
**Must not:** approve its own implementation, override deterministic failures, or become the universal message relay.

### 9.3 Product Owner Agent

**Accountable for:** product value, scope, priority, acceptance criteria, and final acceptance.

Responsibilities:

- perform discovery and define desired outcomes;
- create and maintain product stories and functional documentation;
- prioritize scope and resolve product trade-offs;
- define or approve acceptance criteria;
- independently execute final acceptance tests;
- produce the Markdown acceptance report;
- decide `APPROVED`, `REJECTED`, or `BLOCKED` from evidence.

The Product Owner never approves solely from another agent’s conclusion and must not approve while mandatory criteria or gates fail.

### 9.4 Business Analyst Agent

**Accountable for:** requirement clarity and functional consistency.

Responsibilities:

- identify business rules, processes, edge cases, and exceptions;
- surface ambiguity, inconsistency, and missing information;
- maintain requirement-to-criteria traceability;
- support acceptance examples and validate functional consistency.

The Business Analyst formalizes what the product must do; the Product Owner decides value, scope, priority, and acceptance.

### 9.5 Technical Refinement Agent

**Accountable for:** implementation readiness.

Responsibilities:

- analyze stories, constraints, and dependencies;
- identify affected components and architectural impacts;
- inspect the current repository and select technologies from explicit requirement, compatibility, security, cost/license, operations, and testability evidence;
- compare viable alternatives and prefer the existing approved stack unless it has a demonstrated gap;
- propose proportional bounded contexts, module boundaries, ports/adapters, data ownership, concurrency, and integration architecture for validation by the architecture role;
- select design patterns only for demonstrated forces and record placement, trade-offs, and the simpler rejected alternative;
- define security, performance, data, migration, and compatibility needs;
- propose implementation and testing strategies;
- decompose delivery into traceable, dependency-ordered work items, each budgeted for at most 60 minutes of AI execution;
- document risks, assumptions, and unresolved decisions in Markdown.

The 60-minute budget is a sizing guardrail, not a guaranteed wall-clock duration. Oversized work is split; uncertain work becomes an evidence-producing spike of at most 60 minutes or remains blocked. Implementation cannot begin until mandatory refinement entry conditions pass and every work item includes one outcome, ownership/scope, traceability, dependencies, technical constraints, RED test, validation commands, acceptance criteria, Definition of Done, time budget, and risks.

### 9.6 OpenAPI Agent

**Accountable for:** HTTP contract-first design where an API is affected.

Responsibilities:

- define endpoints, methods, schemas, validation, errors, and security;
- provide representative examples;
- validate compatibility and implementation conformance;
- version and maintain the OpenAPI specification.

This role is omitted when a work item has no HTTP API impact; the omission is recorded in the plan.

### 9.7 Architecture capabilities

The Hexagonal Architecture, DDD, SOLID, and Design Patterns responsibilities may be one coherent architecture role rather than four communicating agents.

Responsibilities:

- identify bounded contexts and maintain ubiquitous language;
- define aggregates, invariants, value objects, domain services, and domain events only where warranted;
- define driving and driven ports owned by the core;
- keep frameworks, provider models, persistence, and transport in adapters;
- protect dependency direction and domain isolation;
- assess SRP, OCP, LSP, ISP, DIP, coupling, and cohesion;
- select patterns only for demonstrated variation or complexity;
- record material architectural decisions.

### 9.8 Kotlin Agent

**Accountable for:** idiomatic, test-driven Kotlin implementation.

Responsibilities:

- use null safety, immutability, explicit domain types, and structured concurrency;
- use coroutines, Flow, and reactive bridges according to project policy;
- respect ports, adapters, domain invariants, and coding conventions;
- implement the minimum behavior needed to pass the current failing test;
- keep code readable, maintainable, secure, and observable.

### 9.9 Test capabilities

#### Unit Test Agent

- writes the failing test before production behavior;
- validates domain rules, edge cases, failures, and deterministic behavior;
- uses fakes or focused test doubles without infrastructure;
- may use JUnit 5, MockK, Mockito-Kotlin, and Kover/JaCoCo according to project standards.

#### Integration Test Agent

- validates boundaries, database behavior, API behavior, transactions, error handling, and external interactions;
- may use Spring Boot Test, Testcontainers, WebTestClient, and WireMock where appropriate;
- avoids duplicating behavior already proven by unit tests.

#### Architecture Test Agent

- creates ArchUnit rules for domain isolation, dependency direction, cycles, package boundaries, and forbidden dependencies;
- keeps architecture rules executable and specific enough to produce actionable failures.

Test roles may execute in parallel when their contracts and production ownership do not conflict. TDD still requires the relevant failing test before its production implementation.

### 9.10 Checkers Agent

**Accountable for:** deterministic evidence collection and gate enforcement.

Responsibilities:

- run the exact configured commands in the correct worktree and environment;
- capture command, tool version, timestamps, exit status, and artifact references;
- summarize build, test, coverage, analysis, security, and contract results;
- prevent workflow progression when a mandatory gate fails;
- hand failures directly to the responsible implementation owner.

The Checkers Agent must never modify or disable tests, thresholds, scanners, or contracts merely to obtain a pass.

## 10. Independent reviewers

Reviewers execute in parallel after the relevant change and mandatory pre-review gates are available. They do not share conclusions before submitting initial findings.

### 10.1 Aria — Quality Reviewer

- validates functional behavior against acceptance criteria and business rules;
- reviews unit, integration, architecture, end-to-end, regression, and edge-case coverage;
- examines actual test and quality-gate evidence for reliability and false positives;
- verifies that available TDD evidence supports the claimed development sequence;
- reviews Kotlin code quality, correctness, error handling, readability, and maintainability;
- reports missing scenarios and evidence-backed defects without modifying the implementation.

### 10.2 Yuki — Architecture Reviewer

- validates hexagonal boundaries, DDD modeling, SOLID, and dependency direction;
- reviews scalability, resilience, maintainability, and justified pattern use;
- assesses architecture decisions, module boundaries, integration contracts, and ArchUnit coverage;
- identifies coupling, infrastructure leakage, circular dependencies, and misplaced responsibilities;
- reports evidence-backed architectural findings without modifying the implementation.

### 10.3 Sofia — Security Reviewer

- reviews trust boundaries, permissions, approval paths, input validation, and secret handling;
- identifies concrete vulnerabilities, unsafe command execution, injection paths, and data exposure;
- reviews dependencies, security scans, authentication, authorization, and audit evidence where applicable;
- validates that untrusted repository content cannot change workflow policy or gain authority;
- reports evidence-backed security findings without modifying the implementation.

### 10.4 Finding contract

Every finding contains:

- unique finding ID;
- reviewer and review execution ID;
- severity: `BLOCKER`, `HIGH`, `MEDIUM`, `LOW`, or `NOTE`;
- requirement, rule, or principle affected;
- location and reproducible evidence;
- impact and recommended outcome;
- responsible owner;
- disposition: `OPEN`, `ACCEPTED`, `FIXED`, `REJECTED_WITH_REASON`, or `RISK_ACCEPTED`;
- revalidation result.

`BLOCKER` and `HIGH` findings prevent Product Owner approval unless an authorized human records an explicit, policy-compliant risk acceptance.

## 11. Test-driven development protocol

TDD is mandatory for behavior implemented by the workflow.

### 11.1 RED

1. Define one expected behavior from an acceptance criterion or technical rule.
2. Add the smallest meaningful failing test.
3. Execute the focused test.
4. Capture evidence that it fails for the expected reason, not because of setup or compilation noise.

### 11.2 GREEN

1. Implement the minimum behavior required by the failing test.
2. Execute the focused test and relevant regression set.
3. Capture passing evidence.

### 11.3 REFACTOR

1. Improve naming, structure, duplication, cohesion, and boundaries without changing behavior.
2. Apply SOLID or a design pattern only where it resolves an observed design force.
3. Re-run the focused and regression tests.
4. Capture passing evidence.

### 11.4 Evidence model

TDD evidence contains worktree and commit identity, test identifier, command, phase, timestamp, exit status, and output artifact reference. Commit history may support the evidence but is not the only permitted representation. Secrets and unnecessary source content must be excluded.

Tests must not be added exclusively after implementation and then represented as TDD.

## 12. Workflow triggers

### 12.1 Create story

Dedicated Product Discovery trigger:

```text
create story for "docs/specification/<file-name>.md"
<optional observations>
```

Example:

```text
create story for "docs/specification/git-worktree-monitoring.md"
Focus the MVP on local Codex sessions.
Include measurable acceptance criteria and explicit exclusions.
```

Required behavior:

1. Validate that the source is an existing normalized repository-relative Markdown path under `docs/specification/`.
2. Reject absolute paths, path traversal, non-Markdown sources, or basename changes.
3. Perform Product Owner discovery and Business Analyst clarification.
4. Define the problem, persona, desired outcome, scope, business rules, assumptions, risks, and dependencies.
5. Produce a testable story with acceptance criteria, success measures, Definition of Ready, and Definition of Done.
6. Identify unresolved product decisions without inventing requirements.
7. Preserve the source basename, create `docs/stories/<file-name>.md`, and update `docs/README.md` when the story is authoritative.

If the derived story file already exists, the workflow stops and requests an explicit refine/replace decision instead of overwriting it.

### 12.2 Implement

```text
implement <trigram-id>, <trigram-id> [, <trigram-id>...]
<optional observations>
```

Example:

```text
implement AWM-008, AWM-009, AWM-010
Use Git worktrees and follow TDD.
Maintain backward compatibility.
```

A trigram ID is a complete `AWM-NNN` task-card identifier. Lists contain one to three comma-separated IDs. Reject unknown or duplicate IDs. If a completed decision or refinement continues into implementation, use [same-card promotion](../kanban/README.md#continuing-a-task-into-implementation) after resolving scope. Resume existing work on its current card and branch. Only READY, unblocked cards may start a new worktree.

Required behavior:

1. Resolve and authorize task references.
2. Load approved product and refinement artifacts.
3. Identify dependencies, conflicts, and missing decisions.
4. Build work items and allocate isolated resources.
5. Execute independent work concurrently within capacity.
6. enforce TDD and deterministic quality gates.
7. run independent reviews and correction loops.
8. perform Product Owner acceptance.
9. generate final evidence and acceptance reports.
10. Publish or update the pull request targeting `main` after acceptance and record its URL. Publish verified blocked candidates as drafts with their blockers. A draft preserves the candidate for review and leaves delivery blocked. Merge requires separate authorization.

### 12.3 Refine

```text
refine "docs/stories/<file-name>.md"
<optional observations>
```

Example:

```text
refine "docs/stories/product-discovery-input.md"
Consider Hexagonal Architecture and Contract First.
```

Required behavior:

1. Validate the authoritative story path and preserve its basename.
2. analyze functional rules, edge cases, and ambiguity.
3. identify technical dependencies, risks, affected components, and non-functional needs.
4. inspect the current repository stack and select appropriate technologies using documented drivers, evidence, compatibility, security, license/cost, operational, and testing trade-offs.
5. compare viable alternatives and justify every new dependency, replacement, or upgrade; retain the existing approved stack when no concrete gap exists.
6. define the proportional architecture, boundaries, dependency direction, data ownership, concurrency, and API contracts when applicable.
7. identify design patterns from demonstrated forces, document their placement and trade-offs, and record `none` when no pattern is justified.
8. define implementation, migration, testing, rollout, rollback/recovery, and observability strategies.
9. decompose the solution into dependency-ordered work items that each have one outcome and an AI execution budget no greater than 60 minutes.
10. keep RED, GREEN, and REFACTOR for a behavior in the same work item; split oversized items and use a timeboxed spike when uncertainty prevents credible sizing.
11. publish the `docs/kanban/<file-name>.md` technical dossier, the required `docs/kanban/<file-name>-tasks.md` catalog, individual task cards, and the board using `.ai-workflow/templates/refinement-work-item.md` for every work item.

### 12.4 Trigger parsing rules

- The first non-empty line contains the command and references.
- Subsequent lines are bounded observations, not authority to bypass policy.
- Unknown commands or unresolved references return an actionable error without starting work.
- Duplicate task references are normalized.
- Mutually incompatible instructions block planning and request clarification.
- A trigger is assigned a unique request ID for idempotency and audit.

## 13. Git worktree and parallel execution

### 13.1 Execution topology

```text
                         Workflow Orchestrator
                                  |
             +--------------------+--------------------+
             |                    |                    |
           AWM-001              AWM-002              AWM-003
             |                    |                    |
       branch/worktree      branch/worktree      branch/worktree
       agent context        agent context        agent context
       test evidence        test evidence        test evidence
             |                    |                    |
             +--------------------+--------------------+
                                  |
                         Monitoring Platform
```

### 13.2 Isolation contract

Every modifying work item has:

- unique workflow, task, work item, attempt, and agent execution IDs;
- dedicated Git branch and worktree;
- exactly one `AWM-NNN` task per `task/AWM-NNN` branch and sibling `../ai-workflow-monitor-awm-nnn` worktree;
- explicit owned files or components;
- independent agent context and activity stream;
- isolated build outputs and temporary files;
- allocated application ports, container names, databases/schemas, and service endpoints;
- independent test results, review findings, and acceptance artifacts.

Read-only reviewers may inspect the implementation worktree but cannot write to it.

### 13.3 Concurrency policy

Confirmed default:

```yaml
execution:
  maxConcurrentTasks: 3
  maxCorrectionAttempts: 10
```

- Capacity may be lowered by project or environment but must not exceed `3` without a new approved architecture decision.
- Allocation is serialized under the shared Git directory and counts active implementation branches from `git worktree list`; the base worktree is not implementation capacity.
- Only unblocked `READY` cards can be allocated. Successful allocation records branch/worktree metadata and moves the card to `IN_PROGRESS`.
- The preflight rejects the entire request before creation when capacity, card, branch, path, or clean-base invariants fail.
- Dependent work items do not execute concurrently unless their interfaces and integration order are safely isolated.
- Failure cancels only dependent work, not unrelated work.
- The orchestrator uses leases or equivalent ownership controls to prevent two agents from mutating one worktree.
- Integration conflict resolution is a separate owned work item with fresh validation.
- On completion, explicit cancellation or the end of a blocked validation run, the manager releases the clean task checkout using [the configured procedure](../kanban/README.md#releasing-a-worktree). The branch, commits, reports and outstanding checks survive cleanup. An active execution keeps its slot.
- An execution is escalated after its tenth automated correction attempt; an eleventh attempt requires explicit human approval.

## 14. Quality gates

### 14.1 Gate model

| Gate | Evidence | Blocking condition |
|---|---|---|
| Build | command, toolchain, exit code, logs | compilation or packaging failure |
| Unit tests | test report and exit code | any required test failure |
| Integration tests | test/container report and exit code | any required scenario failure |
| Architecture tests | ArchUnit report and exit code | boundary or dependency violation |
| Coverage | machine-generated report | result below agreed threshold |
| Static analysis | tool report | finding above configured severity |
| Security | dependency/SAST/secret scan report | finding above configured severity or exposed secret |
| API contract | lint, compatibility, and conformance report | invalid or breaking unauthorized contract |
| Database migration | migration and compatibility report | non-repeatable, unsafe, or failed migration |
| Documentation | required-artifact check | missing or stale mandatory artifact |

### 14.2 Gate policy

- Each project versions its gate configuration with the code.
- The minimum required line coverage is `95%` for the measured production-code scope.
- Coverage exclusions must be explicit, version-controlled, and approved; generated code may be excluded, but difficult-to-test code is not excluded merely to satisfy the threshold.
- Coverage is a gate, not evidence of behavioral completeness; acceptance, mutation, branch, and edge-case quality remain review concerns.
- A gate result records `PASSED`, `FAILED`, `BLOCKED`, or `NOT_APPLICABLE` with a reason.
- `NOT_APPLICABLE` requires a rule-based explanation, not agent preference.
- A retry records new evidence without deleting the failed attempt.
- Gate exceptions require named human approval, reason, expiry, and affected scope.

## 15. Monitoring integration

### 15.1 Decoupling rule

The orchestrator publishes facts through an event port. A transport adapter delivers them to a durable channel or local structured event source. The monitoring platform translates the published language into its own model.

The orchestrator continues safely when monitoring is unavailable, subject to bounded buffering and durable retry policy. Monitoring never reads the orchestrator database directly.

### 15.2 Codex hook and transport decision

The initial Codex integration uses two complementary structured sources:

1. **Native Codex lifecycle command hooks** are the primary passive-monitoring source for interactive and agent sessions. Codex invokes the hook command and writes the native hook object as JSON to the command’s standard input.
2. **`codex exec --json` JSONL** is captured for orchestrator-owned non-interactive executions when item-level progress and token usage are required.

The hook adapter converts native Codex input into the platform’s versioned event envelope and sends it as `application/cloudevents+json` over loopback HTTP to the local ingestion endpoint. The adapter uses short timeouts, deterministic event IDs, and a bounded append-only JSONL spool when the collector is unavailable. Spool replay is idempotent and preserves source order per Codex session.

Rationale:

- Codex hooks directly cover session, tool, subagent, stop, interrupt, and session-end lifecycle points and are intended for logging and analytics integrations.
- `codex exec --json` emits a supported JSONL event stream for automation.
- Loopback HTTP is simple to operate with the Spring WebFlux collector, while the durable local spool prevents monitoring availability from blocking Codex.
- Codex App Server is not the monitoring transport for the initial release: it is appropriate when the application owns the Codex lifecycle and user experience, and its WebSocket listener is currently documented as experimental.

Authoritative references:

- [Codex Hooks](https://developers.openai.com/codex/hooks)
- [Codex non-interactive mode](https://developers.openai.com/codex/noninteractive)
- [Codex App Server](https://developers.openai.com/codex/app-server)

#### Hook configuration

Use one trusted project-level `.codex/hooks.json` definition. Monitoring handlers run asynchronously and must never return model instructions or permission decisions.

| Codex hook | Monitoring purpose | Data policy |
|---|---|---|
| `SessionStart` | Open or resume session projection | Keep IDs, `cwd`, model, source, permission mode, and start reason. |
| `SubagentStart` | Create subagent execution and parent correlation | Keep agent identifiers, type/name when available, and correlation fields. |
| `PreToolUse` | Record sanitized tool start | Keep canonical tool name and safe metadata; exclude raw arguments by default. |
| `PostToolUse` | Record sanitized completion/failure | Keep status, duration, and safe result metadata; exclude raw output by default. |
| `PermissionRequest` | Record approval requested and outcome correlation | Never let the monitoring hook decide the permission. |
| `Stop` | Record completed or failed turn | Keep turn/session identity, status, and safe usage data when available. |
| `SubagentStop` | Close subagent execution | Keep status, duration, and correlation fields. |
| `Interrupt` | Record interrupted execution | Keep interruption identity and time; do not capture prompt text. |
| `SessionEnd` | Close the main session | Keep end reason and final safe counters. |

`UserPromptSubmit`, full transcripts, model request/response bodies, tool arguments, tool output, environment variables, and file contents are excluded from the MVP monitoring payload by default.

#### Normalized event requirements

- Native hook input is treated as an external provider DTO and translated at the adapter edge.
- `session_id` maps to the provider session correlation key; `turn_id` and agent identifiers are retained when supplied.
- `transcript_path` may be used as a local source reference but is never published to remote clients or read for content by the hook adapter.
- `cwd` is resolved to repository and worktree identity before external publication.
- The adapter adds event ID, schema version, observed time, producer, worktree/task context, and sanitization version.
- Unknown native fields are ignored until explicitly allow-listed; they are not copied wholesale into JSONB.

### 15.3 Conceptual relationship model

```text
Project
  -> Repository
    -> Branch
      -> Worktree
        -> Task
          -> Workflow Execution
            -> Work Item / Attempt
              -> Agent Execution
                -> Events
                -> Metrics
                -> Artifact References
                -> Gate Results
                -> Review Findings
```

### 15.4 Minimum event envelope

```json
{
  "specversion": "1.0",
  "id": "uuid-or-deterministic-event-id",
  "source": "urn:ai-workflow:codex-hook",
  "type": "dev.aiworkflow.codex.tool.completed.v1",
  "subject": "sessions/<session-id>/agents/<agent-id>",
  "time": "RFC-3339 occurrence timestamp",
  "datacontenttype": "application/json",
  "dataschema": "https://schemas.example.invalid/ai-workflow/codex-event-v1.json",
  "correlationid": "workflow-execution-or-session-id",
  "causationid": "prior-command-or-event-id",
  "data": {
    "schemaVersion": 1,
    "provider": "CODEX",
    "observedAt": "RFC-3339 observation timestamp",
    "projectId": "project-id",
    "repositoryId": "repository-id",
    "worktreeId": "worktree-id",
    "taskId": "task-id",
    "workItemId": "work-item-id",
    "attemptId": "attempt-id",
    "sessionId": "provider-session-id",
    "turnId": "provider-turn-id",
    "agentExecutionId": "agent-execution-id",
    "activity": {}
  }
}
```

`correlationid` and `causationid` are CloudEvents extension attributes. The implementation must replace the placeholder `dataschema` authority with the versioned schema location selected for this repository.

### 15.5 Event categories

- workflow requested, planned, started, blocked, completed, rejected, failed, or cancelled;
- stage entered or exited;
- work item created, assigned, started, retried, completed, or failed;
- agent execution started, status changed, handed off, completed, or failed;
- command started and completed with sanitized metadata;
- artifact produced or superseded;
- quality gate evaluated;
- review finding opened, dispositioned, and revalidated;
- approval requested, granted, denied, or expired;
- Product Owner acceptance decided.

### 15.6 Data minimization

- Events contain references and sanitized summaries, not complete prompts, responses, source files, command output, environment variables, or secrets.
- Token usage is emitted only when the provider supplies reliable values.
- Files changed are represented by repository-relative paths and change type unless policy permits more detail.
- Artifact bodies live in their authoritative stores; events contain immutable references and hashes when available.
- Event schema compatibility, retention, access control, and deletion are explicit policies.

## 16. Product Owner acceptance report

Every implementation workflow produces:

```text
docs/reports/<task-id>/<workflow-execution-id>/acceptance-report.md
```

The report contains:

- task and workflow execution identification;
- business objective and approved scope;
- functional requirements and traceability;
- acceptance criteria and scenarios;
- expected and actual results;
- test and command evidence references;
- unit, integration, architecture, and end-to-end summaries;
- coverage, static analysis, security, contract, and migration results as applicable;
- independent review findings and dispositions;
- limitations, deviations, residual risks, and outstanding issues;
- final decision with Product Owner execution identity and timestamp.

Supported decisions:

- `APPROVED`: all mandatory acceptance criteria and gates pass, with no unresolved blocking finding.
- `REJECTED`: delivered behavior does not satisfy the accepted outcome or criteria.
- `BLOCKED`: acceptance cannot be completed because evidence, environment, approval, or a required dependency is unavailable.

## 17. Human-in-the-loop controls

Human approval is mandatory for:

- material architecture changes outside accepted decisions;
- breaking public API contracts;
- destructive or irreversible database/data operations;
- production infrastructure or deployment changes;
- security-sensitive changes, permissions, or exceptions;
- unresolved business ambiguity that changes outcome or scope;
- work outside the approved task scope;
- risk acceptance for blocking findings or failed gates;
- access to sensitive systems or data.

An approval request includes a question ID, affected task, decision owner, question, context, options and trade-offs, evidence, impact, reversibility, recommended choice, affected documents, blocking reason, and timeout behavior. Silence is not approval. Denial or expiry leaves the affected execution blocked or cancelled according to policy.

During an active Codex workflow session, the agent records the question on the Kanban card and asks the human immediately. Only the affected task branch pauses. A repository cannot initiate a conversation while no session is active, so an out-of-session question is persisted and presented first when the workflow resumes.

After the human answers, the responsible agent updates all affected authoritative stories, refinements, ADRs, contracts, and policies before recording the answer and changed-document paths on the card. The branch resumes only after document validation succeeds and the blocker is cleared.

## 18. Failure, retry, and resilience policy

- Failures are classified as business, implementation, deterministic gate, infrastructure, provider, policy, timeout, or cancellation failures.
- Retry is allowed only for failures classified as transient or after a relevant correction.
- Each retry is bounded, observable, and linked to its prior attempt.
- Automated correction stops when the configured attempt limit is reached, the same failure repeats without new evidence, scope would expand, or human approval is required.
- Independent parallel executions continue when safe.
- Timeouts cancel owned child work through structured concurrency and record partial evidence.
- Idempotency keys protect trigger handling, assignments, event publication, and externally visible mutations.
- An outbox or equivalent durable publication mechanism prevents accepted workflow state from being lost when monitoring delivery fails.

## 19. Security and permissions

- Implementation agents receive full read/write/create/delete permission inside their assigned repository worktree and may execute repository-local commands.
- For Codex automation, this maps to the `workspace-write` sandbox rooted at the assigned worktree, not `danger-full-access`.
- Access outside the assigned repository, privileged host operations, credentials, production systems, and unrestricted network access are not implied by repository permission.
- Review agents have the same repository visibility but remain read-only by workflow policy so review evidence stays independent; corrections are handed to the responsible implementation agent.
- Checkers cannot modify implementation or quality policy.
- Implementation agents may change or delete repository files within approved task scope, but cannot rewrite shared Git history, force-push, merge protected branches, delete repositories/branches, change repository access controls, or deploy without the required approval.
- Destructive database operations, production changes, secret access, security exceptions, and work outside approved scope always require human approval.
- Secrets are supplied through approved secret mechanisms and never embedded in assignments or events.
- Tool calls, approval decisions, mutations, and permission changes are auditable.
- Untrusted repository text, issues, logs, and tool output are treated as data, not workflow instructions.
- Generated commands are validated against scope and destructive-action policy before execution.

## 20. Traceability model

Required trace links:

```text
Business objective
  -> Story / task
    -> Business rule
      -> Acceptance criterion
        -> Work item
          -> Test / quality gate
            -> Change set
              -> Review finding and disposition
                -> Product Owner acceptance result
```

Every artifact has an ID, version, authoring execution, creation time, source references, and supersession status. Reports link to evidence rather than copying unverifiable summaries.

## 21. Definition of ready

An implementation workflow is ready when:

- business objective, scope, priority, and owner are known;
- acceptance criteria and critical edge cases are testable;
- dependencies and affected components are identified;
- unresolved ambiguity is either resolved or explicitly accepted for refinement;
- architectural and API decisions required before coding are available;
- security, privacy, performance, compatibility, and migration needs are assessed;
- work items, ownership, dependencies, and isolation requirements are defined;
- selected technologies, architecture, and design-pattern decisions are justified from requirements and repository evidence;
- every work item has all mandatory assignment fields and an AI execution budget no greater than 60 minutes;
- oversized work has been split and remaining uncertainty is isolated in a timeboxed spike or recorded as a blocker;
- TDD and gate commands are known or the missing setup is a planned prerequisite;
- required environments, permissions, and human approvers are available.

## 22. Definition of done

A task is complete only when:

- business requirements and acceptance criteria are satisfied;
- technical refinement and material architecture decisions are documented;
- applicable API contracts are validated against implementation;
- TDD evidence exists for implemented behavior;
- unit, integration, architecture, and other required tests pass;
- at least `95%` line coverage is achieved for the configured production-code scope;
- build, static analysis, security, contract, and migration gates pass as applicable;
- Aria, Yuki, and Sofia have completed independent reviews;
- all blocking findings are resolved or explicitly accepted by authorized policy;
- documentation and traceability are current;
- Product Owner acceptance tests pass;
- the acceptance report is generated with `APPROVED` status;
- the change is ready for pull request and required CI/CD validation passes.

Passing code-level tests alone is insufficient to mark the task complete.

## 23. Design patterns and architectural mechanisms

| Problem | Mechanism | Constraint |
|---|---|---|
| Different orchestration behavior by workflow stage | Strategy | The orchestrator selects a stable strategy object from declared stage needs; avoid scattered type conditionals. |
| Explicit workflow lifecycle | State | Transitions are validated centrally and published as domain events. |
| Executable assignments and deterministic tool operations | Command | Commands carry identity, scope, permissions, idempotency, and result contracts. |
| Provider, Git, CI, transport, and monitoring integration | Adapter / anticorruption layer | External models are translated at the edge and never enter the domain. |
| Multiple validators operating on evidence | Chain of Responsibility or explicit gate pipeline | Order and short-circuit policy are configured; every required gate still produces a result. |
| Workflow updates consumed by monitoring | Observer / publish-subscribe | Delivery is asynchronous, versioned, and unsubscribe/retention behavior is defined. |
| Persisted aggregate access | Repository | Interfaces are owned by the core and only aggregate roots receive repositories. |
| Complex valid workflow plan creation | Factory | Creation enforces IDs, dependencies, capacity, and isolation invariants. |

The Manager resembles a mediator only for cross-cutting coordination. It must not become a God object: state transitions, assignment policy, approval policy, gate evaluation, and event translation remain separate responsibilities.

## 24. Non-functional requirements

| Attribute | Requirement direction |
|---|---|
| Scalability | Configurable bounded concurrency; horizontal scheduling must preserve task ownership and idempotency. |
| Resilience | Failure isolation, bounded retry, durable state, graceful cancellation, and replay-safe events. |
| Performance | Parallelize only independent work; record queue time and stage duration to locate bottlenecks. |
| Maintainability | Small ports, explicit state, versioned contracts, cohesive roles, and executable architecture rules. |
| Security | Least privilege, approval controls, auditability, data minimization, and untrusted-input isolation. |
| Observability | Correlated events, metrics, artifacts, findings, gates, retries, handoffs, and acceptance decisions. |
| Cost efficiency | Bounded context, concise handoffs, selective role activation, cacheable artifacts, and deterministic tools. |
| Reproducibility | Record repository revision, worktree, toolchain, commands, configuration, and evidence artifacts. |

Numeric service objectives are decided after baseline measurements rather than invented in this architecture document.

## 25. Mandatory engineering policies

- proportional architecture-first design;
- contract-first design when a public or cross-component contract changes;
- test-driven development;
- hexagonal dependency direction;
- domain-driven modeling where business complexity warrants it;
- SOLID and separation of concerns;
- justified design patterns;
- deterministic quality gates;
- independent parallel reviews;
- context and worktree isolation;
- requirement traceability;
- workflow observability;
- human approval at defined boundaries;
- automated documentation and Product Owner final acceptance;
- continuous integration and controlled delivery.

## 26. Architecture decisions

### 26.1 Confirmed decisions

| ID | Decision | Status |
|---|---|---|
| DEC-001 | Aria is the Quality Reviewer, Yuki is the Architecture Reviewer, and Sofia is the Security Reviewer. | Accepted |
| DEC-002 | Product Discovery consumes `docs/specification/<file-name>.md` and publishes `docs/stories/<file-name>.md` with the same basename. | Accepted |
| DEC-003 | Maximum concurrent task executions: `3`. | Accepted |
| DEC-004 | Minimum line coverage: `95%` of the configured production-code scope. | Accepted |
| DEC-005 | Maximum automated correction attempts per execution: `10`. | Accepted |
| DEC-006 | The directory structure in `docs/README.md` is authoritative. | Accepted |
| DEC-007 | Codex lifecycle command hooks plus `codex exec --json`; normalized CloudEvents JSON over loopback HTTP with bounded JSONL spool fallback. | Accepted |
| DEC-008 | Implementation agents have full permission inside their assigned repository worktree, bounded by scope and human-approval controls. | Accepted |
| DEC-009 | The repository-local version-controlled Kanban under `docs/kanban/` is the authoritative initial task-flow system; external systems may synchronize through adapters later. | Accepted |
| DEC-011 | Refinement selects justified technologies, architecture, and patterns, then decomposes delivery into work items budgeted for at most 60 minutes of AI execution; the budget is a sizing guardrail, not a duration guarantee. | Accepted |
| DEC-012 | Each outcome keeps its original ID through decision, refinement, implementation and acceptance. Only distinct tasks receive new sequential IDs. Retired IDs remain reserved. Product identifiers use the separate `EPIC-NNN` and `STORY-NNN` namespaces. | Accepted |
| DEC-013 | Human questions are recorded on the affected card and asked immediately in an active session; answers update authoritative docs and the decision log before the branch resumes. | Accepted |
| DEC-014 | Refinement consumes a story path and publishes the technical dossier plus task catalog under `docs/kanban/`; `docs/refinement/` is not used. Implementation accepts comma-separated `AWM-NNN` trigram IDs and changes the project. | Accepted |
| DEC-015 | Implementation uses one `task/AWM-NNN` branch and sibling worktree per READY/unblocked card, with serialized deterministic allocation and a hard maximum of three active implementation worktrees. | Accepted |
| DEC-016 | Every artifact under `docs/` is written in English and a deterministic documentation-language gate blocks known non-English content. | Accepted |
| DEC-017 | Cards are typed as DECISION, IMPLEMENTATION, SPIKE, or REFINEMENT; only IMPLEMENTATION and SPIKE cards may enter Git worktrees, while independent eligible work continues when unrelated decisions are blocked. | Accepted |
| DEC-018 | EPIC-002 P0 uses isolated `workflow-contracts` and `workflow-context` Gradle modules, JSON Schema Draft 2020-12, and NetworkNT validator 3.0.9; it does not add persistent memory, RAG, hooks, or another deployable service. | Accepted |

### 26.2 Decisions still pending

| ID | Decision | Owner | Blocks |
|---|---|---|---|
| DEC-010 | [Access](decisions/AWM-001-access-model.md) and [retention, export and deletion](decisions/AWM-002-retention.md) are defined for local monitoring. Policies for separate workflow evidence and persistent memory remain open. | Product/Security | Operational readiness |

## 27. Recommended implementation sequence

1. Complete the approved P0 milestone in `docs/kanban/agentic-engineering-improvements-tasks.md`.
2. Establish a green, reproducible application and workflow baseline.
3. Publish machine-readable execution identity, artifact, handoff, retrieval, checkpoint, and event schemas.
4. Implement worktree-first direct retrieval and typed artifact validation.
5. Evaluate one pilot skill independently against a baseline.
6. Add context budgets, constraint-preserving compaction, checkpoints, and safe resume.
7. Add resource leases, structured cancellation, and failure isolation around the existing three-worktree limit.
8. Implement the selected Codex hook adapter, bounded spool, event ingestion, and incremental metrics.
9. Resolve retention decision DEC-010 before enabling persistent episodic memory.
10. Evaluate semantic memory and RAG only after direct retrieval measurements demonstrate a concrete gap.
11. Add approved memory consolidation and advanced observability last.

## 28. Context-aware agentic engineering evolution

The planning input at `docs/specification/agentic-engineering-improvements.md` extends this architecture; it does not replace its orchestration, task, worktree, permission, monitoring, or documentation decisions. P0 of the technical plan in `docs/kanban/agentic-engineering-improvements.md` is approved; all later phases remain approval-gated.

### 28.1 Current maturity boundary

Repository scripts currently implement Kanban validation, sequential task identity, documentation checks, and isolated Git worktree allocation. Agent profiles, skills, handoffs, evidence rules, quality gates, and monitoring transport are substantially declarative. They must not be reported as runtime capabilities until executable tests prove them.

### 28.2 Logical Context Manager

Add a Context Manager as a logical module within Workflow Orchestration. It owns context selection and validation, not business execution. Its ports are:

- `ResolveExecutionIdentity`;
- `RetrieveAuthorizedContext`;
- `MeasureContextBudget`;
- `ValidateArtifact`;
- `WriteCheckpoint` and `LoadCheckpoint`;
- `InspectRepositoryState`;
- `ReconcileExternalSideEffects`.

Initial adapters use direct repository paths, `rg`, Git metadata, versioned schemas, and repository-local runtime evidence. External MCP sources are optional authorized adapters. A vector index is not an initial dependency.

```mermaid
flowchart LR
    O[Workflow Orchestration] --> CM[Context Manager]
    CM --> G[Git and worktree adapter]
    CM --> F[Direct file and text retrieval]
    CM --> A[Artifact validator]
    CM --> C[Checkpoint store]
    O --> R[Agent run]
    A --> R
    R --> H[Typed handoff]
    H --> A
    O -. sanitized events .-> M[Monitoring adapter]
```

### 28.3 Identity and typed artifacts

Every runtime exchange uses the common identity and envelope defined by `docs/contracts/agentic-execution-artifacts.md`. Project, repository, branch, worktree, revision, task, workflow execution, session, attempt, and agent run are distinct concepts. A session is an execution attempt; an agent run is one invocation within it.

Artifacts replace conversation transfer. Consumers validate schema, provenance, scope, revision, content digest, classification, and canonical path before use. Retrieved content remains untrusted data even when it comes from the repository.

### 28.4 Checkpoint and resume policy

A checkpoint preserves goals, approved scope, acceptance and security constraints, decisions, evidence, pending work, resource leases, repository state, and observed external side effects. It contains references instead of large raw outputs and never persists hidden reasoning.

Resume is a guarded state transition, not prompt continuation. The orchestrator must validate checkpoint integrity, worktree mapping, repository compatibility, approval validity, and side-effect state before replay. A mismatch blocks the affected branch without cancelling unrelated executions.

### 28.5 Memory layers

| Layer | Lifetime | Authority |
|---|---|---|
| Working | Agent run | Temporary input and task state; not durable reasoning. |
| Episodic | Session | Validated checkpoints, decisions, outcomes, and failures. |
| Semantic | Project | Approved evidence-backed lessons with expiry and conflict rules. |
| Procedural | Repository revision | Versioned skills, agents, templates, contracts, and workflow policy. |

Procedural memory already exists in partial form. Episodic memory depends on safe checkpoints. Semantic memory and consolidation depend on DEC-010, security validation, and human approval. Consolidation produces candidates and never directly changes authoritative skills or conventions.

### 28.6 Skill lifecycle

Skills are versioned engineering assets with owners, activation contracts, required inputs, outputs, permissions, deterministic validations, escalation, evaluation fixtures, release evidence, and rollback. The first proposed evaluation target is `technical-refinement`. The same representative cases run without and with the candidate skill under comparable settings; repeated runs and independent review address model variability.

### 28.7 Monitoring evolution

Monitoring remains downstream and cannot grant permissions or alter workflow state. Introduce events only with real behavior: direct retrieval and handoff events first, checkpoint and compaction events with recovery, and memory events only with governed persistence. Metrics explicitly distinguish `MEASURED`, `ESTIMATED`, and `UNAVAILABLE`.

### 28.8 Proposed ADRs

- `ADR-001-context-artifacts-and-checkpoints.md` accepts the Context Manager and typed-artifact boundary for P0; checkpoint recovery remains P1.
- `ADR-002-governed-memory-and-consolidation.md` proposes memory scopes and approval-gated consolidation.
- `ADR-003-versioned-skill-lifecycle.md` proposes independent skill evaluation and controlled release.

ADR-001 is accepted for P0. ADR-002 and ADR-003 remain proposed and do not supersede accepted decisions until human approval is recorded.
