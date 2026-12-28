# AWM-004 — Safe Codex monitoring data

**Option A approved by the user · OQ-06 · 2026-12-28**

[Card](../../kanban/tasks/AWM-004.md) · [Story](../../stories/product-discovery-input.md) · Specification §§12–13 and 27 · BR-014 through BR-017 · AC-006 and AC-011 · SM-06

An owner investigating a failed tool call needs the responsible agent, time, operation and outcome. A fixed summary such as “File update failed” preserves that evidence without copying the tool input or error text.

## Decision options

- **A, selected.** Remove unsafe optional fields and preserve the validated event. Reject the event if a required field is unsafe or the sanitizer cannot verify the result.
- **B.** Reject the entire event whenever sensitive material is detected. This simplifies rejection rules but loses otherwise useful status updates.

Discard unknown fields and protect every output. The fixture expectations below apply to option A.

## Classification and trust boundaries

| Class | Examples | Required treatment |
|---|---|---|
| Authorized identifiers | Project, repository, branch, worktree, task, execution, agent, event and evidence references | Accept only validated, bounded identifiers in the authorized scope. Map private names to opaque references. Never dereference a producer-supplied path or URL. |
| Structured facts | Time, stage, activity kind, result, severity, duration, count and file operation | Validate type, range and known vocabulary. Build summaries from approved labels. Keep absent measurements unavailable. |
| Confidential material | Passwords, keys, authentication headers, session cookies, tokens, signed links, connection strings, sensitive arguments, personal paths | Exclude the value, including any identifying fragment. Never use a secret as a correlation key. |
| Excluded content | Private reasoning, prompts, responses, raw commands and arguments, environment values, tool input/output, file bodies, diffs, stack traces and arbitrary text | Do not collect. Ignore unrecognized provider extensions, including nested fields and arrays. |

1. The Codex adapter constructs a new allow-listed record before writing a spool entry, logging or sending. Exclude unknown content even if a pattern detector finds nothing.
2. The collector authenticates and checks project scope independently. Validate schema, size, nesting and permitted values before persistence or publication. Reject ambiguous duplicate keys and malformed input. Apply the same checks to replayed records. Avoid raw body and exception logging on every path.
3. Match sensitive key names case-insensitively across naming styles. Treat authorization schemes, credential-bearing URIs, signed query values and multiline key blocks as sensitive. Inspect parsed values after normal decoding. Reject unsupported encodings in required fields. Only allow-listed, validated values can pass.
4. On failure, stop delivery of the unsafe record. Emit a fixed reason code and minimal authorized audit metadata under the [retention policy](AWM-002-retention.md). No raw retry, quarantine copy, reflected error or fallback to unsanitized output. Abort an export if sanitization fails.

## Synthetic fixture catalog

Use a synthetic authorized project A, execution E and agent G. Start each case from one valid file-update event. Insert the indicated inert marker only in the test harness. No real credentials or production samples are needed.

| ID | Input variation | Expected observation under A |
|---|---|---|
| F01 | Valid file update, opaque file reference, status FAILED and count 0 | Preserve actor, timestamp, operation, status, reference and zero. Generate the fixed summary. |
| F02 | Optional metadata contains a mixed-case token key with marker `CANARY_TWO` inside a list | Omit the field. Keep the safe event. |
| F03 | Optional authorization, cookie, password and API key fields contain `CANARY_THREE` | Remove all values before spooling. |
| F04 | Optional arguments, environment, tool output, diff and absolute path contain `CANARY_FOUR` | Preserve only the structured operation and safe reference. |
| F05 | Unknown nested extension contains prompt, response and private reasoning markers `CANARY_FIVE` | Exclude the whole extension. No reasoning field enters the monitoring model. |
| F06 | A required execution ID contains a credential-bearing URI or a multiline key marker `CANARY_SIX` | Reject before storage, with only a safe reason code. |
| F07 | Duplicate identity keys, invalid encoding or an injected sanitizer exception carrying `CANARY_SEVEN` | Reject each variant. No raw fallback, retry or exception text. |
| F08 | Producer scoped to A names project B or replays after revocation | Deny before disclosure. No timeline mutation or confirmation that B exists. |
| F09 | Safe activity type with an absent optional count and a valid ID containing the letters KEY | Preserve valid metadata. The count remains unavailable. |
| F10 | Inject a corrupt spool input or export source in memory with an optional signed link marked `CANARY_TEN` | Drop the link and replay only validated fields. Block the export if a safe result cannot be established. |

## Release checks

For each variation, inspect the spool and outbound envelope, storage and projections, logs, traces, metric labels, audit and rejection records, live and replay views, history, artifacts and exports. Check decoded representations as well as serialized values. Require **zero marker disclosures** and verify the expected record count and field set. A missing observation is unverified. A leak blocks release. This catalog defines future tests and contains no runtime pass claim.

A false positive fails the safe controls. Keep the safer behavior while Security reviews the smallest correction, add a synthetic regression case and rerun the whole suite. Never relax the allow-list at runtime. Defer library selection and a Strategy abstraction until refinement establishes a real need.
