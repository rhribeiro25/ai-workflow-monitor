#!/usr/bin/env python3
"""Allocate isolated Git worktrees for at most three implementation tasks."""

from __future__ import annotations

import argparse
import fcntl
import importlib.util
import re
import subprocess
import tomllib
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


MAX_ACTIVE_IMPLEMENTATIONS = 3
TASK_ID_PATTERN = re.compile(r"^AWM-\d{3,}$")
IMPLEMENTATION_BRANCH_PATTERN = re.compile(r"^refs/heads/task/(AWM-\d{3,})$")


def _card_field(text: str, field: str) -> str | None:
    match = re.search(rf"(?m)^\| {re.escape(field)} \| (.*) \|$", text)
    return match.group(1).replace("\\|", "|") if match else None


def _git(root: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=root,
        check=check,
        capture_output=True,
        text=True,
    )


def active_implementation_worktrees(root: Path) -> dict[str, Path]:
    result = _git(root, "worktree", "list", "--porcelain")
    active: dict[str, Path] = {}
    worktree_path: Path | None = None
    for line in [*result.stdout.splitlines(), ""]:
        if line.startswith("worktree "):
            worktree_path = Path(line.removeprefix("worktree "))
        elif line.startswith("branch ") and worktree_path is not None:
            match = IMPLEMENTATION_BRANCH_PATTERN.fullmatch(line.removeprefix("branch "))
            if match:
                active[match.group(1)] = worktree_path
        elif not line:
            worktree_path = None
    return active


def validate_allocation(
    root: Path,
    task_ids: list[str],
    *,
    active_task_ids: set[str],
) -> list[str]:
    errors: list[str] = []
    if not task_ids:
        return ["At least one task ID is required"]
    if len(task_ids) != len(set(task_ids)):
        errors.append("Duplicate task IDs are not allowed")
    requested = set(task_ids)
    already_active = sorted(requested & active_task_ids)
    if already_active:
        errors.append(f"Tasks already have active implementation worktrees: {already_active}")
    new_tasks = requested - active_task_ids
    if len(active_task_ids) + len(new_tasks) > MAX_ACTIVE_IMPLEMENTATIONS:
        errors.append(
            "Allocation would exceed the maximum of 3 active implementation worktrees: "
            f"active={len(active_task_ids)}, requested_new={len(new_tasks)}"
        )

    for task_id in task_ids:
        if not TASK_ID_PATTERN.fullmatch(task_id):
            errors.append(f"Invalid task ID: {task_id}")
            continue
        card = root / "docs" / "kanban" / "tasks" / f"{task_id}.md"
        if not card.is_file():
            errors.append(f"Unknown task card: {task_id}")
            continue
        text = card.read_text(encoding="utf-8")
        state = _card_field(text, "State")
        blocked = _card_field(text, "Blocked")
        task_type = _card_field(text, "Task type")
        if task_type not in {"IMPLEMENTATION", "SPIKE"}:
            errors.append(
                f"Task {task_id} type {task_type!r} is not implementation-eligible"
            )
        if state != "READY":
            errors.append(f"Task {task_id} must be READY, found {state!r}")
        if blocked != "false":
            errors.append(f"Task {task_id} is blocked")
    return errors


def _load_kanban(root: Path):
    path = root / ".ai-workflow" / "scripts" / "kanban.py"
    spec = importlib.util.spec_from_file_location("ai_workflow_kanban", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load Kanban module")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@contextmanager
def _allocation_lock(root: Path) -> Iterator[None]:
    common_dir_result = _git(root, "rev-parse", "--git-common-dir")
    common_dir = Path(common_dir_result.stdout.strip())
    if not common_dir.is_absolute():
        common_dir = (root / common_dir).resolve()
    lock_path = common_dir / "ai-workflow-worktree.lock"
    with lock_path.open("a+", encoding="utf-8") as stream:
        fcntl.flock(stream.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(stream.fileno(), fcntl.LOCK_UN)


def allocate_worktrees(root: Path, task_ids: list[str], *, now: str) -> dict[str, Path]:
    root = root.resolve()
    with _allocation_lock(root):
        active = active_implementation_worktrees(root)
        errors = validate_allocation(root, task_ids, active_task_ids=set(active))
        if _git(root, "status", "--porcelain").stdout.strip():
            errors.append("Base worktree must be clean before implementation allocation")

        plans: list[tuple[str, str, str, Path, bool]] = []
        for task_id in task_ids:
            if not TASK_ID_PATTERN.fullmatch(task_id):
                continue
            branch = f"task/{task_id}"
            relative_worktree = f"../ai-workflow-monitor-{task_id.lower()}"
            absolute_worktree = (root / relative_worktree).resolve()
            branch_exists = _git(
                root,
                "show-ref",
                "--verify",
                "--quiet",
                f"refs/heads/{branch}",
                check=False,
            ).returncode == 0
            card = root / "docs" / "kanban" / "tasks" / f"{task_id}.md"
            if not card.is_file():
                continue
            text = card.read_text(encoding="utf-8")
            recorded = _card_field(text, "Branch")
            resume = recorded == branch
            if _card_field(text, "Worktree") != "unallocated" or recorded not in {"unallocated", branch}:
                errors.append(f"Unexpected assignment for {task_id}")
            if resume and not branch_exists:
                errors.append(f"Retained branch is missing: {branch}")
            elif branch_exists and not resume:
                errors.append(f"Implementation branch already exists: {branch}")
            elif resume:
                expected = _card_field(text, "Retained revision")
                if _git(root, "rev-parse", f"refs/heads/{branch}").stdout.strip() != expected:
                    errors.append(f"Retained branch revision changed: {branch}")
            if absolute_worktree.exists():
                errors.append(f"Worktree path already exists: {absolute_worktree}")
            plans.append((task_id, branch, relative_worktree, absolute_worktree, resume))

        if errors:
            raise ValueError("\n".join(errors))

        kanban = _load_kanban(root)
        allocated: dict[str, Path] = {}
        for task_id, branch, relative_worktree, absolute_worktree, resume in plans:
            if resume:
                _git(root, "worktree", "add", str(absolute_worktree), branch)
            else:
                _git(root, "worktree", "add", "-b", branch, str(absolute_worktree), "main")
            kanban.assign_worktree(
                root,
                task_id,
                branch=branch,
                worktree=relative_worktree,
                now=now,
            )
            kanban.move_task(
                root,
                task_id,
                to_state="IN_PROGRESS",
                actor="workflow_manager",
                reason="Retained task branch restored" if resume else "Dedicated implementation worktree allocated",
                now=now,
            )
            allocated[task_id] = absolute_worktree
        return allocated


def release_worktree(root: Path, task_id: str, *, revision: str, now: str) -> None:
    """End the assigned checkout only. Never force removal, delete a branch or change acceptance."""
    root = root.resolve()
    if not TASK_ID_PATTERN.fullmatch(task_id):
        raise ValueError(f"Invalid task ID: {task_id}")
    with _allocation_lock(root):
        if _git(root, "branch", "--show-current").stdout.strip() != "main":
            raise ValueError("Release must run from the main checkout")
        with (root / ".ai-workflow/workflow.toml").open("rb") as stream:
            policy = tomllib.load(stream).get("worktree_policy", {})
        if policy.get("release_on_finish") is not True:
            raise ValueError("Worktree release is disabled")
        relative = f"../ai-workflow-monitor-{task_id.lower()}"
        checkout = root.parent / f"ai-workflow-monitor-{task_id.lower()}"
        active = active_implementation_worktrees(root)
        if active.get(task_id) != checkout or checkout.is_symlink() or not checkout.is_dir():
            raise ValueError("Expected active task checkout is missing or mismatched")

        kanban = _load_kanban(root)
        with kanban._repository_lock(root):
            card = kanban._card_path(root, task_id)
            text = card.read_text(encoding="utf-8")
            if (_card_field(text, "Task ID") != task_id
                    or _card_field(text, "Task type") not in {"IMPLEMENTATION", "SPIKE"}
                    or _card_field(text, "Branch") != f"task/{task_id}"
                    or _card_field(text, "Worktree") != relative):
                raise ValueError("Worktree does not match the assigned card")
            state = _card_field(text, "State")
            pause = (
                state == "VALIDATION"
                and policy.get("release_on_blocked_validation") is True
                and _card_field(text, "Blocked") == "true"
                and _card_field(text, "Blocked reason") not in (None, "none", "")
            )
            if state not in {"DONE", "CANCELLED"} and not pause:
                raise ValueError("Execution has not finished")
            if _git(checkout, "rev-parse", "HEAD").stdout.strip() != revision:
                raise ValueError("The task revision has changed")
            if _git(checkout, "status", "--porcelain", "--untracked-files=all", "--ignored").stdout:
                raise ValueError("Preserve local changes and ignored files before release")

            if pause:
                # Close the execution, not the task. Persist both transitions with the release.
                for target, reason in (
                    ("CANCELLED", "Blocked validation run ended. Retain the branch and unresolved checks."),
                    ("BACKLOG", "Paused for same-branch resumption after the blocker is resolved."),
                ):
                    text = kanban._transition(
                        root, text, task_id, to_state=target,
                        actor="workflow_manager", reason=reason, now=now,
                    )
            if _card_field(text, "Retained revision") is None:
                marker = f"| Branch | task/{task_id} |"
                text = text.replace(marker, f"{marker}\n| Retained revision | {revision} |", 1)
            else:
                text = kanban._replace_field(text, "Retained revision", revision)
            text = kanban._replace_field(text, "Worktree", "unallocated")
            text = kanban._replace_field(text, "Updated at", now)
            text = kanban._append_row(
                text, "<!-- decisions -->",
                f"| {kanban._clean(now)} | WORKTREE | Released checkout and retained task/{task_id} "
                f"at {revision}. | docs/kanban/tasks/{task_id}.md | workflow_manager |",
            )
            _git(root, "worktree", "remove", str(checkout))
            kanban._atomic_write(card, text)
            kanban.rebuild_board(root, now=now)


def validate_repository_worktrees(root: Path) -> list[str]:
    errors: list[str] = []
    active = active_implementation_worktrees(root)
    if len(active) > MAX_ACTIVE_IMPLEMENTATIONS:
        errors.append(
            f"Active implementation worktrees exceed maximum of 3: {len(active)}"
        )
    for task_id, path in active.items():
        card = root / "docs" / "kanban" / "tasks" / f"{task_id}.md"
        if not card.is_file():
            errors.append(f"Active worktree has no task card: {task_id}")
            continue
        text = card.read_text(encoding="utf-8")
        expected_branch = f"task/{task_id}"
        recorded_branch = _card_field(text, "Branch")
        recorded_worktree = _card_field(text, "Worktree")
        if _card_field(text, "Task type") not in {"IMPLEMENTATION", "SPIKE"}:
            errors.append(f"Task {task_id} has an active worktree but is not implementation-eligible")
        if recorded_branch != expected_branch:
            errors.append(
                f"Task {task_id} branch mismatch: expected {expected_branch}, "
                f"found {recorded_branch!r}"
            )
        if recorded_worktree is None or (root / recorded_worktree).resolve() != path.resolve():
            errors.append(
                f"Task {task_id} worktree mismatch: Git={path}, card={recorded_worktree!r}"
            )
        if _card_field(text, "State") in {"BACKLOG", "READY", "DONE", "CANCELLED"}:
            errors.append(
                f"Task {task_id} has an active worktree in incompatible state "
                f"{_card_field(text, 'State')!r}"
            )
    return errors


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[2])
    subparsers = parser.add_subparsers(dest="command", required=True)
    allocate = subparsers.add_parser("allocate")
    allocate.add_argument("task_ids", nargs="+")
    allocate.add_argument("--now", required=True)
    release = subparsers.add_parser("release", help="Free a finished clean checkout and keep its branch")
    release.add_argument("task_id")
    release.add_argument("--revision", required=True)
    release.add_argument("--now", required=True)
    subparsers.add_parser("status")
    subparsers.add_parser("validate")
    return parser


def main() -> int:
    args = _parser().parse_args()
    root = args.repo_root.resolve()
    if args.command == "status":
        active = active_implementation_worktrees(root)
        print(f"Active implementation worktrees: {len(active)}/{MAX_ACTIVE_IMPLEMENTATIONS}")
        for task_id, path in sorted(active.items()):
            print(f"- {task_id}: {path}")
        return 0
    if args.command == "validate":
        errors = validate_repository_worktrees(root)
        if errors:
            print("Worktree validation: FAILED")
            for error in errors:
                print(f"- {error}")
            return 1
        print("Worktree validation: PASSED")
        return 0
    try:
        if args.command == "release":
            release_worktree(root, args.task_id, revision=args.revision, now=args.now)
            print(f"{args.task_id}: checkout released, branch retained")
            return 0
        allocated = allocate_worktrees(root, args.task_ids, now=args.now)
    except (OSError, subprocess.CalledProcessError, ValueError) as error:
        print(f"Worktree {args.command}: BLOCKED\n{error}")
        return 1
    for task_id, path in allocated.items():
        print(f"{task_id}: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
