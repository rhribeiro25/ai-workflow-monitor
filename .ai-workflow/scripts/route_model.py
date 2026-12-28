"""Select one Codex dispatch from trusted workflow and client capabilities."""

import argparse
import json
import tomllib
from pathlib import Path

from validate_workflow import validate_definition


ROOT = Path(__file__).resolve().parents[2]


def select_route(stage, policy, workload, available):
    stage_id = stage["id"]
    result = {
        "stage": stage_id,
        "agent": stage["agent"],
        "skill": stage["skill"],
        "read_only": stage.get("read_only", False),
        "model": None,
        "effort": None,
    }
    if stage["mode"] == "deterministic":
        return dict(result, action="tools", reason="deterministic")

    if stage_id in policy["deep_stages"] or workload in ("complex", "sensitive"):
        tier = "deep"
    elif stage_id in policy["routine_stages"] and workload == "routine":
        tier = "routine"
    else:
        tier = "standard"

    result.update(tier=tier, workload=workload)
    for index, pair in enumerate(policy[tier]):
        if pair in available:
            model, effort = pair.split(":")
            return dict(result, action="select", model=model, effort=effort,
                        reason="preferred" if index == 0 else "preferred-unavailable",
                        skipped=policy[tier][:index])
    return dict(result, action="inherit", reason="no-confirmed-pair")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", help="Workflow stage ID")
    parser.add_argument("--workload", choices=["routine", "standard", "complex", "sensitive"],
                        default="standard")
    parser.add_argument("--available", action="append", default=[], metavar="MODEL:EFFORT",
                        help="Repeat for each supported pair from the active client")
    args = parser.parse_args()
    try:
        with (ROOT / ".ai-workflow/workflow.toml").open("rb") as stream:
            workflow = tomllib.load(stream)
    except (OSError, tomllib.TOMLDecodeError) as error:
        parser.error(str(error))
    errors = validate_definition(workflow, ROOT)
    if errors:
        parser.error("\n".join(errors))
    stages = {s["id"]: s for s in workflow["stages"]}
    if args.stage not in stages:
        parser.error("Unknown workflow stage")
    route = select_route(stages[args.stage], workflow["model_routing"], args.workload,
                         set(args.available))
    print(json.dumps(route, sort_keys=True))


if __name__ == "__main__":
    main()
