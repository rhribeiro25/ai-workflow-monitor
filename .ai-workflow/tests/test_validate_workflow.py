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


if __name__ == "__main__":
    unittest.main()

