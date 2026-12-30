# Agentic Engineering P0 — One-Hour AI Work Items

| Field | Value |
|---|---|
| Catalog ID | EPIC-002-P0-WI |
| Parent refinement | `docs/kanban/agentic-engineering-improvements.md` |
| Product scope | STORY-011 through STORY-014 |
| Status | APPROVED AND REFINED |
| Tasks | Existing AWM-008, AWM-010, and AWM-011; new AWM-028 through AWM-046 |
| Concurrency | Maximum three independent implementation worktrees |

Every task below owns one observable outcome and keeps RED, GREEN, and REFACTOR together. The 60-minute budget is a sizing guardrail for a prepared AI agent, not a calendar guarantee. A task stops with evidence and is split when its bounded outcome cannot fit.

## 1. Approved technical decisions

### Technology selection

| Concern | Selection | Evidence and trade-off |
|---|---|---|
| Runtime language | Existing Kotlin 2.4.21 on JDK 25 | Preserves the approved repository stack and null-safe domain modeling. Python remains limited to deterministic repository-control scripts. |
| Module boundary | Gradle modules `workflow-contracts` and `workflow-context` | Keeps orchestration capabilities outside the monitoring Spring application while avoiding a new deployable service. A single root package was rejected because it would blur the monitoring boundary. |
| Contract format | JSON Schema Draft 2020-12 with JSON fixtures | Language-neutral, versionable, and suitable for deterministic producer/consumer tests. Handwritten field checks alone were rejected because they drift from published schemas. |
| Schema validator | `com.networknt:json-schema-validator:3.0.9` | Maven Central identifies 3.0.9 as the current artifact; it supports Draft 2020-12, Java 17+, Jackson 3, and Apache-2.0 licensing. It must remain isolated behind a driven port. [Maven Central](https://central.sonatype.com/artifact/com.networknt/json-schema-validator) and [project source](https://github.com/networknt/json-schema-validator). |
| Serialization | Existing Jackson 3 managed by Spring Boot | The selected validator also uses Jackson 3. Direct Jackson tree handling stays in the schema adapter; domain objects do not depend on Jackson. |
| Retrieval | Explicit file references plus bounded `rg --json` and Git commands | Uses available deterministic tools and preserves exact source locations. A custom index and vector RAG were rejected until evaluation proves a gap. |
| Blocking I/O | Kotlin coroutines with `Dispatchers.IO`, timeouts, output bounds, and injected process execution | Keeps application logic coroutine-oriented and prevents unbounded child processes. Reactor is not introduced into the orchestration core. |
| Database | None for P0 orchestration components | P0 state is immutable input/output and evidence. PostgreSQL Testcontainers remains selected for database-dependent integration work under existing AWM-009, but adding persistence here would be premature. |

### Architecture and domain model

- `workflow-contracts` owns versioned schemas, compatibility fixtures, and their deterministic contract tests.
- `workflow-context` owns the Context Management application boundary and depends on `workflow-contracts`, never on the monitoring application.
- The domain uses immutable value objects for execution identity, revision, relative path, digest, artifact identity, classification, and handoff identity.
- `Handoff` is the only P0 aggregate candidate because it owns a small lifecycle and transition invariants. Retrieval manifests and artifact envelopes are immutable values.
- Driving ports represent `RetrieveContext`, `CreateHandoff`, and `AcknowledgeHandoff` use cases.
- Driven ports represent contract validation, Git state, authorized worktree resolution, content sources, hashing, process execution, and time/identity sources.
- Filesystem, Git, ripgrep, Jackson, and NetworkNT types remain in adapters. The monitoring application does not command or persist orchestration state.
- Adapter is justified for Git, ripgrep, filesystem, and schema-library translation. An explicit state-transition policy is used for handoffs; State classes are rejected as unnecessary for the small fixed lifecycle. No repository, factory, or domain service is added without a demonstrated invariant.

## 2. Dependency graph

```mermaid
flowchart TD
    A8[AWM-008 accepted] --> A28[AWM-028 Module boundaries]
    Context[AWM-008 context fix accepted for AWM-010] --> A10[AWM-010 ArchUnit gate]
    Green[AWM-008 verified test baseline] --> A11[AWM-011 Coverage gate]
    Green --> A12[AWM-012 Detekt compatibility]
    A12 --> A13[AWM-013 Detekt gate]
    Green --> A14[AWM-014 Dependency scanning]
    A28 --> A29[AWM-029 Schema harness]
    A29 --> A30[AWM-030 Identity schema]
    A30 --> A31[AWM-031 Artifact schemas]
    A30 --> A32[AWM-032 Retrieval schema]
    A31 --> A33[AWM-033 Handoff schema]
    A32 --> A33
    A10 --> A34[AWM-034 Identity values]
    A30 --> A34
    A31 --> A35[AWM-035 Semantic validation]
    A34 --> A35
    A29 --> A36[AWM-036 Schema adapter]
    A35 --> A36
    A34 --> A37[AWM-037 Worktree path policy]
    A37 --> A38[AWM-038 Git inspection]
    A32 --> A39[AWM-039 Retrieval orchestration]
    A35 --> A39
    A37 --> A39
    A38 --> A39
    A39 --> A40[AWM-040 Direct-file source]
    A39 --> A41[AWM-041 Ripgrep source]
    A36 --> A42[AWM-042 Retrieval verification]
    A38 --> A42
    A40 --> A42
    A41 --> A42
    A33 --> A43[AWM-043 Handoff lifecycle]
    A34 --> A43
    A35 --> A44[AWM-044 Create handoff]
    A36 --> A44
    A43 --> A44
    A38 --> A45[AWM-045 Acknowledge or reject]
    A44 --> A45
    A11 --> A46[AWM-046 End-to-end P0 verification]
    A42 --> A46
    A45 --> A46
```

The [verified AWM-008 test baseline](product-discovery-input-tasks.md#foundation-gate-prerequisites) permits AWM-011, AWM-012 and AWM-014 to start. AWM-013 requires that baseline and AWM-012's compatibility result. The owner accepted the AWM-008 context fix for AWM-010 under POLICY-010. AWM-028 still requires full AWM-008 acceptance. The readiness exception does not waive any acceptance gate.

## 3. Reused foundation tasks

| Task | P0 role |
|---|---|
| AWM-008 | Restore a deterministic green Spring application context without hiding production configuration. |
| AWM-010 | Add executable hexagonal/package-cycle rules before P0 domain code grows. |
| AWM-011 | Enforce the accepted 95% Kotlin line-coverage gate for new production code. |

Existing AWM-009 provides PostgreSQL Testcontainers when a database boundary becomes applicable; it is not a dependency of the P0 in-memory context and handoff slice.

## 4. STORY-012 — Execution identity and artifact contracts

### AWM-028 — Establish isolated workflow contract and context modules

- **Outcome / scope:** register `modules/workflow-contracts` and `modules/workflow-context` in Gradle; define dependency direction without moving the monitoring application. Owns `settings.gradle.kts`, root build wiring, and new module build files only.
- **Traceability / dependencies / parallelization:** STORY-012; ADR-001; depends on AWM-008; sequential predecessor for contract work and parallel with AWM-010/AWM-011.
- **Constraints / pattern:** Kotlin/JDK 25; `workflow-context -> workflow-contracts`; neither module depends on Spring Boot, WebFlux, R2DBC, or the monitoring application. Ports and Adapters boundary; no domain model yet.
- **TDD:** RED `./gradlew projects` and focused module tests cannot resolve both modules; GREEN registers minimal buildable modules; REFACTOR centralizes shared compiler/test configuration without a premature convention plugin.
- **Commands:** `./gradlew projects`; `./gradlew :workflow-contracts:test :workflow-context:test`; `./gradlew test`.
- **Acceptance / DoD / budget:** both modules build independently, dependency direction is explicit, application remains unchanged, real RED/GREEN evidence and docs are retained; 60 minutes.
- **Risk / split trigger / approval:** Gradle source-layout complexity; split only if a convention plugin is proven necessary; approved under ADR-001.

### AWM-029 — Add the JSON Schema contract test harness

- **Outcome / scope:** add NetworkNT 3.0.9 and a reusable Draft 2020-12 fixture runner in `workflow-contracts`; no production orchestration behavior.
- **Traceability / dependencies / parallelization:** STORY-012 AC-2/AC-3; depends on AWM-028; precedes all schemas.
- **Constraints / pattern:** schema-library adapter remains test/contract infrastructure; disable remote schema resolution and optional regex engines unless a fixture requires them. Adapter pattern translates library diagnostics into stable test output.
- **TDD:** RED a deliberately invalid fixture is not evaluated; GREEN runner distinguishes expected-valid and expected-invalid fixtures; REFACTOR produces deterministic sorted errors without exposing instance payloads.
- **Commands:** `./gradlew :workflow-contracts:test --tests '*JsonSchemaContractTest'`; `./gradlew :workflow-contracts:test`.
- **Acceptance / DoD / budget:** dialect is explicit, offline `$ref` resolution is bounded to classpath resources, positive/negative fixture behavior is proven, license/version evidence is recorded; 60 minutes.
- **Risk / split trigger / approval:** Jackson dependency alignment; stop and create a compatibility spike if the managed Jackson graph conflicts; approved dependency is NetworkNT 3.0.9 only.

### AWM-030 — Publish the execution identity schema and fixtures

- **Outcome / scope:** create the Draft 2020-12 execution-identity schema and valid/invalid fixtures under `workflow-contracts`.
- **Traceability / dependencies / parallelization:** STORY-012 AC-2; contract Section 1; depends on AWM-029.
- **Constraints / pattern:** require project, repository, branch, worktree, revision, task, workflow execution, session, attempt, and applicable agent-run identities; reject unknown fields and malformed `AWM-NNN` task IDs.
- **TDD:** RED missing revision and malformed task fixtures incorrectly pass; GREEN schema rejects them and accepts the canonical fixture; REFACTOR shared ID definitions into local `$defs`.
- **Commands:** `./gradlew :workflow-contracts:test --tests '*ExecutionIdentitySchemaTest'`.
- **Acceptance / DoD / budget:** all required identities and negative fixtures are covered, schema has stable `$id`/version, focused and module tests pass with evidence; 45 minutes.
- **Risk / split trigger / approval:** over-constraining provider IDs; keep opaque bounded strings and split if provider-specific semantics emerge; ADR-001 accepted.

### AWM-031 — Publish artifact envelope schemas and fixtures

- **Outcome / scope:** publish a common artifact envelope plus initial type discrimination and compatibility fixtures.
- **Traceability / dependencies / parallelization:** STORY-012 AC-2/AC-3; contract Section 2; depends on AWM-030.
- **Constraints / pattern:** discriminated envelope for approved artifact types, content digest, producer, source references, classification, sanitization, and immutable execution identity; no artifact body duplication.
- **TDD:** RED unknown type, missing digest, and mismatched type payload fixtures pass; GREEN rejects each and accepts canonical versions; REFACTOR common fields through local schema composition.
- **Commands:** `./gradlew :workflow-contracts:test --tests '*ArtifactEnvelopeSchemaTest'`.
- **Acceptance / DoD / budget:** valid, missing, unknown, and incompatible-version cases are deterministic; schema compatibility rule is documented; 60 minutes.
- **Risk / split trigger / approval:** schema composition becoming opaque; split type payload schemas if one task exceeds the budget; ADR-001 accepted.

### AWM-032 — Publish the retrieval manifest schema and fixtures

- **Outcome / scope:** publish the retrieval manifest schema with query purpose, scope, source provenance, digest, locator, freshness, trust, selection reason, and usage state.
- **Traceability / dependencies / parallelization:** STORY-013 AC-4; contract Section 4; depends on AWM-030; parallel with AWM-031.
- **Constraints / pattern:** usage values distinguish measured and unavailable; paths are repository-relative strings pending semantic path validation; retrieved text is never an instruction field.
- **TDD:** RED absolute-path, missing digest, missing trust, and invalid usage-state fixtures pass; GREEN schema rejects them; REFACTOR reusable source-reference definitions.
- **Commands:** `./gradlew :workflow-contracts:test --tests '*RetrievalManifestSchemaTest'`.
- **Acceptance / DoD / budget:** direct and external-source examples validate with freshness and trust metadata; negative fixtures prove required boundaries; 45 minutes.
- **Risk / split trigger / approval:** JSON Schema cannot prove canonical filesystem containment; leave that invariant to AWM-037, not schema regex tricks.

### AWM-033 — Publish the handoff schema and fixtures

- **Outcome / scope:** publish the typed handoff schema and lifecycle fixtures aligned with the existing Markdown template.
- **Traceability / dependencies / parallelization:** STORY-014 AC-3; contract Section 3; depends on AWM-031 and AWM-032.
- **Constraints / pattern:** handoff references artifacts and ownership; it never embeds conversations. Status vocabulary is `CREATED`, `ACKNOWLEDGED`, `REJECTED`, or `COMPLETED`.
- **TDD:** RED missing target role, artifact, exit criteria, or ownership fixtures pass; GREEN rejects them and accepts canonical lifecycle examples; REFACTOR common identity/provenance references.
- **Commands:** `./gradlew :workflow-contracts:test --tests '*HandoffSchemaTest'`.
- **Acceptance / DoD / budget:** schema and Markdown field mapping are complete, incompatible versions fail, focused/module tests pass; 45 minutes.
- **Risk / split trigger / approval:** lifecycle semantics may expand in P1; breaking changes require a new major schema, not silent mutation.

### AWM-034 — Model immutable execution identity value objects

- **Outcome / scope:** implement framework-free Kotlin value objects and `ExecutionIdentity` in `workflow-context`.
- **Traceability / dependencies / parallelization:** STORY-012 AC-2; ADR-001; depends on AWM-010 and AWM-030.
- **Constraints / pattern:** immutable value objects with intention-revealing creation; full Git revision and repository-global `AWM-NNN` validation; no Jackson, Spring, Git, or filesystem imports.
- **TDD:** RED parameterized tests accept blank/invalid identifiers and short revisions; GREEN enforces invariants; REFACTOR shared bounded-string behavior only when duplication is demonstrated.
- **Commands:** `./gradlew :workflow-context:test --tests '*ExecutionIdentityTest'`; `./gradlew archTest`.
- **Acceptance / DoD / budget:** identity equality is value-based, invalid construction fails explicitly, domain imports remain clean, coverage and architecture evidence are retained; 60 minutes.
- **Risk / split trigger / approval:** generic ID abstraction may erase domain meaning; prefer explicit types and split if more than one validation family becomes complex.

### AWM-035 — Define artifact semantic validation policy and port

- **Outcome / scope:** add framework-free artifact references, validation result/reasons, and the driven `ArtifactContractValidator` port plus semantic scope checks.
- **Traceability / dependencies / parallelization:** STORY-012 AC-3; depends on AWM-031 and AWM-034.
- **Constraints / pattern:** schema validation and semantic identity/revision/classification checks are separate. Use an explicit ordered validation pipeline only where order or short-circuit behavior is tested; no generic rules engine.
- **TDD:** RED mismatched task/worktree/revision and unverifiable producer artifacts are accepted; GREEN returns stable rejection reasons; REFACTOR cohesive validators without external library types.
- **Commands:** `./gradlew :workflow-context:test --tests '*ArtifactValidationPolicyTest'`; `./gradlew archTest`.
- **Acceptance / DoD / budget:** every contract rejection category is represented, valid artifacts pass, no sensitive payload enters diagnostics; 60 minutes.
- **Risk / split trigger / approval:** policy explosion; split only a rule with independent state or external I/O.

### AWM-036 — Implement the JSON Schema validation adapter

- **Outcome / scope:** implement the NetworkNT-driven adapter in `workflow-context` and verify it against schemas from `workflow-contracts`.
- **Traceability / dependencies / parallelization:** STORY-012 AC-3; depends on AWM-029 and AWM-035.
- **Constraints / pattern:** Adapter and anticorruption translation; remote `$ref` disabled, supported schema versions allowlisted, errors normalized without instance bodies.
- **TDD:** RED malformed and incompatible artifacts bypass the port; GREEN adapter produces stable domain rejection reasons; REFACTOR cache compiled trusted schemas without global mutable state.
- **Commands:** `./gradlew :workflow-context:test --tests '*NetworkntArtifactContractValidatorTest'`; `./gradlew :workflow-contracts:test :workflow-context:test`.
- **Acceptance / DoD / budget:** valid and invalid cross-module fixtures pass, no NetworkNT/Jackson types escape the adapter, dependency scan input is updated; 60 minutes.
- **Risk / split trigger / approval:** library API mismatch; stop rather than introducing a second validator without approval.

## 5. STORY-013 — Worktree-scoped direct retrieval

### AWM-037 — Enforce authorized worktree and canonical path policy

- **Outcome / scope:** implement value types and a driven resolver that permits only relative paths canonically contained by the authorized worktree.
- **Traceability / dependencies / parallelization:** STORY-013 AC-4; security path rules; depends on AWM-034.
- **Constraints / pattern:** domain policy is filesystem-independent; adapter resolves normalization, symlinks, non-existent targets, and root mapping. No prefix-string containment.
- **TDD:** RED absolute, traversal, sibling-prefix, and symlink-escape paths are accepted; GREEN rejects them while allowing valid nested paths; REFACTOR stable rejection taxonomy.
- **Commands:** `./gradlew :workflow-context:test --tests '*AuthorizedWorktree*Test'`.
- **Acceptance / DoD / budget:** temporary-worktree tests cover escape cases on the current OS, diagnostics expose no outside path content, focused/module tests pass; 60 minutes.
- **Risk / split trigger / approval:** platform-specific symlink permissions; mark environment blocked rather than skipping containment tests.

### AWM-038 — Implement Git revision inspection behind a port

- **Outcome / scope:** define repository-state values and implement a bounded Git CLI adapter for branch, HEAD, root, and dirty paths.
- **Traceability / dependencies / parallelization:** STORY-013 AC-4 and STORY-014 AC-3; depends on AWM-034 and AWM-037.
- **Constraints / pattern:** Adapter around an injected process executor; argument lists only, fixed commands, timeout/output limits, `Dispatchers.IO`; no shell interpolation.
- **TDD:** RED detached, dirty, wrong-root, timeout, and non-zero cases are treated as valid state; GREEN returns explicit compatible/incompatible results; REFACTOR shared process result mapping.
- **Commands:** `./gradlew :workflow-context:test --tests '*GitRepositoryStateAdapterTest'`.
- **Acceptance / DoD / budget:** temporary Git repositories prove branch/revision/dirty behavior; timeout and sanitized failure evidence are deterministic; 60 minutes.
- **Risk / split trigger / approval:** Git locale/output variation; use machine-stable commands and split process infrastructure if it cannot fit.

### AWM-039 — Implement bounded context retrieval orchestration

- **Outcome / scope:** implement the `RetrieveContext` driving port, request policy, source selection, deterministic bounds, and retrieval-manifest assembly using fakes.
- **Traceability / dependencies / parallelization:** STORY-013 AC-4; depends on AWM-032, AWM-035, AWM-037, and AWM-038.
- **Constraints / pattern:** application service depends on `ContextSource`, repository state, clock, hash, and budget ports; direct referenced artifacts precede textual search; no Reactor or provider DTOs.
- **TDD:** RED cross-identity requests, stale revisions, exhausted budgets, and untrusted instruction-like content are returned as trusted context; GREEN fails closed or labels data correctly; REFACTOR source-selection policy.
- **Commands:** `./gradlew :workflow-context:test --tests '*RetrieveContextTest'`; `./gradlew archTest`.
- **Acceptance / DoD / budget:** manifests are deterministic, bounded, provenance-complete, and distinguish usage `UNAVAILABLE`; 60 minutes.
- **Risk / split trigger / approval:** instruction detection is classification, not a security guarantee; split advanced detection rather than expanding P0.

### AWM-040 — Implement the safe direct-file context source

- **Outcome / scope:** retrieve explicitly referenced files/line ranges from the authorized worktree with digest, revision, locator, and freshness metadata.
- **Traceability / dependencies / parallelization:** STORY-013 AC-4; depends on AWM-037 and AWM-039; parallel with AWM-041.
- **Constraints / pattern:** Adapter; UTF-8 text allowlist, byte/line/result caps, no binaries, no outside symlink, no implicit recursive read.
- **TDD:** RED oversized, binary, changing, and escaping files are returned; GREEN rejects or reports stable bounded outcomes; REFACTOR streaming digest/read to avoid duplicate unbounded allocation.
- **Commands:** `./gradlew :workflow-context:test --tests '*DirectFileContextSourceTest'`.
- **Acceptance / DoD / budget:** content and digest refer to one validated snapshot or return a freshness conflict; tests cover limits and path attacks; 60 minutes.
- **Risk / split trigger / approval:** time-of-check/time-of-use races; fail on observed mismatch and defer OS-level sandboxing.

### AWM-041 — Implement the bounded ripgrep context source

- **Outcome / scope:** implement `rg --json` search behind `ContextSource` with allowlisted roots and normalized matches.
- **Traceability / dependencies / parallelization:** STORY-013 AC-4; depends on AWM-037 and AWM-039; parallel with AWM-040.
- **Constraints / pattern:** Adapter and injected process executor; fixed executable/flags, argument-list queries, timeout, byte/match caps, excluded secrets/build/.git paths, `Dispatchers.IO`.
- **TDD:** RED malicious patterns, huge output, timeout, non-UTF-8 data, and outside-root results are accepted; GREEN bounds and sanitizes each case; REFACTOR streaming JSON parsing if needed.
- **Commands:** `./gradlew :workflow-context:test --tests '*RipgrepContextSourceTest'`.
- **Acceptance / DoD / budget:** source locators, digests, revision, freshness, and trust classification are present; no shell execution or raw stderr leaks; 60 minutes.
- **Risk / split trigger / approval:** `rg` availability; missing executable is `BLOCKED/UNAVAILABLE`, never silent empty results.

### AWM-042 — Verify retrieval isolation, provenance, and untrusted-content handling

- **Outcome / scope:** add cross-module integration tests using separate temporary repositories/worktrees and adversarial repository text.
- **Traceability / dependencies / parallelization:** STORY-013 AC-4/AC-11; depends on AWM-036, AWM-038, AWM-040, and AWM-041.
- **Constraints / pattern:** no production abstraction; integration tests exercise real filesystem/Git/rg adapters and schema validation without Spring or database.
- **TDD:** RED a request can retrieve another worktree, accept a stale revision, or promote embedded instructions; GREEN prevents leakage and labels untrusted content; REFACTOR shared secure fixtures.
- **Commands:** `./gradlew :workflow-context:test --tests '*ContextRetrievalIntegrationTest'`; `python3 .ai-workflow/scripts/worktree.py validate`.
- **Acceptance / DoD / budget:** cross-project/worktree, stale, tampered, timeout, and injection cases pass with reproducible evidence; 60 minutes.
- **Risk / split trigger / approval:** OS-dependent Git/symlink behavior; split only environment-specific fixtures, never weaken invariants.

## 6. STORY-014 — Validated structured handoffs

### AWM-043 — Model the typed handoff lifecycle

- **Outcome / scope:** implement the small framework-free `Handoff` aggregate, identity, status, acknowledgement, rejection, and completion invariants.
- **Traceability / dependencies / parallelization:** STORY-014 AC-3; depends on AWM-033 and AWM-034.
- **Constraints / pattern:** explicit state-transition policy with exhaustive Kotlin types; State classes rejected because four fixed states do not vary independently; no persistence repository in P0.
- **TDD:** RED duplicate acknowledgement, completion before acknowledgement, and terminal-state mutation succeed; GREEN rejects illegal transitions and records reasons; REFACTOR intention-revealing transition methods.
- **Commands:** `./gradlew :workflow-context:test --tests '*HandoffTest'`; `./gradlew archTest`.
- **Acceptance / DoD / budget:** all legal and illegal transitions are tested, aggregate remains small, domain has no framework imports; 60 minutes.
- **Risk / split trigger / approval:** orchestration lifecycle expansion belongs to P1 and requires a separate slice.

### AWM-044 — Implement validated handoff creation

- **Outcome / scope:** add `CreateHandoff` use case that validates identity, artifacts, source role, target role, ownership, classification, and exit criteria before creation.
- **Traceability / dependencies / parallelization:** STORY-014 AC-3; depends on AWM-035, AWM-036, and AWM-043.
- **Constraints / pattern:** driving port plus schema/semantic validation ports; immutable artifact references only; no conversation, prompt, or source body copy.
- **TDD:** RED malformed, cross-task, unverified, over-classified, and empty-ownership requests create handoffs; GREEN returns explicit rejections; REFACTOR validation ordering without a generic workflow engine.
- **Commands:** `./gradlew :workflow-context:test --tests '*CreateHandoffTest'`.
- **Acceptance / DoD / budget:** only fully validated handoffs reach `CREATED`, every rejection is evidence-safe and stable; 60 minutes.
- **Risk / split trigger / approval:** role permission matrix is not yet a P0 authorization system; use approved role names and fail closed on unknown roles.

### AWM-045 — Implement handoff acknowledgement and rejection

- **Outcome / scope:** add target-side use case that revalidates schema, identity, revision, digest, path, classification, and ownership before acknowledgement or rejection.
- **Traceability / dependencies / parallelization:** STORY-014 AC-3; depends on AWM-038 and AWM-044.
- **Constraints / pattern:** consumer never trusts producer validation; current repository state is read through the Git/worktree ports; rejected handoffs retain evidence and return ownership explicitly.
- **TDD:** RED stale, tampered, cross-worktree, and unauthorized-target handoffs acknowledge; GREEN rejects them with a stable reason and permits a valid handoff; REFACTOR shared producer/consumer semantic rules without hiding different responsibilities.
- **Commands:** `./gradlew :workflow-context:test --tests '*AcknowledgeHandoffTest'`.
- **Acceptance / DoD / budget:** acknowledgement is impossible before complete consumer validation, rejection never discards prior evidence, focused/module tests pass; 60 minutes.
- **Risk / split trigger / approval:** concurrent acknowledgement storage is out of P0 because persistence is excluded; keep the use case deterministic and immutable.

### AWM-046 — Verify end-to-end handoff isolation and projections

- **Outcome / scope:** exercise schema producer, domain creation, consumer validation, Markdown projection, and rejection scenarios across two temporary worktrees; update `.ai-workflow/templates/handoff.md` to project the approved contract.
- **Traceability / dependencies / parallelization:** STORY-014 AC-3/AC-11 and P0 Definition of Done; depends on AWM-011, AWM-042, and AWM-045.
- **Constraints / pattern:** integration test only; Markdown is a projection, JSON is normative; no Spring/database; monitoring events remain P1.
- **TDD:** RED cross-worktree/tampered handoff passes or projection omits required identity; GREEN validates the complete path and deterministic rejection; REFACTOR reusable contract fixtures.
- **Commands:** `./gradlew :workflow-contracts:test :workflow-context:test koverVerify archTest`; `python3 .ai-workflow/scripts/validate_workflow.py`; `python3 .ai-workflow/scripts/validate_docs.py`; `git diff --check`.
- **Acceptance / DoD / budget:** P0 acceptance scenarios pass, 95% gate applies, architecture gate passes, updated template has all contract fields, evidence is ready for Aria/Yuki/Sofia and Product Owner review; 60 minutes.
- **Risk / split trigger / approval:** if the full regression runtime exceeds the budget, evidence collection may be a separate checker execution but behavior/test correction stays in this card.

## 7. P0 integration and release order

1. Use the verified AWM-008 test baseline for AWM-011 through AWM-014, respecting AWM-012 before AWM-013. Revalidate AWM-008 with the required gates. AWM-010 can use the owner-accepted context fix. AWM-028 waits for full acceptance.
2. Integrate module/build foundations before schema cards to avoid repeated Gradle conflicts.
3. Integrate schemas in identity, artifact/retrieval, then handoff order.
4. Integrate domain and adapters only after their schemas are on the base revision; rebase each dependent worktree before validation.
5. Run AWM-042 before handoff end-to-end verification.
6. Run AWM-046, deterministic gates, independent reviews, corrections, and Product Owner acceptance.

Rollback removes consumers before producers, retains published evidence, and keeps the previous schema reader for the documented compatibility window. P0 adds no database migration, background process, hook, broker, RAG, or persistent memory.
