#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
import sys
import tomllib
from collections import Counter
from pathlib import Path
from typing import Any


EXPECTED_REVIEWERS = {"aria", "yuki", "sofia"}
TOOL_STAGES = {
    "kanban_publish", "worktree_allocation", "quality_gates", "revalidation",
    "pull_request_readiness", "cicd",
}
EXPECTED_TRIGGERS = {"create_story", "refine", "implement"}
EXPECTED_FLOWS = {"create_story", "refine", "implement"}
EXPECTED_TERMINAL_STATES = {"COMPLETED", "REJECTED", "CANCELLED", "FAILED"}
EXPECTED_KANBAN_COLUMNS = [
    "BACKLOG",
    "READY",
    "IN_PROGRESS",
    "VALIDATION",
    "REVIEW",
    "ACCEPTANCE",
    "DONE",
    "CANCELLED",
]
EXPECTED_REFINEMENT_OUTPUTS = {
    "technical-specification",
    "technology-selection",
    "architecture-blueprint",
    "design-pattern-rationale",
    "one-hour-ai-work-items",
    "work-item-dependency-graph",
    "test-strategy",
    "risk-register",
}
EXPECTED_REFINEMENT_WORK_ITEM_FIELDS = {
    "id",
    "outcome",
    "requirement_traceability",
    "dependencies",
    "owner",
    "file_or_component_scope",
    "technology_and_architecture_constraints",
    "design_patterns",
    "tdd_red_test",
    "test_commands",
    "acceptance_criteria",
    "definition_of_done",
    "ai_execution_budget_minutes",
    "risks_and_assumptions",
}


def _read_toml(path: Path) -> dict[str, Any]:
    with path.open("rb") as stream:
        return tomllib.load(stream)


def _agent_names(repo_root: Path, errors: list[str]) -> set[str]:
    names: set[str] = set()
    agent_dir = repo_root / ".codex" / "agents"
    if not agent_dir.is_dir():
        errors.append("missing .codex/agents directory")
        return names
    for path in sorted(agent_dir.glob("*.toml")):
        try:
            data = _read_toml(path)
        except (OSError, tomllib.TOMLDecodeError) as error:
            errors.append(f"invalid agent file {path.relative_to(repo_root)}: {error}")
            continue
        name = data.get("name")
        if not isinstance(name, str) or not name:
            errors.append(f"agent file {path.relative_to(repo_root)} has no name")
        elif name in names:
            errors.append(f"duplicate agent name '{name}'")
        else:
            names.add(name)
    return names


def _skill_names(repo_root: Path, errors: list[str]) -> set[str]:
    names: set[str] = set()
    skill_dir = repo_root / ".agents" / "skills"
    if not skill_dir.is_dir():
        errors.append("missing .agents/skills directory")
        return names
    for path in sorted(skill_dir.glob("*/SKILL.md")):
        text = path.read_text(encoding="utf-8")
        match = re.search(r"(?m)^name:\s*['\"]?([a-z0-9-]+)['\"]?\s*$", text)
        if not match:
            errors.append(f"skill file {path.relative_to(repo_root)} has no valid name")
            continue
        name = match.group(1)
        if name in names:
            errors.append(f"duplicate skill name '{name}'")
        names.add(name)
    return names


def _detect_cycle(dependencies: dict[str, list[str]]) -> list[str] | None:
    visiting: set[str] = set()
    visited: set[str] = set()
    path: list[str] = []

    def visit(node: str) -> list[str] | None:
        if node in visiting:
            start = path.index(node)
            return path[start:] + [node]
        if node in visited:
            return None
        visiting.add(node)
        path.append(node)
        for dependency in dependencies.get(node, []):
            cycle = visit(dependency)
            if cycle:
                return cycle
        path.pop()
        visiting.remove(node)
        visited.add(node)
        return None

    for node in dependencies:
        cycle = visit(node)
        if cycle:
            return cycle
    return None


def _validate_routing(policy: Any, stages: dict[str, dict[str, Any]]) -> list[str]:
    if not isinstance(policy, dict):
        return ["model_routing must be a table"]
    errors = []
    for tier in ("routine", "standard", "deep"):
        pairs = policy.get(tier)
        if not isinstance(pairs, list) or not pairs:
            errors.append(f"model_routing.{tier} requires ordered candidates")
            continue
        for pair in pairs:
            if not isinstance(pair, str) or not re.fullmatch(
                r"gpt-[0-9]+(?:\.[0-9]+)?-(?:astra|sol|luna):(?:low|medium|high)", pair
            ):
                errors.append(f"model_routing.{tier} requires Codex model:effort pairs")
            elif tier == "standard" and (pair.endswith(":low") or "-luna:" in pair):
                errors.append("model_routing.standard requires medium or high effort on Astra or Sol")
            elif tier == "deep" and (not pair.endswith(":high") or "-luna:" in pair):
                errors.append("model_routing.deep requires high effort on Astra or Sol")
    eligible = {key for key, stage in stages.items() if stage.get("mode") != "deterministic"}
    groups = {}
    for key in ("routine_stages", "deep_stages"):
        values = policy.get(key)
        if not isinstance(values, list) or not all(isinstance(s, str) and s in eligible for s in values):
            errors.append(f"model_routing.{key} must list known non-deterministic stages")
            continue
        groups[key] = set(values)
    if len(groups) == 2:
        routine, deep = groups["routine_stages"], groups["deep_stages"]
        if routine & deep or routine - {"request_intake", "story_publish", "acceptance_report"}:
            errors.append("model_routing.routine_stages may only contain unambiguous clerical stages")
        for key, stage in stages.items():
            if stage.get("agent") in EXPECTED_REVIEWERS or key == "product_acceptance":
                if key not in deep or stage.get("read_only") is not True:
                    errors.append(f"model_routing requires deep read-only assessment for {key}")
    return errors


def validate_workflow(path: Path, repo_root: Path) -> list[str]:
    try:
        data = _read_toml(path)
    except FileNotFoundError:
        return [f"workflow definition not found: {path}"]
    except tomllib.TOMLDecodeError as error:
        return [f"invalid workflow TOML: {error}"]
    return validate_definition(data, repo_root)


def validate_definition(data: dict[str, Any], repo_root: Path) -> list[str]:
    errors: list[str] = []

    workflow = data.get("workflow", {})
    expected_values = {
        "max_concurrent_tasks": 3,
        "maximum_correction_attempts": 10,
        "minimum_line_coverage": 95,
        "manager_agent": "workflow_manager",
        "final_acceptance_agent": "product_owner",
        "provider": "CODEX",
    }
    for key, expected in expected_values.items():
        actual = workflow.get(key)
        if actual != expected:
            errors.append(f"workflow.{key} must equal {expected!r}, found {actual!r}")
    if workflow.get("fail_closed") is not True:
        errors.append("workflow.fail_closed must be true")

    agents = _agent_names(repo_root, errors)
    skills = _skill_names(repo_root, errors)

    stages = data.get("stages", [])
    if not isinstance(stages, list) or not stages:
        errors.append("workflow must define stages")
        stages = []
    stage_ids = [stage.get("id") for stage in stages]
    for stage_id, count in Counter(stage_ids).items():
        if stage_id and count > 1:
            errors.append(f"duplicate stage id '{stage_id}'")
    known_stage_ids = {stage_id for stage_id in stage_ids if isinstance(stage_id, str)}

    dependencies: dict[str, list[str]] = {}
    stage_by_id: dict[str, dict[str, Any]] = {}
    for index, stage in enumerate(stages):
        stage_id = stage.get("id")
        if not isinstance(stage_id, str) or not stage_id:
            errors.append(f"stage at index {index} has no id")
            continue
        stage_by_id.setdefault(stage_id, stage)
        agent = stage.get("agent")
        skill = stage.get("skill")
        if agent not in agents:
            errors.append(f"stage '{stage_id}' references unknown agent '{agent}'")
        if skill not in skills:
            errors.append(f"stage '{stage_id}' references unknown skill '{skill}'")
        depends_on = stage.get("depends_on", [])
        if not isinstance(depends_on, list) or not all(isinstance(item, str) for item in depends_on):
            errors.append(f"stage '{stage_id}' has invalid depends_on")
            depends_on = []
        dependencies[stage_id] = depends_on
        for dependency in depends_on:
            if dependency not in known_stage_ids:
                errors.append(f"stage '{stage_id}' references unknown dependency '{dependency}'")
        if stage.get("mode") not in {"sequential", "parallel", "hierarchical", "handoff", "deterministic"}:
            errors.append(f"stage '{stage_id}' has invalid mode")
        if stage.get("mode") == "parallel" and not stage.get("parallel_group"):
            errors.append(f"parallel stage '{stage_id}' has no parallel_group")
        if not stage.get("outputs"):
            errors.append(f"stage '{stage_id}' has no declared outputs")

    pr_policy = data.get("pull_request_policy")
    if pr_policy != {
        "base_branch": "main",
        "required_for_implementation_completion": True,
        "reuse_existing": True,
        "blocked_validation": "draft",
        "merge": "separate-authorization",
    }:
        errors.append("pull_request_policy must require a PR to main and keep blocked runs in draft")
    pr_stage = stage_by_id.get("pull_request_readiness", {})
    if ("pull-request-url" not in (pr_stage.get("outputs") or [])
            or pr_stage.get("condition") != "acceptance-approved"
            or pr_stage.get("mandatory") is not True):
        errors.append("pull_request_policy requires a mandatory publication stage after acceptance")
    completion = data.get("acceptance_policy", {}).get("completion_requires", [])
    if "pull-request-to-main-recorded" not in completion:
        errors.append("pull_request_policy requires the PR to main to be recorded before completion")

    errors.extend(_validate_routing(data.get("model_routing"), stage_by_id))
    cycle = _detect_cycle(dependencies)
    if cycle:
        errors.append(f"dependency cycle detected: {' -> '.join(cycle)}")

    triggers = data.get("triggers", {})
    if set(triggers) != EXPECTED_TRIGGERS:
        errors.append(f"triggers must be exactly {sorted(EXPECTED_TRIGGERS)}")
    flows = data.get("flows", {})
    if set(flows) != EXPECTED_FLOWS:
        errors.append(f"flows must be exactly {sorted(EXPECTED_FLOWS)}")
    for trigger_name, trigger in triggers.items():
        flow = trigger.get("flow")
        if flow not in flows:
            errors.append(f"trigger '{trigger_name}' references unknown flow '{flow}'")

    expected_trigger_contracts = {
        "create_story": {
            "syntax": 'create story for "docs/specification/<file-name>.md"',
            "source_pattern": r"^docs/specification/[a-z0-9][a-z0-9-]*\.md$",
            "output_template": "docs/stories/{file_name}.md",
            "same_basename": True,
        },
        "refine": {
            "syntax": 'refine "docs/stories/<file-name>.md"',
            "source_pattern": r"^docs/stories/[a-z0-9][a-z0-9-]*\.md$",
            "output_template": "docs/kanban/{file_name}.md",
            "task_catalog_template": "docs/kanban/{file_name}-tasks.md",
            "same_basename": True,
        },
        "implement": {
            "syntax": "implement <trigram-id>, <trigram-id> [, <trigram-id>...]",
            "task_id_pattern": r"^AWM-\d{3,}$",
            "trigram_id_format": "AWM-NNN",
            "list_pattern": r"^AWM-\d{3,}(,\s*AWM-\d{3,})*$",
            "separator": ",",
            "minimum_tasks": 1,
            "maximum_tasks": 3,
            "output": "project",
        },
    }
    for trigger_name, expected_fields in expected_trigger_contracts.items():
        trigger = triggers.get(trigger_name, {})
        for field, expected in expected_fields.items():
            if trigger.get(field) != expected:
                errors.append(
                    f"triggers.{trigger_name}.{field} must equal {expected!r}, "
                    f"found {trigger.get(field)!r}"
                )
    for flow_name, flow in flows.items():
        flow_stages = flow.get("stages", [])
        if not flow_stages:
            errors.append(f"flow '{flow_name}' has no stages")
        for stage_id in flow_stages:
            if stage_id not in known_stage_ids:
                errors.append(f"flow '{flow_name}' references unknown stage '{stage_id}'")
    if "kanban_publish" not in flows.get("refine", {}).get("stages", []):
        errors.append("refine flow must include kanban_publish")
    if "kanban_publish" not in flows.get("implement", {}).get("stages", []):
        errors.append("implement flow must include kanban_publish")

    kanban_publish = stage_by_id.get("kanban_publish", {})
    for stage_id in sorted(TOOL_STAGES):
        if stage_by_id.get(stage_id, {}).get("mode") != "deterministic":
            errors.append(f"{stage_id} stage must be deterministic")
    required_kanban_outputs = {"awm-task-ids", "kanban-cards", "kanban-board", "task-sequence"}
    missing_kanban_outputs = required_kanban_outputs - set(kanban_publish.get("outputs", []))
    if missing_kanban_outputs:
        errors.append(f"kanban_publish outputs are missing: {sorted(missing_kanban_outputs)}")

    review_policy = data.get("review_policy", {})
    reviewers = set(review_policy.get("required_agents", []))
    if reviewers != EXPECTED_REVIEWERS:
        errors.append(f"review_policy.required_agents must equal {sorted(EXPECTED_REVIEWERS)}")
    expected_review_stages = {
        "aria_quality_review": "aria",
        "yuki_architecture_review": "yuki",
        "sofia_security_review": "sofia",
    }
    for stage_id, reviewer in expected_review_stages.items():
        stage = stage_by_id.get(stage_id, {})
        if stage.get("skill") != "independent-review":
            errors.append(f"review stage '{stage_id}' must use independent-review")
        if stage.get("agent") != reviewer:
            errors.append(f"review stage '{stage_id}' must use agent '{reviewer}'")
        if stage.get("parallel_group") != "independent-reviews":
            errors.append(f"review stage '{stage_id}' must use parallel group 'independent-reviews'")
        if stage.get("read_only") is not True:
            errors.append(f"review stage '{stage_id}' must be read-only by policy")

    acceptance = data.get("acceptance_policy", {})
    if acceptance.get("agent") != "product_owner":
        errors.append("acceptance_policy.agent must equal 'product_owner'")
    acceptance_stage = stage_by_id.get("product_acceptance", {})
    if acceptance_stage.get("agent") != "product_owner":
        errors.append("product_acceptance stage must use product_owner")

    correction = data.get("correction_policy", {})
    if correction.get("maximum_automated_attempts") != 10:
        errors.append("correction_policy.maximum_automated_attempts must equal 10")

    refinement = data.get("refinement_policy", {})
    required_true_flags = {
        "technology_selection_required",
        "technology_evidence_required",
        "alternative_comparison_required",
        "architecture_selection_required",
        "design_pattern_selection_required",
        "pattern_force_and_tradeoff_required",
    }
    for flag in sorted(required_true_flags):
        if refinement.get(flag) is not True:
            errors.append(f"refinement_policy.{flag} must be true")
    if refinement.get("ai_work_item_target_minutes") != 60:
        errors.append("refinement_policy.ai_work_item_target_minutes must equal 60")
    if refinement.get("ai_work_item_maximum_minutes") != 60:
        errors.append("refinement_policy.ai_work_item_maximum_minutes must equal 60")
    if refinement.get("oversized_work_item_action") != "split-or-block":
        errors.append("refinement_policy.oversized_work_item_action must equal 'split-or-block'")
    if refinement.get("uncertain_work_item_action") != "split-or-create-timeboxed-spike":
        errors.append(
            "refinement_policy.uncertain_work_item_action must equal "
            "'split-or-create-timeboxed-spike'"
        )
    if refinement.get("estimation_is_commitment") is not False:
        errors.append("refinement_policy.estimation_is_commitment must be false")
    work_item_fields = set(refinement.get("required_work_item_fields", []))
    if work_item_fields != EXPECTED_REFINEMENT_WORK_ITEM_FIELDS:
        missing = sorted(EXPECTED_REFINEMENT_WORK_ITEM_FIELDS - work_item_fields)
        extra = sorted(work_item_fields - EXPECTED_REFINEMENT_WORK_ITEM_FIELDS)
        errors.append(
            "refinement_policy.required_work_item_fields mismatch: "
            f"missing={missing}, extra={extra}"
        )

    interaction = data.get("interaction_policy", {})
    expected_interaction = {
        "delivery_during_active_session": "ask-immediately",
        "outside_active_session": "persist-question-and-ask-on-resume",
        "pause_scope": "affected-task-branch-only",
        "silence_is_approval": False,
        "record_question_on_kanban_card": True,
        "update_authoritative_docs_after_answer": True,
        "update_kanban_decision_log_after_answer": True,
        "resume_only_after_persisted_updates": True,
    }
    for key, expected in expected_interaction.items():
        if interaction.get(key) != expected:
            errors.append(
                f"interaction_policy.{key} must equal {expected!r}, "
                f"found {interaction.get(key)!r}"
            )
    expected_question_types = {
        "missing-required-input",
        "trigger-ambiguity",
        "unresolved-product-decision",
        "business-ambiguity",
        "material-architecture-choice",
        "security-or-privacy-decision",
        "scope-expansion",
        "risk-acceptance",
    }
    if set(interaction.get("question_types", [])) != expected_question_types:
        errors.append(
            "interaction_policy.question_types must equal "
            f"{sorted(expected_question_types)}"
        )

    task_ids = data.get("task_id_policy", {})
    expected_task_id_values = {
        "prefix": "AWM",
        "trigram": "AWM",
        "numeric_width": 3,
        "first_number": 1,
        "format": "AWM-NNN",
        "sequence_scope": "repository-global",
        "allocation": "serialized-deterministic-allocator",
        "registry": ".ai-workflow/task-sequence.toml",
        "reuse_retired_ids": False,
        "preserve_task_id_for_implementation": True,
        "promotion_command": "python3 .ai-workflow/scripts/kanban.py promote",
        "manual_id_creation": False,
    }
    for key, expected in expected_task_id_values.items():
        if task_ids.get(key) != expected:
            errors.append(
                f"task_id_policy.{key} must equal {expected!r}, found {task_ids.get(key)!r}"
            )

    kanban = data.get("kanban_policy", {})
    if kanban.get("columns") != EXPECTED_KANBAN_COLUMNS:
        errors.append(f"kanban_policy.columns must equal {EXPECTED_KANBAN_COLUMNS}")
    if kanban.get("blocked_is_flag") is not True:
        errors.append("kanban_policy.blocked_is_flag must be true")
    expected_wip_limits = {
        "in_progress_wip_limit": 3,
        "validation_wip_limit": 3,
        "review_wip_limit": 3,
        "acceptance_wip_limit": 1,
    }
    for key, expected in expected_wip_limits.items():
        if kanban.get(key) != expected:
            errors.append(f"kanban_policy.{key} must equal {expected}")
    for flag in (
        "transition_history_required",
        "decision_log_required",
        "timestamps_required",
        "done_requires_definition_of_done",
    ):
        if kanban.get(flag) is not True:
            errors.append(f"kanban_policy.{flag} must be true")

    worktree = data.get("worktree_policy", {})
    expected_worktree_values = {
        "required_for_modifying_work_items": True,
        "max_active_implementation_worktrees": 3,
        "one_task_per_worktree": True,
        "eligible_kanban_state": "READY",
        "blocked_tasks_allowed": False,
        "state_after_allocation": "IN_PROGRESS",
        "base_ref": "main",
        "branch_pattern": "task/<task-id>",
        "worktree_pattern": "../ai-workflow-monitor-<lowercase-task-id>",
        "allocator_command": (
            "python3 .ai-workflow/scripts/worktree.py allocate "
            "<task-ids> --now <iso-8601-utc>"
        ),
        "status_command": "python3 .ai-workflow/scripts/worktree.py status",
        "validation_command": "python3 .ai-workflow/scripts/worktree.py validate",
        "serialized_allocation": True,
        "clean_base_worktree_required": True,
        "exclusive_lease": True,
        "release_on_finish": True,
        "release_on_blocked_validation": True,
        "release_command": (
            "python3 .ai-workflow/scripts/worktree.py release "
            "<task-id> --revision <full-commit> --now <iso-8601-utc>"
        ),
        "cleanup": "clean-checkout-only-retain-branch-and-evidence",
    }
    for key, expected in expected_worktree_values.items():
        if worktree.get(key) != expected:
            errors.append(
                f"worktree_policy.{key} must equal {expected!r}, "
                f"found {worktree.get(key)!r}"
            )

    documentation = data.get("documentation_policy", {})
    expected_documentation_values = {
        "root": "docs",
        "required_language": "English",
        "language_code": "en",
        "non_english_action": "block-and-request-translation",
        "validator_command": "python3 .ai-workflow/scripts/validate_docs.py",
    }
    for key, expected in expected_documentation_values.items():
        if documentation.get(key) != expected:
            errors.append(
                f"documentation_policy.{key} must equal {expected!r}, "
                f"found {documentation.get(key)!r}"
            )

    readiness = data.get("readiness_policy", {})
    expected_readiness_values = {
        "implementation_task_types": ["IMPLEMENTATION", "SPIKE"],
        "ready_requires_unblocked": True,
        "ready_requires_dependencies_satisfied": True,
        "ready_requires_approved_human_decisions": True,
        "independent_tasks_continue_when_others_blocked": True,
        "blocked_resolution": "ask-human-immediately-update-docs-and-revalidate",
        "silent_default_decisions": False,
    }
    for key, expected in expected_readiness_values.items():
        if readiness.get(key) != expected:
            errors.append(
                f"readiness_policy.{key} must equal {expected!r}, "
                f"found {readiness.get(key)!r}"
            )

    technical_refinement = stage_by_id.get("technical_refinement", {})
    refinement_outputs = set(technical_refinement.get("outputs", []))
    missing_refinement_outputs = EXPECTED_REFINEMENT_OUTPUTS - refinement_outputs
    if missing_refinement_outputs:
        errors.append(
            "technical_refinement outputs are missing: "
            f"{sorted(missing_refinement_outputs)}"
        )

    request_intake_outputs = set(stage_by_id.get("request_intake", {}).get("outputs", []))
    required_request_outputs = {
        "request-id",
        "normalized-trigger",
        "validated-source",
        "derived-output-paths",
        "task-set",
        "dependency-graph",
        "initial-state",
    }
    if not required_request_outputs.issubset(request_intake_outputs):
        errors.append(
            "request_intake outputs are missing: "
            f"{sorted(required_request_outputs - request_intake_outputs)}"
        )

    state_machine = data.get("state_machine", {})
    terminal = set(state_machine.get("terminal", []))
    if terminal != EXPECTED_TERMINAL_STATES:
        errors.append(f"terminal states must equal {sorted(EXPECTED_TERMINAL_STATES)}")
    transitions = state_machine.get("transitions", [])
    completion_sources = {transition.get("from") for transition in transitions if "COMPLETED" in transition.get("to", [])}
    if completion_sources != {"ACCEPTING"}:
        errors.append("COMPLETED must be reachable only from ACCEPTING")

    gate_ids: list[str] = []
    for index, gate in enumerate(data.get("quality_gates", [])):
        gate_id = gate.get("id")
        if not gate_id:
            errors.append(f"quality gate at index {index} has no id")
            continue
        gate_ids.append(gate_id)
        if not gate.get("command"):
            errors.append(f"quality gate '{gate_id}' has no command")
        if gate.get("mandatory") is not True:
            errors.append(f"quality gate '{gate_id}' must be mandatory when applicable")
        if not gate.get("evidence"):
            errors.append(f"quality gate '{gate_id}' has no evidence contract")
    for gate_id, count in Counter(gate_ids).items():
        if count > 1:
            errors.append(f"duplicate quality gate id '{gate_id}'")
    coverage_gates = [gate for gate in data.get("quality_gates", []) if gate.get("id") == "coverage"]
    if len(coverage_gates) != 1 or coverage_gates[0].get("threshold") != 95:
        errors.append("coverage quality gate threshold must equal 95")

    approvals = {approval.get("id") for approval in data.get("approvals", [])}
    required_approvals = {
        "material-architecture-change",
        "breaking-api-change",
        "destructive-data-change",
        "production-change",
        "security-sensitive-decision",
        "business-ambiguity",
        "scope-expansion",
        "risk-acceptance",
    }
    missing_approvals = required_approvals - approvals
    if missing_approvals:
        errors.append(f"missing approval policies: {sorted(missing_approvals)}")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate the repository AI workflow definition")
    parser.add_argument(
        "--workflow",
        type=Path,
        default=None,
        help="Path to workflow TOML (default: <repo>/.ai-workflow/workflow.toml)",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=None,
        help="Repository root (default: inferred from this script)",
    )
    args = parser.parse_args()
    inferred_root = Path(__file__).resolve().parents[2]
    repo_root = (args.repo_root or inferred_root).resolve()
    workflow_path = (args.workflow or repo_root / ".ai-workflow" / "workflow.toml").resolve()
    errors = validate_workflow(workflow_path, repo_root)
    if errors:
        print("Workflow validation: FAILED", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print(f"Workflow validation: PASSED ({workflow_path})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

