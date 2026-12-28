# AWM-002 — How long should monitoring history remain available?

**Option A approved by the user · OQ-03 · 2026-12-28**

[Card](../../kanban/tasks/AWM-002.md) · [Product rules](../../stories/product-discovery-input.md) · BR-018, AC-005, AC-012, NFR-04 · DEC-010

The approved local MVP policy keeps completed history for 30 days and minimal audit records for 90 days. It provides sanitized exports, confirmed deletion, a 24-hour spool limit and no managed backups. The shorter alternative (7 and 30 days) would reduce storage and exposure but shorten the investigation window.

## Data inventory

Product and Security own the approved policy above. This inventory applies it to monitoring data. Clock definitions, cleanup scheduling, export format and handling of abandoned runs are proposed for technical refinement. A day is 24 hours in UTC. The history clock starts when the collector records a terminal outcome. Later retries with the same event identity never extend it.

| Monitoring data | Accountable owner | Retention under option A | Deletion, export and audit |
|---|---|---|---|
| Project, repository and worktree associations, producer grants | Project owner | Until deregistration | Revoke grants immediately. Remove active mappings and retain only historical identifiers until the corresponding history expires. Export authorized metadata only. Audit grant changes. |
| Execution and agent events, attempts, activities, sanitized errors and metrics | Project owner | 30 days after completion | Export sanitized records on request. Purge together by execution. Audit counts and outcome. |
| Quality gates, findings, decisions, artifact and acceptance report references | Project owner | Same as linked history | Export sanitized summaries and references. Remove references on purge. Original Git documents and external artifacts remain under their own owners. Audit purge outcome. |
| Projections, deduplication receipts, replay indexes and checkpoints | Engineering | At most the source lifetime | Exclude internals from export. Invalidate with the source, audit cleanup failures and prevent deleted data from reappearing on rebuild. |
| Pending delivery records and local producer spool | Producer operator | Until acknowledged or 24 hours after enqueue, whichever comes first | Exclude from export. Discard expired entries, count lost deliveries and surface degraded health. Do not retry deleted scopes. |
| Security access, rejection, export, purge and grant audit records | Security | 90 days from action | Keep timestamp, opaque scope and actor, operation, outcome and count. Restrict audit access. Exclude from ordinary exports and history deletion. Record aggregate expiry outcomes without copying expired entries. |
| Export files and backups | Export recipient or local operator | No retained service copy or managed backups | Stream the export to the owner. Audit the operation. Independently saved copies require separate handling by their owner. |

## Proposed lifecycle and acceptance checks

- An active execution stays visible. Flag an incomplete run for owner review after one history period without activity. Never infer success or silently delete a running execution. The owner can close an abandoned attempt as incomplete or explicitly delete its monitoring data.
- Immediately before expiry, an authorized history query returns the run and its evidence. At expiry, exclude it from history, live replay and exports. Complete physical cleanup within 24 hours, retry failed cleanup and record outstanding failures. A cursor beyond available history returns a recovery gap. OQ-07 separately defines reconnect guarantees.
- Require project authorization and explicit confirmation of the affected scope before early deletion. Invalidate affected reads and exports immediately. Repeated deletion must be safe. Preserve the minimal deletion audit until its own expiry. A producer cannot export or delete.
- Use sanitized, project-scoped JSON export. Verify that unrelated projects, credentials, command arguments, provider payloads and private reasoning are absent. A masking failure blocks export. OQ-06 owns the masking suite.
- Restoring an operator-managed copy requires reconciling deletions, expirations and revoked grants before access resumes. If that cannot be established, keep the restored copy offline. Shortening retention requires an impact preview and explicit approval because purged history cannot be restored by increasing the window.

This decision covers monitoring records. DEC-010 also covers workflow evidence outside the collector. No approval here authorizes a live purge, storage migration or persistent agent memory.
