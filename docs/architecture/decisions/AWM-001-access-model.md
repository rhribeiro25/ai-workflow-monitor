# AWM-001 — Who can access the MVP?

**Option A approved by the user · OQ-02 · 2026-12-28**

[Card](../../kanban/tasks/AWM-001.md) · [Product rules](../../stories/product-discovery-input.md) · BR-017, AC-011, NFR-06 · Specification §27

The first user needs to watch several Codex worktrees without giving a producer access to another project's history. The local-first scope and existing loopback ingestion decision (DEC-007) favor option A. Every option requires authenticated users and producers.

| Choice | Access boundary | Main exposure to test | Relative operating cost and migration |
|---|---|---|---|
| A. Single-user local | One authenticated owner on one machine. Each producer has an explicit project grant. | Another local process or browser origin attempts to read history or submit events. | Lowest. Keep stable project and principal IDs so a later team release can introduce membership records. |
| B. Team-hosted | Named users with per-project viewer and administrator roles. Producers remain separate. | A removed member keeps a live subscription or reuses a saved export link. | Higher. Requires shared hosting, identity management, membership changes and revocation tests. Convert existing owner grants explicitly. |
| C. Multi-tenant | Organization membership plus project grants within that organization. | A query, cache, job or export crosses organizations. | Highest. Requires tenant isolation across storage, delivery and operations. Assign existing projects to verified tenants and validate isolation before cutover. |

## Permissions for the approved local model

| Principal | Allowed in an explicitly granted project | Denied |
|---|---|---|
| Local owner | Register projects, manage producer grants, view live and historical data and inspect sanitized evidence. Export and confirmed deletion follow OQ-03. | Other projects, unrestricted source material and orchestration commands. |
| Codex producer | Submit sanitized events for its assigned project and receive the delivery result. | History, subscriptions, exports, deletion, user administration and assigning its own project. |
| Anonymous, revoked or unknown principal | No monitoring access. | All ingestion, reads, subscriptions and management operations. |

Bind the local service to loopback. Authenticate each request and subscription independently of its network address. Resolve grants from the authenticated identity before looking up an object. Enforce the same scope on history, artifact references, live delivery, replay and export. Revocation ends affected subscriptions and prevents further reads or submissions. Record denials with minimal safe metadata.

## Acceptance examples

1. A producer registered for project A submits a valid event naming B. Deny ingestion without changing either timeline or revealing whether B exists.
2. An unauthenticated client connects from localhost. Deny access. An authenticated owner with access to A can inspect A and cannot read B by guessing a resource ID.
3. Revoke a grant while a subscription is open. No subsequent event for that project reaches the client, including on reconnect. Audit evidence contains no token or raw payload.

Approval selects the access boundary. Credential provisioning and the Spring Security adapter belong to later refinement. Revisit B when a second user needs shared access. Preserve existing grants during migration and deny unmapped identities until reviewed.
