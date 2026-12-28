# AWM-003 — MVP reference workload

**Approved profile · OQ-04 · Product Owner · 2026-12-28**

[Card](../../kanban/tasks/AWM-003.md) · [Success measures](../../stories/product-discovery-input.md) · SM-01 through SM-05, NFR-01 through NFR-03

The approved local benchmark uses three concurrent workflow executions, five authorized subscribers, 100,000 historical events, 10 unique events per second and a 30-second burst at 50 per second. Events range from 1 to 16 KiB. This sets an acceptance target. No product performance measurements exist yet.

## Reproducible fixture

Use the following test procedure for the approved profile. The scheduling details make runs comparable and can be revised with the fixture version.

1. Run the application, PostgreSQL and test clients on the same local host with a combined budget of 4 CPUs and 8 GiB RAM. Use JDK 25, local SSD storage and loopback transport. Record the OS, hardware, commit, configuration, exact runtime and database versions and fixture version. Use a disposable database and synthetic identities.
2. Seed 1,000 completed executions of 100 distinct events each within the last 24 hours, split equally between projects A and B. Include gate, review and final acceptance references for every execution. Verify the seed count before timing.
3. Use three distinct tasks, branches, worktrees, executions and agent runs. Assign the first two to A and the third to B. Connect five subscribers authorized for both projects before the first event. The subscribers may be separate sessions for the same owner.
4. Number new events from 1 and assign them cyclically to executions 1, 2 and 3. Use deterministic IDs derived from the trial and ordinal. In each group of 20 events, send 16 at 1 KiB, three at 4 KiB and one at 16 KiB, measured as UTF-8 bytes of the serialized event. Use contract-valid synthetic fields. Include all expected correlations and a terminal outcome with evidence for each run.
5. Submit at evenly spaced intervals across all producers combined. Replace the base rate during the burst. Stop the clock at 600 seconds for generation, then drain deliveries and record missing IDs. Repeat from the same seed for three independent trials and report each trial separately.

| Interval in seconds | Rate | New events |
|---|---:|---:|
| 0 through 299 | 10/s | 3,000 |
| 300 through 329 | 50/s | 1,500 |
| 330 through 599 | 10/s | 2,700 |
| Total | | 7,200 |

Each execution has 2,400 new events. Five continuously connected subscribers expect 36,000 unique event/subscriber pairs. Report rejected or missing submissions separately. A trial that fails to admit the full valid workload cannot pass by shrinking the denominator.

## Fault trials

Repeat with fresh trial identities. Keep these cases separate from the continuous latency trial.

- Resubmit every hundredth event with the same identity and body, adding 72 submissions. Simulate a lost acknowledgement and deliver one adjacent pair out of order within the same execution. Verify one activity per ID and no state regression.
- Disconnect subscriber five during seconds 120 through 129. Reconnect from its last acknowledged position. Expect all 100 missed events exactly once alongside continuing live traffic. The other four clients stay connected. Verify [AWM-006](AWM-006-reconnect-recovery.md) with a test clock at 15 minutes minus one millisecond, exactly 15 minutes and 15 minutes plus one millisecond. Expect live replay in the first two cases and visible history recovery in the third.
- Simulate a two-day gap using a test clock and the approved 15-minute window. The owner must still recover every missed, authorized event held in the 30-day history, for example by fetching history after cursor expiry. Repeat after grant revocation and after confirmed deletion. Neither case may reveal protected or deleted records.
- Isolate one producer for ten seconds, then replay its queued events. Compare its final event set with the generator manifest and verify the other two executions continue during the interruption.

## Pass criteria and evidence

| Measure | Required observation per trial |
|---|---|
| SM-01 | For each continuously connected subscriber, at least 6,840 of 7,200 events become visible within two seconds of collector acceptance. Use a shared clock and the client-visible update timestamp. Count missing observations as misses. |
| SM-02 | Zero additional visible activities from duplicate deliveries. Compare per subscriber and execution. |
| SM-03 | At least 7,128 of 7,200 unique events match all supplied correlations. Any cross-project or cross-execution disclosure independently fails isolation under BR-006. |
| SM-04 | Recover 100% of authorized, retained events missed while disconnected, including after live cursor expiry. Compare the recovered view against accepted history and check for gaps and duplicates. |
| SM-05 | All 1,003 completed executions remain queryable within retention with their expected evidence. Check each ID and reference against the manifest. |

Record trial IDs, counts, timing distributions, retries, missing or mismatched IDs and evidence references. Keep raw payloads out of reports. The benchmark does not change the three-worktree limit or define production capacity.
