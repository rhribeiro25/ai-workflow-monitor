# Agent Watch — Product Discovery and MVP Backlog

| Field | Value |
|---|---|
| Product | Agent Watch / AI Workflow Monitor |
| Discovery ID | AWM-PD-001 |
| Source | `docs/specification/product-discovery-input.md` |
| Status | Draft — product decisions required |
| Owner | Product Owner |
| Priority | Must have |
| Target | MVP, delivered through incremental vertical slices |
| Created | 2026-12-25 |

## 1. Product decision summary

Agent Watch will give software engineers a trusted, centralized view of AI-assisted software delivery across projects, repositories, branches, worktrees, tasks, workflow executions, and participating agents. It will consume structured monitoring events without depending on an orchestration framework's internal implementation, maintain live and historical execution views, and expose evidence of tests, quality gates, reviews, retries, and Product Owner acceptance.

The discovery input describes a product portfolio rather than one INVEST-sized implementation story. This document therefore establishes the product outcome, business rules, acceptance model, prioritized epics, and delivery slices. Each backlog story must receive technical refinement before implementation.

## 2. Problem and opportunity

Engineers supervising concurrent AI agents cannot reliably answer basic operational questions from scattered terminals and tool-specific logs:

- What work is active, waiting, blocked, failed, or complete?
- Which project, worktree, task, execution, and agent owns an activity?
- What commands, file operations, tests, reviews, handoffs, or retries occurred?
- Did deterministic quality gates pass, and where is their evidence?
- Was the final delivery approved, rejected, or blocked by the Product Owner?
- Can an earlier execution be reconstructed after the live session ends?

This visibility gap makes failures slower to diagnose, complicates supervision of parallel work, and encourages decisions based on agent claims rather than execution evidence.

## 3. Product outcome and hypothesis

### Desired outcome

A software engineer can determine the current state, ownership, progress, quality, and acceptance status of an AI-driven workflow from one monitoring product, then reconstruct the same execution later from retained evidence.

### Hypothesis

If orchestration systems publish provider-independent, correlated events and Agent Watch turns them into reliable live and historical views, engineers will detect stalled or failed work sooner, spend less time inspecting individual sessions, and make delivery decisions from verifiable evidence.

### Success measures

The MVP is successful when an agreed reference workload demonstrates that:

| ID | Measure | MVP target |
|---|---|---|
| SM-01 | Accepted events become visible to a connected user | At least 95% within 2 seconds |
| SM-02 | Repeated submission of the same event creates duplicate visible activities | 0 duplicates |
| SM-03 | Valid events are associated with the expected project, task, execution, and agent when those correlations are supplied | At least 99% |
| SM-04 | A reconnecting user can recover events missed during a temporary disconnection | 100% of authorized events still held within the configured retention window, including after live cursor expiry |
| SM-05 | Completed reference executions remain retrievable with their quality and acceptance evidence | 100% |
| SM-06 | Secret fixtures from the agreed masking suite appear in stored or displayed monitoring data | 0 occurrences |
| SM-07 | A moderated user can identify a failed or blocked execution and its latest relevant error | Within 30 seconds |

The [reference workload](../architecture/decisions/AWM-003-reference-workload.md) defines local MVP acceptance targets. The [retention policy](../architecture/decisions/AWM-002-retention.md) limits history availability. Production service levels remain outside this benchmark.

## 4. Personas and stakeholders

### Primary persona — supervising software engineer

Runs or supervises one or more AI-assisted workflows and needs a reliable operational view without visiting every agent session.

### Secondary personas

- **Engineering lead:** compares execution outcomes and recurring delivery problems.
- **Product Owner:** verifies acceptance criteria, evidence, and final acceptance state.
- **Quality reviewer:** inspects tests, coverage, quality gates, and review findings.
- **Security reviewer:** investigates sensitive-data handling and security findings.
- **Platform maintainer:** integrates orchestration providers and diagnoses collection failures.

### External actor

- **Event producer:** an authorized orchestration system or hook that reports structured monitoring events.

## 5. Product principles

- Monitoring is independent of the orchestration framework and AI provider.
- Observable actions and results are monitored; private model reasoning is not collected.
- Deterministic execution evidence is distinguished from agent-authored claims.
- Missing optional provider metrics are unknown, never silently represented as zero.
- Live monitoring and historical reconstruction use the same execution identity and event history.
- Collection failures should not unnecessarily stop the monitored engineering workflow.
- Security, project isolation, and redaction are product behavior, not optional implementation details.

## 6. Capability map and epics

| Epic | Capability | User value | MVP classification |
|---|---|---|---|
| EP-01 | Project and workspace context | Distinguish projects, repositories, branches, and worktrees | Must have |
| EP-02 | Task and workflow lifecycle | Understand execution state, stage, attempts, and outcome | Must have |
| EP-03 | Agent lifecycle and activity | See agent identity, status, work, parent/child relationships, and chronology | Must have |
| EP-04 | Reliable event collection | Integrate producers without duplicates or corrupted state | Must have |
| EP-05 | Live monitoring | Observe changes without manual refresh and recover after reconnect | Must have |
| EP-06 | Commands, tools, and file activity | Understand operational effects without storing full file contents | Must have |
| EP-07 | Tests, quality gates, and reviews | Base quality decisions on evidence and follow finding resolution | Must have |
| EP-08 | Errors, retries, and recovery | Diagnose failure and recovery history | Must have |
| EP-09 | Historical analysis | Investigate and compare completed executions | Must have |
| EP-10 | Product acceptance and artifacts | Distinguish technical completion from product approval | Must have |
| EP-11 | Security, privacy, and retention | Protect access and confidential monitoring data | Must have |
| EP-12 | Advanced analytics and optimization | Analyze cost, predict issues, and optimize workflows | Future |

## 7. Primary product story

### EPIC-001 — Monitor an AI software-delivery execution

**As a** software engineer supervising AI-assisted delivery,
**I want** authorized workflow events to produce a correlated, live, and historically retrievable view of projects, tasks, executions, agents, activities, quality evidence, and acceptance,
**so that** I can understand progress, diagnose failure, and judge delivery readiness without inspecting each agent session.

### Business value

- Reduces supervision and investigation time.
- Makes concurrent tasks and worktrees distinguishable.
- Provides a shared operational record across engineering roles.
- Makes quality and acceptance decisions traceable to evidence.
- Creates a provider-independent foundation for future integrations.

## 8. Scope

### MVP scope — mandatory

- Register and navigate multiple projects with repository context.
- Distinguish branches, worktrees, tasks, and independent execution attempts.
- Receive authenticated, structured lifecycle and activity events from external producers.
- Correlate each accepted event to its supplied execution context.
- Handle duplicate, delayed, concurrent, and out-of-order submissions predictably.
- Display workflow topology, stages, dependencies, state, and participating agents.
- Display chronological agent activity, handoffs, commands/tools, file activity, errors, and retries.
- Display executed test results, quality gates, independent reviews, findings, and resolution state.
- Display generated artifact references and final Product Owner acceptance results.
- Provide live updates and recover missed updates after reconnection.
- Retain completed executions for filtering and historical investigation.
- Redact sensitive values and enforce user and producer access controls.
- Record relevant security and access events.

### Future enhancements — optional

- Provider token and estimated-cost analytics where reliable data exists.
- Predictive failure analysis.
- Automated workflow optimization.
- Semantic or natural-language search.
- Automated control of agents or orchestration workflows.
- Cross-organization benchmarking.

### Explicitly excluded from this discovery

- Programming language, framework, database, schema, endpoint path, and payload design.
- Event transport implementation and infrastructure topology.
- Storage of private model reasoning.
- Storage of complete file contents solely for monitoring.
- Treating a completed implementation as automatically accepted.

## 9. Ubiquitous language

| Term | Product definition |
|---|---|
| Project | A monitored software initiative associated with one or more repositories. |
| Repository | A source-control repository belonging to a project. |
| Branch | A named line of development within a repository. |
| Worktree | An independently located working tree associated with a repository and branch or revision. |
| Task | A unit of requested work, optionally linked to an external system. |
| Workflow execution | One independently identifiable attempt to process a task through a workflow. |
| Workflow stage | A named position or activity group in an execution lifecycle. |
| Agent | A logical specialized actor that may participate in many executions. |
| Agent execution | One agent's independently monitored participation in one workflow execution. |
| Activity | A timestamped observable action or result associated with an execution. |
| Handoff | A transfer of responsibility or context from one agent to another. |
| Evidence | A reference to an actual execution result or artifact supporting a reported outcome. |
| Quality gate | A deterministic validation with an expected rule, actual result, and status. |
| Finding | A review issue with severity, ownership, resolution state, and revalidation result. |
| Artifact | A generated document or result referenced by the monitored execution. |
| Acceptance decision | The Product Owner's `APPROVED`, `REJECTED`, `BLOCKED`, or awaiting decision state. |
| Occurred time | When an activity happened at its source. |
| Received time | When Agent Watch received the corresponding event. |

## 10. Business process

### Normal flow

1. An authorized producer identifies the project, task, workflow, and execution attempt.
2. The producer reports lifecycle and activity events with stable event and correlation identities.
3. Agent Watch validates, redacts, records, and projects accepted events.
4. Connected authorized users receive relevant live updates.
5. Users navigate from project and task context into execution topology, agents, activity, errors, and quality evidence.
6. Reviews and correction attempts update finding resolution without erasing history.
7. The Product Owner records a final acceptance decision and report reference.
8. The completed execution remains available for authorized historical analysis.

### Alternate and exception flows

- A repeated event is acknowledged without creating a duplicate activity.
- A delayed or out-of-order event is retained without incorrectly regressing current state.
- A malformed or unauthorized event is rejected and auditable without corrupting the execution.
- An incomplete execution remains identifiable as incomplete rather than being inferred as successful.
- A live connection interruption is followed by recovery of missed updates.
- Missing optional token or cost data remains unavailable rather than becoming zero.
- A monitoring delivery failure does not automatically fail the engineering workflow; the producer can retry according to the agreed reliability policy.

## 11. Business rules

| ID | Rule | Source sections |
|---|---|---|
| BR-001 | Every event has an independently identifiable event identity. | 23 |
| BR-002 | Repeated submission of the same event must not duplicate visible activity or incorrectly change state. | 23 |
| BR-003 | Occurred time and received time are distinct facts. | 23 |
| BR-004 | Delayed and out-of-order events may enrich history but must not incorrectly regress the current projection. | 23 |
| BR-005 | Every execution attempt is independently identifiable and historically retrievable. | 5–6 |
| BR-006 | Activity from concurrent projects, tasks, worktrees, executions, and agents must not be mixed. | 3–8, 28 |
| BR-007 | The same logical agent may participate concurrently, but each participation is a distinct agent execution. | 8 |
| BR-008 | Status history must distinguish successful completion from failure, cancellation, blocking, skipping, and waiting. | 9 |
| BR-009 | Deterministic test or gate execution must be distinguishable from an agent assertion or authored artifact. | 14–16 |
| BR-010 | Review findings retain severity, ownership, correction attempts, resolution state, and revalidation outcome. | 17 |
| BR-011 | Failure in one execution must not prevent monitoring unrelated executions. | 18 |
| BR-012 | Optional provider metrics are unavailable when absent and must not be represented as zero. | 19 |
| BR-013 | A completed implementation is not approved until a Product Owner acceptance decision is recorded. | 21 |
| BR-014 | File monitoring does not require storage of complete file contents. | 13 |
| BR-015 | Credentials, tokens, confidential arguments, and other agreed sensitive data must be redacted before exposure. | 12, 27 |
| BR-016 | Private model reasoning must not be collected. | 27 |
| BR-017 | Producers and users must be authenticated, and users may access only authorized project information. | 27 |
| BR-018 | Historical information remains available after completion for the configured retention period. | 25, 27 |
| BR-019 | Workflow visualization must support hierarchical, sequential, parallel, handoff, deterministic, conditional, retry, and recovery relationships without assuming one fixed topology. | 7 |
| BR-020 | Agent Watch remains loosely coupled to the provider and orchestrator and relies only on the accepted monitoring contract. | 1, 22, 28 |

## 12. Acceptance criteria for EPIC-001

### AC-001 — Context isolation

**Given** two authorized producers report activity for different projects, worktrees, tasks, or execution attempts<br>
**When** a user opens either execution<br>
**Then** only correctly correlated activity is shown in that execution<br>
**And** each execution retains its own status, agents, evidence, and history.

Traces: BR-005, BR-006, BR-007.

### AC-002 — Live lifecycle visibility

**Given** an authorized user is viewing an active execution<br>
**When** accepted workflow, stage, agent, activity, handoff, error, or retry events occur<br>
**Then** the view updates without manual refresh<br>
**And** shows the current state and chronological activity.

Traces: BR-008, BR-019.

### AC-003 — Idempotent event handling

**Given** an event with an already accepted event identity is submitted again<br>
**When** Agent Watch processes the submission<br>
**Then** no duplicate visible activity is created<br>
**And** the execution projection remains consistent.

Traces: BR-001, BR-002.

### AC-004 — Out-of-order delivery

**Given** a later lifecycle event has already been accepted<br>
**When** an earlier event arrives afterward<br>
**Then** both occurred and received times remain available<br>
**And** history is enriched without incorrectly regressing the current state.

Traces: BR-003, BR-004.

### AC-005 — Reconnection recovery

**Given** a user loses the live connection while events continue to be accepted<br>
**When** a valid checkpoint is at most 15 minutes old when the owner reconnects<br>
**Then** missed authorized events appear in acceptance order per stream without visible duplicates<br>
**And** the user sees catch-up progress until the view agrees with accepted history.

**Given** the checkpoint has expired or a subscriber buffer has overflowed<br>
**When** the user reconnects or resumes monitoring<br>
**Then** show a history refresh and recover authorized, retained events<br>
**And** indicate unavailable history without revealing deleted or inaccessible records.

Traces to BR-002, BR-004, BR-006, BR-017, BR-018 and PD-07.

### AC-006 — Observable work effects

**Given** agents report commands, tool invocations, and file activities<br>
**When** an authorized user examines an execution or agent<br>
**Then** the user can see responsible agent, timestamps, status, result summary, and affected file metadata<br>
**And** full file contents and sensitive command values are not required or exposed.

Traces: BR-014, BR-015.

### AC-007 — Deterministic quality evidence

**Given** test and quality-gate events include actual execution evidence<br>
**When** a user examines quality status<br>
**Then** executed results are distinguishable from tests merely authored or outcomes merely asserted by an agent<br>
**And** expected thresholds, actual results, status, and evidence references are shown when applicable.

Traces: BR-009.

### AC-008 — Review finding lifecycle

**Given** a reviewer records a finding<br>
**When** correction and revalidation events are subsequently reported<br>
**Then** the finding retains its original identity and severity<br>
**And** displays ownership, attempt count, resolution status, and revalidation result.

Traces: BR-010.

### AC-009 — Independent failure handling

**Given** one monitored execution or producer experiences a failure<br>
**When** unrelated executions continue reporting events<br>
**Then** those executions remain monitorable<br>
**And** the failed execution exposes its error and recovery history without being reported as successful.

Traces: BR-008, BR-011.

### AC-010 — Product acceptance state

**Given** implementation activities have completed<br>
**When** no Product Owner decision has been recorded<br>
**Then** the delivery is shown as awaiting acceptance rather than approved<br>
**And when** a decision is recorded, its status, scenarios, results, issues, and report reference are available.

Traces: BR-013.

### AC-011 — Security and privacy

**Given** an unauthenticated producer or an unauthorized user<br>
**When** access or ingestion is attempted<br>
**Then** deny the operation and audit the denial without disclosing protected data.

**Given** an authorized producer submits an event containing a synthetic secret<br>
**When** the adapter or collector validates the event<br>
**Then** omit unsafe optional fields, discard unknown fields and keep the remaining valid event<br>
**But** reject the entire event if any required field is unsafe or sanitization fails<br>
**And** no synthetic secret reaches any monitored output<br>
**And** relevant security activity is auditable without exposing the secret.

Traces: BR-015, BR-016, BR-017.

### AC-012 — Historical investigation

**Given** completed executions exist within the retention period<br>
**When** an authorized owner filters by project, task, execution, status, activity type, review severity or completion range<br>
**Then** return each matching attempt once, newest completion first, with stable pagination and access to its agents, timeline, artifacts, quality evidence and outcome<br>
**And** a valid empty result preserves the filters and offers to clear them.

Traces: BR-005, BR-018.

### AC-013 — Optional metrics

**Given** a provider does not supply token or cost information<br>
**When** execution metrics are displayed<br>
**Then** those values are shown as unavailable<br>
**And** all other monitoring capabilities continue to work.

Traces: BR-012.

### AC-014 — Flexible orchestration topology

**Given** executions contain different combinations of sequential, parallel, hierarchical, handoff, conditional, retry, or deterministic activities<br>
**When** the workflow relationship view is opened<br>
**Then** each supplied topology is represented without forcing it into one fixed workflow shape.

Traces: BR-019, BR-020.

## 13. Non-functional product requirements

| ID | Requirement | Acceptance approach |
|---|---|---|
| NFR-01 | The product supports concurrent independent execution contexts. | Reference workload demonstrates the approved concurrency profile without mixed context. |
| NFR-02 | Collection tolerates temporary producer or network failure. | Retry and delayed-delivery scenarios preserve eventual consistency and idempotency. |
| NFR-03 | Live update latency meets SM-01 under the reference workload. | Timestamped performance acceptance test. |
| NFR-04 | Historical information is retrievable for the configured retention period. | Retention-boundary acceptance test. |
| NFR-05 | New event types and providers can be introduced without changing established product meaning. | Contract compatibility review during refinement. |
| NFR-06 | Security and privacy behavior satisfies BR-015 through BR-018. | Authentication, authorization, redaction, audit, and retention acceptance tests. |

## 14. Prioritized MVP backlog and dependencies

| Order | Story | Outcome | Depends on | Priority |
|---:|---|---|---|---|
| 1 | STORY-001 — Establish execution context | Users can register/navigate projects and distinguish repositories, branches, worktrees, tasks, and attempts. | None | Must |
| 2 | STORY-002 — Collect reliable lifecycle events | Authorized producers can submit identifiable, correlated events with duplicate and ordering safety. | STORY-001 | Must |
| 3 | STORY-003 — Observe workflow and agent lifecycle | Users see topology, stage, status, agents, parent/child relationships, and timeline. | STORY-002 | Must |
| 4 | STORY-004 — Receive live updates and recover | Connected users receive changes and recover missed events after reconnect. | STORY-002, STORY-003 | Must |
| 5 | STORY-005 — Inspect commands, tools, files, errors, and retries | Users understand operational actions and recovery without secret or file-content exposure. | STORY-002, STORY-003 | Must |
| 6 | STORY-006 — Inspect tests and quality gates | Users distinguish deterministic test/gate evidence from agent assertions. | STORY-002 | Must |
| 7 | STORY-007 — Track reviews and corrections | Users follow findings from identification through revalidation. | STORY-002, STORY-006 | Must |
| 8 | STORY-008 — Track artifacts and product acceptance | Users access artifact references and distinguish completion from PO approval. | STORY-002, STORY-006, STORY-007 | Must |
| 9 | STORY-009 — Investigate historical executions | Users filter and reconstruct retained execution outcomes. | STORY-003, STORY-005 through STORY-008 | Must |
| 10 | STORY-010 — Report optional efficiency metrics | Users see available performance/token/cost metrics without false zeroes. | STORY-009 | Should |

Security, access isolation, redaction, auditability, and observability are acceptance requirements across every slice, not a final hardening story.

## 15. INVEST-aware delivery slicing

The primary story is too large to implement as one unit. The backlog above creates vertical outcomes that can be demonstrated independently while retaining explicit dependencies:

- **Slice 1 — Context and lifecycle foundation:** STORY-001 and STORY-002 establish usable ingestion with navigable context.
- **Slice 2 — Live operational view:** STORY-003 and STORY-004 demonstrate real-time supervision and recovery.
- **Slice 3 — Engineering evidence:** STORY-005 and STORY-006 expose observable effects and deterministic quality.
- **Slice 4 — Governance and acceptance:** STORY-007 and STORY-008 close findings and product decisions.
- **Slice 5 — Historical analysis:** STORY-009 makes completed executions investigable.
- **Slice 6 — Optional analytics:** STORY-010 is included only after reliable provider data and privacy approval exist.

Each slice must be refined into independently testable stories. Dependencies are minimized but not hidden; security rules and event identity remain cross-cutting invariants.

## 16. Assumptions

| ID | Assumption requiring validation |
|---|---|
| AS-01 | Orchestration systems can supply stable event, execution, task, and agent correlation identities. |
| AS-02 | Product users prefer one centralized monitoring context over provider-native views for cross-workflow supervision. |
| AS-03 | Event summaries and evidence references provide sufficient diagnostic value without private reasoning or full file contents. |
| AS-04 | Producers can retry event delivery without being blocked by Agent Watch availability. |
| AS-05 | A configurable retention policy can satisfy both historical analysis and confidentiality needs. |

## 17. Risks and mitigations

| Risk | Product impact | Discovery response |
|---|---|---|
| Event producers use inconsistent meanings | Misleading cross-provider views | Define a versioned semantic contract during refinement and validate provider conformance. |
| Excessive event volume creates noise | Users cannot find actionable problems | Prioritize filtering, summaries, and severity without deleting the underlying history. |
| Monitoring payloads leak secrets | Loss of trust and security exposure | Require producer-side minimization plus platform redaction and security tests. |
| Partial event history implies a false success | Incorrect delivery decisions | Expose incomplete/unknown states and never infer approval from completion. |
| Scope is delivered as one large release | Slow feedback and high delivery risk | Use the ordered vertical slices in Section 15. |
| Provider adapters could leak provider-specific behavior into the monitoring domain | Reduced portability and costly future integrations | Keep the ingestion contract provider-independent and isolate Codex lifecycle hooks in the first producer adapter. |

## 18. Confirmed product decisions

| ID | Decision | Rationale |
|---|---|---|
| PD-01 | The monitoring product uses provider-independent event ingestion. Codex lifecycle hooks are the first producer adapter and may use a sanitized local durable spool before delivery. Direct parsing of unstable Codex transcript/history formats is excluded. | Provides a free local-first MVP path without coupling the monitoring domain to Codex internals. |
| PD-02 | [AWM-001 · OQ-02 · Access model](../architecture/decisions/AWM-001-access-model.md). Single-user local MVP with one authenticated owner and project-scoped, write-only producers. | Restrict access to the owner and isolate producer grants by project. |
| PD-03 | [AWM-002 · OQ-03 · Retention and deletion](../architecture/decisions/AWM-002-retention.md). Keep completed history for 30 days and minimal audit records for 90 days. Limit spooling to 24 hours, sanitize exports, confirm deletion and provide no managed backups. | Keep recent investigations possible while limiting retained data. |
| PD-04 | [AWM-003 · OQ-04 · Reference workload](../architecture/decisions/AWM-003-reference-workload.md). Use 3 concurrent executions, 5 subscribers and 100,000 historical events. Submit 1–16 KiB events at 10/s with a 30-second burst at 50/s on 4 CPUs and 8 GiB RAM. | Measure live delivery and recovery against a repeatable local workload. |
| PD-05 | [AWM-005 · OQ-05 · Historical filters](../architecture/decisions/AWM-005-historical-filters.md). Require project, task, execution, status, activity type, review severity and completion range. Show newest completions first with stable pagination and a clear empty state. Add branch, worktree and agent next, then stage and error category. | Let owners find a failed attempt and reopen its evidence. |
| PD-06 | [AWM-004 · OQ-06 · Sensitive data and fixtures](../architecture/decisions/AWM-004-sensitive-data.md). Accept only validated metadata. Drop unknown fields, omit unsafe optional fields and reject unsafe required fields or sanitizer failures. No synthetic secret may leak. | Preserve useful status updates without collecting confidential input. |
| PD-07 | [AWM-006 · OQ-07 · Reconnect recovery](../architecture/decisions/AWM-006-reconnect-recovery.md). Resume live delivery for 15 minutes. Replay in order without visible duplicates. After expiry or overflow, show catch-up from authorized, retained history. | Recover short interruptions cheaply while preserving access to retained events. |

## 19. Open product decisions

| ID | Decision owner | Question | Blocks |
|---|---|---|---|
| OQ-08 | Product Owner | Is monitoring-delivery health itself visible as a first-class warning to users? | Incomplete-execution experience |

## 20. Definition of Ready

The first implementation slice is ready for technical refinement only when:

- Apply approved decisions PD-02 through PD-07 to the relevant slices.
- The slice has a named persona, measurable outcome, bounded scope, and testable acceptance criteria.
- Required event semantics and correlation fields are agreed at product level without prematurely choosing transport or schemas.
- Dependencies on earlier stories are satisfied or explicitly planned.
- Security, privacy, retention, and incomplete-data behavior are included.
- Success measurement data can be collected ethically and practically.
- The Product Owner approves the slice priority.

**NOT READY.** The product decisions required for STORY-001 are recorded. The Product Owner still needs to confirm bounded scope, acceptance criteria and event semantics for this slice.

## 21. Definition of Done

A delivery slice is done only when:

- Its approved business rules and acceptance criteria pass against the running product.
- Required deterministic tests and quality gates pass with evidence.
- Context isolation, idempotency, ordering, security, and privacy scenarios applicable to the slice pass.
- User-facing statuses do not imply success or approval when evidence is missing.
- Documentation and traceability from story to acceptance evidence are current.
- Blocking review findings are resolved and revalidated.
- The Product Owner independently records `APPROVED`; `REJECTED` or `BLOCKED` is not done.

## 22. Traceability

| Source area | Product artifacts in this document |
|---|---|
| Product objective and centralized monitoring | Sections 1–3, EPIC-001 |
| Projects, branches, worktrees, tasks, executions | EP-01, EP-02, STORY-001, AC-001 |
| Workflow topology and agents | EP-02, EP-03, STORY-003, AC-002, AC-014 |
| Activities, handoffs, commands, tools, files | EP-03, EP-06, STORY-005, AC-006 |
| Tests, TDD, quality, and reviews | EP-07, STORY-006, STORY-007, AC-007, AC-008 |
| Errors and retries | EP-08, STORY-005, AC-009 |
| Metrics | SM-01–SM-07, STORY-010, AC-013 |
| Artifacts and Product Owner acceptance | EP-10, STORY-008, AC-010 |
| Reliable API-based collection | EP-04, STORY-002, AC-003, AC-004 |
| Live and historical monitoring | EP-05, EP-09, STORY-004, STORY-009, AC-005, AC-012 |
| Security, privacy, and retention | EP-11, BR-015–BR-018, AC-011, NFR-06 |
| Initial priorities and future capabilities | Sections 8, 14, and 15 |

## 23. Product Owner disposition

- Product direction: **ACCEPTED FOR DISCOVERY**.
- Backlog structure and MVP slicing: **PROPOSED**.
- **Implementation remains blocked** pending STORY-001 scope, event semantics, acceptance criteria and technical refinement. OQ-08 concerns the later health display.
- Once the first slice meets the Definition of Ready, use `refine "docs/stories/product-discovery-input.md"`.
