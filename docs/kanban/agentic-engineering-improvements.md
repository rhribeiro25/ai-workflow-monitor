# Technical Plan — Agentic Engineering Evolution

| Field | Value |
|---|---|
| Plan ID | AE-PLAN-001 |
| Source story | `docs/stories/agentic-engineering-improvements.md` |
| Status | **P0 APPROVED AND REFINED — P1 THROUGH P3 NOT AUTHORIZED** |
| Baseline revision | `1a4267c` |
| Assessed | 2026-12-28 |
| Implementation tasks | Reused AWM-008, AWM-010, AWM-011; allocated AWM-028 through AWM-046 |

## 1. Executive decision

Adopt the requested evolution incrementally, but do not build memory or RAG first. The approved P0 milestone is a thin, testable control plane around explicit execution identity, worktree-first direct retrieval, a machine-validated artifact envelope, and structured handoffs. Skill evaluation and checkpoint recovery remain P1.

The Product Owner approved P0 and the recommended defaults on 2026-12-28. This authorizes only the cards in `docs/kanban/agentic-engineering-improvements-tasks.md`. It does not authorize P1–P3, a new deployable service, hooks, persistent memory, RAG, or production infrastructure.

## 2. Current-state assessment

### 2.1 Repository inventory

| Area | Current evidence | Assessment |
|---|---|---|
| Application | `src/main/kotlin/.../AiWorkflowMonitorApplication.kt` is an 11-line Spring Boot shell; `application.yaml` only names the application. | Foundation only |
| Tests | One 13-line `@SpringBootTest`; `./gradlew test` fails while creating R2DBC connection options because test database configuration is absent. | Red baseline |
| Build | `build.gradle.kts` pins Kotlin, Spring Boot, Java 25, WebFlux, R2DBC, Flyway, PostgreSQL, coroutines, and OpenAPI UI. | Stack declared, behavior absent |
| Quality tasks | `./gradlew tasks --all` has no `integrationTest`, `archTest`, `koverVerify`, `detekt`, `dependencyCheckAnalyze`, `openapiValidate`, or `migrationTest`. | Policies declared; gates not executable |
| Workflow policy | `.ai-workflow/workflow.toml` defines stages, three-task concurrency, ten correction attempts, 95% coverage, approvals, evidence, and handoffs. | Strong declarative design |
| Workflow automation | Four Python scripts and four test modules total 2,029 lines; workflow validation, Kanban state, and worktree allocation are executable. | Implemented repository controls |
| Agents and skills | Role profiles exist under `.codex/agents/`; ten project skills exist under `.agents/skills/`. | Installed instructions, no lifecycle telemetry or evaluation suite |
| Worktree isolation | `.ai-workflow/scripts/worktree.py` allocates one `task/AWM-NNN` worktree, enforces a clean base and a hard maximum of three. | Implemented filesystem isolation |
| Handoffs | `.ai-workflow/templates/handoff.md` and the TOML handoff contract define required prose fields. | Structured Markdown, not schema validated |
| Context management | Skills instruct bounded context and retrieval, but no context budget, retrieval manifest, checkpoint, compaction, or resume implementation exists. | Missing runtime capability |
| Memory | No episodic/semantic memory store, consolidation workflow, retention enforcement, or conflict process exists. | Missing; deliberately deferred |
| Monitoring integration | Architecture selects Codex hooks, CloudEvents-compatible JSON, loopback HTTP, and JSONL spool; `.codex/config.toml` enables hooks, but `.codex/hooks.json` and adapter code are absent. | Designed, not implemented |
| Contracts and ADRs | Paths are configured, but contract and ADR directories had no artifacts before this plan. | Missing planning artifacts |
| CI/CD | No repository workflow was found under `.github/workflows/`. | Missing |

### 2.2 What is genuinely implemented

- deterministic allocation of sequential `AWM-NNN` cards;
- repository-local Kanban validation and transition history;
- worktree allocation with a maximum of three active implementation tasks;
- documentation-language and workflow configuration validation;
- role profiles, project skills, templates, and an extensive architecture policy;
- direct human-question and blocked-branch policies.

These are useful foundations, but configuration statements and agent prompts are not runtime proof.

## 3. Requirement gap analysis

| Requirement | State | Evidence and gap | Proposed response |
|---|---|---|---|
| Hybrid orchestration | Partial | Stages and role rules exist in `.ai-workflow/workflow.toml`; no stateful workflow runtime executes them. | Implement deterministic single-task execution before richer delegation. |
| Bounded retries, timeout, cancellation, recovery | Partial | Retry limit and state names exist; no durable execution/checkpoint engine exists. | Define state-transition and checkpoint contracts, then add recovery tests. |
| Independent failure isolation | Partial | Separate worktrees exist; runtime child cancellation and shared-resource leases do not. | Add execution ownership and structured cancellation tests. |
| Existing command compatibility | Implemented as policy | Parser patterns and documentation preserve current command forms. | Keep current syntax; do not adopt illustrative source syntax. |
| Minimal dynamic context | Partial | Skills request bounded context, but no retrieval manifest or budget is produced. | Add worktree-first retrieval plan and manifest. |
| Direct retrieval before RAG | Missing runtime | No retrieval component exists. | Use `rg`, path allowlists, Git revision, and content hashes first. |
| Model-aware context budgets | Missing | No budget policy, counters, or reserve exists. | Introduce provider-neutral budget records; mark unavailable usage explicitly. |
| Compaction and checkpoints | Missing | No schema, validator, or storage. | Define typed checkpoint and resume preconditions. |
| Context isolation identity | Partial | Task/worktree/revision appear in evidence templates; project, branch, session, and agent run are not consistently mandatory. | Adopt a common execution identity block. |
| Typed artifacts and handoffs | Partial | Markdown handoff template exists; no JSON Schema, provenance verification, or consumer validation. | Publish schema and deterministic validator. |
| Working memory | Implicit | Agent context exists but is not governed or measured. | Add policy and telemetry without persisting reasoning. |
| Episodic memory | Missing | No validated checkpoints or session store. | Build only after checkpoint contract passes. |
| Semantic memory | Missing | No persistent lesson model or lifecycle. | Defer until retention and evaluation decisions are approved. |
| Procedural memory | Partial | Versioned skills, templates, agents, and workflow config exist. | Add version metadata, ownership, change control, and tests. |
| Memory consolidation | Missing | No extraction, evidence validation, approval, expiry, or conflict mechanism. | Design after episodic foundation; never auto-promote. |
| Skill lifecycle | Partial | Skills exist and give completion rules; no version, release, owner, evaluation, or regression records. | Pilot lifecycle on `technical-refinement`. |
| Independent skill evaluation | Missing | No fixtures, baseline comparison, repeats, or activation metrics. | Create repository-local evaluation corpus and deterministic assertions. |
| Multi-project support | Designed | Domain documentation anticipates it; scripts operate on this repository only. | Keep identities project-aware; postpone multi-repo runtime until single-project controls pass. |
| Worktree execution | Implemented | Allocator and tests enforce one task per worktree and maximum three. | Extend identity/resource leases; retain limit three. |
| Deterministic quality gates | Partial | Workflow scripts run; most Gradle gates do not exist and current test is red. | Establish a green baseline and add gates incrementally. |
| Security controls | Partial | Approval and redaction policy exists; no artifact path validator or hook sanitization implementation. | Add canonical-path, schema, redaction, and prompt-injection tests. |
| Monitoring events | Designed | Architecture defines envelope and transport; no hook config, adapter, ingestion, or schema. | Publish event schemas first, then implement a local adapter/spool. |
| Metrics | Missing | No emission or dashboard behavior. | Instrument each phase; distinguish measured, estimated, and unavailable. |
| Human approval | Implemented as workflow policy | Question and approval rules exist; no durable runtime enforcement. | Preserve cards/docs as authoritative first, then enforce in runtime. |

## 4. Target logical architecture

```mermaid
flowchart LR
    U[User command] --> O[Workflow Orchestrator]
    O --> CM[Context Manager]
    CM --> WR[Authorized worktree retrieval]
    CM --> AR[Artifact registry and validator]
    O --> AG[Specialized agent run]
    AR --> AG
    AG --> HO[Typed handoff]
    HO --> AR
    O --> DG[Deterministic gates]
    DG --> EV[Evidence store]
    O --> CP[Checkpoint and recovery]
    CP --> EV
    O -. redacted events .-> MON[Monitoring adapter]
    MON --> ING[Monitoring ingestion]
    EV --> MC[Future memory consolidation]
    MC --> HA[Human approval]
    HA --> PM[Future project memory]
```

The Context Manager is initially a logical module and library, not a service. Artifact and checkpoint records use the repository's existing persistence and filesystem conventions until measurements justify a different store.

### 4.1 Dependency direction

- orchestration owns execution state but not monitoring projections;
- context policy depends on abstract source, token-meter, and artifact ports;
- filesystem, Git, Codex, PostgreSQL, and HTTP are adapters;
- monitoring consumes sanitized events asynchronously and cannot control execution permissions;
- memory consolidation consumes completed evidence and cannot mutate procedural rules without approval.

### 4.2 Recommended patterns

| Force | Pattern | Placement | Guardrail |
|---|---|---|---|
| Provider-specific retrieval and token usage | Ports and Adapters | Context sources and token meters | Do not create an interface per class. |
| Multiple artifact types with common identity | Discriminated envelope | Artifact contract | Validate type-specific payloads. |
| Ordered deterministic validation | Chain of Responsibility | Artifact and quality validation | Explicit order and complete results. |
| Execution state and recovery | State machine | Orchestrator/checkpoint lifecycle | Persist transitions and reject illegal replay. |
| Provider DTO translation | Anticorruption layer | Codex hook adapter | Never expose native untrusted fields to domain code. |
| Decoupled monitoring | Transactional outbox or durable spool | Adapter edge | Start with bounded JSONL spool; no broker yet. |

## 5. Proposed contracts

The normative planning contract is `docs/contracts/agentic-execution-artifacts.md`. It defines:

- common execution identity;
- retrieval manifest;
- typed artifact/handoff envelope;
- checkpoint and resume validation;
- skill evaluation record;
- versioned monitoring event envelope.

Machine-readable JSON Schemas are a first-milestone deliverable after approval. Markdown examples are not a substitute for validators.

## 6. Handoff and recovery sequence

```mermaid
sequenceDiagram
    actor User
    participant O as Orchestrator
    participant C as Context Manager
    participant A as Artifact Validator
    participant R as Agent Run
    participant G as Deterministic Gates
    participant M as Monitoring Adapter

    User->>O: approved task and revision
    O->>C: request bounded role context
    C->>C: validate worktree, paths, revision, budget
    C-->>O: retrieval manifest and artifact references
    O->>R: minimal instructions plus typed context
    R->>A: candidate result or handoff
    A->>A: validate schema, provenance, scope, revision
    A-->>O: accepted artifact reference
    O->>G: execute applicable commands
    G-->>O: immutable evidence references
    O->>A: persist checkpoint
    O-->>M: redacted lifecycle events
    Note over O,A: Resume revalidates revision and side effects before replay
```

## 7. Prioritized implementation backlog

P0 now has governed product IDs and allocated Kanban tasks. P1 through P3 remain planning slices.

| Priority | Product slice | Acceptance focus | Dependencies | Work items |
|---|---|---|---|---:|
| P0 | STORY-011 — Establish green deterministic baseline | Context test is intentionally configured; build/test/workflow gates are reproducible. | Approval | AWM-008, AWM-010, AWM-011 |
| P0 | STORY-012 — Publish execution identity and artifact contracts | Valid and invalid fixtures prove schema, provenance, and semantic identity behavior. | ADR-001, STORY-011 | AWM-028–AWM-036 |
| P0 | STORY-013 — Worktree-first direct retrieval | Allowlisted search returns content hashes, Git revision, freshness, and trust classification. | STORY-012 | AWM-037–AWM-042 |
| P0 | STORY-014 — Validate structured handoffs | Producers and consumers reject malformed, stale, cross-task, and cross-worktree artifacts. | STORY-012, STORY-013 | AWM-043–AWM-046 |
| P1 | P1-01 — Evaluate the technical-refinement skill | Baseline/candidate fixtures cover activation, normal, negative, adversarial, and tool-failure cases. | ADR-003, STORY-013 | 7–10 |
| P1 | P1-02 — Implement checkpoint and safe resume | Constraints survive compaction; revision/side-effect mismatches block replay. | STORY-012, STORY-014 | 8–12 |
| P1 | P1-03 — Emit sanitized context and skill events | Schema compatibility, idempotency, spool replay, and redaction pass. | Event contract, STORY-012 | 7–10 |
| P2 | P2-01 — Add resource leases and isolated cancellation | Shared resources do not collide; unrelated executions survive failure. | P1-02 | 6–9 |
| P2 | P2-02 — Govern episodic memory | Session records honor retention, deletion, access, and provenance. | ADR-002, DEC-010, P1-02 | 8–12 |
| P3 | P3-01 — Evaluate semantic memory and optional RAG | Adopt only if measured quality gain exceeds cost/risk under approved thresholds. | P1-01, P2-02 | 6–10 spike |
| P3 | P3-02 — Consolidate candidate lessons | Deduplication, conflict, revalidation, expiry, and approval are enforced. | P2-02, P3-01 | 8–12 |

Effort is expressed as refinement-sized AI slices, not calendar promises. Human review, environment instability, and integration debugging are additional elapsed-time risks.

## 8. Dependency map

```mermaid
flowchart TD
    AP[Plan approval] --> B[STORY-011 Green baseline]
    AP --> ID[STORY-012 Identity and schemas]
    ID --> RET[STORY-013 Direct retrieval]
    RET --> HO[STORY-014 Handoffs]
    RET --> SE[Proposed P1 skill evaluation]
    HO --> CP[Proposed P1 checkpoint and resume]
    ID --> OE[Proposed P1 observable events]
    CP --> RL[Proposed P2 resource leases]
    CP --> EM[Proposed P2 episodic memory]
    RP[Retention approval] --> EM
    SE --> RG[Proposed P3 RAG evaluation]
    EM --> RG
    RG --> MC[Proposed P3 consolidation]
```

## 9. Test and evaluation strategy

### Deterministic suites

- JSON Schema and semantic contract tests with valid, missing, unknown, stale, tampered, and cross-scope fixtures;
- canonical path and symlink-escape tests rooted in temporary worktrees;
- Git revision and dirty-worktree tests;
- property tests for identity and event idempotency;
- checkpoint round-trip, constraint-preservation, replay, and incompatible-side-effect tests;
- concurrent worktree, port, container, and cancellation isolation tests;
- spool interruption, ordering, duplication, corruption, and bounded-capacity tests;
- redaction tests for secrets, prompt content, environment values, and unsafe external text.

### Skill evaluation

Run the same representative cases with no skill and with a versioned candidate skill under comparable model settings. Repeat stochastic cases. Measure activation precision/recall, required-field completeness, unsupported claims, deterministic gate results, reviewer findings, token usage when available, latency, and cost provenance. Qualitative results require independent review. Thresholds are set only after the baseline is captured.

### Required independent reviews

- Aria: functional correctness, test quality, and evidence reliability;
- Yuki: boundaries, dependency direction, state/recovery design, and pattern proportionality;
- Sofia: path escape, prompt injection, secret leakage, authorization, tampering, retention, and approval bypass.

## 10. Monitoring plan

Instrument every milestone rather than waiting for the dashboard. Initial events are `context.retrieved`, `handoff.created`, `handoff.completed`, `skill.selected`, `skill.evaluated`, `quality_gate.completed`, and existing agent lifecycle events. Add compaction, checkpoint, and memory events only when those behaviors exist.

Metrics must carry a value state of `MEASURED`, `ESTIMATED`, or `UNAVAILABLE`. Cost estimates include pricing source and timestamp. Retrieval hit rate must define its denominator. No raw prompt, response, reasoning, credential, environment value, or unrestricted tool output is emitted by default.

## 11. Migration and rollback

1. Add schemas and validators in audit-only mode while Markdown remains authoritative.
2. Record rejection reasons and repair existing templates/fixtures.
3. Enforce validation for newly produced artifacts, retaining version readers for the immediately previous schema.
4. Add checkpoint writes without enabling resume; verify round trips first.
5. Enable resume for idempotent, side-effect-free stages, then expand by evidence.
6. Add monitoring through the bounded local spool; orchestration continues if monitoring is unavailable.
7. Introduce persistent memory only behind a disabled-by-default feature flag after retention approval.

Rollback disables the new producer or feature flag, preserves append-only evidence, and continues reading the previous compatible schema. Database migrations must be additive before cutover; destructive cleanup requires separate approval after rollback windows expire.

## 12. Risks

| Risk | Impact | Mitigation |
|---|---|---|
| Policy mistaken for runtime behavior | False confidence | Require command or test evidence for implemented status. |
| Cross-worktree or stale retrieval | Incorrect changes or leakage | Scope by canonical worktree and revision; hash sources; fail closed. |
| Retrieved prompt injection | Permission or scope manipulation | Treat content as data, label provenance, and ignore embedded instructions. |
| Over-complex memory design | Cost, privacy, and brittle behavior | Defer semantic memory and RAG until evaluation proves benefit. |
| Sensitive observability payloads | Credential or source disclosure | Allowlist fields, redact at producer, test fixtures, and minimize retention. |
| Schema churn | Producer/consumer breakage | Compatibility policy, fixtures, version readers, and staged enforcement. |
| Flaky LLM evaluation | Misleading improvement claims | Repeated comparable runs plus deterministic and independent assessment. |
| Excessive parallelism | Resource collision and noisy evidence | Preserve the measured limit of three and add leases before reconsidering. |

## 13. Decisions requiring approval

| Decision | Status or recommendation | Blocks |
|---|---|---|
| P0 implementation sequence | Approved on 2026-12-28; reassess after evidence. | Resolved for P0 |
| First evaluated skill | `technical-refinement` approved as the P1 default; P1 execution remains unauthorized. | P1-01 |
| Artifact representation | JSON Schema 2020-12 plus JSON instances approved; Markdown remains a human projection. | Resolved for P0 |
| Checkpoint persistence | Repository-local/runtime evidence is the approved default; P1 execution remains unauthorized. | P1-02 |
| Retention, access, and deletion | Resolve existing DEC-010 before persistent episodic or semantic memory. | P2-02 onward |
| Concurrency | Maximum three confirmed. | Resolved |
| RAG and pgvector | Deferred until direct retrieval and skill baselines show a measurable gap. | P3-01 |
| Hook deployment | Use the already selected trusted project hook, loopback HTTP, and bounded JSONL spool after schema/redaction approval. | P1-03 |

## 14. Approval record

On 2026-12-28, the Product Owner approved P0, ADR-001, JSON Schema Draft 2020-12, direct retrieval before RAG, the three-worktree limit, PostgreSQL Testcontainers when a database boundary applies, and `technical-refinement` as the future pilot skill. EPIC-002 and STORY-011 through STORY-014 were allocated. P0 work is decomposed in `docs/kanban/agentic-engineering-improvements-tasks.md`.

P1–P3, hooks, persistent memory, RAG, a new service, and production infrastructure still require separate approval.
