# Decision validation and review evidence

| Field | Value |
|---|---|
| Workflow execution | `decisions-20261228T183403Z` |
| Items | AWM-004, AWM-005 and AWM-006, DECISION |
| Checker | workflow_manager, deterministic checks, attempt 1 after approval |
| Scope | Base worktree at `eaf880c` plus the reviewed documents below |
| Validation interval | 2026-12-28T18:38:41Z to 2026-12-28T18:38:44Z |
| Tools | Python 3.14.4, Git 2.53.0, ripgrep 16.0.0 |
| Decision checks | PASSED |

## Reviewed decision records

The [catalog](../../../kanban/product-discovery-input-tasks.md) defines these documentation tasks. The previous story listed OQ-05, OQ-06 and OQ-07 as unanswered. The approved [story](../../../stories/product-discovery-input.md) and [technical dossier](../../../kanban/product-discovery-input.md) now match the human decision logs on [AWM-004](../../../kanban/tasks/AWM-004.md), [AWM-005](../../../kanban/tasks/AWM-005.md) and [AWM-006](../../../kanban/tasks/AWM-006.md). Only OQ-08 remains in the open decisions table.

The reviewed SHA-256 covers the decision content independently of Kanban transitions and report publication.

```bash
cat docs/README.md docs/architecture/decisions/AWM-00[3456]*.md docs/kanban/product-discovery-input{,-tasks}.md docs/stories/product-discovery-input.md | sha256sum
```

`136651126447ee9700da48ec68275671516cb66182facd429ed73fbe757bb345`

## Executed documentation checks

| Command | Exit | Evidence |
|---|---:|---|
| `rg -n 'OQ-06\|masking\|redaction\|fixture' docs/stories docs/security docs/architecture/decisions` | 0 | 19 matching lines |
| `rg -n 'OQ-05\|historical filter\|sort' docs/stories docs/architecture/decisions` | 0 | 2 matching lines |
| `rg -n 'OQ-07\|recovery window\|resume cursor\|SSE\|WebSocket' docs/stories docs/architecture/decisions` | 0 | 5 matching lines |
| `git diff --check -- docs` and `git diff --check` | 0 each | No whitespace errors |
| `python3 .ai-workflow/scripts/validate_docs.py` | 0 | English documentation |
| `python3 .ai-workflow/scripts/validate_workflow.py` | 0 | Valid configuration |
| `python3 .ai-workflow/scripts/kanban.py validate` | 0 | Consistent cards and board |
| `python3 .ai-workflow/scripts/worktree.py validate` | 0 | Valid isolation under DEC-017 |
| `python3 -m unittest discover -s .ai-workflow/tests -p 'test_*.py'` | 0 | 39 passed |

Additional local assertions checked 111 links across 12 documents, the three answer mappings, and the following examples.

- [Masking](../../../architecture/decisions/AWM-004-sensitive-data.md) has ten distinct fixture IDs in sequence.
- [History](../../../architecture/decisions/AWM-005-historical-filters.md) yields E01 alone for the combined criteria, E01 then E02 for the time interval and no matches for successful attempts with HIGH findings.
- [Recovery](../../../architecture/decisions/AWM-006-reconnect-recovery.md) yields 100 missed updates over ten baseline seconds. At 899,999 and 900,000 milliseconds the checkpoint is within the live window. At 900,001 milliseconds the client must recover from history.

## Review handoff

The three tasks affect sensitive data and authorization during ingestion, search or replay. The router selected `gpt-6.3-astra` with high reasoning for Aria, Yuki, Sofia and Product Owner acceptance on all three. The client accepted these requests in fresh read-only contexts. Independent runtime model telemetry was unavailable.

| Reviewer | Result on `13665112` | Evidence |
|---|---|---|
| Aria, quality | PASS | Safe controls, filter ties, duplicate findings, empty results and recovery boundaries are testable. |
| Yuki, architecture | PASS | Producer and collector validation are independent. Pagination is bounded. Recovery distinguishes applied checkpoints from transport receipt. |
| Sofia, security | APPROVED | Explicit approval for the AWM-004 policy and F01–F10. Authorization and retention checks cover pagination, revocation and replay. |

## Application baseline and handoff

**FAILED** on unchanged application inputs. Gradle 9.9.4 ran `./gradlew check --console=plain` in an isolated copy from 2026-12-28T18:34:31Z to approximately 18:34:38Z. Exit 1. Compilation succeeded. The single test, `AiWorkflowMonitorApplicationTests.contextLoads`, failed because Spring could not determine a suitable R2DBC connection URL. The local report was written to `build/reports/tests/test/index.html` in that copy. [AWM-008](../../../kanban/tasks/AWM-008.md) tracks the fix.

The catalog scope is limited to documentation and synthetic examples. Worktree allocation, application TDD, integration, ArchUnit, coverage, static analysis, dependency scanning, contracts, migration and release checks do not apply to these three decision records. No runtime behavior or release readiness is certified.
