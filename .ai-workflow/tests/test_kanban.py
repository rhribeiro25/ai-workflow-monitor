from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
KANBAN_PATH = REPO_ROOT / ".ai-workflow" / "scripts" / "kanban.py"


def load_kanban_module():
    spec = importlib.util.spec_from_file_location("kanban", KANBAN_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load Kanban module")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class KanbanTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.kanban = load_kanban_module()

    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / ".ai-workflow").mkdir()
        (self.root / ".ai-workflow" / "task-sequence.toml").write_text(
            'prefix = "AWM"\nwidth = 3\nfirst_number = 1\nnext_number = 1\nlast_allocated = 0\n',
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self.temp.cleanup()

    def allocate(self, title: str = "Test task") -> str:
        return self.kanban.allocate_task(
            self.root,
            title=title,
            owner="technical_refiner",
            priority="MUST",
            class_of_service="STANDARD",
            dependencies="none",
            budget_minutes=60,
            now="2026-12-26T12:00:00Z",
        )

    def test_allocates_global_sequential_ids_and_cards(self) -> None:
        self.assertEqual("AWM-001", self.allocate("First"))
        self.assertEqual("AWM-002", self.allocate("Second"))
        self.assertTrue((self.root / "docs/kanban/tasks/AWM-001.md").is_file())
        registry = (self.root / ".ai-workflow/task-sequence.toml").read_text(encoding="utf-8")
        self.assertIn("next_number = 3", registry)
        self.assertIn("last_allocated = 2", registry)

    def test_moves_card_and_records_transition(self) -> None:
        task_id = self.allocate()
        self.kanban.move_task(
            self.root,
            task_id,
            to_state="READY",
            actor="workflow_manager",
            reason="Dependencies resolved",
            now="2026-12-26T12:05:00Z",
        )
        card = (self.root / f"docs/kanban/tasks/{task_id}.md").read_text(encoding="utf-8")
        self.assertIn("| State | READY |", card)
        self.assertIn("| 2026-12-26T12:05:00Z | BACKLOG | READY | workflow_manager | Dependencies resolved |", card)

    def test_question_blocks_then_answer_records_docs_and_unblocks(self) -> None:
        task_id = self.allocate()
        updated_doc = self.root / "docs/refinement/decision.md"
        updated_doc.parent.mkdir(parents=True)
        updated_doc.write_text("decision\n", encoding="utf-8")
        self.kanban.record_question(
            self.root,
            task_id,
            question_id="Q-001",
            owner="Product Owner",
            question="Which option?",
            context="The requirement is ambiguous.",
            options="A: simple; B: flexible",
            recommendation="A",
            affected_docs="docs/refinement/decision.md",
            reason="Product decision required",
            now="2026-12-26T12:10:00Z",
        )
        self.kanban.record_answer(
            self.root,
            task_id,
            question_id="Q-001",
            answer="Choose A",
            updated_docs=["docs/refinement/decision.md"],
            actor="human",
            now="2026-12-26T12:15:00Z",
        )
        card = (self.root / f"docs/kanban/tasks/{task_id}.md").read_text(encoding="utf-8")
        self.assertIn("| Blocked | false |", card)
        self.assertIn("| Current question | none |", card)
        self.assertIn("| Q-001 | Choose A | docs/refinement/decision.md | human |", card)

    def test_done_requires_explicit_definition_of_done_confirmation(self) -> None:
        task_id = self.allocate()
        for state in ("READY", "IN_PROGRESS", "VALIDATION", "REVIEW", "ACCEPTANCE"):
            self.kanban.move_task(
                self.root,
                task_id,
                to_state=state,
                actor="workflow_manager",
                reason="Progress",
                now="2026-12-26T12:20:00Z",
            )
        with self.assertRaisesRegex(ValueError, "Definition of Done"):
            self.kanban.move_task(
                self.root,
                task_id,
                to_state="DONE",
                actor="product_owner",
                reason="Accepted",
                now="2026-12-26T12:30:00Z",
            )

    def test_validates_registry_against_allocated_cards(self) -> None:
        self.allocate()
        self.assertEqual([], self.kanban.validate_repository(self.root))
        (self.root / ".ai-workflow/task-sequence.toml").write_text(
            'prefix = "AWM"\nwidth = 3\nfirst_number = 1\nnext_number = 1\nlast_allocated = 0\n',
            encoding="utf-8",
        )
        errors = self.kanban.validate_repository(self.root)
        self.assertTrue(any("next_number" in error for error in errors), errors)

    def test_detects_a_gap_in_the_persisted_task_sequence(self) -> None:
        self.allocate("First")
        self.allocate("Second")
        (self.root / "docs/kanban/tasks/AWM-001.md").unlink()
        errors = self.kanban.validate_repository(self.root)
        self.assertTrue(any("missing persisted task IDs" in error for error in errors), errors)

    def test_retired_number_is_accounted_for_and_never_allocated_again(self):
        self.allocate("Original")
        self.allocate("Duplicate")
        registry = self.root / ".ai-workflow/task-sequence.toml"
        with registry.open("a") as stream:
            stream.write('\n[retired]\nAWM-002 = "AWM-001"\n')
        self.assertTrue(self.kanban.validate_repository(self.root))
        (self.root / "docs/kanban/tasks/AWM-002.md").unlink()
        self.assertEqual([], self.kanban.validate_repository(self.root))
        self.assertEqual("AWM-003", self.allocate("Independent outcome"))
        self.assertEqual([], self.kanban.validate_repository(self.root))
        (self.root / "docs/kanban/tasks/AWM-001.md").unlink()
        self.assertTrue(any("target" in e for e in self.kanban.validate_repository(self.root)))

    def test_allocation_rejects_rewound_counter_pointing_to_retired_id(self):
        self.allocate("Original")
        registry = self.root / ".ai-workflow/task-sequence.toml"
        with registry.open("a") as stream:
            stream.write('\n[retired]\nAWM-002 = "AWM-001"\n')
        before = registry.read_bytes()
        with self.assertRaisesRegex(ValueError, "retired"):
            self.allocate("Another outcome")
        self.assertEqual(before, registry.read_bytes())
        self.assertFalse((self.root / "docs/kanban/tasks/AWM-002.md").exists())

    def test_promote_preserves_completed_decision_and_restarts_readiness_on_same_card(self):
        task = self.kanban.allocate_task(
            self.root, title="Decide retention", owner="product_owner", priority="MUST",
            class_of_service="STANDARD", dependencies="none", budget_minutes=30,
            now="2026-12-26T12:00:00Z", task_type="DECISION",
        )

        def promote(dependencies="none"):
            self.kanban.promote_task(
                self.root, task, title="Apply retention", owner="kotlin_developer",
                budget_minutes=45, dependencies=dependencies, scope="Approved UTC cutoff policy",
                now="2026-12-27T12:00:00Z",
            )

        with self.assertRaises(ValueError):
            promote()
        for state in ("READY", "IN_PROGRESS", "VALIDATION", "REVIEW", "ACCEPTANCE", "DONE"):
            self.kanban.move_task(
                self.root, task, to_state=state, actor="product_owner", reason="Decision evidence",
                now="2026-12-26T13:00:00Z", definition_of_done_confirmed=True,
            )
        registry = self.root / ".ai-workflow/task-sequence.toml"
        before = registry.read_bytes()
        with self.assertRaisesRegex(ValueError, "itself"):
            promote(dependencies=task)
        promote()
        self.assertEqual(before, registry.read_bytes())
        card = (self.root / "docs/kanban/tasks/AWM-001.md").read_text()
        for value in ("| Task type | IMPLEMENTATION |", "| State | BACKLOG |", "Decide retention",
                      "Apply retention", "Approved UTC cutoff policy", "Decision evidence",
                      "| DONE | BACKLOG |", "| AI execution budget | 45 minutes |"):
            self.assertIn(value, card)
        self.assertIn("Apply retention", (self.root / "docs/kanban/board.md").read_text())
        with self.assertRaises(ValueError):
            promote()
        self.assertEqual([], self.kanban.validate_repository(self.root))

    def test_assigns_branch_and_worktree_to_a_ready_task(self) -> None:
        task_id = self.allocate()
        self.kanban.move_task(
            self.root,
            task_id,
            to_state="READY",
            actor="workflow_manager",
            reason="Ready",
            now="2026-12-26T12:05:00Z",
        )
        self.kanban.assign_worktree(
            self.root,
            task_id,
            branch="task/AWM-001",
            worktree="../ai-workflow-monitor-awm-001",
            now="2026-12-26T12:06:00Z",
        )
        card = (self.root / "docs/kanban/tasks/AWM-001.md").read_text(encoding="utf-8")
        self.assertIn("| Branch | task/AWM-001 |", card)
        self.assertIn("| Worktree | ../ai-workflow-monitor-awm-001 |", card)


if __name__ == "__main__":
    unittest.main()
