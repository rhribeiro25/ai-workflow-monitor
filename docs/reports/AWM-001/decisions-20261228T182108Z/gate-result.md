# Decision validation and review evidence

| Field | Value |
|---|---|
| Workflow execution | `decisions-20261228T182108Z` |
| Items | AWM-001, AWM-002 and AWM-003, DECISION |
| Checker | workflow_manager, deterministic checks, attempt 2 |
| Scope | Base worktree at `baf207d` plus the documentation identified below |
| Validation interval | 2026-12-28T18:27:57Z to 2026-12-28T18:27:59Z |
| Tools | Python 3.14.4, Git 2.53.0, ripgrep 16.0.0 |
| Decision checks | PASSED |

## Candidate

The [catalog](../../../kanban/product-discovery-input-tasks.md) defines the acceptance criteria. The initial story left OQ-02 through OQ-04 open and the dossier marked all three as failed. After the human answers, checks confirmed all three moved into the story's confirmed decisions, have matching PASS rows and have an unblocked card with a human decision log. OQ-05 through OQ-08 remain open.

The following command identifies the reviewed documents. Changing Kanban states and publishing evidence do not change this digest.

```bash
cat docs/README.md docs/architecture/decisions/AWM-00[123]*.md docs/architecture/hybrid-multi-agent-workflow.md docs/kanban/product-discovery-input{,-tasks}.md docs/stories/product-discovery-input.md | sha256sum
```

Reviewed SHA-256 `ffbb1fa7cf60f17fa2b07cadd06723d4f08de703ab2df034975a795866e55a39`.

## Executed documentation checks

| Command | Exit | Evidence |
|---|---:|---|
| `rg -n 'OQ-02\|access model\|authorization' docs/stories docs/architecture/decisions` | 0 | 5 matching lines |
| `rg -n 'OQ-03\|retention\|deletion\|export' docs/stories docs/architecture/decisions` | 0 | 37 matching lines |
| `rg -n 'OQ-04\|reference workload\|event rate\|payload' docs/stories docs/architecture/decisions` | 0 | 11 matching lines |
| `git diff --check -- docs` and `git diff --check` | 0 each | No whitespace errors |
| `python3 .ai-workflow/scripts/validate_docs.py` | 0 | English documentation |
| `python3 .ai-workflow/scripts/validate_workflow.py` | 0 | Valid configuration |
| `python3 .ai-workflow/scripts/kanban.py validate` | 0 | Valid cards and board |
| `python3 .ai-workflow/scripts/worktree.py validate` | 0 | Valid isolation |
| `python3 -m unittest discover -s .ai-workflow/tests -p 'test_*.py'` | 0 | 39 passed |

The local link check resolved all 91 references in the 12 candidate documents. An independent calculation reproduced 7,200 events, 36,000 subscriber observations, the 6,840 and 7,128 thresholds, 72 repeated submissions, 100 missed updates and 1,003 completed runs. These are fixture expectations.

## Independent review handoff

For each item, the access, deletion and disclosure boundaries warranted sensitive routing. Aria, Yuki, Sofia and the independent Product Owner each received a fresh read-only context. The router selected `gpt-6.3-astra` with high reasoning for each role. The client accepted those requests. Independent runtime model telemetry was unavailable.

| Reviewer | First review of `4ae3c267` | Recheck of `ffbb1fa7` |
|---|---|---|
| Aria, quality | ARIA-003-01, medium. A shorter live cursor window could weaken SM-04. | PASS. The fixture covers a two-day gap, expired cursor, revocation and deletion. |
| Yuki, architecture | YUKI-001, low. Dossier §11 treated the local model as unresolved. | PASS. Remaining contract work covers credentials, grants and enforcement. |
| Sofia, security | PASS. Scope checks precede access and exports require sanitization. | PASS. Expired cursors cannot bypass access or deletion rules in the specified scenarios. |

## Application baseline and handoff

**FAILED** on unchanged application inputs. Gradle 9.9.4 ran `./gradlew check --console=plain` in an isolated copy from 2026-12-28T18:25:18Z to approximately 18:25:24Z. Exit 1. Compilation succeeded. The only test, `AiWorkflowMonitorApplicationTests.contextLoads`, failed because Spring could not determine a suitable R2DBC connection URL. The local report was generated at `build/reports/tests/test/index.html` in that copy. [AWM-008](../../../kanban/tasks/AWM-008.md) tracks the fix.

The three catalog entries require decision records and documentation checks. Production integration, architecture, coverage, static analysis, dependency scanning, contracts and migration checks are outside these cards. No production delivery, runtime security or benchmark result is certified.
