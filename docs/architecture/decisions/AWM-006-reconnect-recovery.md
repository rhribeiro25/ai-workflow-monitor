# AWM-006 — Reconnect and recover missed events

**Option A approved by the user · OQ-07 · 2026-12-28**

[Card](../../kanban/tasks/AWM-006.md) · [Story](../../stories/product-discovery-input.md) · Specification §§23–24 · STORY-004 · AC-005 · SM-02 and SM-04 · BR-001 through BR-006 and BR-018

The owner should be able to tell when the live view is incomplete. A slow or disconnected client must never stall ingestion or other subscribers.

## Resume policy

The approved live resume window is **15 minutes**. A 24-hour alternative would support overnight disconnects at higher replay cost. The owner can still recover all authorized events held under the [retention policy](AWM-002-retention.md). The producer spool limit is independent of the live resume window.

| Situation | What the owner sees | Required behavior |
|---|---|---|
| Connection lost | Reconnecting, with the last known state marked stale | Retry with bounded backoff. Preserve the last contiguous position applied by this client. |
| Valid cursor within the window | Catching up, then Live | Replay after the saved position through a fixed high-water mark. Deliver subsequent accepted events without gaps. |
| Expired or missing cursor, or subscriber buffer overflow | Refreshing from history | Stop using the stale live position. Reconcile from authorized history in bounded pages and obtain a fresh position. |
| Some history no longer available | History incomplete | Recover remaining authorized events. Indicate the gap without identifying deleted data. Never present missing outcomes as success. |
| Invalid cursor, changed scope or revoked access | Generic failure or access denied | Reject the cursor without revealing protected state. Clear inaccessible data. A fresh authorized subscription requires a new scope check. |
| Catch-up fails | Recovery incomplete, with retry | Do not advance past a gap. Resume from the last verified position or restart history recovery. |

## Cursor and ordering rules

1. Use an opaque, integrity-protected position bound to the authenticated owner, authorized project scope and subscription selection. A cursor conveys no access rights. Validate it and reauthorize at reconnect, during replay and before delivery. Keep credentials and raw cursor values out of logs.
2. Measure the live window from the server-recorded checkpoint time to the resume request. At the exact limit, resume is allowed. Beyond it, recover through history. Refresh checkpoints on healthy idle connections so a quiet stream does not expire merely because no business events arrived. Never renew a stale position past unapplied changes.
3. Within each subscribed stream, use durable acceptance order. Distinguish source time from receipt time. A late event may add history without regressing current state. Multi-stream subscriptions need an equivalent complete position for each stream. No global order across unrelated projects is required.
4. Save progress only after applying a contiguous prefix. Deduplicate by scoped event identity, including replay overlapping live traffic. Establish a consistent recovery boundary and fetch later accepted records from durable history. If the subscriber queue fills, shed that subscription and switch to bounded catch-up. Never discard an accepted fact to protect a client queue.
5. History recovery covers active executions as well as retained completed ones. Reconcile the current projection and missing authorized events, including deletions and revocations. Resume live delivery only after verifying continuity from the new checkpoint. An immutable historical gap remains visible even when the current feed is live.

## Acceptance examples for AC-005

- Use the [benchmark](AWM-003-reference-workload.md) disconnect at seconds 120–129. Subscriber five recovers 100 missed IDs exactly once. The other four continue. Compare with the accepted manifest while new data arrives.
- With a test clock, reconnect immediately before the limit, exactly at it and one millisecond after it. Expect live replay, live replay and history catch-up respectively. A two-day gap follows the history path under the approved policy.
- Apply position 40 and interrupt processing of 41 after receipt. Reconnect from 40. Events 41 and 42 must appear once even if 41 is redelivered and its source timestamp is earlier. A missing 41 prevents checkpointing 42.
- Fill a single subscriber queue to its configured bound, then deliver one more event. Expect a visible recovery transition and eventual equality with history. Repeat with an expired record and show the gap. Repeat after grant revocation and expose no protected records.

## Transport constraints

[Server-sent events](https://html.spec.whatwg.org/multipage/server-sent-events.html#the-last-event-id-header) support browser reconnect with a last event ID. The browser's received position can lead the application's applied position. A client must reconcile against its applied checkpoint before trusting resume. SSE is the simpler candidate for a one-way feed if authentication and recovery can satisfy these rules.

[WebSocket](https://www.rfc-editor.org/rfc/rfc6455.html) supports two-way communication. It would need application messages for resume, acknowledgement and flow control. Consider it if bidirectional requirements justify that work.

STORY-004 owns the transport decision, checkpoint encoding, limits and API contract. Keep subscription and recovery rules behind application ports and implement transport in adapters.
