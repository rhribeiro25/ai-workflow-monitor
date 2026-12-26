from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
WORKTREE_PATH = REPO_ROOT / ".ai-workflow" / "scripts" / "worktree.py"
KANBAN_PATH = REPO_ROOT / ".ai-workflow" / "scripts" / "kanban.py"


def load_worktree_module():
    spec = importlib.util.spec_from_file_location("worktree", WORKTREE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load worktree module")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class WorktreeAllocationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.worktree = load_worktree_module()

    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        card_dir = self.root / "docs/kanban/tasks"
        card_dir.mkdir(parents=True)
        for number in range(1, 5):
            (card_dir / f"AWM-{number:03d}.md").write_text(
                f"# AWM-{number:03d} — Task\n\n"
                "| Field | Value |\n|---|---|\n"
                f"| Task ID | AWM-{number:03d} |\n"
                "| Task type | IMPLEMENTATION |\n"
                "| State | READY |\n| Blocked | false |\n",
                encoding="utf-8",
            )

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_accepts_up_to_three_ready_unblocked_tasks(self) -> None:
        errors = self.worktree.validate_allocation(
            self.root,
            ["AWM-001", "AWM-002", "AWM-003"],
            active_task_ids=set(),
        )
        self.assertEqual([], errors)

    def test_rejects_a_fourth_concurrent_task(self) -> None:
        errors = self.worktree.validate_allocation(
            self.root,
            ["AWM-002", "AWM-003", "AWM-004"],
            active_task_ids={"AWM-001"},
        )
        self.assertTrue(any("maximum of 3" in error for error in errors), errors)

    def test_rejects_blocked_or_non_ready_tasks(self) -> None:
        card = self.root / "docs/kanban/tasks/AWM-001.md"
        text = card.read_text(encoding="utf-8").replace("| Blocked | false |", "| Blocked | true |")
        card.write_text(text, encoding="utf-8")
        errors = self.worktree.validate_allocation(
            self.root,
            ["AWM-001"],
            active_task_ids=set(),
        )
        self.assertTrue(any("blocked" in error for error in errors), errors)

    def test_rejects_decision_tasks_for_implementation(self) -> None:
        card = self.root / "docs/kanban/tasks/AWM-001.md"
        text = card.read_text(encoding="utf-8").replace(
            "| Task type | IMPLEMENTATION |",
            "| Task type | DECISION |",
        )
        card.write_text(text, encoding="utf-8")
        errors = self.worktree.validate_allocation(
            self.root,
            ["AWM-001"],
            active_task_ids=set(),
        )
        self.assertTrue(any("not implementation-eligible" in error for error in errors), errors)

    def test_allocates_a_real_git_worktree_and_updates_the_card(self) -> None:
        repo = self.root / "repo"
        scripts = repo / ".ai-workflow/scripts"
        scripts.mkdir(parents=True)
        shutil.copy2(KANBAN_PATH, scripts / "kanban.py")
        (repo / ".ai-workflow/task-sequence.toml").write_text(
            'prefix = "AWM"\nwidth = 3\nfirst_number = 1\nnext_number = 1\nlast_allocated = 0\n',
            encoding="utf-8",
        )
        subprocess.run(["git", "init", "-b", "main"], cwd=repo, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, check=True)
        subprocess.run(["git", "config", "user.email", "test@example.invalid"], cwd=repo, check=True)
        subprocess.run(
            [
                sys.executable,
                str(scripts / "kanban.py"),
                "allocate",
                "--title",
                "Task",
                "--owner",
                "kotlin_developer",
                "--budget-minutes",
                "60",
                "--now",
                "2026-12-26T12:00:00Z",
            ],
            cwd=repo,
            check=True,
            capture_output=True,
        )
        subprocess.run(
            [
                sys.executable,
                str(scripts / "kanban.py"),
                "move",
                "AWM-001",
                "READY",
                "--actor",
                "workflow_manager",
                "--reason",
                "Ready",
                "--now",
                "2026-12-26T12:01:00Z",
            ],
            cwd=repo,
            check=True,
            capture_output=True,
        )
        subprocess.run(["git", "add", "."], cwd=repo, check=True)
        subprocess.run(["git", "commit", "-m", "test fixture"], cwd=repo, check=True, capture_output=True)

        allocated = self.worktree.allocate_worktrees(
            repo,
            ["AWM-001"],
            now="2026-12-26T12:02:00Z",
        )

        self.assertTrue(allocated["AWM-001"].is_dir())
        card = (repo / "docs/kanban/tasks/AWM-001.md").read_text(encoding="utf-8")
        self.assertIn("| State | IN_PROGRESS |", card)
        self.assertIn("| Branch | task/AWM-001 |", card)
        self.assertEqual(
            {"AWM-001": allocated["AWM-001"]},
            self.worktree.active_implementation_worktrees(repo),
        )


if __name__ == "__main__":
    unittest.main()
