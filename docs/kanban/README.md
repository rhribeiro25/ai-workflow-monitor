# Repository Kanban Method

## Purpose

This directory is the authoritative task-flow record for AI Workflow Monitor. Every refinable or implementable work item receives one repository-global `AWM-NNN` ID and one version-controlled card under `tasks/`. The generated [board](board.md) is a projection of those cards.

Each `refine "docs/stories/<file-name>.md"` publishes a technical dossier at `docs/kanban/<file-name>.md` and a task catalog at `docs/kanban/<file-name>-tasks.md`; the catalog defines decomposition and dependencies, while `tasks/AWM-NNN.md` records each task's live execution state and history.

## Flow

```text
BACKLOG -> READY -> IN_PROGRESS -> VALIDATION -> REVIEW -> ACCEPTANCE -> DONE
    ^          |          |             |           |
    +----------+----------+-------------+-----------+

Any non-terminal state -> CANCELLED
```

`BLOCKED` is a card flag, not a column. This preserves the task's true workflow position and makes blocked time visible. A blocked card cannot advance until the question or dependency is resolved.

| Column | Exit policy | WIP limit |
|---|---|---:|
| BACKLOG | Refinement exists and dependencies are understood | none |
| READY | Definition of Ready is met and capacity is available | none |
| IN_PROGRESS | Scoped implementation/refinement outcome is complete | 3 |
| VALIDATION | Required deterministic checks have executable evidence | 3 |
| REVIEW | Aria/Yuki/Sofia reviews are complete as applicable | 3 |
| ACCEPTANCE | Product Owner has evaluated acceptance evidence | 1 |
| DONE | Definition of Done is explicitly confirmed | none |
| CANCELLED | Cancellation reason is recorded | none |

## Task IDs

- Format: `AWM-NNN`, beginning at `AWM-001`; numeric width expands naturally after `AWM-999`.
- Product identifiers use separate `EPIC-NNN` and `STORY-NNN` namespaces and never consume task numbers.
- Scope: one monotonically increasing sequence for this repository.
- Allocation is serialized with a file lock; IDs are never reused or manually invented.
- Registry: `.ai-workflow/task-sequence.toml`.
- Current allocation command:

```bash
python3 .ai-workflow/scripts/kanban.py allocate \
  --title "Observable outcome" \
  --owner technical_refiner \
  --priority MUST \
  --class-of-service STANDARD \
  --dependencies "none" \
  --budget-minutes 60 \
  --now "<ISO-8601 UTC>"
```

## Continuing a task into implementation

One outcome keeps one ID. Document its decision, refinement, implementation scope, tests, gate results, corrections and acceptance on the same card and in its existing catalog entry. Use the same ID in the branch, worktree and report directory. Reserve `allocate` for distinct new outcomes.

For a completed DECISION or REFINEMENT, record the approved implementation scope and update the existing catalog entry. The manager runs this internal command with the actual card details.

```bash
python3 .ai-workflow/scripts/kanban.py promote "<AWM-NNN>" \
  --title "<implementation outcome>" --owner kotlin_developer \
  --scope "<approved scope and refinement link>" --dependencies "<other IDs or none>" \
  --budget-minutes 45 --now "<ISO-8601 UTC>"
```

Promotion preserves the earlier phase and reports, changes the card type to IMPLEMENTATION and returns it to BACKLOG. Recheck scope, dependencies, approvals and budget before moving to READY. Normal worktree, validation and acceptance rules still apply. Resume an existing implementation on its recorded branch. A documentation approval cannot establish that the code passed validation.

An explicitly authorized consolidation records retired numbers and their surviving targets in the sequence registry. Retired numbers have no cards and remain unavailable for allocation.

## Human decisions in real time

When an agent reaches an unresolved product, business, architecture, security, privacy, scope, or risk decision:

1. Pause only the affected task branch.
2. Record the question and its options on the task card with `kanban.py ask`; set `Blocked: true`.
3. During an active Codex session, ask the human immediately. Outside an active session, persist the question and ask it first when the workflow resumes; the repository cannot initiate an out-of-session conversation by itself.
4. After the answer, update every authoritative story, refinement, ADR, contract, or policy affected by the decision.
5. Record the answer and updated document paths with `kanban.py answer`.
6. Revalidate the documents, clear the blocker, and resume the affected branch.

Silence is never approval. The answer command requires at least one existing updated document, so a conversational answer alone cannot resume work.

## Moving cards

```bash
python3 .ai-workflow/scripts/kanban.py move AWM-001 IN_PROGRESS \
  --actor workflow_manager \
  --reason "Capacity allocated and dependencies resolved" \
  --now "<ISO-8601 UTC>"
```

Moving to `DONE` additionally requires `--definition-of-done-confirmed`. Every transition is appended to the card and the board is rebuilt. Never edit generated board membership manually; update the card through the deterministic command.

## Implementation worktrees

Implementation never runs in the base worktree. Allocate one to three READY, unblocked cards with:

```bash
python3 .ai-workflow/scripts/worktree.py allocate AWM-008 AWM-009 AWM-010 \
  --now "<ISO-8601 UTC>"
```

Each task receives branch `task/AWM-NNN` and sibling worktree `../ai-workflow-monitor-awm-nnn`. Allocation is serialized through the shared Git directory and checks actual `git worktree list` capacity. A successful allocation records both values on the card and moves it to `IN_PROGRESS`. A fourth active implementation, a dirty base, a blocked/non-READY card, duplicate ID, unverified existing branch or existing path blocks the whole preflight.

```bash
python3 .ai-workflow/scripts/worktree.py status
python3 .ai-workflow/scripts/worktree.py validate
```

## Releasing a worktree

At the end of an execution the manager runs the configured release from the main checkout. Completed, explicitly cancelled and blocked validation runs release their slots at the end of execution. A blocked flag alone does not end a run. Leave active or dirty checkouts alone. Finish all writers, commit the intended changes on the task branch and verify the full task revision against the handoff. Save the evidence on the original card and under its report directory. Preserve generated build reports locally before cleanup.

```bash
python3 .ai-workflow/scripts/worktree.py release "AWM-NNN" --revision "<verified full commit>" --now "<ISO-8601 UTC>"
python3 .ai-workflow/scripts/worktree.py validate
python3 .ai-workflow/scripts/kanban.py validate
python3 .ai-workflow/scripts/worktree.py status
```

The command checks the assigned branch, path, revision and card under the allocation lock. It refuses unintended changes, untracked files and ignored files. Move only known generated artifacts to safe local storage before release. Leave unknown files in place and report the blocker. Never use forced removal. Save the resulting card and board together. The task branch, implementation, review history and reports remain available.

For an ended blocked validation, the manager records the failed checks before invoking release. The command records `VALIDATION → CANCELLED → BACKLOG` under the Kanban lock. Cancellation closes only the execution. The card retains its blocker, open question and full branch revision, freeing the checkout and validation capacity without marking work accepted.

After resolving the blocker and rechecking readiness, use the normal allocator on the same READY card. It restores the recorded branch only at the retained revision. A missing or changed branch stops allocation for reconciliation. Never create a replacement ID or discard the retained commit.

## Stored methodology data

Each card retains state, blocker, owner, priority, class of service, dependencies, AI budget, worktree/branch assignment, timestamps, transition history, open questions, decisions, updated-document references, and Definition of Done status. These records support flow analysis without persisting prompts, secrets, or raw tool output.

Task types prevent false readiness:

- `DECISION`: human/product/security decision work; never receives an implementation worktree.
- `IMPLEMENTATION`: project-changing work eligible for a worktree when READY and unblocked.
- `SPIKE`: bounded evidence-producing project work eligible for a worktree.
- `REFINEMENT`: documentation and decomposition work; never receives an implementation worktree.
