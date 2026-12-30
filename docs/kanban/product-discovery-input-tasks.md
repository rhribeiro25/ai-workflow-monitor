# Agent Watch Product Discovery — One-Hour AI Work Items

| Field | Value |
|---|---|
| Catalog ID | AWM-REF-PD-001-WI |
| Parent refinement | `docs/kanban/product-discovery-input.md` |
| Status | STORY-001 scope and acceptance criteria pending. OQ-08 remains open for health presentation. |
| Sizing policy | Each work item has an AI execution budget of at most 60 minutes |
| Concurrency | Maximum three independent task executions |

The budget is a sizing guardrail for a prepared AI agent in the reference repository, not a wall-clock guarantee. Human approval wait time is excluded. If an item exceeds its budget or discovers more than one unresolved problem, it stops with evidence and emits smaller successor items.

## 1. Dependency graph

The graph uses the approved decisions on AWM-001 through AWM-006 as inputs. Each implementation has its own validation and acceptance evidence on the same card. Decision approval alone never counts as implementation acceptance.

```text
AWM-001 access model -----------+
AWM-002 retention --------------+--> AWM-018 --> AWM-019 --> AWM-020 --> AWM-021
AWM-003 workload ---------------+       |           |          |          |
AWM-004 masking ----------------+       |           +-------> AWM-022     |
AWM-005 history filters ----------------+                       |          |
AWM-006 recovery window ----------------------------------------+----------+
AWM-007 health visibility --------------------------------------+          |
                                                                         v
AWM-008 --> AWM-009 --> AWM-016                                         AWM-026 --> AWM-027
   |          |
   |          +----------------------------------------------+
   +--> AWM-010                                               |
   +--> AWM-015                                               |
   +------------------------------------------------------> AWM-017

AWM-008 verified test baseline --> AWM-011
                               +-> AWM-012 --> AWM-013
                               +-> AWM-014

AWM-019 --> AWM-023 --> AWM-024 --> AWM-025 --> AWM-026
AWM-020 --> AWM-022 ---------------------------> AWM-026
```

Decision briefs and foundation tasks may start in parallel where their file ownership does not overlap. Story refinements remain sequential according to product dependencies. Implementation is limited to the approved scope recorded under each card.

## 2. Product and security work items

### AWM-001 — Project access policy

[Current card](tasks/AWM-001.md) · Implementation scope and tests

| Field | Value |
|---|---|
| Outcome | Decide whether an authenticated principal may perform one operation in one project. |
| Type and owner | IMPLEMENTATION · kotlin_developer · 45 minutes |
| Traceability | PD-02, BR-017, AC-011, NFR-06 and [dossier §26](product-discovery-input.md#26-separately-authorized-project-access-policy) |
| Prerequisites | PD-02 approved. No other implementation dependency. |
| Worktree | Paused at `915bb54` on `task/AWM-001`. Checkout released with GATE-001 open. |
| Ownership | `access/domain/ProjectAccessPolicy.kt` and corresponding `ProjectAccessPolicyTest.kt` in the existing Kotlin source sets. |
| Constraints | Existing Kotlin and JDK 25 toolchain, JUnit and Kotlin test assertions. No new dependencies, adapters or build changes. |

The user approved this scope separately on 2026-12-28. A single stateless policy keeps the access matrix in the domain. Test one active owner grant first against a deny-all baseline. Then cover the entire role matrix, refactor for explicit denial and rerun. Split out any credential or adapter work before expanding this bounded task.

- An active owner grant permits project registration, grant management, history, live delivery, replay, sanitized evidence, export and confirmed deletion in scope. It cannot submit as a producer.
- An active producer grant permits only event submission in that project. No role grants access to raw content or orchestration.
- Missing identity, missing grant, principal or project mismatch and revoked grants deny every operation. Recheck a revoked grant on the next live or replay decision.
- Test the decision directly with synthetic identities. HTTP, migration and integration tests belong to later adapter work.

```bash
./gradlew test --tests '*ProjectAccessPolicyTest'
./gradlew assemble
./gradlew test
./gradlew check
./gradlew archTest
./gradlew koverVerify
./gradlew detekt
./gradlew dependencyCheckAnalyze
```

Completion requires RED, GREEN and refactor evidence, all applicable gates including domain isolation and 95% coverage, independent reviews and Product Owner acceptance. The known context failure and missing foundation tasks may prevent acceptance. Preserve any failure and keep the card open until resolved.

#### Completed decision — Prepare the MVP access-model decision

[AWM-001 · OQ-02 · Access model](../architecture/decisions/AWM-001-access-model.md) was approved on 2026-12-28.

- **Outcome:** decision brief comparing local single-user, team-hosted, and multi-tenant access models, with one recommended option ready for human approval.
- **Traceability:** OQ-02; BR-017; AC-011; NFR-06.
- **Dependencies / parallelization:** none; parallel with AWM-002 through AWM-007.
- **Owner / scope:** Product Owner with Security; `docs/stories/product-discovery-input.md` and a decision artifact under `docs/architecture/decisions/`; no production files.
- **Technology and architecture constraints:** local-first baseline, Spring Security only after approval, project-scoped authorization, least privilege.
- **Design patterns:** none; this is a product/security decision, not an implementation abstraction.
- **RED validation:** OQ-02 remains open; `rg -n 'OQ-02' docs/stories/product-discovery-input.md` returns a match.
- **Commands:** `rg -n 'OQ-02|access model|authorization' docs/stories docs/architecture/decisions`; `git diff --check -- docs`.
- **Acceptance criteria:** options, threat impact, cost, migration path, recommendation, and approver are documented; story decision/status is updated only after human approval.
- **Definition of Done:** acceptance criteria and listed commands pass; evidence and traceability are updated; no task-local blocker remains.
- **AI budget:** 45 minutes.
- **Risks / assumptions / approval:** assumes local-first remains preferred; requires Product Owner and Security approval.

### AWM-002 — Retention and history actions

[Current card](tasks/AWM-002.md) · Implementation scope and tests

| Field | Value |
|---|---|
| Outcome | Evaluate record retention and the eligibility of scoped deletion and sanitized export. |
| Type and owner | IMPLEMENTATION · kotlin_developer · 45 minutes |
| Traceability | PD-03, BR-017, BR-018, AC-005, AC-011, AC-012, NFR-04 and [dossier §27](product-discovery-input.md#27-separately-authorized-retention-policy) |
| Prerequisites | PD-03 approved. Independent of the project access implementation. |
| Worktree | Paused at `cc73a76` on `task/AWM-002`. Checkout released with GATE-002 open. |
| Ownership | `access/domain/RetentionPolicy.kt` and `RetentionPolicyTest.kt` in the Kotlin source sets. |
| Constraints | Existing Kotlin and JDK 25 toolchain and JUnit. No new dependencies, storage, transport, migrations or actual deletions. |

Use a pure domain policy with fixed instants. First prove that a deny-all baseline fails one nanosecond before the history cutoff. Implement only the approved rules, consolidate cutoff comparisons and rerun. Keep adapter and integration work separate.

- Keep active history until explicitly deleted. Expire completed history at 30 elapsed days and minimal audit at 90 elapsed days. Test the instant before, at and after each cutoff.
- Retire spool entries at acknowledgement, scope deletion or exactly 24 hours after enqueue, whichever happens first.
- Reject unauthorized, mismatched, expired and deleted history actions. Require scope-specific confirmation for early deletion and a successful sanitization result for export.
- Keep audit independent of history deletion. No policy call may modify stored data.

```bash
./gradlew test --tests '*RetentionPolicyTest'
./gradlew assemble
./gradlew test
./gradlew check
./gradlew archTest
./gradlew koverVerify
./gradlew detekt
./gradlew dependencyCheckAnalyze
```

Completion requires RED, GREEN and refactor evidence, applicable gates including 95% coverage and architecture checks, independent reviews and Product Owner acceptance. Keep validation blocked if the context test or missing foundation tasks prevent these checks.

#### Completed decision — Prepare retention, deletion, and export decision

[AWM-002 · OQ-03 · Retention and deletion](../architecture/decisions/AWM-002-retention.md) was approved on 2026-12-28.

- **Outcome:** decision brief with retention classes, durations, deletion/export semantics, audit retention, backup interaction, and recommendation.
- **Traceability:** OQ-03; BR-018; AC-005; AC-012; NFR-04.
- **Dependencies / parallelization:** none; parallel with other decision briefs.
- **Owner / scope:** Product Owner with Security; documentation only.
- **Technology and architecture constraints:** PostgreSQL/Flyway baseline; no destructive migration or retention job implementation.
- **Design patterns:** none.
- **RED validation:** `rg -n 'OQ-03' docs/stories/product-discovery-input.md` shows the unresolved decision.
- **Commands:** `rg -n 'OQ-03|retention|deletion|export' docs/stories docs/architecture/decisions`; `git diff --check -- docs`.
- **Acceptance criteria:** every retained data category has owner, period, deletion/export rule, audit behavior, and approval status.
- **Definition of Done:** acceptance criteria and listed commands pass; evidence and traceability are updated; no task-local blocker remains.
- **AI budget:** 45 minutes.
- **Risks / assumptions / approval:** legal requirements are unknown; requires Product Owner and Security approval.

### AWM-003 — Executable reference workload

[Current card](tasks/AWM-003.md) · Implementation scope and tests

| Field | Value |
|---|---|
| Outcome | Reproduce and score the approved benchmark from synthetic input without a running application. |
| Type and owner | IMPLEMENTATION · kotlin_developer · 60 minutes |
| Traceability | PD-04, PD-07, SM-01 through SM-05, BR-002, BR-004, BR-006, AC-005, NFR-01 through NFR-03 and [dossier §28](product-discovery-input.md#28-separately-authorized-reference-workload) |
| Prerequisites | PD-04 and AWM-006 decision approved. Independent of the two policy implementations. |
| Worktree | Paused at `8cd7911` on `task/AWM-003`. Worktree released for AWM-005. |
| Scope | The Kotlin test package `benchmark` only. Existing Kotlin, JDK 25, Jackson and JUnit versions from Gradle. No production, dependency or build changes. |

Use plain fixture values and pure scoring functions. First demonstrate that an empty plan fails the 7,200-event assertion. Implement the profile, exercise the scorer with boundary and invalid observations, then simplify shared generation and checks. Keep integration with ingestion, subscribers and PostgreSQL for later work.

- Verify 100,000 seed events and three distinct 600-second trials, including project split, identifiers, terminal evidence, timing, burst boundaries and serialized sizes.
- Require complete admission, per-subscriber latency, correlation accuracy, isolation, duplicate detection and all 1,003 evidence-bearing executions. Exercise failures as well as passing synthetic observations.
- Exercise duplicate submission, lost acknowledgement, reordering, disconnect and replay, cursor expiry, revocation, deletion and a queued producer. Verify missed IDs and continuing traffic.

```bash
./gradlew test --tests '*ReferenceWorkloadTest'
./gradlew assemble
./gradlew test
./gradlew check
./gradlew koverVerify
./gradlew detekt
./gradlew dependencyCheckAnalyze
```

Completion requires RED, GREEN and refactor evidence, applicable mandatory gates, independent reviews and Product Owner acceptance. Keep unavailable checks visible. The tests validate the fixture and scoring rules only. No live performance target can be certified by synthetic timings.

#### Completed decision — Define the MVP reference workload

[AWM-003 · OQ-04 · Reference workload](../architecture/decisions/AWM-003-reference-workload.md) was approved on 2026-12-28.

- **Outcome:** measurable reference workload covering event rate/burst, payload size, concurrent executions/subscribers, database history, and test environment.
- **Traceability:** OQ-04; SM-01–SM-05; NFR-01–NFR-03.
- **Dependencies / parallelization:** none; parallel with other decision briefs.
- **Owner / scope:** Product Owner with Engineering; documentation and reproducible fixture specification only.
- **Technology and architecture constraints:** maximum three workflow tasks does not automatically define event/subscriber load.
- **Design patterns:** none.
- **RED validation:** `rg -n 'OQ-04' docs/stories/product-discovery-input.md` shows no approved workload.
- **Commands:** `rg -n 'OQ-04|reference workload|event rate|payload' docs/stories docs/architecture/decisions`; `git diff --check -- docs`.
- **Acceptance criteria:** workload has numeric inputs, measurement environment, success thresholds, and Product Owner approval status.
- **Definition of Done:** acceptance criteria and listed commands pass; evidence and traceability are updated; no task-local blocker remains.
- **AI budget:** 45 minutes.
- **Risks / assumptions / approval:** requires baseline assumptions because production measurements do not exist; Product Owner approval required.

### AWM-004 — Sanitize file update metadata

[Current card](tasks/AWM-004.md) · [Dossier §29](product-discovery-input.md#29-separately-authorized-metadata-sanitizer) · [Fixture catalog](../architecture/decisions/AWM-004-sensitive-data.md#synthetic-fixture-catalog)

| Field | Value |
|---|---|
| Outcome | An authorized caller receives only validated file update metadata or a fixed, safe rejection. |
| Type and owner | IMPLEMENTATION · kotlin_developer · 60 minutes |
| Traceability | PD-06, OQ-06, BR-014 through BR-017, AC-006, AC-011, SM-06 and NFR-06 |
| Dependencies | Approved policy and standalone scope. Use synthetic scope inputs independently of the unmerged access policy. |
| Isolation | Reserve `task/AWM-004` and `../ai-workflow-monitor-awm-004` through the allocator only when capacity permits. Other worktrees remain untouched. |
| Ownership | `intake/domain/MetadataSanitizer.kt` and `intake/domain/MetadataSanitizerTest.kt` in the existing Kotlin main and test source sets. |
| Constraints | Kotlin, JDK 25 and existing JUnit support. No new dependencies, build changes, raw provider DTOs, live integrations or data changes. |

Start RED with a valid synthetic file update carrying an unknown extension and an unsafe optional field. Assert exact equality with the expected safe record, including the zero count. Confirm the failure before implementing the allow-list. Add rejection and safe-control tests before each behavior. Refactor validation and summary construction with the full fixture suite green.

| Cases | Required observations |
|---|---|
| F01, F09 | Preserve authorized references, actor, time, operation and status. Check the fixed summary, zero versus absent count and a valid identifier containing KEY. |
| F02–F05 | Discard unknown and excluded content even in nested inputs. Omit unsafe optional values while retaining the safe result. |
| F06, F07 | Reject unsafe required identifiers, duplicate identity signals, invalid decoding and injected failures with fixed reasons. No partial result or reflected exception. |
| F08 | A mismatched project and revoked replay both yield the same denial with no event. |
| F10 | Revalidate replay input, omit an optional signed link and withhold the result on failed export sanitization. |

Assert exact field sets and record counts as well as zero synthetic marker occurrences in returned values, rendered results and rejection details. Simulate decoder and authorization outcomes in memory. Raw parsing, live sinks, audit, replay transport and export generation are outside this task. A passing unit suite cannot establish end-to-end SM-06 compliance.

Planned commands for the dedicated worktree follow.

```bash
./gradlew test --tests '*MetadataSanitizerTest'
./gradlew assemble
./gradlew test
./gradlew check
./gradlew archTest
./gradlew koverVerify
./gradlew detekt
./gradlew dependencyCheckAnalyze
git diff --check
```

Completion requires RED, GREEN and refactor evidence, passing applicable gates including domain isolation and 95% line coverage, independent quality, architecture and security reviews, and Product Owner acceptance. The application context and planned checks tracked by AWM-008 and AWM-010 through AWM-014 may block validation. Record failures without weakening the policy or checks.

#### Completed decision — Define the sensitive-data policy and fixture suite

[AWM-004 · OQ-06 · Sensitive data and fixtures](../architecture/decisions/AWM-004-sensitive-data.md) was approved on 2026-12-28.

- **Outcome:** approved candidate classification, allow-list, redaction behavior, failure policy, and synthetic secret-fixture catalog.
- **Traceability:** OQ-06; BR-014–BR-017; AC-006; AC-011; SM-06.
- **Dependencies / parallelization:** none; parallel with other decision briefs.
- **Owner / scope:** Security with Product Owner; documentation and non-secret synthetic fixtures only.
- **Technology and architecture constraints:** sanitize before logs/storage/publication; unknown provider fields excluded; no raw prompts, responses, tool output, environment, or file contents.
- **Design patterns:** Strategy remains deferred until more than one real sanitization policy exists.
- **RED validation:** `rg -n 'OQ-06' docs/stories/product-discovery-input.md` shows the missing policy.
- **Commands:** `rg -n 'OQ-06|masking|redaction|fixture' docs/stories docs/security docs/architecture/decisions`; `git diff --check -- docs`.
- **Acceptance criteria:** field classes, allow/deny rules, synthetic fixtures, false-positive policy, failure mode, and approver are documented.
- **Definition of Done:** acceptance criteria and listed commands pass; evidence and traceability are updated; no task-local blocker remains.
- **AI budget:** 60 minutes.
- **Risks / assumptions / approval:** fixture content must never contain real secrets; Security approval required.

### AWM-005 — Filter and page historical executions

[Current card](tasks/AWM-005.md) · [Dossier §30](product-discovery-input.md#30-standalone-historical-execution-queries) · [Approved examples](../architecture/decisions/AWM-005-historical-filters.md#acceptance-examples-for-ac-012)

| Field | Value |
|---|---|
| Outcome | An authorized owner can filter completed attempts and page through a stable result without exposing deleted, expired or unauthorized history. |
| Type and owner | IMPLEMENTATION · kotlin_developer · 60 minutes |
| Traceability | PD-02, PD-03, PD-05, OQ-05, BR-005, BR-006, BR-017, BR-018, AC-012, STORY-009 |
| Prerequisites | Approved access, retention and history decisions. Synthetic trusted inputs allow testing independently of the unmerged policy branches. |
| Isolation | Paused for AWM-006. Branch `task/AWM-005` retained at `bfdde83`. |
| Ownership | `query/domain/HistoryQueryPolicy.kt` and `query/domain/HistoryQueryPolicyTest.kt` under the existing Kotlin main and test package roots. |
| Constraints | Pure Kotlin and JDK time types. No new dependencies, database, HTTP, UI, provider DTOs or build changes. |

Start RED with `matchesCombinedFiltersOnce` using the approved E01–E04 fixture. Assert that A, T1, FAILED, file update and HIGH return exactly E01 despite two HIGH findings. Verify the expected failure, implement the smallest matching rule and add each subsequent case test-first. Refactor eligibility checks, ordering and snapshot traversal with the suite green.

| Scenario | Expected result |
|---|---|
| Exact and combined filters | Direct execution E02 returns only E02. Verify each of the seven filters, OR within a selection and AND across filters. Missing severity never satisfies HIGH. Separate attempts cannot supply each other's matches. |
| Empty and cleared selections | A with SUCCEEDED and HIGH yields a valid empty result retaining selections. Clearing filters within A returns E03, E01, E02. Unauthorized E04 contributes no row or metadata. |
| Time and ties | With a one-row test cap, UTC [12:00, 12:05) returns E01 then E02. E03 is excluded. Test open bounds, equal and reversed intervals, tied completions and distinct retries. |
| Snapshot stability | Insert a matching 12:03 completion after page one. It appears only on refresh. Pages never exceed the supplied cap or repeat a returned identity. |
| Live eligibility | Delete E02 or reach its exact retention cutoff between pages. Skip it and preserve remaining eligible rows. Revoke project access and return a generic denial without names, counts or continuation. |
| Continuation isolation | Unknown, expired or mismatched caller, scope, query or ordering requires restart when access is otherwise valid. A continuation grants no authority. |

Planned commands for the dedicated worktree follow.

```bash
./gradlew test --tests '*HistoryQueryPolicyTest.matchesCombinedFiltersOnce'
./gradlew test --tests '*HistoryQueryPolicyTest'
./gradlew assemble
./gradlew test
./gradlew check
./gradlew archTest
./gradlew koverVerify
./gradlew detekt
./gradlew dependencyCheckAnalyze
git diff --check
```

Completion requires RED, GREEN and refactor evidence, passing applicable gates including domain isolation and 95% line coverage, independent quality, architecture and security reviews, and Product Owner acceptance. The application context and planned checks tracked by AWM-008 and AWM-010 through AWM-014 may block validation. Unit results cannot establish production performance or end-to-end AC-012.

#### Completed decision — Select mandatory historical filters

[AWM-005 · OQ-05 · Historical filters](../architecture/decisions/AWM-005-historical-filters.md) was approved on 2026-12-28.

- **Outcome:** prioritized first-release filter/sort set for historical execution analysis.
- **Traceability:** OQ-05; AC-012; STORY-009.
- **Dependencies / parallelization:** AWM-002; otherwise independent of AWM-006 and AWM-007.
- **Owner / scope:** Product Owner; story/decision documentation only.
- **Technology and architecture constraints:** filters must support bounded pagination and approved retention.
- **Design patterns:** none.
- **RED validation:** `rg -n 'OQ-05' docs/stories/product-discovery-input.md` returns a match.
- **Commands:** `rg -n 'OQ-05|historical filter|sort' docs/stories docs/architecture/decisions`; `git diff --check -- docs`.
- **Acceptance criteria:** must/should/could filters, default sort, empty-result behavior, and acceptance examples are approved.
- **Definition of Done:** acceptance criteria and listed commands pass; evidence and traceability are updated; no task-local blocker remains.
- **AI budget:** 30 minutes.
- **Risks / assumptions / approval:** query cost depends on AWM-003; Product Owner approval required.

### AWM-006 — Recover missed events

[Card](tasks/AWM-006.md) · [Dossier §31](product-discovery-input.md#31-standalone-reconnect-recovery) · [Approved examples](../architecture/decisions/AWM-006-reconnect-recovery.md#acceptance-examples-for-ac-005)

| Field | Value |
|---|---|
| Outcome | A reconnecting subscriber recovers eligible events once in stream order, with an explicit fallback or gap when necessary. |
| Type and owner | IMPLEMENTATION · kotlin_developer · 60 minutes |
| Traceability | PD-02, PD-03, PD-04, PD-07, OQ-07, STORY-004, AC-005, BR-001 through BR-006, BR-017, BR-018, SM-02 and SM-04 |
| Prerequisites | Approved access, retention and reference workload decisions. Independent of other implementation branches. |
| Isolation | Paused for AWM-008. Branch `task/AWM-006` retained at `f5be24b`. |
| Ownership | `query/domain/ReconnectRecoveryPolicy.kt` and `query/domain/ReconnectRecoveryPolicyTest.kt` in the Kotlin main and test roots. |
| Constraints | Existing Kotlin, JDK time types and Kotlin/JUnit tests. No new dependency, storage, transport or provider adapter. |

Start RED with a checkpoint at 40 exactly 15 minutes old and a high-water mark of 42. Assert replay starts at the applied position without advancing it. Add each subsequent case test-first. Refactor transition and validation logic under the focused suite.

| Scenario | Expected observation |
|---|---|
| Window | Replay at 899,999 and 900,000 milliseconds. Use bounded history at 900,001 milliseconds, two days, a missing checkpoint or overflow. |
| Continuity | Repeat 41 after interruption, then apply 42 in acceptance order. An unexplained missing 41 prevents progress. A failed application retries from verified progress. |
| Overlap | Suppress scoped duplicates across batches, including live overlap. Fetch 43 beyond the original boundary only on a subsequent pass. Never renew a stale position on idle. |
| History | Reconcile active and retained records. Preserve an anonymous gap for unavailable history, deletion or exact 30-day expiry. Show recovery until caught up. |
| Authorization | Invalid, mismatched and revoked access, including mid-replay, stop disclosure. Recheck fresh grants before delivery. |
| Reference interruption | Recover all 100 synthetic missed identities once for subscriber five across three streams. Other subscribers retain independent progress. |

Planned commands in the isolated checkout follow.

```bash
./gradlew test --tests '*ReconnectRecoveryPolicyTest.replaysAtExactlyFifteenMinutes'
./gradlew test --tests '*ReconnectRecoveryPolicyTest'
./gradlew assemble
./gradlew test
./gradlew check
./gradlew archTest
./gradlew koverVerify
./gradlew detekt
./gradlew dependencyCheckAnalyze
git diff --check
```

Completion requires RED, GREEN and refactor evidence, passing mandatory checks including architecture and 95% line coverage, independent quality, architecture and security reviews, and Product Owner acceptance. The application context and tooling tracked by AWM-008 and AWM-010 through AWM-014 may block validation.

#### Completed decision — Select reconnect recovery behavior

[AWM-006 · OQ-07 · Reconnect recovery](../architecture/decisions/AWM-006-reconnect-recovery.md) was approved on 2026-12-28.

- **Outcome:** approved recovery window, cursor semantics, expired-cursor behavior, and candidate transport constraints.
- **Traceability:** OQ-07; AC-005; STORY-004.
- **Dependencies / parallelization:** AWM-003; may run parallel with AWM-005 and AWM-007.
- **Owner / scope:** Product Owner with Engineering; documentation only.
- **Technology and architecture constraints:** compare SSE native resume semantics with WebSocket custom cursor recovery; no protocol implementation.
- **Design patterns:** Observer/publish-subscribe is retained; transport remains an adapter.
- **RED validation:** `rg -n 'OQ-07' docs/stories/product-discovery-input.md` returns a match.
- **Commands:** `rg -n 'OQ-07|recovery window|resume cursor|SSE|WebSocket' docs/stories docs/architecture/decisions`; `git diff --check -- docs`.
- **Acceptance criteria:** recovery window, ordering, overflow, reconnect, expiration, and user-visible outcomes are approved.
- **Definition of Done:** acceptance criteria and listed commands pass; evidence and traceability are updated; no task-local blocker remains.
- **AI budget:** 45 minutes.
- **Risks / assumptions / approval:** bidirectional requirements may change the choice; Product Owner approval required.

### AWM-007 — Decide monitoring-delivery health visibility

- **Outcome:** approved user-visible behavior for collector, spool, projection, and live-delivery degradation.
- **Traceability:** OQ-08; AC-009; NFR-02.
- **Dependencies / parallelization:** none; parallel with AWM-005 and AWM-006.
- **Owner / scope:** Product Owner with Engineering; documentation only.
- **Technology and architecture constraints:** health state cannot expose secrets or incorrectly mark workflow delivery failed.
- **Design patterns:** none.
- **RED validation:** `rg -n 'OQ-08' docs/stories/product-discovery-input.md` returns a match.
- **Commands:** `rg -n 'OQ-08|delivery health|spool|projection lag' docs/stories docs/architecture/decisions`; `git diff --check -- docs`.
- **Acceptance criteria:** degraded, unavailable, recovering, overflow, and recovered states have approved user outcomes.
- **Definition of Done:** acceptance criteria and listed commands pass; evidence and traceability are updated; no task-local blocker remains.
- **AI budget:** 30 minutes.
- **Risks / assumptions / approval:** depends on product vocabulary; Product Owner approval required.

## 3. Engineering foundation work items

### Foundation gate prerequisites

The owner approved POLICY-008 on 2026-12-29. [AWM-008 test evidence](../reports/AWM-008/context-20261229T152218Z/gate-result.md) verifies the isolated test commit `d3a9e21f07ed1925368114cd4f614dd8e6de1f8b`. This approval covers AWM-011 through AWM-014. On 2026-12-30 the owner accepted the AWM-008 context fix for AWM-010 under POLICY-010. Under POLICY-009 on 2026-12-30 the owner also approved this same baseline for AWM-009. The outstanding automated checks on AWM-008 remain open. AWM-013 also requires the version and compatibility evidence from AWM-012. All other dependencies are unchanged.

For AWM-009 through AWM-014, allocate the normal isolated checkout from main. If the context fix is absent, apply only the verified test commit there with `git cherry-pick -x d3a9e21f07ed1925368114cd4f614dd8e6de1f8b`. If equivalent changes are already present, verify them directly. Resolve any conflicts before proceeding. Run `./gradlew test --tests '*AiWorkflowMonitorApplicationTests'` and `./gradlew check` to confirm the baseline. Coordinate shared Gradle files and keep each gate's own RED test and evidence.

This changes eligibility to start gate setup only. All mandatory gates, including 95% line coverage, static analysis and dependency scanning, independent reviews and Product Owner acceptance still apply. Revalidate on the combined candidate before closing any affected task.

### AWM-008 — Make the application context test database-independent

- **Outcome:** the context-load test starts deterministically without requiring an unconfigured external R2DBC URL.
- **Traceability:** refinement Section 3; workflow unit-test gate prerequisite.
- **Dependencies / parallelization:** none. The [foundation gate prerequisites](#foundation-gate-prerequisites) distinguish baseline readiness from acceptance.
- **Owner / scope:** Kotlin/test engineer; test configuration and `AiWorkflowMonitorApplicationTests` only.
- **Technology and architecture constraints:** Spring Boot Test; no production persistence behavior or hidden production defaults.
- **Design patterns:** none; test configuration only.
- **RED test:** existing `contextLoads()` fails with “Failed to determine a suitable R2DBC Connection URL”.
- **Commands:** `./gradlew test --tests '*AiWorkflowMonitorApplicationTests'`; `./gradlew test`.
- **Acceptance criteria:** focused and full unit-test tasks pass without a developer database; failure cause is not suppressed by removing meaningful configuration.
- **Definition of Done:** acceptance criteria and listed commands pass; evidence and traceability are updated; no task-local blocker remains.
- **AI budget:** 60 minutes.
- **Risks / assumptions / approval:** exact test slice may differ under Spring Boot 4.2; no human approval unless production configuration changes.

### AWM-009 — Add PostgreSQL integration-test source set

- **Outcome:** `integrationTest` executes a minimal PostgreSQL Testcontainers/R2DBC connectivity test independently from unit tests.
- **Traceability:** refinement Section 15; workflow integration gate.
- **Dependencies / parallelization:** Use the [owner-accepted AWM-008 test commit](#foundation-gate-prerequisites) under POLICY-009. Coordinate shared Gradle files with the other foundation gates.
- **Owner / scope:** integration-test engineer; Gradle test configuration and integration-test sources.
- **Technology and architecture constraints:** Spring Boot Test, WebTestClient where needed, Testcontainers PostgreSQL managed by the Spring Boot dependency set. POLICY-009 authorizes the integration-only module, disposable containers and the existing Docker group for the test process.
- **Design patterns:** none; infrastructure test harness.
- **RED test:** `./gradlew integrationTest` initially fails because the task/source set does not exist.
- **Commands:** `./gradlew integrationTest`; `./gradlew test integrationTest`.
- **Acceptance criteria:** task exists, starts PostgreSQL, proves connectivity, emits JUnit XML, and does not run as part of the focused unit-test task.
- **Definition of Done:** acceptance criteria and listed commands pass; evidence and traceability are updated; no task-local blocker remains.
- **AI budget:** 60 minutes.
- **Risks / assumptions / approval:** Docker must be available; otherwise mark environment BLOCKED rather than weakening the test.

### AWM-010 — Add executable hexagonal ArchUnit gate

- **Outcome:** `archTest` enforces initial domain framework isolation and package-cycle rules.
- **Traceability:** refinement Sections 7 and 15; DEC-011.
- **Dependencies / parallelization:** Owner-accepted [AWM-008 context fix](#foundation-gate-prerequisites) under POLICY-010. Parallel with other foundation gates.
- **Owner / scope:** architecture-test engineer; Gradle architecture test configuration and architecture-test sources.
- **Technology and architecture constraints:** Use `com.tngtech.archunit:archunit-junit6:1.5.1` for the architecture test suite only (ARCHUNIT-010). Rules target real packages and production classes only.
- **Design patterns:** none; executable architecture policy.
- **RED test:** `./gradlew archTest` initially fails because the task/rules do not exist; a representative forbidden dependency must be caught during development.
- **Commands:** `./gradlew archTest`; `./gradlew test archTest`.
- **Acceptance criteria:** rule fails for a temporary representative violation, passes after removal, and has no broad empty-rule allowance.
- **Definition of Done:** acceptance criteria and listed commands pass; evidence and traceability are updated; no task-local blocker remains.
- **AI budget:** 60 minutes.
- **Risks / assumptions / approval:** package layout may not yet contain a domain package; scope rules narrowly and avoid false confidence.

### AWM-011 — Configure the 95% Kotlin coverage gate

- **Outcome:** `koverVerify` deterministically enforces 95% line coverage and publishes XML/HTML reports.
- **Traceability:** DEC-004; workflow coverage gate.
- **Dependencies / parallelization:** Verified AWM-008 test baseline. Coordinate Gradle changes with other gate owners. See [foundation gate prerequisites](#foundation-gate-prerequisites).
- **Owner / scope:** Build and test engineer. Configure coverage in `build.gradle.kts` and run the real entry point through the existing offline Spring context test (MAIN-011, approved 2026-12-29). Keep every assertion and production source unchanged.
- **Technology and architecture constraints:** Kover `0.9.11`; exclusions explicit and limited to approved generated code.
- **Design patterns:** none.
- **RED test:** `./gradlew koverVerify` initially fails because the task/plugin is absent.
- **Commands:** `./gradlew test koverVerify`; `test -f build/reports/kover/report.xml`.
- **Acceptance criteria:** threshold is 95, reports exist, and difficult production code is not excluded merely to pass.
- **Definition of Done:** acceptance criteria and listed commands pass; evidence and traceability are updated; no task-local blocker remains.
- **AI budget:** 45 minutes.
- **Risks / assumptions / approval:** initial shell code may trivially satisfy coverage; the gate still must cover future production sources.

### AWM-012 — Spike Detekt compatibility on Kotlin 2.4.21/JDK 25

- **Outcome:** evidence-backed recommendation for an exact Detekt version and configuration path.
- **Traceability:** workflow static-analysis gate; refinement Section 23.
- **Dependencies / parallelization:** Verified AWM-008 test baseline. Isolate the compatibility spike from other build changes. See [foundation gate prerequisites](#foundation-gate-prerequisites).
- **Owner / scope:** build engineer; disposable branch/worktree, build files, and `build/ai-workflow/` evidence only.
- **Technology and architecture constraints:** compare stable `1.23.8` with the compatible Detekt 2.x candidate; do not retain both.
- **Design patterns:** none.
- **RED validation:** current `./gradlew detekt` fails because no task exists.
- **Commands:** `./gradlew detekt`; `./gradlew help --task detekt`; capture plugin/Kotlin/JDK compatibility output.
- **Acceptance criteria:** one version is recommended with reproducible commands, known limitations, and a rollback option; no production behavior is changed.
- **Definition of Done:** acceptance criteria and listed commands pass; evidence and traceability are updated; no task-local blocker remains.
- **AI budget:** 45 minutes.
- **Risks / assumptions / approval:** Detekt 2.x is currently alpha; unresolved compatibility yields BLOCKED rather than a guessed pin.

### AWM-013 — Configure the selected Detekt gate

- **Outcome:** `detekt` runs reproducibly and fails on configured blocking severity without a blanket baseline.
- **Traceability:** AWM-012; workflow static-analysis gate.
- **Dependencies / parallelization:** Verified AWM-008 test baseline and the AWM-012 compatibility result. Coordinate shared build files. See [foundation gate prerequisites](#foundation-gate-prerequisites).
- **Owner / scope:** build engineer; Gradle and Detekt configuration only.
- **Technology and architecture constraints:** Use `dev.detekt` version `2.0.0-alpha.8` from the [AWM-012 compatibility report](../reports/AWM-012/detekt-20261229T161647Z/compatibility.md). Confirm compatibility with Kotlin 2.4.21 and JDK 25. Address the two existing `PackageNaming` findings within approved scope.
- **Design patterns:** none.
- **RED test:** introduce a disposable known violation and confirm `detekt` fails before removing it.
- **Commands:** `./gradlew detekt`; `./gradlew check`.
- **Acceptance criteria:** deterministic reports exist, a representative violation is detected, and `check` includes the gate.
- **Definition of Done:** acceptance criteria and listed commands pass; evidence and traceability are updated; no task-local blocker remains.
- **AI budget:** 60 minutes.
- **Risks / assumptions / approval:** false positives require narrow rule configuration, not mass suppression.

### AWM-014 — Configure dependency vulnerability scanning

- **Outcome:** `dependencyCheckAnalyze` reports all findings in machine-readable form and fails for any dependency vulnerability with CVSS ≥ 7.0 (CVSS-014, approved 2026-12-29).
- **Traceability:** workflow security gate; AC-011.
- **Dependencies / parallelization:** Verified AWM-008 test baseline. Coordinate security plugin changes with other build work. See [foundation gate prerequisites](#foundation-gate-prerequisites).
- **Owner / scope:** Security and build engineer. CORRECTION-014 authorizes a repository-local Gitleaks gate, tests, sanitized evidence and investigation of the eight blocking CVE IDs. No global installation or hooks. Dependency changes and exceptions require separate approval.
- **Technology and architecture constraints:** OWASP Dependency-Check `13.1.0`; secrets are not committed; network/cache failure is BLOCKED.
- **REMEDIATE-014 (2026-12-29):** Replace Springdoc WebFlux UI with the API-only starter at 3.2.1. Retain the OpenAPI document. Defer the interactive UI until a patched version is verified. Record four expiring exceptions only for the [verified matches](../reports/AWM-014/remediation-20261229T204909Z/applicability.md). Limit the two Detekt exceptions to the verified Kotlin 2.5.0 artifacts on JDK 25. All exceptions expire at 2027-01-28T00:00:00Z.
- **Required negative controls:** Keep CVE-2022-3171, CVE-2020-9493 and CVE-2022-23307 blocking until patched. Do not waive the build failure. Verify the approved selectors, expiry and reports.
- **Design patterns:** none.
- **RED validation:** The initial dependency task was absent. For the correction, verify the missing secret report and use a disposable synthetic secret as a negative control.
- **Commands:** `./gradlew dependencyCheckAnalyze`; verify both reports and run `./gradlew secretScan` independently.
- **Acceptance criteria:** verify a report is generated, 6.9 stays below the threshold and 7.0 fails. Suppressions require justification and expiry. Treat an unavailable feed or scanner as BLOCKED. Pin and verify Gitleaks by checksum. Require a separate secret-scan report, fail on synthetic leaks and persist no matched content.
- **Definition of Done:** acceptance criteria and listed commands pass; evidence and traceability are updated; no task-local blocker remains.
- **AI budget:** 45 minutes.
- **Risks / assumptions / approval:** vulnerability feeds may require network or API configuration; policy exception requires Security approval.

### AWM-015 — Configure OpenAPI syntax validation

- **Outcome:** `openapiValidate` validates source-controlled OpenAPI documents without generating production controllers.
- **Traceability:** contract-first policy; workflow OpenAPI gate.
- **Dependencies / parallelization:** AWM-008; parallel with other foundation gates.
- **Owner / scope:** OpenAPI/build engineer; Gradle configuration and a minimal test contract fixture.
- **Technology and architecture constraints:** OpenAPI Generator plugin `7.28.0`; authoritative files remain under `docs/contracts/`.
- **Design patterns:** Published Language/Open Host Service at the contract boundary; no generated-domain model.
- **RED test:** invalid fixture fails validation; current task is initially absent.
- **Commands:** `./gradlew openapiValidate`; `./gradlew check` when API contracts exist.
- **Acceptance criteria:** valid fixture passes, invalid fixture fails, task is documented, and production source generation is disabled unless separately approved.
- **Definition of Done:** acceptance criteria and listed commands pass; evidence and traceability are updated; no task-local blocker remains.
- **AI budget:** 45 minutes.
- **Risks / assumptions / approval:** compatibility diff is a separate capability; breaking contract requires human approval.

### AWM-016 — Add Flyway migration verification

- **Outcome:** `migrationTest` applies all migrations to a fresh PostgreSQL container and reports success/failure.
- **Traceability:** refinement Sections 10 and 17; workflow migration gate.
- **Dependencies / parallelization:** AWM-009; may run parallel with AWM-013–AWM-015 after its dependency.
- **Owner / scope:** database/integration-test engineer; migration-test sources and Gradle task only.
- **Technology and architecture constraints:** Flyway, JDBC migration driver, PostgreSQL Testcontainers; runtime persistence remains R2DBC.
- **Design patterns:** none.
- **RED test:** current `migrationTest` task is absent; a deliberately invalid disposable migration must be detected during development.
- **Commands:** `./gradlew migrationTest`; `./gradlew integrationTest migrationTest`.
- **Acceptance criteria:** clean-database migration passes, invalid migration is detected, and reports are retained.
- **Definition of Done:** acceptance criteria and listed commands pass; evidence and traceability are updated; no task-local blocker remains.
- **AI budget:** 60 minutes.
- **Risks / assumptions / approval:** no destructive migration is added; destructive behavior requires human approval.

### AWM-017 — Wire the complete deterministic `check` lifecycle

- **Outcome:** one documented aggregate command invokes all configured mandatory gates without silently skipping unavailable applicable gates.
- **Traceability:** Definition of Ready/Done; deterministic workflow policy.
- **Dependencies / parallelization:** AWM-009 through AWM-016; sequential integration task.
- **Owner / scope:** checkers/build engineer; Gradle lifecycle wiring and workflow documentation.
- **Technology and architecture constraints:** existing Gradle wrapper; no custom replacement for tool exit codes.
- **Design patterns:** explicit gate pipeline; Chain of Responsibility is not introduced unless configurable handler behavior becomes necessary.
- **RED test:** `./gradlew check` currently does not execute all declared workflow gates.
- **Commands:** `./gradlew check`; `python3 .ai-workflow/scripts/validate_workflow.py`.
- **Acceptance criteria:** task graph includes applicable gates, reports are discoverable, and unavailable mandatory tools produce BLOCKED workflow evidence.
- **Definition of Done:** acceptance criteria and listed commands pass; evidence and traceability are updated; no task-local blocker remains.
- **AI budget:** 45 minutes.
- **Risks / assumptions / approval:** aggregate runtime may exceed one hour even though configuration work does not; execution timeout is operational evidence, not a reason to skip gates.

## 4. Story refinement work items

These tasks produce implementation-ready refinements; they do not implement product behavior. Each output must replace the corresponding refinement task with smaller implementation work items that use the mandatory template.

### AWM-018 — Refine monitoring context foundation

- **Outcome:** approved STORY-001 refinement with contract impact, architecture, and implementation tasks each at most 60 minutes.
- **Traceability:** STORY-001; EP-01/EP-02; AC-001; BR-005–BR-007.
- **Dependencies / parallelization:** approved AWM-001 through AWM-004; sequential before AWM-019.
- **Owner / scope:** technical refiner; `docs/kanban/STORY-001.md`, related ADR proposals, and contract plan only.
- **Technology and architecture constraints:** Kotlin/Spring Boot/PostgreSQL baseline; Catalog bounded context; hexagonal ports/adapters.
- **Design patterns:** Repository only for confirmed roots; Factory only for invariant-bearing creation; record `none` where CRUD behavior needs no pattern.
- **RED validation:** required story-level refinement file and task graph do not exist.
- **Commands:** `test -f docs/kanban/STORY-001.md`; `rg -n 'AI execution budget|RED|Definition of Done' docs/kanban/STORY-001.md`; `git diff --check -- docs`.
- **Acceptance criteria:** all STORY-001 rules/criteria are allocated, OpenAPI status is explicit, and every implementation item satisfies the 60-minute policy.
- **Definition of Done:** acceptance criteria and listed commands pass; evidence and traceability are updated; no task-local blocker remains.
- **AI budget:** 60 minutes.
- **Risks / assumptions / approval:** blocks if access/identity behavior remains ambiguous; Product Owner approves story scope.

### AWM-019 — Refine reliable event intake and Codex adapter

- **Outcome:** approved STORY-002 refinement with normalized event contract and one-hour implementation tasks.
- **Traceability:** STORY-002; EP-04; BR-001–BR-004/BR-020; AC-003/AC-004.
- **Dependencies / parallelization:** AWM-018 plus approved AWM-003/AWM-004; sequential before AWM-020/AWM-023.
- **Owner / scope:** technical refiner with OpenAPI and architecture roles; documentation/contracts only.
- **Technology and architecture constraints:** WebFlux/coroutines, PostgreSQL/R2DBC, Codex hook ACL, bounded JSONL spool, durable acceptance/publication intent.
- **Design patterns:** Adapter/ACL, Factory, Repository, Observer; full event sourcing rejected unless separately approved.
- **RED validation:** STORY-002 contract and refinement are absent.
- **Commands:** validate the future OpenAPI/JSON schemas with `./gradlew openapiValidate`; run documentation checks.
- **Acceptance criteria:** identity scope, ordering, duplicate/conflict, batch, rejection, spool, and security semantics are testable; all implementation tasks are at most 60 minutes.
- **Definition of Done:** acceptance criteria and listed commands pass; evidence and traceability are updated; no task-local blocker remains.
- **AI budget:** 60 minutes.
- **Risks / assumptions / approval:** event taxonomy may require Product Owner approval; breaking contract approval applies.

### AWM-020 — Refine execution and agent lifecycle monitoring

- **Outcome:** approved STORY-003 refinement with lifecycle/topology model and one-hour tasks.
- **Traceability:** STORY-003; EP-02/EP-03; BR-005–BR-008/BR-019; AC-002/AC-014.
- **Dependencies / parallelization:** AWM-019; parallel with AWM-023 only after the shared event contract freezes.
- **Owner / scope:** technical refiner with architecture role; refinement and ADR proposals only.
- **Technology and architecture constraints:** Execution Monitoring bounded context, immutable facts, rebuildable projections, coroutine application services.
- **Design patterns:** transition policy first; State classes only if proven necessary; Observer for projections.
- **RED validation:** lifecycle transition matrix and story refinement do not exist.
- **Commands:** documentation/contract validation plus planned `archTest` rule references.
- **Acceptance criteria:** states, topology, incomplete/unknown behavior, out-of-order rules, and tasks are traceable and bounded to 60 minutes.
- **Definition of Done:** acceptance criteria and listed commands pass; evidence and traceability are updated; no task-local blocker remains.
- **AI budget:** 60 minutes.
- **Risks / assumptions / approval:** model may become a God aggregate; architecture approval required for aggregate boundaries.

### AWM-021 — Refine live updates and reconnect recovery

- **Outcome:** approved STORY-004 refinement selecting the live protocol and defining resume/backpressure behavior with one-hour tasks.
- **Traceability:** STORY-004; EP-05; AC-005; SM-01/SM-04.
- **Dependencies / parallelization:** AWM-019, AWM-020, approved AWM-003 and AWM-006.
- **Owner / scope:** technical refiner with OpenAPI/architecture roles; contract and refinement only.
- **Technology and architecture constraints:** compare SSE and WebSocket from accepted requirements; bounded buffers and durable cursor recovery.
- **Design patterns:** Observer/publish-subscribe; transport adapter isolated from application port.
- **RED validation:** no approved recovery contract exists.
- **Commands:** future contract validation with `./gradlew openapiValidate`; documentation checks.
- **Acceptance criteria:** connect, resume, expiration, ordering, overflow, authorization, and latency are specified; implementation tasks are at most 60 minutes.
- **Definition of Done:** acceptance criteria and listed commands pass; evidence and traceability are updated; no task-local blocker remains.
- **AI budget:** 60 minutes.
- **Risks / assumptions / approval:** protocol selection is blocked until AWM-006 approval.

### AWM-022 — Refine operational activity views

- **Outcome:** approved STORY-005 refinement for command, tool, file, error, and retry projections with one-hour tasks.
- **Traceability:** STORY-005; EP-06/EP-08; BR-011/BR-014–BR-016; AC-006/AC-009.
- **Dependencies / parallelization:** AWM-019, AWM-020, approved AWM-004; parallel with AWM-023 when shared schemas are frozen.
- **Owner / scope:** technical refiner with Security; refinement/contracts only.
- **Technology and architecture constraints:** safe summaries, relative paths, no raw command arguments/output or file contents.
- **Design patterns:** read projections; no Visitor/Composite unless a real recursive topology behavior demands them.
- **RED validation:** safe activity schema and story refinement are absent.
- **Commands:** contract/document validation and synthetic secret-fixture checks specified by AWM-004.
- **Acceptance criteria:** allowed fields, redaction, error/retry states, filtering, and one-hour tasks are explicit.
- **Definition of Done:** acceptance criteria and listed commands pass; evidence and traceability are updated; no task-local blocker remains.
- **AI budget:** 60 minutes.
- **Risks / assumptions / approval:** accidental disclosure is blocking; Security approval required.

### AWM-023 — Refine deterministic quality evidence

- **Outcome:** approved STORY-006 refinement distinguishing authored claims from executed tests/gates, with one-hour tasks.
- **Traceability:** STORY-006; EP-07; BR-009; AC-007.
- **Dependencies / parallelization:** AWM-019 and foundation gate contracts; parallel with AWM-020/AWM-022 when schemas are frozen.
- **Owner / scope:** technical refiner with quality role; refinement/contracts only.
- **Technology and architecture constraints:** typed evidence references, actual exit status/artifacts, no copied unbounded raw output.
- **Design patterns:** Adapter for deterministic-tool result translation; Factory for valid evidence creation if invariants justify it.
- **RED validation:** evidence-source distinction and refinement are absent.
- **Commands:** documentation validation and future schema fixtures.
- **Acceptance criteria:** evidence provenance, categories, thresholds, missing evidence, and one-hour implementation tasks are testable.
- **Definition of Done:** acceptance criteria and listed commands pass; evidence and traceability are updated; no task-local blocker remains.
- **AI budget:** 60 minutes.
- **Risks / assumptions / approval:** fabricated evidence is a blocker; quality owner validates semantics.

### AWM-024 — Refine reviews, findings, and correction lifecycle

- **Outcome:** approved STORY-007 refinement with finding transitions and one-hour tasks.
- **Traceability:** STORY-007; EP-07; BR-010; AC-008.
- **Dependencies / parallelization:** AWM-023; sequential before AWM-025.
- **Owner / scope:** technical refiner with quality/security/architecture reviewers; refinement/contracts only.
- **Technology and architecture constraints:** immutable finding identity/severity, retained attempts, explicit revalidation result.
- **Design patterns:** transition policy; State classes deferred until complexity proves need.
- **RED validation:** no accepted finding transition contract exists.
- **Commands:** documentation/contract validation and transition-table completeness check.
- **Acceptance criteria:** transitions, permissions, correction count, dispositions, and one-hour tasks are defined.
- **Definition of Done:** acceptance criteria and listed commands pass; evidence and traceability are updated; no task-local blocker remains.
- **AI budget:** 60 minutes.
- **Risks / assumptions / approval:** risk acceptance remains human-controlled.

### AWM-025 — Refine artifacts and Product Owner acceptance

- **Outcome:** approved STORY-008 refinement separating technical completion from acceptance, with one-hour tasks.
- **Traceability:** STORY-008; EP-10; BR-013; AC-010.
- **Dependencies / parallelization:** AWM-023 and AWM-024; sequential before AWM-026.
- **Owner / scope:** technical refiner with Product Owner; refinement/contracts only.
- **Technology and architecture constraints:** immutable artifact references, independently authorized acceptance command, report reference.
- **Design patterns:** AcceptanceEligibilityPolicy as domain policy; Product Owner decision is not automated.
- **RED validation:** acceptance command/query contract does not exist.
- **Commands:** documentation/contract validation and authorization-example checks.
- **Acceptance criteria:** awaiting/approved/rejected/blocked semantics, authority, evidence, and one-hour tasks are explicit.
- **Definition of Done:** acceptance criteria and listed commands pass; evidence and traceability are updated; no task-local blocker remains.
- **AI budget:** 60 minutes.
- **Risks / assumptions / approval:** implementation must not infer approval; Product Owner owns final behavior.

### AWM-026 — Refine historical execution analysis

- **Outcome:** approved STORY-009 refinement with filters, pagination, retention visibility, indexing evidence, and one-hour tasks.
- **Traceability:** STORY-009; EP-09; BR-018; AC-012.
- **Dependencies / parallelization:** AWM-020, AWM-022–AWM-025, approved AWM-002/AWM-003/AWM-005.
- **Owner / scope:** technical refiner with database/query roles; refinement/contracts and index ADR proposal only.
- **Technology and architecture constraints:** PostgreSQL read projections, bounded pagination, indexes derived from accepted filters/workload.
- **Design patterns:** query projection/CQRS-style separation; Specification only if reusable composable domain filters emerge.
- **RED validation:** accepted query contract and workload-based index evidence are absent.
- **Commands:** future query contract validation and planned Testcontainers explain-plan evidence.
- **Acceptance criteria:** filters, sort, pagination, retention boundary, performance tests, and one-hour tasks are defined.
- **Definition of Done:** acceptance criteria and listed commands pass; evidence and traceability are updated; no task-local blocker remains.
- **AI budget:** 60 minutes.
- **Risks / assumptions / approval:** speculative indexes are prohibited; retention and workload decisions must be approved.

### AWM-027 — Refine optional efficiency metrics

- **Outcome:** approved or explicitly deferred STORY-010 refinement for reliable optional model/token/cost metrics.
- **Traceability:** STORY-010; EP-12; BR-012; AC-013.
- **Dependencies / parallelization:** AWM-026 and provider/privacy evidence; last MVP refinement.
- **Owner / scope:** technical refiner with Product Owner/Security; refinement only.
- **Technology and architecture constraints:** absent metrics remain unknown, not zero; no inferred cost without an approved pricing source.
- **Design patterns:** Adapter for provider-specific metric translation; no analytics framework until query value is proven.
- **RED validation:** provider reliability and privacy approval are absent.
- **Commands:** documentation checks and provider fixture conformance plan.
- **Acceptance criteria:** story is either deferred with reason or has reliable fields, privacy rules, tests, and one-hour tasks.
- **Definition of Done:** acceptance criteria and listed commands pass; evidence and traceability are updated; no task-local blocker remains.
- **AI budget:** 45 minutes.
- **Risks / assumptions / approval:** provider data may be unavailable or unstable; Product Owner and Security approval required.

## 5. Catalog readiness

- Every item has one outcome and a budget of at most 60 minutes.
- Product decisions and story refinements are not falsely represented as implementation.
- RED/GREEN/REFACTOR remains mandatory inside every future implementation work item produced by AWM-018 through AWM-027.
- Maximum parallel execution remains three and requires non-overlapping ownership/worktrees.
- The authoritative cards are `docs/kanban/tasks/AWM-001.md` through `AWM-027.md`; state, blockers, decisions, timestamps, and transitions are maintained by the deterministic Kanban command.
- AWM-001 through AWM-006 have approved answers. STORY-001 still needs bounded scope, acceptance criteria and agreed event semantics.

### AWM-050 — Migrate the existing monitor to bounded-context hexagonal packages

- **Outcome:** The existing Spring application and domain policies use the package layout in [ADR-004](../architecture/decisions/ADR-004-hexagonal-package-structure.md) with behavior preserved.
- **Traceability:** [AWM-050](tasks/AWM-050.md), technical dossier Sections 5, 7 and 15, and the original AWM-001, AWM-002, AWM-004, AWM-005 and AWM-006 policy tests.
- **Dependencies:** Use the integrated ArchUnit gate from AWM-010 and the AWM-013 Detekt configuration. Confirm the current Detekt baseline before moving files. Preserve the AWM-014 findings and all mandatory gates.
- **Owner and isolation:** Kotlin developer on `task/AWM-050` via the repository worktree allocator. Scope covers existing Kotlin source sets, package references and architecture tests, plus any required bootstrap or package-rule configuration.
- **Design:** Package by context using the ADR migration map. Preserve current policy interfaces and thin framework boundaries. Use existing Spring Boot, Kotlin and ArchUnit. No new dependency or design pattern is needed for the moves.
- **RED:** Add the target package assertions and run `./gradlew archTest`. Confirm that the legacy layout fails. Use disposable fixtures to show that domain infrastructure references, application-to-adapter references and package cycles are rejected.
- **GREEN and REFACTOR:** Move the entry point, existing policies and tests. Update the composition root and package selectors. Remove the obsolete Detekt naming allowance. Keep package moves separate from behavior changes so the patch can be reverted cleanly.
- **Verification:** Run `./gradlew assemble test archTest integrationTest detekt check koverVerify` and `./gradlew dependencyCheckAnalyze`. Confirm bootstrap runs the real entry point, OpenAPI JSON remains available, PostgreSQL connectivity passes and production bytecode has no old root. Preserve the existing 95% coverage gate.
- **Acceptance:** Production code uses only packages needed by the first slice. Domain isolation and cycle checks have both positive and negative evidence. Canonical event, API and storage contracts are unchanged. Final acceptance requires the mandatory gates, independent reviews and Product Owner evidence. Open a PR targeting `main` and record it on the card.
- **Budget:** 60 minutes of AI execution for one package migration. Provider changes, new context behavior, boundary APIs, new modules and unrelated security remediation are outside this slice.
