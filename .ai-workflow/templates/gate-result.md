# Deterministic Gate Result

| Field | Value |
|---|---|
| Gate | `<gate-id>` |
| Result | `PASSED | FAILED | BLOCKED | NOT_APPLICABLE` |
| Workflow execution ID | `<workflow-execution-id>` |
| Task/work item/attempt | `<identifiers>` |
| Agent execution ID | `<checker-execution-id>` |
| Worktree and revision | `<path and commit>` |
| Command | `<exact command>` |
| Tool version | `<version>` |
| Started/completed | `<RFC-3339 timestamps>` |
| Exit status | `<integer or unavailable>` |

## Evidence

- `<report, log, or artifact reference>`

## Safe summary

`<result explanation without credentials, prompt bodies, or unbounded raw output>`

## Handoff

`<responsible owner and reproduction details when FAILED/BLOCKED>`

