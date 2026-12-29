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

    def _allocate_fixture(self) -> tuple[Path, Path]:
        repo = self.root / "repo"
        scripts = repo / ".ai-workflow/scripts"
        scripts.mkdir(parents=True)
        shutil.copy2(KANBAN_PATH, scripts / "kanban.py")
        shutil.copy2(REPO_ROOT / ".ai-workflow/workflow.toml", repo / ".ai-workflow/workflow.toml")
        (repo / ".gitignore").write_text("*.private\n.ai-workflow/task-sequence.lock\n__pycache__/\n")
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

        return repo, allocated["AWM-001"]

    def test_allocates_a_real_git_worktree_and_updates_the_card(self) -> None:
        repo, checkout = self._allocate_fixture()
        self.assertTrue(checkout.is_dir())
        card = (repo / "docs/kanban/tasks/AWM-001.md").read_text(encoding="utf-8")
        self.assertIn("| State | IN_PROGRESS |", card)
        self.assertIn("| Branch | task/AWM-001 |", card)
        self.assertEqual(
            {"AWM-001": checkout},
            self.worktree.active_implementation_worktrees(repo),
        )

    def _finish(self, repo: Path) -> None:
        kanban = self.worktree._load_kanban(repo)
        for state in ("VALIDATION", "REVIEW", "ACCEPTANCE", "DONE"):
            kanban.move_task(repo, "AWM-001", to_state=state, actor="product_owner",
                             reason="Fixture evidence", now="2026-12-26T12:03:00Z",
                             definition_of_done_confirmed=True)

    def test_release_preserves_branch_commit_and_done_card(self):
        repo, checkout = self._allocate_fixture()
        self._finish(repo)
        self.worktree._git(checkout, "commit", "--allow-empty", "-m", "preserve this commit")
        revision = self.worktree._git(checkout, "rev-parse", "HEAD").stdout.strip()
        self.worktree.release_worktree(repo, "AWM-001", revision=revision, now="2026-12-26T12:05:00Z")
        self.assertFalse(checkout.exists())
        self.assertEqual({}, self.worktree.active_implementation_worktrees(repo))
        self.assertEqual(revision, self.worktree._git(repo, "rev-parse", "task/AWM-001").stdout.strip())
        card = (repo / "docs/kanban/tasks/AWM-001.md").read_text()
        for value in ("| State | DONE |", "| Branch | task/AWM-001 |", "| Worktree | unallocated |", revision):
            self.assertIn(value, card)

    def test_release_protects_active_work_unexpected_revisions_and_local_files(self):
        repo, checkout = self._allocate_fixture()
        revision = self.worktree._git(checkout, "rev-parse", "HEAD").stdout.strip()

        def refuse(commit: str) -> None:
            with self.assertRaises(ValueError):
                self.worktree.release_worktree(repo, "AWM-001", revision=commit, now="2026-12-26T12:05:00Z")
            self.assertTrue(checkout.is_dir())

        refuse(revision)
        self._finish(repo)
        refuse("0" * 40)
        for filename in ("local.private", "new.txt", ".gitignore"):
            path = checkout / filename
            path.write_text("local edits")
            refuse(revision)
            self.assertEqual("local edits", path.read_text())
            path.unlink()

    def _block_validation(self, repo):
        kanban = self.worktree._load_kanban(repo)
        now = "2026-12-26T12:04:00Z"
        kanban.move_task(repo, "AWM-001", to_state="VALIDATION", actor="manager",
                         reason="Run checks", now=now)
        kanban.record_question(
            repo, "AWM-001", question_id="GATE-001", owner="Engineering", question="Passed?",
            context="Test", options="Recheck", recommendation="Recheck", affected_docs="report",
            reason="Missing gate", now=now,
        )
        return kanban

    def test_blocked_run_releases_capacity_and_resumes_the_retained_commit(self):
        repo, checkout = self._allocate_fixture()
        kanban = self._block_validation(repo)
        git = self.worktree._git
        git(checkout, "commit", "--allow-empty", "-m", "retained work")
        revision = git(checkout, "rev-parse", "HEAD").stdout.strip()
        report = repo / "docs/reports/AWM-001/run/gate-result.md"
        report.parent.mkdir(parents=True)
        report.write_text("Evidence")
        self.worktree.release_worktree(repo, "AWM-001", revision=revision, now="2026-12-26T12:05:00Z")
        self.assertFalse(checkout.exists())
        self.assertEqual("Evidence", report.read_text())
        self.assertEqual(revision, git(repo, "rev-parse", "task/AWM-001").stdout.strip())
        card = (repo / "docs/kanban/tasks/AWM-001.md").read_text()
        for value in ("| State | BACKLOG |", "| Branch | task/AWM-001 |", "| Worktree | unallocated |",
                      "| Current question | GATE-001 |", "| Blocked | true |", "Missing gate", revision):
            self.assertIn(value, card)
        self.assertIn("VALIDATION — WIP 0/3", (repo / "docs/kanban/board.md").read_text())
        now = "2026-12-26T12:06:00Z"
        with self.assertRaisesRegex(ValueError, "is blocked"):
            self.worktree.allocate_worktrees(repo, ["AWM-001"], now=now)
        kanban.record_answer(repo, "AWM-001", question_id="GATE-001", answer="Fixed",
                             updated_docs=["docs/reports/AWM-001/run/gate-result.md"], actor="checkers", now=now)
        kanban.move_task(repo, "AWM-001", to_state="READY", actor="manager", reason="Ready", now=now)
        git(repo, "add", "docs")
        git(repo, "commit", "-m", "Resume")
        git(repo, "branch", "-m", "task/AWM-001", "retained")
        with self.assertRaisesRegex(ValueError, "missing"):
            self.worktree.allocate_worktrees(repo, ["AWM-001"], now=now)
        git(repo, "branch", "task/AWM-001", "main")
        with self.assertRaisesRegex(ValueError, "revision changed"):
            self.worktree.allocate_worktrees(repo, ["AWM-001"], now=now)
        git(repo, "branch", "-m", "task/AWM-001", "unrelated")
        git(repo, "branch", "-m", "retained", "task/AWM-001")
        self.worktree.allocate_worktrees(repo, ["AWM-001"], now=now)
        self.assertEqual(revision, git(checkout, "rev-parse", "HEAD").stdout.strip())
        self.assertEqual([], self.worktree.validate_repository_worktrees(repo))

    def test_blocked_release_rejects_dirty_checkout_and_disabled_policy(self):
        repo, checkout = self._allocate_fixture()
        self._block_validation(repo)
        revision = self.worktree._git(checkout, "rev-parse", "HEAD").stdout.strip()
        card = repo / "docs/kanban/tasks/AWM-001.md"
        before = card.read_bytes()
        local = checkout / "local.private"
        local.write_text("preserve")
        with self.assertRaisesRegex(ValueError, "local changes"):
            self.worktree.release_worktree(repo, "AWM-001", revision=revision, now="2026-12-26T12:05:00Z")
        self.assertEqual("preserve", local.read_text())
        local.unlink()
        config = repo / ".ai-workflow/workflow.toml"
        config.write_text(config.read_text().replace("release_on_blocked_validation = true",
                                                     "release_on_blocked_validation = false"))
        with self.assertRaises(ValueError):
            self.worktree.release_worktree(repo, "AWM-001", revision=revision, now="2026-12-26T12:05:00Z")
        self.assertEqual(before, card.read_bytes())
        self.assertTrue(checkout.is_dir())

    def test_incomplete_validation_cannot_release_an_active_run(self):
        repo, checkout = self._allocate_fixture()
        kanban = self.worktree._load_kanban(repo)
        kanban.move_task(repo, "AWM-001", to_state="VALIDATION", actor="manager",
                         reason="Checks running", now="2026-12-26T12:04:00Z")
        revision = self.worktree._git(checkout, "rev-parse", "HEAD").stdout.strip()
        with self.assertRaises(ValueError):
            self.worktree.release_worktree(repo, "AWM-001", revision=revision, now="2026-12-26T12:05:00Z")
        self.assertTrue(checkout.is_dir())

    def test_unrelated_branch_cannot_be_adopted_as_a_resume(self):
        repo, checkout = self._allocate_fixture()
        git = self.worktree._git
        git(repo, "worktree", "remove", str(checkout))
        card = repo / "docs/kanban/tasks/AWM-001.md"
        text = card.read_text().replace("| State | IN_PROGRESS |", "| State | READY |")
        card.write_text(text.replace("| Worktree | ../ai-workflow-monitor-awm-001 |", "| Worktree | unallocated |"))
        git(repo, "add", "docs")
        git(repo, "commit", "-m", "Unverified branch")
        with self.assertRaisesRegex(ValueError, "revision"):
            self.worktree.allocate_worktrees(repo, ["AWM-001"], now="2026-12-26T12:06:00Z")
        self.assertFalse(checkout.exists())

    def test_release_checks_assignment_and_respects_git_worktree_lock(self) -> None:
        repo, checkout = self._allocate_fixture()
        self._finish(repo)
        revision = self.worktree._git(checkout, "rev-parse", "HEAD").stdout.strip()
        card = repo / "docs/kanban/tasks/AWM-001.md"
        original = card.read_text()
        card.write_text(original.replace("task/AWM-001", "task/AWM-002"))
        with self.assertRaisesRegex(ValueError, "assigned card"):
            self.worktree.release_worktree(repo, "AWM-001", revision=revision, now="2026-12-26T12:05:00Z")
        card.write_text(original)
        self.worktree._git(repo, "worktree", "lock", str(checkout))
        with self.assertRaises(subprocess.CalledProcessError):
            self.worktree.release_worktree(repo, "AWM-001", revision=revision, now="2026-12-26T12:05:00Z")
        self.assertEqual(original, card.read_text())
        self.assertTrue(checkout.is_dir())


if __name__ == "__main__":
    unittest.main()
