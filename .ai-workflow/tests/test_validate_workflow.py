from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
VALIDATOR_PATH = REPO_ROOT / ".ai-workflow" / "scripts" / "validate_workflow.py"
WORKFLOW_PATH = REPO_ROOT / ".ai-workflow" / "workflow.toml"


def load_validator_module():
    spec = importlib.util.spec_from_file_location("validate_workflow", VALIDATOR_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load workflow validator")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class WorkflowValidationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.validator = load_validator_module()
        cls.valid_text = WORKFLOW_PATH.read_text(encoding="utf-8")

    def validate_text(self, text: str) -> list[str]:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "workflow.toml"
            path.write_text(text, encoding="utf-8")
            return self.validator.validate_workflow(path, REPO_ROOT)

    def test_repository_workflow_is_valid(self) -> None:
        self.assertEqual([], self.validator.validate_workflow(WORKFLOW_PATH, REPO_ROOT))

    def test_implementation_pull_request_must_target_main(self):
        for old, new in [
            ('[pull_request_policy]', '[disabled_pull_request_policy]'),
            ('base_branch = "main"', 'base_branch = "other"'),
            ('blocked_validation = "draft"', 'blocked_validation = "ready"'),
            ('"pull-request-to-main-recorded",', ''),
        ]:
            with self.subTest(change=old):
                self.assertIn(old, self.valid_text)
                errors = self.validate_text(self.valid_text.replace(old, new))
                self.assertTrue(any("pull_request_policy" in error for error in errors), errors)

    def test_same_task_implementation_is_required(self):
        invalid = self.valid_text.replace("preserve_task_id_for_implementation = true",
                                          "preserve_task_id_for_implementation = false")
        self.assertTrue(any("preserve_task_id" in e for e in self.validate_text(invalid)))

    def test_rejects_missing_routing_and_invalid_candidates(self):
        for old, new in [("[model_routing]", "[disabled_routing]"),
                         ("gpt-6.3-astra:high", "external:high"),
                         ("gpt-6.3-astra:high", "gpt-6.3-astra:low")]:
            errors = self.validate_text(self.valid_text.replace(old, new))
            self.assertTrue(any("model_routing" in error for error in errors), errors)

    def test_review_role_cannot_be_routed_to_authoring_skill(self):
        invalid = self.valid_text.replace('skill = "independent-review"', 'skill = "test-engineering"')
        self.assertTrue(any("independent-review" in e for e in self.validate_text(invalid)))

    def test_preserves_tool_only_and_high_risk_boundaries(self):
        for old, new in [
            ('skill = "deterministic-quality-gates"\nmode = "deterministic"',
             'skill = "deterministic-quality-gates"\nmode = "sequential"'),
            ('provider = "CODEX"', 'provider = "unknown"'),
            ('"sofia_security_review", "finding_triage"', '"finding_triage"'),
            ('"request_intake", "story_publish"', '"implementation_green", "story_publish"'),
            ('"gpt-6.2-sol:medium", "gpt-6.3-astra:medium"', '"gpt-6-luna:high"'),
        ]:
            with self.subTest(change=old):
                self.assertTrue(self.validate_text(self.valid_text.replace(old, new)))

    def test_rejects_duplicate_stage_ids(self) -> None:
        invalid = self.valid_text + "\n[[stages]]\nid = \"request_intake\"\n"
        errors = self.validate_text(invalid)
        self.assertTrue(any("duplicate stage id" in error for error in errors), errors)

    def test_rejects_unknown_agent(self) -> None:
        invalid = self.valid_text.replace(
            '\nagent = "workflow_manager"',
            '\nagent = "missing_agent"',
            1,
        )
        errors = self.validate_text(invalid)
        self.assertTrue(any("unknown agent 'missing_agent'" in error for error in errors), errors)

    def test_rejects_dependency_cycle(self) -> None:
        invalid = self.valid_text + """

[[stages]]
id = "cycle_a"
agent = "workflow_manager"
skill = "hybrid-workflow-orchestration"
mode = "sequential"
depends_on = ["cycle_b"]

[[stages]]
id = "cycle_b"
agent = "workflow_manager"
skill = "hybrid-workflow-orchestration"
mode = "sequential"
depends_on = ["cycle_a"]
"""
        errors = self.validate_text(invalid)
        self.assertTrue(any("dependency cycle" in error for error in errors), errors)

    def test_rejects_policy_threshold_drift(self) -> None:
        invalid = self.valid_text.replace("max_concurrent_tasks = 3", "max_concurrent_tasks = 4")
        invalid = invalid.replace("maximum_correction_attempts = 10", "maximum_correction_attempts = 11")
        invalid = invalid.replace("minimum_line_coverage = 95", "minimum_line_coverage = 90")
        errors = self.validate_text(invalid)
        self.assertTrue(any("max_concurrent_tasks must equal 3" in error for error in errors), errors)
        self.assertTrue(any("maximum_correction_attempts must equal 10" in error for error in errors), errors)
        self.assertTrue(any("minimum_line_coverage must equal 95" in error for error in errors), errors)

    def test_rejects_refinement_work_items_larger_than_one_ai_hour(self) -> None:
        invalid = self.valid_text.replace(
            "ai_work_item_maximum_minutes = 60",
            "ai_work_item_maximum_minutes = 90",
        )
        errors = self.validate_text(invalid)
        self.assertTrue(any("ai_work_item_maximum_minutes must equal 60" in error for error in errors), errors)

    def test_rejects_incomplete_refinement_outputs(self) -> None:
        invalid = self.valid_text.replace(
            '  "technology-selection",\n',
            "",
            1,
        )
        errors = self.validate_text(invalid)
        self.assertTrue(any("technical_refinement outputs are missing" in error for error in errors), errors)

    def test_requires_real_time_human_question_policy(self) -> None:
        invalid = self.valid_text.replace(
            'delivery_during_active_session = "ask-immediately"',
            'delivery_during_active_session = "defer"',
        )
        errors = self.validate_text(invalid)
        self.assertTrue(
            any("interaction_policy.delivery_during_active_session" in error for error in errors),
            errors,
        )

    def test_requires_global_sequential_awm_task_ids(self) -> None:
        invalid = self.valid_text.replace('prefix = "AWM"', 'prefix = "TASK"', 1)
        errors = self.validate_text(invalid)
        self.assertTrue(any("task_id_policy.prefix" in error for error in errors), errors)

        invalid_start = self.valid_text.replace("first_number = 1", "first_number = 0", 1)
        errors = self.validate_text(invalid_start)
        self.assertTrue(any("task_id_policy.first_number" in error for error in errors), errors)

    def test_rejects_kanban_wip_above_concurrency_limit(self) -> None:
        invalid = self.valid_text.replace("in_progress_wip_limit = 3", "in_progress_wip_limit = 4")
        errors = self.validate_text(invalid)
        self.assertTrue(any("kanban_policy.in_progress_wip_limit" in error for error in errors), errors)

    def test_refine_flow_must_publish_kanban_cards(self) -> None:
        invalid = self.valid_text.replace('  "kanban_publish",\n', "", 1)
        errors = self.validate_text(invalid)
        self.assertTrue(any("refine flow must include kanban_publish" in error for error in errors), errors)

    def test_requires_source_to_output_trigger_contracts(self) -> None:
        invalid = self.valid_text.replace(
            'output_template = "docs/stories/{file_name}.md"',
            'output_template = "docs/stories/other.md"',
            1,
        )
        errors = self.validate_text(invalid)
        self.assertTrue(any("triggers.create_story.output_template" in error for error in errors), errors)

        invalid = self.valid_text.replace(
            'output_template = "docs/kanban/{file_name}.md"',
            'output_template = "docs/refinement/{file_name}.md"',
            1,
        )
        errors = self.validate_text(invalid)
        self.assertTrue(any("triggers.refine.output_template" in error for error in errors), errors)

    def test_implement_trigger_requires_comma_separated_awm_ids(self) -> None:
        invalid = self.valid_text.replace(
            'separator = ","',
            'separator = "space"',
            1,
        )
        errors = self.validate_text(invalid)
        self.assertTrue(any("triggers.implement.separator" in error for error in errors), errors)

        invalid_maximum = self.valid_text.replace("maximum_tasks = 3", "maximum_tasks = 4", 1)
        errors = self.validate_text(invalid_maximum)
        self.assertTrue(any("triggers.implement.maximum_tasks" in error for error in errors), errors)

    def test_worktree_policy_limits_active_implementations_to_three(self) -> None:
        invalid = self.valid_text.replace(
            "max_active_implementation_worktrees = 3",
            "max_active_implementation_worktrees = 4",
            1,
        )
        errors = self.validate_text(invalid)
        self.assertTrue(
            any("worktree_policy.max_active_implementation_worktrees" in error for error in errors),
            errors,
        )

    def test_worktree_cleanup_is_required(self) -> None:
        invalid = self.valid_text.replace('release_on_finish = true', 'release_on_finish = false', 1)
        self.assertTrue(any("worktree_policy.release_on_finish" in e for e in self.validate_text(invalid)))

    def test_worktree_cleanup_includes_ended_blocked_validation(self) -> None:
        invalid = self.valid_text.replace('release_on_blocked_validation = true',
                                          'release_on_blocked_validation = false', 1)
        errors = self.validate_text(invalid)
        self.assertTrue(any("worktree_policy.release_on_blocked_validation" in e for e in errors))

    def test_documentation_policy_requires_english(self) -> None:
        invalid = self.valid_text.replace(
            'required_language = "English"',
            'required_language = "Portuguese"',
            1,
        )
        errors = self.validate_text(invalid)
        self.assertTrue(any("documentation_policy.required_language" in error for error in errors), errors)


if __name__ == "__main__":
    unittest.main()

