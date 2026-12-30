# Technical Refinement — Agent Watch Product Discovery

| Field | Value |
|---|---|
| Refinement ID | AWM-REF-PD-001 |
| Source | `docs/stories/product-discovery-input.md` (`AWM-PD-001`) |
| Refined scope | Product portfolio and backlog STORY-001 through STORY-010 |
| Status | **BLOCKED — NOT IMPLEMENTATION READY** |
| API impact | Yes — contract-first work required, currently blocked |
| Architecture impact | Yes — preliminary boundaries defined below |
| Created | 2026-12-25 |
| Revision | 4 — safe monitoring data, history filters and reconnect behavior |
| Last refined | 2026-12-28 |

## 1. Refinement outcome

The source is authoritative for discovery but is not an approved, implementation-sized story. It defines ten dependent backlog stories and explicitly fails its own Definition of Ready. A single implementation plan or OpenAPI contract for the entire artifact would hide dependencies, couple unrelated capabilities, and make acceptance unmanageable.

This refinement therefore:

- confirms the technical feasibility and affected system boundaries;
- defines provisional domain, hexagonal, security, reliability, and test constraints;
- decomposes the portfolio into refinement units;
- identifies the contracts and architecture decisions each unit requires;
- records exact blockers that must be resolved by the Product Owner or Security owner;
- does not authorize implementation or publish an invented API contract.

No production behavior was changed by this refinement.

## 2. Definition of Ready assessment

| Ready condition | Result | Evidence or blocker |
|---|---|---|
| Business objective, persona, value, and priority are known | PASS | Story Sections 1–7 |
| Scope and exclusions are known | PASS at portfolio level | Story Section 8 |
| Rules and acceptance criteria are testable | PARTIAL | Rules and portfolio criteria exist, but must be allocated to individual stories |
| Story is independently deliverable and suitably sized | FAIL | STORY-001 through STORY-010 form a product backlog, not one implementation unit |
| Access model is approved | PASS | [AWM-001 · OQ-02 · Access model](../architecture/decisions/AWM-001-access-model.md) |
| Retention and deletion policy is approved | PASS | [AWM-002 · OQ-03 · Retention and deletion](../architecture/decisions/AWM-002-retention.md) |
| Reference workload and concurrency profile are approved | PASS | [AWM-003 · OQ-04 · Reference workload](../architecture/decisions/AWM-003-reference-workload.md) |
| Sensitive-data masking suite is approved | PASS | [AWM-004 · OQ-06 · Sensitive data and fixtures](../architecture/decisions/AWM-004-sensitive-data.md) |
| Event semantics and required correlations are approved | PARTIAL | Core semantics exist; per-event required/optional fields remain undefined |
| Dependencies and delivery order are known | PASS at backlog level | Story Sections 14–15 |
| API behavior is approved for contract design | FAIL | Resource operations, query behavior, pagination, replay, and error semantics are unresolved |

**BLOCKED.** The product decisions for STORY-001 are in place. Story-level scope, criteria and event semantics still require confirmation.

## 3. Confirmed technical baseline

The following constraints already exist in repository configuration or accepted architecture and are inputs, not new decisions:

- Kotlin on JDK 25 with Spring Boot, WebFlux, coroutines, R2DBC, Flyway, and PostgreSQL.
- Hexagonal dependency direction with framework and transport types confined to adapters.
- Provider-independent monitoring domain with Codex lifecycle hooks as the first producer adapter.
- Native hook input is sanitized and normalized before durable storage or publication.
- Loopback HTTP is the initial local transport, with a bounded append-only JSONL spool for temporary collector unavailability.
- CloudEvents-compatible normalized event envelopes and deterministic event identities.
- Maximum three concurrent workflow task executions and ten automated correction attempts.
- Minimum 95% line coverage for configured production-code scope.
- Contract-first HTTP design, TDD, ArchUnit boundaries, deterministic gates, and independent reviews.

Current repository reality:

- only the Spring Boot application shell exists;
- no domain, application, adapter, migration, API contract, security configuration, or monitoring behavior exists;
- the [AWM-008 candidate](product-discovery-input-tasks.md#foundation-gate-prerequisites) passes the full context test without a developer database and supplies the owner-accepted context fix for AWM-009 and AWM-010 and the verified baseline for AWM-011 through AWM-014 while automated acceptance remains pending,
- dedicated integration, architecture, coverage, static-analysis, security, contract, and migration gates are not yet configured.

## 4. Refinement boundary

### Included in technical analysis

- STORY-001 through STORY-009 mandatory MVP capabilities.
- STORY-010 only as an extension point; provider usage and cost data remain optional.
- Collection, normalization, correlation, projection, query, live delivery, history, security, and retention boundaries.
- Codex hook adapter and durable local spool as the first producer integration.
- Required HTTP, live-update, and event contracts.
- Database migration, testing, observability, recovery, and rollout concerns.

### Excluded from implementation authorization

- production code, migrations, endpoints, and payload schemas;
- final authentication and authorization mechanisms;
- physical database schema and indexing decisions until queries are agreed,
- implementation of retention and deletion jobs,
- speculative multi-provider implementations;
- advanced cost analytics, prediction, optimization, or semantic search.

## 5. Proposed bounded contexts

These boundaries are provisional until the first story refinements confirm their invariants and query needs.

| Bounded context | Responsibility | Owns | Does not own |
|---|---|---|---|
| Monitoring Catalog | Projects, repositories, branches, worktrees, and tasks used as monitoring context | Context identity and lifecycle | Git operations or source content |
| Execution Monitoring | Workflow executions, attempts, stages, agent executions, activities, handoffs, errors, retries, artifacts, and acceptance state | Authoritative normalized execution history and current state | Provider-native DTOs or orchestration commands |
| Evidence and Assurance | Test executions, quality gates, reviews, findings, correction attempts, and evidence references | Quality and review facts | Running tests or changing implementation |
| Event Intake | Authentication of producers, schema/version validation, sanitization, deduplication, and accepted-event handoff | Intake receipt and rejection facts | Monitoring projections or provider semantics |
| Monitoring Query | Read-optimized live and historical views, filtering, and reconnect recovery | Projections and subscriptions | Source-of-truth lifecycle decisions |
| Access Governance | User/producer identities, project access, audit, retention, and deletion policy | Access and lifecycle policy | Provider credentials or private model reasoning |
| Codex Integration | Translation of supported Codex hook events into the published intake language | Provider mapping, spool, retry, workspace resolution | Monitoring-domain rules |

### Context relationships

- Codex Integration is an anticorruption layer upstream of Event Intake.
- Event Intake publishes accepted normalized facts to Execution Monitoring and Evidence and Assurance.
- Monitoring Query builds projections from accepted facts and must be rebuildable.
- Monitoring Catalog supplies valid context identities; intake does not silently invent unknown projects or tasks.
- Access Governance is consulted at ingress and query boundaries without leaking its technology into the domain.
- No context reads another context's persistence tables directly.

## 6. Candidate domain model

### Aggregate candidates

| Aggregate root | Core responsibility | Important invariants | Likely first story |
|---|---|---|---|
| `Project` | Own project identity and repository associations | Project identity is stable; repository association is explicit | STORY-001 |
| `Workspace` | Represent repository, branch, and worktree monitoring context | A worktree belongs to one repository context; identity does not rely only on directory name | STORY-001 |
| `Task` | Represent requested work and its execution attempts | Each attempt has a distinct execution identity | STORY-001 |
| `WorkflowExecution` | Enforce lifecycle, stage, attempt, agent, and acceptance state rules | State cannot regress incorrectly; approval is distinct from completion; unrelated executions are isolated | STORY-003, STORY-008 |
| `MonitoringEventReceipt` | Establish idempotent acceptance or rejection of an external event | Event identity is unique; acceptance is immutable; occurred and received times remain distinct | STORY-002 |
| `ReviewFinding` | Preserve finding, correction, and revalidation lifecycle | Original identity/severity remain; attempts never erase earlier evidence | STORY-007 |

Large collections of activities, commands, file observations, and evidence should not be loaded into a single `WorkflowExecution` aggregate. They are immutable facts referenced by identity and projected for queries. Aggregate boundaries must be validated against consistency needs during per-story refinement.

### Value-object candidates

- `ProjectId`, `RepositoryId`, `WorktreeId`, `TaskId`, `WorkflowExecutionId`
- `AttemptId`, `AgentId`, `AgentExecutionId`, `EventId`, `FindingId`, `ArtifactId`
- `EventType`, `SchemaVersion`, `EventSource`, `CorrelationId`, `CausationId`
- `OccurredAt`, `ReceivedAt`, `Duration`, `RelativeFilePath`
- `ExecutionStatus`, `AgentStatus`, `AcceptanceStatus`, `FindingSeverity`
- `EvidenceReference`, `SanitizationVersion`, `RetentionClass`

All identifiers and time concepts must be immutable and validated. Raw provider identifiers enter through adapter translation and do not replace domain identities.

### Domain services only where behavior crosses aggregates

- `ExecutionTransitionPolicy`: validates lifecycle transitions using domain status and event facts.
- `EventAcceptancePolicy`: applies semantic acceptance rules after adapter/schema validation.
- `CurrentStateProjectionPolicy`: prevents late events from incorrectly regressing current state.
- `AcceptanceEligibilityPolicy`: determines whether evidence permits Product Owner approval; it does not make the decision.

Do not introduce a generic `MonitoringManager`, one repository per table, or a God aggregate containing the complete execution graph.

## 7. Hexagonal boundaries

Follow the [target package structure and dependency rules](../architecture/decisions/ADR-004-hexagonal-package-structure.md) for the monitoring application. [AWM-050](tasks/AWM-050.md) covers the migration of the existing code to `com.agentmonitoring`. The context map above continues to define ownership.

### Driving ports

Names are conceptual and must be finalized per story:

- `RegisterMonitoringContext`
- `AcceptMonitoringEvent`
- `GetExecutionOverview`
- `GetExecutionTimeline`
- `SearchExecutionHistory`
- `SubscribeToExecutionUpdates`
- `RecordAcceptanceDecision`
- `ApplyRetentionPolicy`

### Driven ports

- aggregate repositories only for confirmed aggregate roots;
- immutable event/evidence store;
- projection store and checkpoint;
- domain clock and identifier source;
- accepted-event publisher;
- audit publisher;
- authorization decision port;
- transaction boundary;
- retention/deletion scheduler;
- workspace resolver for provider adapters.

### Adapters

- HTTP ingestion and query adapters;
- live-update adapter, selected during STORY-004 refinement;
- PostgreSQL/R2DBC persistence adapters;
- Flyway migration adapter;
- Codex lifecycle-hook translator;
- bounded JSONL spool and replay adapter;
- Spring Security adapter for the authenticated owner and project-scoped producers,
- deterministic test/report evidence translators.

Spring, Reactor, R2DBC, Jackson, PostgreSQL, CloudEvents libraries, filesystem APIs, and Codex DTOs remain outside domain packages. Coroutines are permitted in application orchestration; Reactor interoperation terminates at WebFlux and R2DBC adapter edges.

## 8. Design mechanisms and justification

| Force | Mechanism | Constraint |
|---|---|---|
| Codex and future producers expose incompatible event models | Adapter plus anticorruption layer | Translate into the published monitoring language; never copy unknown provider fields wholesale |
| Current state changes by lifecycle rules | Explicit transition policy; State pattern only if behavior becomes complex | Begin with pure transition functions rather than a class per state |
| Different sanitization policies may evolve by source and schema version | Strategy | The application context holds an injected strategy selected at the intake boundary |
| Accepted facts feed live and historical projections | Observer/publish-subscribe | Durable acceptance precedes publication; subscribers cannot mutate source state |
| Persistence is replaceable and domain-owned | Repository | Only confirmed aggregate roots receive repositories |
| Accepted event creation has identity, time, and sanitization invariants | Factory | Creation fails atomically when mandatory invariants are absent |
| Rebuildable query models differ from write decisions | CQRS-style separation without a framework mandate | Separate command and query responsibilities; avoid premature event-sourcing claims |

Command, Mediator, Chain of Responsibility, or full event sourcing are not approved merely because they appear in the architecture catalog. Each requires a demonstrated force in a story-level refinement.

## 9. Event intake and consistency model

Provisional intake sequence:

1. Authenticate the producer according to the approved OQ-02 decision.
2. Enforce request size, content type, schema version, and rate constraints.
3. Parse into an external contract DTO.
4. Apply an allow-list and sensitive-data sanitization before diagnostic logging or persistence.
5. Translate provider-specific input into the normalized published language.
6. Attempt idempotent acceptance by `EventId` within the defined identity scope.
7. Record `ReceivedAt` independently from producer-supplied `OccurredAt`.
8. Commit accepted fact and durable publication intent atomically.
9. Update current projections using monotonic version/ordering rules appropriate to the event category.
10. Publish live-update references after durable acceptance.

### Required consistency properties

- At-least-once producer delivery with idempotent consumer acceptance.
- No duplicate externally visible activity for one accepted event identity.
- Ordering guaranteed only within a declared stream key; global ordering is not assumed.
- Late events are retained but cannot incorrectly regress monotonic current state.
- Retries return a stable outcome for the same idempotency identity.
- Projection failure does not invalidate the accepted source fact and is recoverable by replay.
- Monitoring unavailability does not block Codex; the local spool is bounded and exposes overflow/failure health.

The exact stream key, event-identity derivation, conflict response, and projection version rules are contract decisions for STORY-002.

## 10. Data and persistence impact

Physical storage design depends on story-level queries and must account for the approved retention periods and reference workload.

Logical data groups:

- catalog identities and associations;
- task and execution attempts;
- immutable accepted monitoring facts;
- current execution and agent projections;
- quality evidence and finding lifecycles;
- artifact references and acceptance decisions;
- producer receipts/rejections and security audit records;
- projection checkpoints and durable publication records.

Persistence requirements:

- unique constraint for the approved event-idempotency scope;
- explicit schema version and sanitization version;
- UTC instants for occurred and received times;
- typed columns for identity, lifecycle, filtering, and policy fields;
- JSON only for bounded, sanitized attributes whose schema is intentionally extensible;
- indexes derived from accepted STORY-009 filters and OQ-04 workload rather than speculative indexing;
- Flyway forward migrations with rollback/recovery procedures appropriate to data criticality;
- deletion and retention enforcement following OQ-03, subject to security and applicable legal review.

No event body, transcript path, prompt, response, environment value, full command argument/output, or file content may be stored by default.

## 11. Contract-first assessment

HTTP API impact is **APPLICABLE** because the product requires event ingestion, context management, historical queries, acceptance recording, and live-update recovery.

OpenAPI stage result: **BLOCKED**. No authoritative OpenAPI document is emitted because accepted behavior is missing for:

- credential issuance, grant representation and operation-level enforcement of the approved local access model,
- context registration ownership and conflict behavior;
- event batch size, payload limits, idempotency scope, and partial-batch semantics;
- supported event taxonomy and required fields by type;
- pagination bounds, query encoding and consistency guarantees for the selected filters and ordering,
- live delivery protocol, checkpoint encoding and buffer limits for the 15-minute resume policy,
- error taxonomy and information-disclosure policy;
- request schemas, confirmation flow and error handling for the approved deletion, export and audit policy,
- compatibility policy for producers and consumers.

### Planned contract families

| Contract family | Story | Required behavior before schema design |
|---|---|---|
| Monitoring context commands and queries | STORY-001 | Identity ownership, create/update rules, access policy, conflict behavior |
| Event ingestion | STORY-002 | Event taxonomy, correlation, idempotency, batch and error semantics |
| Execution and agent views | STORY-003 | Projection fields, topology semantics, incomplete/unknown representation |
| Live update and recovery | STORY-004 | Transport, scoped checkpoints, ordered replay and history fallback under PD-07 |
| Operational activity views | STORY-005 | Safe summaries, filtering, field redaction |
| Quality and review views | STORY-006–107 | Evidence/reference schemas and finding transitions |
| Artifact and acceptance commands/views | STORY-008 | Decision authority, immutable history, report references |
| Historical search | STORY-009 | Encode PD-05 filters, stable ordering, continuation and retention checks |

Each contract must define validation constraints, standardized errors, security requirements, representative examples, and backward-compatibility checks before controllers are implemented.

## 12. Security and privacy refinement

### Trust boundaries

- untrusted provider/hook input to Codex adapter;
- local spool files to replay process;
- producer to ingestion endpoint;
- authenticated user to project-scoped query and command operations;
- stored event/evidence data to live-update clients;
- artifact reference to external or local authoritative store.

### Mandatory controls

- authenticate producers and users according to OQ-02;
- authorize every project-scoped operation; never rely only on an identifier supplied by the caller;
- apply strict request/schema limits before expensive processing;
- sanitize before logging, persistence, rejection details, metrics labels, or publication;
- allow-list provider fields and ignore unknown fields by default;
- protect spool and evidence paths against traversal, symlink, permission, and tampering risks;
- never execute content from monitoring events;
- avoid secrets and unbounded identifiers in metrics labels;
- record security-relevant access and rejection events without copying sensitive input;
- audit export, deletion and expiry under OQ-03,
- use constant, non-enumerating authorization failures where resource disclosure is a risk.

Apply [AWM-004 · OQ-06 · Sensitive data and fixtures](../architecture/decisions/AWM-004-sensitive-data.md) at the producer and collector boundaries. Only validated metadata may proceed. Drop unknown fields, strip unsafe optional fields and reject unsafe required fields or sanitizer failure. Verify F01–F10 across all outputs, including failures, spool replay and exports. Require zero leaks and preserve safe controls.

## 13. Performance, concurrency, and backpressure

Confirmed product target: at least 95% of accepted events visible within two seconds for the approved reference workload.

Required design properties:

- bounded ingestion concurrency and queues;
- per-stream serialization only where an invariant requires it;
- independent execution streams must not block one another;
- database uniqueness, not an in-memory cache alone, protects idempotency;
- live subscribers are isolated from durable acceptance and cannot exhaust ingestion capacity;
- slow or disconnected subscribers use bounded buffers and explicit recovery cursors;
- spool capacity and overflow behavior are observable and fail safely;
- query pagination is mandatory for unbounded history collections.

OQ-04 sets the combined rate at 10 events/s, rising to 50/s for 30 seconds. Use three executions, five subscribers, 1–16 KiB events and 100,000 historical events on 4 CPUs and 8 GiB RAM. Follow the [fixture and pass criteria](../architecture/decisions/AWM-003-reference-workload.md). For OQ-07, resume through 15 minutes inclusive. Replay in acceptance order per stream without visible duplicates. On expiry or overflow, visibly reconcile from authorized history. Retained events must remain recoverable under SM-04.

## 14. Observability and operations

Record operational telemetry without event bodies:

- accepted, duplicate, rejected, and quarantined event counts by bounded category;
- ingestion and projection latency distributions;
- projection lag and replay progress;
- spool depth, oldest age, retry count, and overflow/failure state;
- live subscriber count, disconnects, recovery attempts, and dropped/overflow signals;
- database and publication failures;
- authorization denials and redaction actions using non-sensitive dimensions;
- retention/deletion job outcomes.

Use correlation identifiers in logs and traces, but never raw prompts, tool arguments, command output, secrets, or private reasoning. Monitoring-delivery health behavior remains a product choice under OQ-08.

## 15. Test strategy

### Unit tests — no framework or infrastructure

- identifier and value-object validation;
- event identity and duplicate semantics;
- status transition and late-event projection rules;
- occurred/received time handling;
- acceptance eligibility without making the Product Owner decision;
- finding correction and revalidation invariants;
- sanitization allow-list and approved secret fixtures;
- optional metrics remain absent rather than zero.

### Integration tests

- R2DBC uniqueness and concurrent duplicate submission using PostgreSQL Testcontainers;
- atomic accepted-fact and publication-intent persistence;
- Flyway migration from every supported baseline;
- WebFlux validation, authentication, authorization, error mapping, and size limits;
- spool append, crash recovery, replay, truncation/corruption handling, and bounded capacity;
- projection replay and recovery after partial failure;
- live reconnect and missed-event recovery after STORY-004 is approved.

### Contract tests

- OpenAPI syntax and linting;
- request/response example validation;
- backward-compatibility comparison against the last released contract;
- provider adapter conformance to the normalized event schema;
- implementation conformance through WebTestClient after implementation.

### Architecture tests with ArchUnit

- domain packages have no Spring, Reactor, R2DBC, Jackson, filesystem, HTTP, PostgreSQL, or Codex dependencies;
- application code depends on domain and owned ports, not concrete adapters;
- inbound and outbound adapters do not depend on one another;
- provider integration depends inward through the normalized port;
- bounded contexts access one another only through declared APIs;
- no package cycles;
- the composition root is the only framework wiring location.

Rules must target the actual packages introduced by the first slice and must not use broad empty-rule allowances.

### Acceptance and resilience tests

- AC-001 through AC-014 allocated to the stories that implement them;
- duplicate, delayed, out-of-order, unauthorized, malformed, and partial-history scenarios;
- concurrent execution isolation;
- database/collector/live-channel interruption and recovery;
- reference-workload latency and history retrieval;
- sensitive fixture non-disclosure across storage, logs, metrics, errors, and live output.

### Required deterministic gates

- build and compilation;
- unit, integration, architecture, contract, and acceptance tests;
- 95% line coverage verification;
- formatting/static analysis;
- dependency, secret, and application security scanning;
- OpenAPI lint and compatibility validation;
- Flyway migration verification;
- documentation and traceability checks.

These gates are not all configured today. A missing mandatory gate is `BLOCKED`, never `PASSED`.

## 16. Delivery decomposition and worktree plan

Refine and implement one story at a time in dependency order. Do not create one worktree for the portfolio.

| Sequence | Refinement unit | Primary ownership | Parallel opportunity | Integration prerequisite |
|---:|---|---|---|---|
| 0 | Build/test/quality foundation | Build and test engineering | Gate tooling can be isolated from product modeling | Stable context-load test and CI commands |
| 1 | STORY-001 Context foundation | Catalog domain + persistence + contract | Contract examples and domain tests can begin in parallel after approved story | Story scope, criteria and event semantics |
| 2 | STORY-002 Reliable intake + Codex adapter | Intake domain, HTTP adapter, Codex adapter | Spool adapter, schema tests, and persistence tests in separate owned worktrees | STORY-001 contract and PD-06 controls |
| 3 | STORY-003 Execution/agent monitoring | Execution domain + query projection | Projection and topology query tests after event contract freezes | STORY-002 |
| 4 | STORY-004 Live recovery | Subscription/query adapter | Protocol contract and resilience tests | STORY-002 and STORY-003 with PD-07 recovery |
| 5 | STORY-005 Operational effects | Safe activity projections | Command/tool/file/error/retry view slices if schemas are independent | STORY-002 and STORY-003 with PD-06 controls |
| 6 | STORY-006 Quality evidence | Evidence context | Test/gate categories after shared evidence contract | STORY-002 |
| 7 | STORY-007 Reviews and correction | Assurance domain | Finding queries and lifecycle tests | STORY-006 |
| 8 | STORY-008 Artifacts and acceptance | Acceptance application service | Artifact views can precede acceptance command after contract agreement | STORY-006–107 |
| 9 | STORY-009 Historical analysis | Query context | Individual filters only after common pagination contract | STORY-003 and STORY-005 through STORY-008 with PD-05 filters |
| 10 | STORY-010 Optional metrics | Metrics projection | Only provider-supported measures | STORY-009 and privacy approval |

Each modifying work item receives a dedicated branch/worktree, explicit file or module ownership, isolated runtime ports and database resources, and an integration order. Maximum concurrent task executions remains three; dependency and shared-contract work may reduce actual concurrency.

## 17. Migration, rollout, and recovery

### Initial rollout

1. Establish deterministic build/test/security/contract gates.
2. Introduce schema through Flyway with no destructive migration.
3. Run the collector locally with no external exposure.
4. Validate the Codex hook adapter against synthetic sanitized fixtures.
5. Enable shadow collection into an isolated environment and compare expected event counts/correlations.
6. Enable live views only after durable intake and replay are proven.
7. Verify deletion and restore behavior under OQ-03 before enabling retention jobs.

### Recovery expectations

- Disable the producer adapter without losing already accepted history.
- Replay the durable spool idempotently after collector recovery.
- Rebuild query projections from accepted facts/checkpoints.
- Roll forward database migrations; destructive rollback requires explicit approval and recovery evidence.
- Preserve failed attempts and rejected receipts as safe metadata according to retention policy.

## 18. Compatibility strategy

- Version the normalized event schema and HTTP contract independently from provider-native versions.
- Add compatible optional fields without changing established meaning.
- Reject unsupported major versions with a stable, non-sensitive error.
- Never reinterpret an existing event type or status value in place.
- Give producers a documented support/deprecation window after product approval.
- Maintain golden conformance fixtures for Codex hook input to normalized event output.
- Treat unknown provider fields as ignored, not automatically persisted extensions.

The duration of compatibility and deprecation windows is a product/operations decision and must be approved before public release.

## 19. Risks and technical debt controls

| ID | Risk | Impact | Required mitigation |
|---|---|---|---|
| TR-01 | Portfolio implemented as one aggregate/story | High coupling and unreviewable delivery | Enforce per-story refinement and vertical slices |
| TR-02 | Provider DTO leaks into core | Future provider work changes domain behavior | Anticorruption adapter plus ArchUnit rules |
| TR-03 | Current projection treated as source of truth | Late/replay recovery loses history | Retain accepted immutable facts and rebuildable projections |
| TR-04 | Event sourcing adopted without need | Operational and modeling complexity | Use immutable intake facts plus projections; require ADR for full event sourcing |
| TR-05 | Redaction occurs after storage/logging | Secret disclosure | Sanitize before every sink and test the full data path |
| TR-06 | In-memory deduplication | Duplicates after restart or concurrency | Durable unique identity and transactional acceptance |
| TR-07 | Unbounded flows or subscriber buffers | Memory exhaustion and ingestion failure | Bounded buffers, backpressure policy, recovery cursors |
| TR-08 | Generic JSONB becomes the domain model | Weak constraints and poor queries | Typed core columns; bounded sanitized extensions only |
| TR-09 | Premature indexes and schemas | Migration churn and wrong optimization | Derive physical design from approved queries and OQ-04 workload |
| TR-10 | Missing deterministic gates accepted temporarily | False delivery confidence | Prerequisite gate-foundation work item; fail closed |

## 20. Traceability matrix

| Product requirement | Technical response | Planned verification |
|---|---|---|
| BR-001–BR-004, AC-003–AC-004 | Idempotent intake, dual timestamps, immutable facts, monotonic projections | Unit + concurrent PostgreSQL integration tests |
| BR-005–BR-008, AC-001–AC-002 | Context identifiers, isolated aggregates/streams, explicit lifecycle policy | Domain, API, and execution-isolation tests |
| BR-009, AC-007 | Typed evidence source and deterministic execution distinction | Contract + acceptance evidence tests |
| BR-010, AC-008 | ReviewFinding lifecycle with retained attempts/revalidation | Domain + persistence tests |
| BR-011, AC-009 | Independent stream failure isolation and bounded retries | Resilience tests |
| BR-012, AC-013 | Nullable/absent optional metrics with no default zero | Unit + contract examples |
| BR-013, AC-010 | Separate acceptance decision and eligibility policy | Domain + authorization + acceptance tests |
| BR-014–BR-017, AC-006/AC-011 | Minimization, allow-listing, redaction, authentication, authorization | Security fixtures + API integration tests |
| BR-018, AC-005/AC-012 | Approved retention plus cursor-based recovery/history | Retention + reconnect + historical query tests |
| BR-019–BR-020, AC-014 | Generic topology facts and provider ACL | Contract fixtures + topology acceptance tests |
| NFR-01–NFR-03 | Bounded concurrency, retry safety, latency telemetry | Reference workload and fault-injection tests |
| NFR-04–NFR-06 | Retention, versioning, security controls | Policy, compatibility, and security tests |

## 21. Required decisions and approvals

### Product decisions approved on 2026-12-28

- [AWM-001 · OQ-02 · Access model](../architecture/decisions/AWM-001-access-model.md). Single-user local MVP with one authenticated owner and project-scoped, write-only producers.
- [AWM-002 · OQ-03 · Retention and deletion](../architecture/decisions/AWM-002-retention.md). Keep completed history for 30 days and minimal audit records for 90 days. Limit spooling to 24 hours, sanitize exports, confirm deletion and provide no managed backups.
- [AWM-003 · OQ-04 · Reference workload](../architecture/decisions/AWM-003-reference-workload.md). Use 3 concurrent executions, 5 subscribers and 100,000 historical events. Submit 1–16 KiB events at 10/s with a 30-second burst at 50/s on 4 CPUs and 8 GiB RAM.
- [AWM-004 · OQ-06 · Sensitive data and fixtures](../architecture/decisions/AWM-004-sensitive-data.md). Accept only validated metadata. Drop unknown fields, omit unsafe optional fields and reject unsafe required fields or sanitizer failures. No synthetic secret may leak.
- [AWM-005 · OQ-05 · Historical filters](../architecture/decisions/AWM-005-historical-filters.md). Require project, task, execution, status, activity type, review severity and completion range. Show newest completions first with stable pagination and a clear empty state. Add branch, worktree and agent next, then stage and error category.
- [AWM-006 · OQ-07 · Reconnect recovery](../architecture/decisions/AWM-006-reconnect-recovery.md). Resume live delivery for 15 minutes. Replay in order without visible duplicates. After expiry or overflow, show catch-up from authorized, retained history.

### Remaining prerequisite for STORY-001

Confirm the scope, event semantics and acceptance criteria of the context foundation with the Product Owner.

### Decisions blocking later stories

- OQ-08 before operational health presentation is accepted.

### Architecture decisions required after product answers

- ADR: identity and tenancy boundary.
- ADR: accepted-fact, outbox, and projection consistency model.
- ADR: live-update protocol and recovery cursor.
- ADR: retention/deletion enforcement and audit evidence.
- ADR: package/module boundaries used by ArchUnit.

## 22. Handoff and next action

| Item | Result |
|---|---|
| Technical specification | Produced as a blocked portfolio-level assessment |
| Technology selection | Defined in Section 23 |
| Architecture blueprint | Defined in Sections 5–9 and ratified in Section 24 |
| Design-pattern rationale | Defined in Sections 8 and 24 |
| Implementation slices | Defined in Section 16 |
| One-hour AI work items | `docs/kanban/product-discovery-input-tasks.md` |
| Work-item dependency graph | `docs/kanban/product-discovery-input-tasks.md` |
| Test strategy | Defined in Section 15 |
| Risk register | Defined in Section 19 |
| Ports and adapters | Provisional definition in Section 7 |
| Domain invariants | Provisional definition in Sections 6 and 9 |
| Architecture test plan | Defined in Section 15 |
| OpenAPI contract | **BLOCKED** pending story-level behavior and contract details in §11 |
| Compatibility result | NOT_APPLICABLE until a baseline contract exists |
| Implementation authorization | **DENIED by fail-closed readiness policy** |

Once the Product Owner confirms the STORY-001 scope, event semantics and acceptance criteria, request refinement with the following trigger.

```text
refine "docs/stories/product-discovery-input.md"
```

## 23. Technology selection

### Selection drivers

Technologies are selected for the accepted local-first Codex MVP, JDK 25 compatibility, Kotlin interoperability, non-blocking I/O, deterministic testing, free/open-source availability, operational simplicity, and preservation of hexagonal boundaries. Existing repository choices are retained unless a requirement demonstrates a gap.

### Selected runtime and application stack

| Area | Selection | Decision and trade-off | Alternative rejected or deferred |
|---|---|---|---|
| Language/runtime | Kotlin `2.4.21`, JDK `25` | Already pinned, null-safe, coroutine-capable, and compatible with the repository baseline | Java-only implementation would duplicate the chosen language model without product benefit |
| Application framework | Spring Boot `4.2.1` | Already pinned and supplies WebFlux, configuration, testing, dependency management, and Actuator integration | A lighter framework would reduce runtime surface but introduce migration and integration work with no demonstrated MVP gain |
| HTTP adapter | Spring WebFlux | Required for bounded non-blocking ingestion and already present | Servlet MVC is simpler for blocking CRUD but conflicts with the approved reactive ingestion direction |
| Application concurrency | Kotlin coroutines and `Flow` | Structured concurrency and readable application orchestration | Reactor is retained only at WebFlux/R2DBC adapter edges to avoid two application-level concurrency models |
| Persistence | PostgreSQL with R2DBC | Durable uniqueness, transactions, JSONB for bounded extensions, and established local tooling | In-memory/file-only storage cannot satisfy concurrent idempotency and historical recovery |
| Migrations | Flyway through JDBC | Already present; deterministic, versioned schema migration | Runtime JDBC persistence is rejected because R2DBC remains the selected runtime adapter |
| Serialization | Jackson Kotlin module | Already present and restricted to adapter DTOs | Domain objects will not carry Jackson annotations |
| API description | OpenAPI 3 with Springdoc WebFlux API 3.2.1 | REMEDIATE-014 temporarily removes Swagger UI pending a patched bundle. Preserve `/v3/api-docs` and the authoritative contract under `docs/contracts/` | Controller-generated API as the source of truth is rejected because the workflow is contract-first |
| Provider event envelope | CloudEvents-compatible JSON DTO without an SDK initially | Preserves a published language without adding an unnecessary runtime dependency | A CloudEvents SDK may be reconsidered only if manual conformance becomes costly |
| First provider adapter | Codex lifecycle hooks plus bounded JSONL spool | Accepted DEC-007; free, local-first, structured, and decoupled from transcript internals | Direct transcript/history parsing is excluded because its format is not a stable contract |

### Selected verification technologies

| Concern | Selection | Version policy and evidence | Alternative/trade-off |
|---|---|---|---|
| Unit tests | Kotlin test on the JUnit Platform plus fakes | Retain existing dependency management | MockK is not selected by default; add it only when interaction-heavy adapter tests prove fakes insufficient |
| Integration tests | Spring Boot Test, WebTestClient, and Testcontainers PostgreSQL | Versions managed by the Spring Boot dependency set; verify the resolved graph in the implementation task | Embedded substitutes are faster but do not prove PostgreSQL/R2DBC behavior |
| Architecture tests | ArchUnit JUnit integration `1.5.1` | Current stable release verified from [ArchUnit releases](https://github.com/TNG/ArchUnit/releases) | Manual package review is not deterministic or regression-safe |
| Kotlin coverage | Kover Gradle plugin `0.9.11` | Current plugin release verified on the [Gradle Plugin Portal](https://plugins.gradle.org/plugin/org.jetbrains.kotlinx.kover) | JaCoCo is mature, but Kover has first-class Kotlin reporting and verification |
| Static analysis | `dev.detekt` `2.0.0-alpha.8` recommended for AWM-013 | The [AWM-012 comparison](../reports/AWM-012/detekt-20261229T161647Z/compatibility.md) verified the default analysis task on Kotlin 2.4.21 and JDK 25. Stable 1.23.8 and alpha.7 failed compiler checks. | Resolve the two package naming findings and rerun on the combined build. No blanket baseline. |
| Dependency scanning | OWASP Dependency-Check Gradle plugin `13.1.0` | Current plugin release verified on the [Gradle Plugin Portal](https://plugins.gradle.org/plugin/org.owasp.dependencycheck) | Require separate secret-scan evidence. Keep the inclusive CVSS 7.0 failure threshold. |
| Secret scanning | [Gitleaks 8.30.1](../reports/AWM-014/security-20261229T204035Z/gate-result.md) on the AWM-014 candidate | A local checksum-verified scanner produces a separate count-only report as a Gradle finalizer | Scan tracked and non-ignored new worktree files. No raw matches or global hooks. |
| OpenAPI validation | OpenAPI Generator Gradle plugin `7.28.0` validation task | Current plugin release verified on the [Gradle Plugin Portal](https://plugins.gradle.org/plugin/org.openapi.generator) | Code generation remains optional; generated server code must not define the domain architecture |
| Migration verification | Flyway plus PostgreSQL Testcontainers | Uses the same database family as production intent | Syntax-only migration checks cannot prove actual PostgreSQL behavior |

### Deferred selections

- Select the authentication mechanism and configure Spring Security within the approved OQ-02 access model.
- Design scheduling, deletion and audit storage against OQ-03.
- Size buffers, rate limits and indexes using measured results from the OQ-04 workload.
- The metadata allow-list is required by PD-06. Library choice remains open. Generic regular expressions alone cannot establish compliance.
- STORY-004 will select the transport for PD-07. Evaluate SSE for one-way delivery and WebSocket if two-way messaging is required. Neither replaces application checkpoint checks.
- Angular, Phaser, dashboard visualization, and browser end-to-end tooling require separate frontend stories and are outside this backend refinement.

## 24. Architecture and design-pattern decision

### Selected architecture

- Modular monolith deployed locally for the first release.
- Hexagonal architecture inside domain-oriented modules, with domain and application dependencies pointing inward.
- Strategic DDD boundaries from Section 5, introduced incrementally rather than as one module per table or one service per bounded context.
- Provider anticorruption layer for Codex and a provider-independent published event language.
- Immutable accepted monitoring facts plus rebuildable read projections; this is not approval for full event sourcing.
- Transactional outbox or equivalent durable publication intent for accepted event and live-projection reliability.
- CQRS-style separation between lifecycle commands and historical/live queries without adopting a CQRS framework.
- Coroutines in application services, Reactor only at adapter boundaries, and bounded backpressure throughout.

Microservices are rejected for the MVP because independent deployment and team ownership do not yet justify distributed transactions, operational overhead, or contract proliferation. A single technical-layer package tree is also rejected because it would mix bounded-context language and weaken ownership.

### Pattern rationale

| Pattern | Demonstrated force | Placement and participants | Trade-off and simpler alternative |
|---|---|---|---|
| Adapter + Anticorruption Layer | Codex hook DTOs and future providers differ from the monitoring language | Provider adapter translates native input to the intake port and normalized DTO | Direct mapping is shorter but leaks provider semantics into the core |
| Repository | Aggregate roots require persistence without R2DBC leakage | Domain-owned interfaces implemented by PostgreSQL/R2DBC adapters | Direct SQL in application services is simpler initially but violates dependency inversion |
| Factory | Accepted-event creation must atomically validate identity, time, schema, and sanitization invariants | Domain/application factory produces an accepted fact or explicit rejection | Public constructors permit invalid combinations |
| Observer / publish-subscribe | Accepted facts feed projections and live subscribers without synchronous coupling | Accepted-event publisher notifies projection adapters after durable acceptance | Direct calls are simpler but make slow subscribers part of ingestion correctness |
| Strategy | Sanitization may vary by provider/schema under PD-06 | Intake context holds an injected sanitization policy selected at composition | A conditional function remains preferred until a second real policy exists |
| State, initially as transition functions | Execution behavior varies by explicit lifecycle state | Pure transition policy validates current state plus event and returns next state | A class per state is deferred until transition behavior becomes complex enough |

Patterns explicitly not selected: Singleton, Mediator, Chain of Responsibility, Visitor, full event sourcing, and a generic service/repository for every data type. They do not currently solve a demonstrated force proportionate to their complexity.

## 25. Work-item decomposition result

The portfolio-level dependency graph and all currently safe work items are published in:

- `docs/kanban/product-discovery-input-tasks.md`

That catalog contains decision tasks, deterministic engineering-foundation tasks, STORY-001 refinement tasks, and one-hour refinement tasks for STORY-002 through STORY-010. Functional implementation tasks are intentionally not invented for unresolved stories. Each downstream refinement must replace its refinement task with implementation work items of at most 60 minutes before `implement` may start.

**BLOCKED.** The first slice still needs STORY-001 scope, acceptance criteria and event semantics. The approved product decisions do not authorize production changes.

## 26. Separately authorized project access policy

On 2026-12-28 the user approved [AWM-001](tasks/AWM-001.md) as a standalone Kotlin policy and tests under [the approved access model](../architecture/decisions/AWM-001-access-model.md), with no new dependencies. This narrow approval leaves the portfolio and STORY-001 implementation gates above unchanged.

The Access Governance domain owns the rule. A trusted caller supplies the authenticated principal, target project, requested operation and current grant for each decision. Never derive authority from a submitted event. Check identity, project and revocation before any protected lookup or delivery. A denial returns only false. A producer submitting to its granted project may proceed to separate payload validation. A submission to another project must stop before touching either timeline.

Use immutable Kotlin values and a stateless, exhaustive permission matrix. One grant comparison per call needs no I/O, cache, shared state or asynchronous runtime. Role checks scattered across adapters would risk different behavior for replay and live delivery. Keep one domain policy without a strategy hierarchy or new port until there is an actual integration boundary.

The caller must supply fresh grant state even for an open subscription. Previously authorized decisions confer no continuing rights. Credential issuance, revocation storage, transport enforcement, audit emission and termination of subscriptions require adapters in later work. No HTTP, data, migration or dependency changes are authorized. The policy can be removed independently before wiring. See the [work item](product-discovery-input-tasks.md#awm-001--project-access-policy) for scope and checks.

## 27. Separately authorized retention policy

On 2026-12-28 the user approved [AWM-002](tasks/AWM-002.md) as a standalone implementation of [the retention decision](../architecture/decisions/AWM-002-retention.md) with Kotlin tests and no new dependencies. The approval includes UTC elapsed time and expiry at the exact limit. It leaves storage, live purges, export generation, backup handling and scheduling outside this task.

The Access Governance domain evaluates one record at a time. Use the existing JDK 25 `Instant` and `Duration` types with an explicit observation time. An elapsed day is 24 hours. Count from the original terminal outcome, audit action or enqueue time. Retries must preserve that instant. An active execution has no terminal instant. Deletion overrides visibility and spool eligibility immediately and leaves the separate audit clock intact.

For each history action the trusted caller supplies current owner authorization for the operation and exact project and execution. Missing permission, a mismatched scope or a different operation denies the action. Early deletion requires confirmation of that same scope. Export requires successful sanitization of the requested history. Authorization, confirmation and sanitization outcomes must come from trusted application checks, never producer fields. This policy neither looks up grants nor handles raw payloads.

Use one stateless domain policy with immutable inputs. Shared cutoff logic avoids drift between reads and exports. Per-record decisions use constant space and require no clock service, framework, persistence port or strategy hierarchy. The standalone rule can be removed before wiring without changing stored data. The [work item](product-discovery-input-tasks.md#awm-002--retention-and-history-actions) specifies boundary tests and delivery gates.

## 28. Separately authorized reference workload

On 2026-12-28 the user approved [AWM-003](tasks/AWM-003.md) as a test-only Kotlin generator, fault scenarios and acceptance checks for [the approved workload](../architecture/decisions/AWM-003-reference-workload.md). This approval covers no new dependencies, production contracts, application changes or infrastructure.

Generate a reproducible manifest using integer millisecond offsets and deterministic identities. Stream the 100,000 seed events, retain only the live manifest and execution references, and serialize synthetic JSON only on demand. The existing Jackson dependency provides UTF-8 byte measurement. The fixture envelope is private to tests until intake has a published schema. Use synthetic values throughout and keep bodies out of reports.

Separate the schedule and expected identities from observed admissions, client visibility and retrieved evidence. Evaluate one trial at a time with fixed denominators. A controlled clock tests replay boundaries without waiting. Independent fault trials prevent retries, downtime and recovery from skewing continuous latency. No sleeps, database, network client or production port is required. A future adapter must provide observations from the running system before any performance claim.

The [work item](product-discovery-input-tasks.md#awm-003--executable-reference-workload) owns only this removable test fixture. It can coexist with the two standalone policy branches without importing them.

## 29. Separately authorized metadata sanitizer

On 2026-12-29 the user approved [AWM-004](tasks/AWM-004.md) for a standalone Kotlin sanitizer and synthetic tests under [PD-06 and OQ-06](../architecture/decisions/AWM-004-sensitive-data.md). The user chose to queue this work and keep all three current worktrees. No new dependency, live integration or wider story approval is included.

Event Intake owns the rule. For one synthetic file update, a trusted caller supplies the current authorized scope and permitted opaque references separately from the untrusted metadata. Recheck that scope on every invocation, including replay. An event cannot authorize itself. Treat missing or revoked access and a project mismatch alike. Return only a fixed denial code in each case.

Build a fresh immutable result from validated fields. Compare bounded identifiers to trusted references and validate time, operation, status and any count. Derive a fixed summary from approved labels. Preserve zero and distinguish it from an absent count. Ignore unknown extensions without traversing or retaining them. Omit an unsafe optional field. An unsafe required field, ambiguous input or sanitizer failure must yield a fixed rejection with no partial result, original value or exception text. A rejected record cannot proceed to export.

Use a stateless, synchronous function in the Event Intake domain. Kotlin and JDK value types suffice for this bounded projection. Copying an input map and removing known secret keys would retain new extensions. One policy needs no Strategy hierarchy, infrastructure port or asynchronous runtime. A test double supplies trusted context and simulated decoder failures. Future adapters own authentication, byte decoding, duplicate detection before key collapse, size and depth limits, audit emission and delivery. Keep Jackson, Spring, Codex types and I/O outside the domain.

The [work item and fixture checks](product-discovery-input-tasks.md#awm-004--sanitize-file-update-metadata) cover the in-memory result only. Reverting the isolated policy and tests has no persistence or protocol impact. Live output checks and performance measurements remain unverified until integration.

## 30. Standalone historical execution queries

On 2026-12-29 the user approved [AWM-005](tasks/AWM-005.md) for all seven [first-release filters](../architecture/decisions/AWM-005-historical-filters.md), deterministic ordering and stable in-memory pagination with synthetic tests. The owner subsequently prioritized AWM-005 ahead of AWM-004 and released the blocked AWM-003 checkout while retaining its branch and evidence. There is no dependency on the sanitizer.

Monitoring Query owns a synchronous Kotlin policy over a bounded collection of immutable, sanitized attempts. A trusted caller supplies the current principal, authorized project scope, available completed attempts, deletion and retention information, observation time and page cap. Evaluate [access](../architecture/decisions/AWM-001-access-model.md) and [retention](../architecture/decisions/AWM-002-retention.md) before matching or producing any result metadata. Exclude active, deleted and expired attempts. At exactly 30 elapsed UTC days after completion the attempt is unavailable. Deny an explicitly unauthorized scope without exposing identifiers or counts.

Match stable project, task and execution IDs, exact status, activity type, review severity and the UTC completion interval. Use OR for selected values within a filter and AND across filters. Unselected filters impose no restriction. Activity and finding matches may come from different facts of the same attempt. An attempt contributes one row even with multiple matching findings. Keep retries distinct. Include the start, exclude the end, allow either bound to be absent and reject equal or reversed bounds.

For the first page, freeze the eligible matching attempt identities in descending completion order with ascending execution ID as the tie-breaker. Keep this immutable snapshot private to the in-memory search. Bind the opaque continuation to the caller, scope, query, order and snapshot position. On every page, recheck current authority and eligibility before returning any row. Advance through the frozen identities, skipping absent, expired or deleted attempts without shifting surviving records. New completions appear on refresh. Access denial takes precedence over cursor diagnostics. An invalid, expired or mismatched continuation requires restarting the search without revealing protected metadata.

Use the existing Kotlin collections, JDK 25 time types and Kotlin/JUnit tests. A direct predicate and comparator keep the seven fixed rules together. A Specification hierarchy would add indirection without demonstrated reuse. A mutable offset over live results could repeat or skip attempts. Snapshot memory grows with the matching identities, so use bounded synthetic inputs and a caller-supplied positive page cap. No global cache or background work is needed.

[Implementation checks](product-discovery-input-tasks.md#awm-005--filter-and-page-historical-executions) cover the standalone domain result. The application supplies fresh trusted inputs in a future integration. [AWM-026](tasks/AWM-026.md) retains STORY-009 contract and performance refinement, including production page limits, cursor representation, storage and indexes. This approval excludes new dependencies, authentication wiring, persistence, HTTP, UI, drill-down integration and additional filters. Removing the isolated policy and tests has no migration or protocol impact.

## 31. Standalone reconnect recovery

On 2026-12-29 the owner approved [AWM-006](tasks/AWM-006.md) for a Kotlin policy and synthetic tests covering [OQ-07](../architecture/decisions/AWM-006-reconnect-recovery.md). It takes the slot released by AWM-005 ahead of AWM-004. The approved access, retention and workload decisions supply the rules without requiring the corresponding implementation branches.

Monitoring Query owns a synchronous transition per subscriber and stream. A trusted caller resolves the current authorized owner, project, stream and selection, supplies server time, a fixed durable high-water mark and bounded batches, and acknowledges successful application. Opaque in-memory checkpoints bind the scope, recorded time and last contiguous applied position. Reject an invalid, future or mismatched checkpoint and revoked access generically before disclosing records. The caller must clear inaccessible state after denial. A checkpoint never authorizes delivery.

Use JDK 25 time types. Resume live replay up to and including 15 elapsed minutes. Missing or older checkpoints and subscriber overflow start history reconciliation from a fresh baseline. Preserve a visible history gap if the source confirms permanent loss. Include active executions and completed history younger than 30 elapsed UTC days. Withhold deleted and expired records. Treat an unexplained hole as retryable. Stay at the last verified position and never skip it to deliver a later event.

Apply scoped identities once in acceptance order through the fixed boundary. Ignore source-time order. Recheck access during recovery. Receipt alone cannot advance the applied position. Advance only after successful application, verified duplicates or confirmed unavailable history. Renew an idle checkpoint only when caught up. Use a subsequent boundary for newly accepted events. The caller owns the scoped record of already applied identities so the policy needs no unbounded global cache.

Use explicit state transitions and immutable values. Keep transport, provider types, persistence and timers outside the domain. A synchronous function is sufficient for a bounded input page. A callback can exercise application failure and changing grants without a running server. The policy owns no threads or I/O. Removing it requires no data or contract changes. [AWM-021](tasks/AWM-021.md) retains protocol choice, authenticated cursor encoding, production page and queue sizes, retry scheduling and integration contracts. The [synthetic cases](product-discovery-input-tasks.md#awm-006--recover-missed-events) do not measure throughput or prove live delivery.
