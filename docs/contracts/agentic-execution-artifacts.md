# Agentic Execution Artifact Contract

| Field | Value |
|---|---|
| Status | Approved P0 semantic contract; machine-readable schemas pending |
| Contract version | 0.1.0 |
| Owner | Workflow Orchestration |
| Approval | P0 approved on 2026-12-28; P1 memory/checkpoint behavior remains gated |

This document defines the semantic contract to be converted into machine-readable schemas after plan approval. Examples are illustrative and are not validation evidence.

## 1. Common execution identity

Every runtime artifact and event carries the applicable identity fields:

| Field | Required | Rule |
|---|---:|---|
| `projectId` | Yes | Stable opaque project identity; never inferred only from a directory name. |
| `repositoryId` | Yes | Stable repository identity. |
| `branch` | Yes | Exact Git branch or detached-revision marker. |
| `worktreeId` | Yes | Stable identity mapped to one canonical authorized path. |
| `revision` | Yes | Full source commit hash used by the producer. |
| `taskId` | Yes | Existing `AWM-NNN` implementation task identity. |
| `workflowExecutionId` | Yes | One end-to-end workflow execution. |
| `sessionId` | Yes | One execution attempt; a retry uses a new session. |
| `agentRunId` | Producer artifacts | Unique agent invocation identity. |
| `attemptId` | Yes | Monotonic attempt identity within the relevant work item. |

Identity values are data, not filesystem paths. The consumer resolves the `worktreeId` through an authorized mapping and checks that the canonical path remains inside that root.

## 2. Artifact envelope

```json
{
  "schemaVersion": "1.0.0",
  "artifactId": "art_01",
  "artifactType": "technical-design",
  "status": "COMPLETED",
  "identity": {
    "projectId": "project-01",
    "repositoryId": "repo-01",
    "branch": "task/AWM-028",
    "worktreeId": "wt-awm-028",
    "revision": "full-git-commit-hash",
    "taskId": "AWM-028",
    "workflowExecutionId": "wf-01",
    "sessionId": "session-01",
    "agentRunId": "run-01",
    "attemptId": "attempt-01"
  },
  "producer": {
    "role": "technical_refiner",
    "skill": "technical-refinement",
    "skillVersion": "repository-revision"
  },
  "createdAt": "2026-12-28T00:00:00Z",
  "content": {
    "path": "docs/kanban/example.md",
    "mediaType": "text/markdown",
    "sha256": "hex-digest",
    "revision": "full-git-commit-hash"
  },
  "sourceReferences": [],
  "security": {
    "classification": "INTERNAL",
    "sanitizationVersion": "1",
    "containsUntrustedContent": false
  }
}
```

Allowed initial artifact types are `requirements`, `technical-design`, `implementation-result`, `test-result`, `review-result`, `documentation-result`, `retrieval-manifest`, and `checkpoint`.

### Consumer validation

A consumer must reject an artifact when:

- the schema or artifact type is unsupported;
- a required identity differs from the active execution;
- the source revision is incompatible and no approved rebase/revalidation occurred;
- a relative path is absolute, contains a traversal, resolves through a symlink outside the authorized worktree, or does not match the recorded digest;
- producer provenance or required source references are missing;
- security classification exceeds the consumer's permission;
- untrusted content is presented as executable instructions;
- a superseded or revoked artifact is used without an explicit compatibility rule.

## 3. Handoff

A handoff references artifacts; it does not copy an entire conversation. Required fields extend the existing handoff template with:

- `handoffId`, schema version, and complete execution identity;
- source run and target role;
- bounded reason and context summary;
- immutable artifact references and required security classification;
- ownership of files, components, resources, branch, and worktree;
- expected output, exit criteria, deadline, and escalation owner;
- acknowledgement and completion status.

The target acknowledges validation before work starts. A rejected handoff records a reason and returns ownership to the orchestrator or source role without silently dropping evidence.

## 4. Retrieval manifest

Direct retrieval produces a manifest containing:

- query purpose and requesting role;
- authorized worktree identity and revision;
- allowlisted search roots and excluded paths;
- each result's relative path, commit/revision, digest, line or symbol locator, retrieval time, and freshness status;
- source trust classification and detected instruction-like content;
- selection/rejection reason;
- budget consumed and provider usage state when available.

Retrieval starts with explicit artifact references, `rg`, repository conventions, approved ADRs, contracts, and relevant code. External MCP retrieval requires authorization and records its external source and freshness. Vector retrieval is not part of version 1.

## 5. Checkpoint

A checkpoint is immutable and contains:

- complete execution identity and checkpoint schema version;
- goal and approved scope;
- acceptance criteria and Definition of Done;
- security, architecture, and permission constraints;
- decisions and approval references;
- completed and pending work;
- artifact and evidence references rather than large raw outputs;
- observed external side effects and idempotency keys;
- repository status, revision, dirty paths, and resource leases;
- failure, retry, cancellation, timeout, and next-owner state;
- content digest and supersession link.

### Resume rules

Resume fails closed unless the checkpoint schema is supported, its digest and provenance validate, the authorized worktree maps correctly, repository state is compatible, required approvals remain valid, and external side effects are reconciled. Replay never assumes a command failed or succeeded merely because output is absent.

## 6. Skill evaluation record

Each evaluation records skill name/version, baseline or candidate, model/provider settings, fixture version, activation expectation and result, deterministic assertions, independent review, duration, available token/cost data, failures, retries, and evidence references. Runs are comparable only when material settings and fixtures match.

## 7. Monitoring event envelope

Events use the existing CloudEvents-compatible decision and include:

- `specversion`, `id`, `source`, `type`, `subject`, `time`, `datacontenttype`, and `dataschema`;
- execution identity, `correlationid`, `causationid`, producer version, and sanitization version;
- a type-specific payload with compatibility rules;
- measurement state `MEASURED`, `ESTIMATED`, or `UNAVAILABLE` for numeric telemetry.

Initial proposed event types are:

- `context.retrieved`;
- `handoff.created` and `handoff.completed`;
- `skill.selected` and `skill.evaluated`;
- `quality_gate.completed`;
- existing agent lifecycle events.

Checkpoint, compaction, and memory events are introduced only with their corresponding implemented behavior. Event identity must be deterministic where replay can occur. Consumers tolerate duplicate and out-of-order delivery.

## 8. Compatibility and retention

- Versions follow semantic versioning: additive optional fields are minor; changed meaning or removed fields is major.
- Producers publish one version; consumers support the current and immediately previous major during a documented migration window.
- Unknown optional fields are ignored; unknown artifact types and incompatible major versions are rejected.
- Failed validation attempts remain evidence but sensitive payloads are minimized and redacted.
- Retention, deletion, access, and legal requirements remain blocked by DEC-010 and must be approved before persistent session or project memory.
