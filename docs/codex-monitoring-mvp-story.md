# Codex Agent Monitoring — MVP Product Story

| Field | Value |
|---|---|
| Document status | Draft for refinement |
| Product | AI Workflow Monitor |
| Delivery scope | Local OpenAI Codex sessions only |
| Story ID | AWM-001 |
| Priority | Must have |
| Owner | Product Owner |
| Intended release | MVP |
| Last updated | 2026-12-25 |

## 1. Executive summary

Developers using Codex across repositories and Git worktrees cannot easily see which agents are active, what each agent is doing, or whether a task has completed or failed. The MVP will provide a local, near-real-time view of Codex activity, grouped by repository, worktree, session, and agent.

The first release is intentionally limited to Codex. It must create clean provider boundaries so another provider can be added later without changing the monitoring domain, but no other provider will be implemented or accepted in this story.

## 2. Problem statement

When several Codex sessions and subagents operate concurrently, activity is distributed across terminals and local log files. A developer must manually inspect each terminal to answer basic operational questions:

- Which Codex agents are currently active?
- Which repository and Git worktree owns each session?
- What stage is an agent in: idle, thinking, using a tool, completed, or failed?
- When was the last activity?
- Did an event appear twice or disappear after a restart?

This context switching increases supervision time, makes failures easier to miss, and reduces confidence in parallel agent workflows.

## 3. Product outcome and hypothesis

### Desired outcome

A developer can understand the current state of all locally observed Codex work within 10 seconds, without opening each Codex terminal.

### Hypothesis

If Codex events are collected locally, normalized, correlated to Git worktrees, and streamed to one monitoring interface, then developers supervising concurrent agent work will spend less time checking terminals and will identify stalled or failed work sooner.

### MVP success measures

The MVP is successful when, during an internal dogfooding period:

- at least 95% of valid fixture events are ingested once and presented under the correct session;
- at least 95% of sessions with a resolvable working directory are assigned to the correct repository and worktree;
- a new activity event becomes available to a connected client within 2 seconds at the 95th percentile on the reference development machine;
- application restart does not create duplicate stored events;
- no raw secret matching the agreed masking test set is persisted or sent to clients;
- a developer can identify active, completed, and failed agents in a moderated usability check without opening a Codex terminal.

These are product targets for the MVP, not production-scale service-level agreements.

## 4. Personas and stakeholders

### Primary persona — supervising developer

A software developer running one or more Codex sessions, sometimes in parallel Git worktrees, who needs a reliable overview of agent activity.

### Stakeholders

- **Developer/operator:** needs accurate, timely, low-noise status.
- **Product owner:** needs a usable vertical slice that proves monitoring value.
- **Maintainer:** needs clear boundaries so Codex format changes are isolated.
- **Security reviewer:** needs local data handling and masking rules to be explicit.

## 5. Epic

**As a** developer supervising Codex work across repositories and Git worktrees,
**I want** a single live view of sessions, agents, status, and recent activity,
**so that** I can understand progress and detect failures without checking every terminal.

## 6. MVP user story — AWM-001

### Story statement

**As a** developer running Codex locally,
**I want** Codex activity to be discovered, safely normalized, correlated with its repository and Git worktree, stored once, and streamed live,
**so that** I can reliably monitor each session and agent from one place.

### Business value

- Reduces time spent switching between Codex terminals.
- Makes concurrent worktree activity distinguishable.
- Establishes a trusted event history for future dashboards and the virtual office.
- Proves the core monitoring workflow before investing in visualization features.

## 7. Scope

### In scope

- Local Codex event/log discovery from configured locations.
- Incremental reading of Codex JSONL-compatible activity sources.
- Safe recovery after application restart.
- Detection of truncation and file rotation.
- Normalization into provider-independent domain events.
- Deduplication using a deterministic event identity.
- Correlation by repository, Git worktree, session, agent, and parent agent when available.
- Explicit representation of unknown or unavailable source fields.
- Status projection for sessions and agents.
- PostgreSQL persistence using JSONB only for sanitized, non-core attributes.
- Initial history retrieval through a documented HTTP API.
- Live updates through a documented WebSocket endpoint.
- Health and ingestion diagnostics that do not reveal prompt or secret content.
- Automated masking before persistence or publication.
- Backend and architecture tests required by this document.
- A minimal monitoring client sufficient to demonstrate the end-to-end story.

### Out of scope

- Claude Code or any non-Codex provider.
- Cloud ingestion, remote agents, or multi-user tenancy.
- Authentication and authorization for remote deployment.
- Virtual-office gameplay, Phaser.js, avatars, animations, desks, or customization.
- Semantic search, embeddings, or `pgvector`.
- Agent control, cancellation, prompt submission, or terminal interaction.
- Full prompt, response, or file-content capture.
- Cost accounting unless Codex supplies reliable structured usage data.
- Mobile support, notifications, and long-term analytics.

## 8. Ubiquitous language

These terms must be used consistently in product documentation, APIs, domain code, and tests.

| Term | Definition |
|---|---|
| **Provider** | A source of agent activity. The MVP has exactly one supported provider: Codex. |
| **Source record** | One raw record read from a configured Codex activity source before translation and masking. |
| **Activity event** | An immutable, sanitized domain fact that something relevant occurred. |
| **Session** | One coherent Codex interaction lifecycle identified by a provider session ID or a stable derived ID. |
| **Agent** | An actor performing work inside a session. An agent may be the root agent or a subagent. |
| **Parent agent** | The agent that created or delegated work to a subagent, when this relationship is observable. |
| **Repository** | The Git repository shared by one or more worktrees. |
| **Worktree** | A concrete Git working tree with its own path and branch or detached HEAD. |
| **Activity status** | The current derived state of an agent: `UNKNOWN`, `IDLE`, `THINKING`, `EXECUTING`, `COMPLETED`, or `FAILED`. |
| **Checkpoint** | The durable position from which ingestion resumes for a particular source file identity. |
| **Event identity** | A deterministic key used to ensure the same source fact is stored no more than once. |
| **Sanitized attributes** | Allow-listed or masked supplementary event data safe to persist and publish. |
| **Last activity** | The most recent observed event time for a session or agent. |

“Task,” “run,” and “conversation” must not be used as synonyms for **session** unless Codex exposes them as distinct concepts and the glossary is revised.

## 9. Domain boundaries

### Core domain — activity monitoring

Owns normalized activity, session/agent lifecycle, event identity, status transitions, and monitoring queries. This is the product’s primary domain and must not depend on Codex, Spring, PostgreSQL, JSON, WebSocket, or the file system.

### Supporting subdomain — workspace resolution

Resolves a working directory into repository and worktree identity using Git metadata. It returns explicit unresolved results rather than inventing repository information.

### Generic subdomain — ingestion infrastructure

Watches files, reads incremental records, manages checkpoints, and handles rotation. It supplies records to the core through ports and contains no monitoring policy.

### Anticorruption layer — Codex integration

The Codex adapter translates changeable Codex source schemas into the published domain language. Raw provider field names and DTOs must stop at this boundary.

## 10. Domain model and invariants

### Aggregate: monitored session

The `MonitoredSession` aggregate is the consistency boundary for a session’s current monitoring state.

Conceptual members:

- `SessionId`
- `ProviderId` (fixed to `CODEX` for the MVP)
- optional `RepositoryId`
- optional `WorktreeId`
- root `AgentId`
- agent summaries keyed by `AgentId`
- `startedAt`, `lastActivityAt`, optional `endedAt`
- session status derived from observed activity

Invariants:

1. A session belongs to exactly one provider.
2. An activity event belongs to exactly one session.
3. An agent belongs to exactly one session.
4. A parent agent, when known, must belong to the same session and cannot equal the child.
5. `lastActivityAt` never moves backwards when events arrive out of order.
6. A terminal state is not replaced by an earlier non-terminal event.
7. Repository and worktree may be unresolved; missing information must not reject an otherwise valid event.
8. The aggregate contains normalized and sanitized values only.

### Value objects

Use validated, immutable value objects rather than raw strings for:

- `EventId`
- `SessionId`
- `AgentId`
- `ProviderId`
- `RepositoryId`
- `WorktreeId`
- `SourceFileId`
- `SourcePosition`
- `OccurredAt`
- `ActivityType`

### Repositories

Repository interfaces are defined inside the core and only for aggregate roots or durable ingestion state:

- `MonitoredSessionRepository`
- `ActivityEventRepository`
- `IngestionCheckpointRepository`

Persistence DTOs and R2DBC types do not cross these interfaces.

## 11. Architecture and design constraints

### Hexagonal architecture

The dependency rule is mandatory: adapters depend inward; the domain never depends on frameworks or infrastructure.

```text
Driving adapters                    Application/core                    Driven adapters
HTTP API -----------\              /------------------\              /-> PostgreSQL/R2DBC
WebSocket ----------- > use-case ports | domain model | driven ports <--> Clock
File watcher --------/              \------------------/              \-> Git command adapter
Codex source translator ------------------------------------------------> checkpoint storage
```

Driving ports:

- `IngestCodexRecord`
- `GetMonitoringSnapshot`
- `SubscribeToActivity`

Driven ports:

- session, event, and checkpoint repositories;
- `WorkspaceResolver`;
- `ActivityPublisher`;
- `MonitoringClock`.

Spring configuration is the composition root. Domain objects must have no Spring, Reactor, R2DBC, Jackson, file-system, or transport annotations/imports.

### SOLID guardrails

- **Single responsibility:** watching, parsing, translating, masking, deduplicating, projecting, persisting, and publishing are separate responsibilities.
- **Open/closed:** a future provider is introduced through a new adapter and translator, not by adding provider conditionals to the domain.
- **Liskov substitution:** test doubles and adapters must honor port contracts, including failure and ordering behavior.
- **Interface segregation:** use-case ports remain small and purpose-specific; no all-purpose monitoring service interface.
- **Dependency inversion:** application and domain policies own the ports; infrastructure implements them.

### Design patterns, used only where they solve a stated problem

| Pattern | Application | Reason |
|---|---|---|
| Adapter / anticorruption layer | Codex record translator, Git resolver, R2DBC persistence | Prevent external schemas and technologies from leaking into the domain. |
| Repository | Aggregate and checkpoint persistence ports | Provide collection-like persistence access without coupling the core to R2DBC. |
| Strategy | Source-record translation selected at the Codex adapter boundary when supported Codex schema variants require different translation | Isolate format variation; do not introduce multiple strategies until a real variant exists. |
| Observer | Domain activity publication to live subscribers | Decouple completed ingestion from WebSocket delivery. Kotlin `SharedFlow` may implement the adapter, not define the domain contract. |
| State | Agent status transition policy | Centralize valid lifecycle transitions and eliminate scattered conditionals. Use explicit transition functions; introduce State classes only if behavior becomes complex enough. |
| Factory | Creation of normalized `ActivityEvent` | Enforce identity, required fields, timestamp rules, and sanitization before an event enters the core. |

Patterns are not acceptance goals by themselves. A simpler implementation is preferred when it preserves the boundaries and invariants.

### Reactive and concurrency policy

- Kotlin coroutines are the default application-level concurrency model.
- `Flow`/`SharedFlow` may be used for internal and live streams.
- Reactor types are confined to Spring WebFlux/R2DBC adapter edges and bridged deliberately.
- Blocking file and Git operations run on `Dispatchers.IO` or an injected blocking-I/O executor.
- Each source file is processed in source order.
- Backpressure is bounded and observable; the implementation must not use an unbounded in-memory queue.
- Structured concurrency owns watcher and reader jobs so shutdown cancels and joins them cleanly.

### MVP technology decisions

The stack is selected to support the story, not treated as a checklist of features. Versions are controlled by the build and compatibility policy.

| Area | MVP decision | Notes |
|---|---|---|
| Language/runtime | Kotlin on JDK 25 | Use idiomatic Kotlin domain types; Lombok is unnecessary for Kotlin code and should be removed unless a concrete Java use remains. |
| Build | Gradle Kotlin DSL | One reproducible build entry point; frontend integration approach is decided during Slice 5. |
| Backend framework | Spring Boot with WebFlux | Framework code stays in adapters and the composition root. |
| Application concurrency | Kotlin Coroutines and Flow | Preferred application model; do not expose coroutine or Reactor types from domain contracts unless streaming semantics truly require it. |
| Reactive adapter APIs | Project Reactor | Used where Spring WebFlux/R2DBC requires it, with explicit coroutine bridges. |
| Persistence | PostgreSQL, Spring Data R2DBC, Flyway with JDBC migration driver | R2DBC for runtime access; JDBC is present for migrations only. |
| Data representation | Typed relational columns plus restricted JSONB attributes | B-tree indexes first; GIN only for a proven JSONB query. |
| API | OpenAPI 3 HTTP API plus versioned WebSocket messages | Swagger UI is a development aid, not the product interface. |
| Serialization | Jackson Kotlin module | Adapter concern; JSON types do not enter the domain. |
| Operations | Spring Boot Actuator | Expose only safe health and ingestion metrics; do not expose event content. |
| Security | Loopback binding and secure defaults for MVP | Add Spring Security when an accepted access-control story exists; it must precede any non-loopback or multi-user deployment. |
| Frontend | Angular, TypeScript, standalone components, Signals, Angular Material, SCSS | Signals own local UI state. RxJS is used at asynchronous integration boundaries without duplicating the same state in Signals and subscriptions. |
| Dashboard charting | Apache ECharts | Deferred until the dashboard-metrics story. |
| Virtual office | Phaser.js with Canvas/WebGL | Deferred until the core event and status model proves stable. |
| Semantic search | `pgvector` | Deferred until a privacy-reviewed product use case exists. |

“Clean Architecture,” hexagonal architecture, DDD, and SOLID are complementary constraints, not four separate directory structures. The implementation uses one coherent dependency model: domain at the center, application use cases around it, and adapters at the edge.

## 12. Business rules

| ID | Rule |
|---|---|
| BR-01 | Only configured local Codex sources are monitored. |
| BR-02 | A source record is masked before it can be persisted, logged as application data, or published. |
| BR-03 | Raw prompt text, model output, file contents, environment values, authorization headers, and credentials are excluded by default. |
| BR-04 | Every accepted activity event has a deterministic event identity. |
| BR-05 | Reprocessing the same source record is idempotent and produces no duplicate event or live notification. |
| BR-06 | The committed checkpoint never advances past a record that has not been durably handled. |
| BR-07 | An incomplete final JSONL line is retained for retry and is not treated as a permanent failure. |
| BR-08 | One malformed record is quarantined or counted with a safe diagnostic and does not stop monitoring other records or files. |
| BR-09 | File truncation or rotation starts reading from the correct safe position without replaying already accepted events. |
| BR-10 | Worktree identity is based on canonical Git metadata, not only the directory name. |
| BR-11 | Worktrees from the same repository remain separately identifiable. |
| BR-12 | If workspace, parent-agent, or activity details cannot be derived, the event remains visible with explicit `UNKNOWN`/unresolved values. |
| BR-13 | Provider timestamps are retained as occurrence time when valid; observation time is recorded separately. |
| BR-14 | Out-of-order events may enrich history but must not regress current status or last-activity time. |
| BR-15 | Live publication occurs only after the event is durably accepted. |
| BR-16 | On graceful shutdown, active jobs stop, safe checkpoints are flushed, and no partially processed record is acknowledged. |

## 13. Status transition policy

The normalized activity type drives a deterministic status projection.

| Observed activity | Resulting status |
|---|---|
| Session/agent discovered without actionable detail | `IDLE` |
| Reasoning/thinking activity | `THINKING` |
| Tool or command started | `EXECUTING` |
| Tool or command completed and further work is expected | `THINKING` |
| Agent/session completed successfully | `COMPLETED` |
| Agent/session terminated with an error | `FAILED` |
| Unrecognized activity | Existing status, or `UNKNOWN` when no status exists |

Terminal status can be amended only by a later event that is explicitly defined as authoritative for the same lifecycle. The initial implementation must document any such Codex event mapping in an adapter-level decision record.

## 14. Primary user journey

1. The developer starts the monitor with one or more configured Codex source locations.
2. The system validates the locations and reports source health without exposing source content.
3. The developer starts Codex in a Git worktree.
4. The monitor observes new source records and incrementally reads only unprocessed bytes.
5. The Codex adapter parses, masks, and translates each supported record.
6. The application resolves repository/worktree context, creates a deterministic event identity, and applies the event to the monitored session.
7. The event, session projection, and checkpoint are durably handled with defined consistency semantics.
8. The client retrieves an initial monitoring snapshot.
9. The client receives subsequent accepted activities over WebSocket and updates the relevant session/agent.
10. After a monitor restart, reading resumes safely and the client sees no duplicated history.

## 15. Acceptance criteria

### AC-01 — Discover and ingest Codex activity

**Given** a configured readable Codex source containing supported complete JSONL records
**When** monitoring starts
**Then** each new record is translated into at most one normalized activity event
**And** already checkpointed records are not presented as new activity.

### AC-02 — Incremental append

**Given** the monitor has consumed a source file to byte position `N`
**When** a valid record is appended after `N`
**Then** only the appended bytes are read
**And** the new event becomes available to a connected client within the MVP latency target.

### AC-03 — Partial and malformed records

**Given** a source ends with an incomplete JSONL record
**When** the remaining bytes are later appended
**Then** the combined record is processed exactly once.

**Given** a complete malformed record
**When** it is read
**Then** a sanitized diagnostic is recorded
**And** subsequent valid records continue to be processed.

### AC-04 — Rotation or truncation

**Given** a monitored source is rotated, replaced, or truncated
**When** new valid records are written
**Then** monitoring continues from a safe position
**And** accepted events are neither lost nor duplicated in the supported rotation scenarios.

### AC-05 — Git worktree correlation

**Given** two Codex sessions run in two worktrees of the same Git repository
**When** their activity is ingested
**Then** both sessions share the same repository identity
**And** each has a different worktree identity and path
**And** its branch or detached-HEAD state is shown when resolvable.

### AC-06 — Session and subagent correlation

**Given** supported Codex records identify a session, an agent, and a parent agent
**When** those records are ingested
**Then** the activity is grouped under the correct session
**And** the child-to-parent relationship is retained.

**Given** Codex does not expose a parent relationship
**Then** the system marks it unknown and does not infer a false parent.

### AC-07 — Deterministic status

**Given** a sequence of supported activity records
**When** they are applied to an agent
**Then** the displayed status follows the status transition policy
**And** an older out-of-order record does not regress a newer current status.

### AC-08 — Deduplication and restart recovery

**Given** an activity event was durably accepted
**When** the same source record is seen again or the application restarts
**Then** no duplicate event is stored
**And** no duplicate live activity is published.

### AC-09 — Sensitive data protection

**Given** a source record contains a value from the agreed secrets test set
**When** the record is processed
**Then** the raw secret is absent from database rows, application logs, diagnostics, HTTP responses, and WebSocket messages
**And** only approved sanitized metadata is retained.

### AC-10 — Snapshot and live stream

**Given** accepted historical activity exists
**When** a client opens the monitor
**Then** it can retrieve a snapshot grouped by repository, worktree, session, and agent.

**Given** that client is subscribed
**When** a new activity event is durably accepted
**Then** the client receives one versioned live message for that event.

### AC-11 — Source health and degraded operation

**Given** one configured source becomes unreadable
**When** other sources remain healthy
**Then** healthy sources continue to be monitored
**And** the unhealthy source is reported with a safe, actionable status.

### AC-12 — Core isolation

**Given** the domain and application test suites
**When** they run
**Then** no database, network server, real file watcher, Git process, Spring context, or wall clock is required
**And** architecture tests fail if framework or adapter dependencies enter the domain.

## 16. API contract expectations

The detailed OpenAPI contract is a delivery artifact, but the MVP contract must follow these product rules:

- HTTP provides a consistent initial snapshot and bounded/paginated history.
- WebSocket provides versioned incremental activity messages.
- Identifiers and timestamps have one canonical representation.
- Unknown fields are represented explicitly or omitted according to the published schema, never fabricated.
- Event payloads expose normalized fields plus a restricted `attributes` object; raw Codex payloads are never exposed.
- Clients can reconnect by obtaining a new snapshot; resumable stream offsets are a later enhancement unless required during technical refinement.
- Error responses use stable machine-readable codes and safe human-readable messages.

## 17. Data and privacy requirements

- Operate locally and bind to loopback by default.
- Persist the minimum data needed to explain agent state and recent activity.
- Use explicit allow-listing for published event attributes; masking is an additional defense, not the sole filter.
- Never store raw source records as a convenience fallback.
- Do not log event bodies at normal or error levels.
- Define retention and deletion before claiming the MVP is suitable for long-running use. Until then, label retention as an open product decision.
- Store core query fields in typed relational columns. Use JSONB only for sanitized, non-core attributes.
- Add B-tree indexes for stable identifiers and time-based queries; add a GIN index only after a demonstrated JSONB query requires it.

## 18. Quality attributes

| Attribute | MVP requirement |
|---|---|
| Correctness | Accepted events are idempotent; status and worktree projections are deterministic. |
| Performance | New local events reach connected clients within 2 seconds at p95 on the reference machine. |
| Resilience | A malformed record or failed source does not terminate healthy source monitoring. |
| Security/privacy | Sensitive content is excluded or masked before any persistence, logging, or publication. |
| Maintainability | Codex schemas, Spring, R2DBC, Git commands, and WebSocket remain outside the domain. |
| Observability | Health exposes source state, lag, processed count, rejected count, and last successful ingestion time without content. |
| Accessibility | The minimal client supports keyboard navigation, visible focus, semantic status text, and does not rely on color alone. |
| Compatibility | Supported OS, Git, Codex, PostgreSQL, browser, and source-schema versions are documented during refinement. |

## 19. Delivery slices

Each slice must leave the codebase integrated and demonstrable.

AWM-001 is a product-level story and is too large to enter one implementation iteration unchanged. During refinement, the slices below become independently tracked child stories (`AWM-001A` through `AWM-001F`) with their own estimates and acceptance examples. This preserves one outcome narrative while satisfying the INVEST expectation that implementation stories are small and testable.

### INVEST assessment

| Quality | Assessment |
|---|---|
| Independent | Child slices minimize coupling, but Slice 0 establishes the evidence required by later slices. |
| Negotiable | Architecture guardrails and safety rules are fixed; UI detail and internal implementation remain negotiable. |
| Valuable | Every slice ends in a demonstrable capability or removes a material delivery risk. |
| Estimable | Estimation begins only after Slice 0 resolves Codex schema uncertainty. |
| Small | The parent is deliberately decomposed; each child must fit the team’s iteration policy before commitment. |
| Testable | Each slice has an exit condition and maps to the acceptance criteria and test strategy. |

### Slice 0 — Source contract discovery and fixtures

- Capture sanitized representative Codex fixtures for the supported version.
- Document source locations, record types, stable IDs, timestamps, lifecycle signals, and unknowns.
- Decide the supported rotation scenarios and compatibility statement.
- Produce a field-to-domain mapping decision record.

Exit: the team can demonstrate, with fixtures, how each accepted status and correlation field is derived.

### Slice 1 — Pure domain and application core

- Ubiquitous-language types, activity factory, session aggregate, and transition policy.
- Driving and driven ports.
- Pure unit tests for invariants, ordering, deduplication decisions, and unknown values.
- Automated architecture rules.

Exit: the core passes without Spring, PostgreSQL, the filesystem, or Git.

### Slice 2 — Codex incremental ingestion

- File discovery/watch adapter, incremental reader, JSONL framing, partial-line recovery, and Codex translator.
- Sanitization and safe diagnostics.
- Checkpoint behavior and deterministic event identity.

Exit: appending, restarting, malformed input, truncation, and supported rotation scenarios pass fixture-based integration tests.

### Slice 3 — Persistence and worktree resolution

- PostgreSQL migrations and R2DBC adapters.
- Git repository/worktree resolution adapter.
- Idempotency constraints and query indexes.
- Testcontainers-based integration tests.

Exit: two worktrees of one temporary repository are distinguished and restart replay creates no duplicates.

### Slice 4 — Query and live delivery

- OpenAPI-described snapshot/history endpoints.
- Versioned WebSocket activity contract.
- Bounded stream buffering and reconnect behavior.
- Contract and end-to-end tests.

Exit: one client receives a consistent snapshot followed by exactly one update for each newly accepted event.

### Slice 5 — Minimal monitoring interface

- Repository/worktree/session/agent hierarchy.
- Status, last activity, source health, and recent sanitized activity.
- Empty, loading, disconnected, degraded, and error states.
- Keyboard and non-color status cues.

Exit: the primary journey and usability success check can be demonstrated end to end.

## 20. Git worktree delivery policy

Git worktrees are both a monitored product concept and the preferred development workflow.

- One story or independently mergeable slice uses one branch and one worktree.
- Suggested branch format: `story/awm-001-<slice-name>`.
- Suggested sibling worktree format: `../ai-workflow-monitor-awm-001-<slice-name>`.
- Create worktrees only from an up-to-date agreed base branch.
- Do not share generated build directories, IDE state, database volumes, or ports between concurrently running worktrees.
- Keep commits small, cohesive, and green; do not mix refactoring unrelated to the active slice.
- Rebase or merge according to the repository’s chosen policy before review; the policy itself is a team decision.
- Remove a worktree only after its branch is integrated or explicitly abandoned and recoverability has been confirmed.

Example setup, to be run only after the base branch and slice are agreed:

```bash
git worktree add ../ai-workflow-monitor-awm-001-domain \
  -b story/awm-001-domain-core main
```

## 21. Test strategy

### Domain tests

- Activity creation invariants and masking boundary contract.
- Status transitions, terminal states, and out-of-order activity.
- Agent-parent validation and unresolved metadata.
- Property-based tests for idempotent application and timestamp monotonicity where valuable.

### Architecture tests

- Domain has no Spring, Reactor, R2DBC, Jackson, filesystem, or adapter dependency.
- Adapters depend on application/core ports, not on other adapters.
- Provider-specific types stay inside the Codex integration package.
- Dependency direction and package rules are enforced automatically.

### Adapter integration tests

- Fixture-based Codex translation.
- Incremental reads, partial lines, malformed lines, restart, truncation, and supported rotation.
- R2DBC persistence and unique event identity using PostgreSQL in a disposable test environment.
- Git resolution using temporary repositories with multiple worktrees and detached HEAD.

### Contract and end-to-end tests

- OpenAPI request/response examples and error contracts.
- Snapshot-to-WebSocket handoff without missing or duplicating the tested event.
- Secret canary assertions across logs, database, HTTP, and WebSocket.
- Graceful shutdown with activity in flight.

## 22. Definition of ready

This story may enter implementation when:

- representative sanitized Codex source fixtures are available;
- supported Codex and source-schema versions are identified;
- input locations and configuration precedence are agreed;
- the field-to-domain mapping and masking allow-list are reviewed;
- event identity and checkpoint consistency behavior are decided;
- supported rotation scenarios are documented;
- the minimal UI expectation is sketched;
- reference machine and performance measurement method are defined;
- retention behavior is either decided or explicitly accepted as an MVP limitation;
- dependencies and development environments are available.

## 23. Definition of done

AWM-001 is done when:

- all acceptance criteria pass in automated tests where feasible;
- the primary journey is demonstrated with a real supported Codex session and two Git worktrees;
- unit, architecture, integration, contract, and end-to-end tests pass in CI;
- database migrations upgrade an empty supported PostgreSQL instance successfully;
- OpenAPI and WebSocket message contracts are versioned and documented;
- supported versions, configuration, local startup, data location, and limitations are documented;
- no critical or high-severity security finding remains open;
- the secrets canary test confirms raw canary values are absent from all outputs and storage;
- operational health and safe diagnostic behavior are demonstrated;
- the product owner accepts the story against the business outcome, not only the technical checklist.

## 24. Dependencies, risks, and mitigations

| Risk or dependency | Impact | Mitigation |
|---|---|---|
| Codex source format is undocumented or changes | Translation may break silently | Fixture corpus, strict adapter validation, compatibility statement, safe unknown-event handling, adapter contract tests. |
| Stable session/agent/parent IDs are unavailable | Correlation may be incomplete | Preserve unknowns, derive IDs only from documented stable inputs, and never imply certainty. |
| File watch events are coalesced or missed | Delayed or missing ingestion | Treat watch signals as hints and reconcile file position/state periodically. |
| Checkpoint and event persistence diverge | Loss or duplication after restart | Define atomicity/idempotency semantics; prefer database uniqueness plus replay-safe checkpointing. |
| Secrets appear in unexpected fields | Privacy exposure | Allow-list first, mask second, use canary tests, and prohibit raw-payload persistence/logging. |
| Mixing Coroutines, Flow, and Reactor obscures ownership | Leaks, cancellation bugs, and hard-to-test code | Coroutines in application logic; Reactor at WebFlux/R2DBC edges; explicit bridges and structured scopes. |
| Too many abstractions before a second provider | Slower MVP with speculative design | Implement one Codex adapter, one narrow provider boundary, and no unused provider framework. |
| Unbounded live consumers | Memory exhaustion | Bounded buffers, defined overflow policy, metrics, and snapshot-based recovery. |

## 25. Product decisions still required

These questions should be resolved during refinement and recorded as product or architecture decisions:

1. Which Codex versions and exact local activity sources are supported?
2. Which event fields are sufficiently stable to create deterministic event identities?
3. Can Codex reliably expose subagent and parent-agent identities? If not, what will the UI say?
4. What sanitized activity detail is useful enough to retain without storing prompt/response content?
5. What is the default retention period and how does the user delete monitoring data?
6. What buffer size and overflow behavior should apply to slow WebSocket clients?
7. What operating systems are in the MVP support matrix?
8. Is loopback-only access sufficient for the MVP, or must authentication become part of a separate story before broader access?

## 26. Roadmap after AWM-001

The following items are candidates, not commitments, and must be prioritized from observed MVP usage:

1. **Operational hardening:** retention controls, deletion, reconnection offsets, packaging, and broader compatibility.
2. **Dashboard metrics:** throughput, duration, failures, and worktree/session trends using Apache ECharts.
3. **Virtual office:** Phaser.js visualization, persistent identities, desks, and animations driven by the stable monitoring model.
4. **Additional providers:** only after a separate discovery story validates their event contracts; each provider receives its own adapter and anticorruption mapping.
5. **Semantic capabilities:** optional `pgvector`-based search only after a privacy-reviewed, user-valued use case exists.

## 27. Traceability

| Product need | Rules / acceptance criteria | Delivery slices |
|---|---|---|
| See live Codex progress | BR-13–BR-15, AC-07, AC-10 | 1, 4, 5 |
| Separate repositories and worktrees | BR-10–BR-12, AC-05 | 1, 3, 5 |
| Trust event history | BR-04–BR-09, AC-01–AC-04, AC-08 | 1, 2, 3 |
| Protect sensitive local data | BR-02–BR-03, AC-09 | 0, 2, 4 |
| Survive source failures and restarts | BR-06–BR-09, BR-16, AC-03, AC-04, AC-08, AC-11 | 2, 3, 4 |
| Keep future integrations isolated | AC-12 and architecture constraints | 0, 1, all adapter slices |
