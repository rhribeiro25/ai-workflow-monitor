import json
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
ROUTER = ROOT / ".ai-workflow/scripts/route_model.py"
MODELS = ["gpt-6-luna:high", "gpt-6.2-sol:medium", "gpt-6.3-astra:high"]


class RoutingTest(unittest.TestCase):
    def run_route(self, stage, workload, models):
        args = [sys.executable, str(ROUTER), stage, "--workload", workload]
        for pair in models:
            args.extend(["--available", pair])
        return subprocess.run(args, cwd=ROOT, capture_output=True, text=True, timeout=5)

    def route(self, stage, workload="standard", models=MODELS):
        result = self.run_route(stage, workload, models)
        self.assertEqual(0, result.returncode, result.stderr)
        return json.loads(result.stdout)

    def test_same_role_can_escalate_without_changing_specialty(self):
        for workload, expected in [("standard", "gpt-6.2-sol"), ("complex", "gpt-6.3-astra"),
                                   ("sensitive", "gpt-6.3-astra")]:
            route = self.route("implementation_green", workload)
            self.assertEqual(("kotlin_developer", "kotlin-tdd-implementation", expected),
                             (route["agent"], route["skill"], route["model"]))

    def test_lightweight_route_only_for_routine_work_on_eligible_stage(self):
        self.assertEqual("gpt-6-luna", self.route("story_publish", "routine")["model"])
        self.assertEqual("gpt-6.2-sol", self.route("implementation_green", "routine")["model"])

    def test_independent_assessments_have_a_reasoning_floor(self):
        for stage, role in [("aria_quality_review", "aria"), ("yuki_architecture_review", "yuki"),
                            ("sofia_security_review", "sofia"), ("product_acceptance", "product_owner")]:
            route = self.route(stage, "routine")
            self.assertEqual((role, True, "high"), (route["agent"], route["read_only"], route["effort"]))
            self.assertEqual("inherit", self.route(stage, "routine", MODELS[:2])["action"])

    def test_deterministic_stages_never_delegate(self):
        for stage in ["kanban_publish", "worktree_allocation", "quality_gates", "revalidation",
                      "pull_request_readiness", "cicd"]:
            route = self.route(stage, "sensitive")
            self.assertEqual("tools", route["action"])
            self.assertIsNone(route["model"])

    def test_sensitive_publication_escalates_and_ignores_client_order(self):
        route = self.route("story_publish", "sensitive", ["gpt-6.2-sol:high", *MODELS])
        self.assertEqual(("gpt-6.3-astra", "high"), (route["model"], route["effort"]))

    def test_only_confirmed_pairs_are_eligible(self):
        for choices in [[], ["gpt-6.3-astra:low", "unknown:high"]]:
            route = self.route("architecture_definition", models=choices)
            self.assertEqual("inherit", route["action"])
            self.assertIsNone(route["model"])
        fallback = self.route("architecture_definition", models=["gpt-6.2-sol:high"])
        self.assertEqual(("gpt-6.2-sol", "high"), (fallback["model"], fallback["effort"]))
        self.assertEqual("preferred-unavailable", fallback["reason"])
        self.assertEqual(["gpt-6.3-astra:high", "gpt-6.2-astra:high"], fallback["skipped"])

    def test_unknown_stage_or_workload_cannot_dispatch(self):
        for args in [("publish_anything", "routine"), ("implementation_green", "skip")]:
            result = self.run_route(*args, MODELS)
            self.assertNotEqual(0, result.returncode)
            self.assertEqual("", result.stdout)
