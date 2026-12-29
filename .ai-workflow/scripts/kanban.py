#!/usr/bin/env python3
"""Deterministic repository-local task ID and Kanban state manager."""

from __future__ import annotations

import argparse
import fcntl
import os
import re
import tempfile
import tomllib
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


STATES = (
    "BACKLOG",
    "READY",
    "IN_PROGRESS",
    "VALIDATION",
    "REVIEW",
    "ACCEPTANCE",
    "DONE",
    "CANCELLED",
)
TRANSITIONS = {
    "BACKLOG": {"READY", "CANCELLED"},
    "READY": {"BACKLOG", "IN_PROGRESS", "CANCELLED"},
    "IN_PROGRESS": {"READY", "VALIDATION", "CANCELLED"},
    "VALIDATION": {"IN_PROGRESS", "REVIEW", "CANCELLED"},
    "REVIEW": {"IN_PROGRESS", "ACCEPTANCE", "CANCELLED"},
    "ACCEPTANCE": {"IN_PROGRESS", "DONE", "CANCELLED"},
    "DONE": set(),
    "CANCELLED": {"BACKLOG"},
}
WIP_LIMITS = {"IN_PROGRESS": 3, "VALIDATION": 3, "REVIEW": 3, "ACCEPTANCE": 1}
TASK_ID_PATTERN = re.compile(r"^AWM-\d{3,}$")


def _clean(value: str) -> str:
    return " ".join(value.replace("|", "\\|").splitlines()).strip()


def _atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


@contextmanager
def _repository_lock(root: Path) -> Iterator[None]:
    lock_path = root / ".ai-workflow" / "task-sequence.lock"
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    with lock_path.open("a+", encoding="utf-8") as stream:
        fcntl.flock(stream.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(stream.fileno(), fcntl.LOCK_UN)


def _registry_path(root: Path) -> Path:
    return root / ".ai-workflow" / "task-sequence.toml"


def _card_path(root: Path, task_id: str) -> Path:
    if not TASK_ID_PATTERN.fullmatch(task_id):
        raise ValueError(f"Invalid task ID: {task_id}")
    return root / "docs" / "kanban" / "tasks" / f"{task_id}.md"


def _replace_field(text: str, field: str, value: str) -> str:
    pattern = re.compile(rf"(?m)^\| {re.escape(field)} \| .* \|$")
    replacement = f"| {field} | {_clean(value)} |"
    updated, count = pattern.subn(lambda _: replacement, text, count=1)
    if count != 1:
        raise ValueError(f"Card is missing field: {field}")
    return updated


def _field(text: str, field: str) -> str:
    match = re.search(rf"(?m)^\| {re.escape(field)} \| (.*) \|$", text)
    if not match:
        raise ValueError(f"Card is missing field: {field}")
    return match.group(1).replace("\\|", "|")


def _append_row(text: str, marker: str, row: str) -> str:
    if marker not in text:
        raise ValueError(f"Card is missing section marker: {marker}")
    return text.replace(marker, f"{marker}\n{row}", 1)


def _render_card(
    task_id: str,
    title: str,
    owner: str,
    priority: str,
    class_of_service: str,
    dependencies: str,
    budget_minutes: int,
    now: str,
    task_type: str,
) -> str:
    values = map(
        _clean,
        (title, owner, priority, class_of_service, dependencies, now),
    )
    title, owner, priority, class_of_service, dependencies, now = values
    return f"""# {task_id} — {title}

| Field | Value |
|---|---|
| Task ID | {task_id} |
| Task type | {task_type} |
| State | BACKLOG |
| Blocked | false |
| Blocked reason | none |
| Current question | none |
| Owner | {owner} |
| Priority | {priority} |
| Class of service | {class_of_service} |
| Dependencies | {dependencies} |
| AI execution budget | {budget_minutes} minutes |
| Branch | unallocated |
| Worktree | unallocated |
| Created at | {now} |
| Updated at | {now} |

## Outcome and Definition of Done

- Outcome: see the linked refinement work item.
- [ ] Work-item acceptance criteria and Definition of Done are satisfied with evidence.

## Transition history

| At | From | To | Actor | Reason |
|---|---|---|---|---|<!-- transitions -->

## Open questions

| Question ID | Owner | Question | Context | Options | Recommendation | Affected docs | Reason | Asked at |
|---|---|---|---|---|---|---|---|---|<!-- questions -->

## Decision log

| At | Question ID | Answer | Updated docs | Actor |
|---|---|---|---|---|<!-- decisions -->
"""


def allocate_task(
    root: Path,
    *,
    title: str,
    owner: str,
    priority: str,
    class_of_service: str,
    dependencies: str,
    budget_minutes: int,
    now: str,
    task_type: str = "IMPLEMENTATION",
) -> str:
    if not 1 <= budget_minutes <= 60:
        raise ValueError("AI execution budget must be between 1 and 60 minutes")
    if task_type not in {"DECISION", "IMPLEMENTATION", "SPIKE", "REFINEMENT"}:
        raise ValueError(f"Invalid task type: {task_type}")
    with _repository_lock(root):
        registry_path = _registry_path(root)
        registry_text = registry_path.read_text(encoding="utf-8")
        registry = tomllib.loads(registry_text)
        prefix = registry.get("prefix")
        width = registry.get("width")
        first_number = registry.get("first_number")
        number = registry.get("next_number")
        retired = registry.get("retired", {})
        if (prefix != "AWM" or width != 3 or first_number != 1 or type(number) is not int
                or number < 1 or not isinstance(retired, dict)):
            raise ValueError("Invalid task sequence registry")
        task_id = f"{prefix}-{number:0{width}d}"
        if registry.get("last_allocated") != number - 1 or task_id in retired:
            raise ValueError(f"Invalid or retired task sequence number: {task_id}")
        card_path = _card_path(root, task_id)
        if card_path.exists():
            raise ValueError(f"Task card already exists: {task_id}")
        # Preserve the retirement ledger and verify both counters before creating a card.
        counters = {"next_number": number + 1, "last_allocated": number}
        for key, value in counters.items():
            registry_text = re.sub(rf"(?m)^{key}\s*=\s*\d+", f"{key} = {value}", registry_text, count=1)
        if tomllib.loads(registry_text) != {**registry, **counters}:
            raise ValueError("Cannot safely update task sequence registry")
        _atomic_write(
            card_path,
            _render_card(
                task_id,
                title,
                owner,
                priority,
                class_of_service,
                dependencies,
                budget_minutes,
                now,
                task_type,
            ),
        )
        _atomic_write(registry_path, registry_text)
        rebuild_board(root, now=now)
        return task_id


def promote_task(
    root: Path,
    task_id: str,
    *,
    title: str,
    owner: str,
    budget_minutes: int,
    dependencies: str,
    scope: str,
    now: str,
) -> None:
    """Continue an approved documentation task on its existing card."""
    if not 1 <= budget_minutes <= 60 or not all(v.strip() for v in (title, owner, scope)):
        raise ValueError("Provide the approved scope, title, owner and a budget of 1–60 minutes")
    if task_id in re.findall(r"AWM-\d+", dependencies):
        raise ValueError("A task cannot depend on itself")
    with _repository_lock(root):
        path = _card_path(root, task_id)
        text = path.read_text(encoding="utf-8")
        previous = _field(text, "Task type")
        if previous not in {"DECISION", "REFINEMENT"} or _field(text, "State") != "DONE":
            raise ValueError("Only completed decisions and refinements can be promoted")
        if _field(text, "Blocked") != "false" or _field(text, "Current question") != "none":
            raise ValueError("Resolve the current question before promotion")
        if any(_field(text, key) != "unallocated" for key in ("Branch", "Worktree")):
            raise ValueError("Card already has an implementation assignment")
        old_title, body = text.split("\n", 1)
        if not old_title.startswith(f"# {task_id} — ") or _field(text, "Task ID") != task_id:
            raise ValueError("Task identity does not match the card")
        old_title = old_title.removeprefix(f"# {task_id} — ")
        text = f"# {task_id} — {_clean(title)}\n{body}"
        marker = "## Outcome and Definition of Done\n"
        if text.count(marker) != 1:
            raise ValueError("Card is missing its outcome section")
        text = text.replace(marker, (
            f"{marker}\n- {_clean(scope)}\n"
            "- [ ] Implementation criteria and Definition of Done are satisfied with evidence.\n\n"
            f"## Completed {previous.lower()} — {old_title}\n\n"
            f"Owner `{_field(text, 'Owner')}` · Budget {_field(text, 'AI execution budget')} · "
            f"Dependencies {_field(text, 'Dependencies')}\n"
        ))
        for key, value in {
            "Task type": "IMPLEMENTATION", "State": "BACKLOG", "Owner": owner,
            "Dependencies": dependencies, "AI execution budget": f"{budget_minutes} minutes",
            "Updated at": now,
        }.items():
            text = _replace_field(text, key, value)
        text = _append_row(text, "<!-- transitions -->",
                           f"| {_clean(now)} | DONE | BACKLOG | technical_refiner | "
                           f"Approved implementation scope after {previous.lower()} completion. |")
        _atomic_write(path, text)
        rebuild_board(root, now=now)


def _state_count(root: Path, state: str, excluding: str | None = None) -> int:
    count = 0
    for path in (root / "docs" / "kanban" / "tasks").glob("AWM-*.md"):
        if path.stem == excluding:
            continue
        if _field(path.read_text(encoding="utf-8"), "State") == state:
            count += 1
    return count


def _transition(
    root: Path, text: str, task_id: str, *, to_state: str, actor: str, reason: str,
    now: str, definition_of_done_confirmed: bool = False,
) -> str:
    """Apply one governed transition under the caller's repository lock."""
    current = _field(text, "State")
    if to_state not in TRANSITIONS[current]:
        raise ValueError(f"Invalid Kanban transition: {current} -> {to_state}")
    if _field(text, "Blocked") == "true" and to_state not in {"BACKLOG", "CANCELLED"}:
        raise ValueError("A blocked task cannot advance")
    limit = WIP_LIMITS.get(to_state)
    if limit is not None and _state_count(root, to_state, excluding=task_id) >= limit:
        raise ValueError(f"WIP limit reached for {to_state}: {limit}")
    if to_state == "DONE" and not definition_of_done_confirmed:
        raise ValueError("Definition of Done confirmation is required")
    text = _replace_field(text, "State", to_state)
    text = _replace_field(text, "Updated at", now)
    row = f"| {_clean(now)} | {current} | {to_state} | {_clean(actor)} | {_clean(reason)} |"
    text = _append_row(text, "<!-- transitions -->", row)
    return text


def move_task(
    root: Path,
    task_id: str,
    *,
    to_state: str,
    actor: str,
    reason: str,
    now: str,
    definition_of_done_confirmed: bool = False,
) -> None:
    if to_state not in STATES:
        raise ValueError(f"Unknown Kanban state: {to_state}")
    with _repository_lock(root):
        path = _card_path(root, task_id)
        text = path.read_text(encoding="utf-8")
        text = _transition(
            root, text, task_id, to_state=to_state, actor=actor, reason=reason, now=now,
            definition_of_done_confirmed=definition_of_done_confirmed,
        )
        _atomic_write(path, text)
        rebuild_board(root, now=now)


def record_question(
    root: Path,
    task_id: str,
    *,
    question_id: str,
    owner: str,
    question: str,
    context: str,
    options: str,
    recommendation: str,
    affected_docs: str,
    reason: str,
    now: str,
) -> None:
    with _repository_lock(root):
        path = _card_path(root, task_id)
        text = path.read_text(encoding="utf-8")
        if _field(text, "State") in {"DONE", "CANCELLED"}:
            raise ValueError("Cannot ask a question on a terminal task")
        if _field(text, "Current question") != "none":
            raise ValueError("Task already has an unanswered question")
        text = _replace_field(text, "Blocked", "true")
        text = _replace_field(text, "Blocked reason", reason)
        text = _replace_field(text, "Current question", question_id)
        text = _replace_field(text, "Updated at", now)
        row = "| " + " | ".join(
            _clean(value)
            for value in (
                question_id,
                owner,
                question,
                context,
                options,
                recommendation,
                affected_docs,
                reason,
                now,
            )
        ) + " |"
        text = _append_row(text, "<!-- questions -->", row)
        _atomic_write(path, text)
        rebuild_board(root, now=now)


def assign_worktree(
    root: Path,
    task_id: str,
    *,
    branch: str,
    worktree: str,
    now: str,
) -> None:
    if not re.fullmatch(r"task/AWM-\d{3,}", branch):
        raise ValueError(f"Invalid implementation branch: {branch}")
    if not re.fullmatch(r"\.\./ai-workflow-monitor-awm-\d{3,}", worktree):
        raise ValueError(f"Invalid implementation worktree: {worktree}")
    with _repository_lock(root):
        path = _card_path(root, task_id)
        text = path.read_text(encoding="utf-8")
        if _field(text, "State") != "READY":
            raise ValueError("Worktree assignment requires a READY task")
        if _field(text, "Blocked") != "false":
            raise ValueError("Worktree assignment requires an unblocked task")
        if branch != f"task/{task_id}" or worktree != f"../ai-workflow-monitor-{task_id.lower()}":
            raise ValueError("Worktree assignment must match the task ID")
        if _field(text, "Branch") not in {"unallocated", branch} or _field(text, "Worktree") != "unallocated":
            raise ValueError("Task already has a branch or worktree assignment")
        text = _replace_field(text, "Branch", branch)
        text = _replace_field(text, "Worktree", worktree)
        text = _replace_field(text, "Updated at", now)
        _atomic_write(path, text)


def record_answer(
    root: Path,
    task_id: str,
    *,
    question_id: str,
    answer: str,
    updated_docs: list[str],
    actor: str,
    now: str,
) -> None:
    if not updated_docs:
        raise ValueError("At least one updated authoritative document is required")
    missing = [doc for doc in updated_docs if not (root / doc).is_file()]
    if missing:
        raise ValueError(f"Updated documents do not exist: {missing}")
    with _repository_lock(root):
        path = _card_path(root, task_id)
        text = path.read_text(encoding="utf-8")
        if _field(text, "Current question") != question_id:
            raise ValueError(f"Question is not current: {question_id}")
        text = _replace_field(text, "Blocked", "false")
        text = _replace_field(text, "Blocked reason", "none")
        text = _replace_field(text, "Current question", "none")
        text = _replace_field(text, "Updated at", now)
        row = "| " + " | ".join(
            _clean(value) for value in (now, question_id, answer, ", ".join(updated_docs), actor)
        ) + " |"
        text = _append_row(text, "<!-- decisions -->", row)
        _atomic_write(path, text)
        rebuild_board(root, now=now)


def rebuild_board(root: Path, *, now: str) -> None:
    cards: dict[str, list[tuple[str, str, bool]]] = {state: [] for state in STATES}
    card_dir = root / "docs" / "kanban" / "tasks"
    if card_dir.is_dir():
        for path in sorted(card_dir.glob("AWM-*.md")):
            text = path.read_text(encoding="utf-8")
            state = _field(text, "State")
            title_match = re.search(rf"^# {re.escape(path.stem)} — (.+)$", text, re.MULTILINE)
            if state not in cards or not title_match:
                raise ValueError(f"Invalid Kanban card: {path}")
            cards[state].append((path.stem, title_match.group(1), _field(text, "Blocked") == "true"))
    lines = ["# AI Workflow Monitor — Kanban", "", f"Generated at: `{_clean(now)}`", ""]
    for state in STATES:
        limit = WIP_LIMITS.get(state)
        suffix = f" — WIP {len(cards[state])}/{limit}" if limit else f" — {len(cards[state])}"
        lines.extend([f"## {state}{suffix}", ""])
        if not cards[state]:
            lines.extend(["_No tasks._", ""])
            continue
        for task_id, title, blocked in cards[state]:
            marker = " — **BLOCKED**" if blocked else ""
            lines.append(f"- [{task_id}](tasks/{task_id}.md) — {title}{marker}")
        lines.append("")
    _atomic_write(root / "docs" / "kanban" / "board.md", "\n".join(lines))


def validate_repository(root: Path) -> list[str]:
    errors: list[str] = []
    try:
        with _registry_path(root).open("rb") as stream:
            registry = tomllib.load(stream)
    except (OSError, tomllib.TOMLDecodeError) as error:
        return [f"Invalid task sequence registry: {error}"]
    if (
        registry.get("prefix") != "AWM"
        or registry.get("width") != 3
        or registry.get("first_number") != 1
    ):
        errors.append("Task sequence registry must use prefix AWM, width 3, and first number 1")

    card_dir = root / "docs" / "kanban" / "tasks"
    numbers: list[int] = []
    state_counts = {state: 0 for state in STATES}
    required_fields = (
        "Task ID",
        "Task type",
        "State",
        "Blocked",
        "Blocked reason",
        "Current question",
        "Owner",
        "Priority",
        "Class of service",
        "Dependencies",
        "AI execution budget",
        "Created at",
        "Updated at",
    )
    for path in sorted(card_dir.glob("AWM-*.md")) if card_dir.is_dir() else []:
        text = path.read_text(encoding="utf-8")
        try:
            fields = {name: _field(text, name) for name in required_fields}
        except ValueError as error:
            errors.append(f"{path.relative_to(root)}: {error}")
            continue
        if fields["Task ID"] != path.stem:
            errors.append(f"{path.relative_to(root)}: Task ID does not match filename")
        if fields["Task type"] not in {"DECISION", "IMPLEMENTATION", "SPIKE", "REFINEMENT"}:
            errors.append(f"{path.relative_to(root)}: invalid Task type")
        match = TASK_ID_PATTERN.fullmatch(path.stem)
        if not match:
            errors.append(f"{path.relative_to(root)}: invalid AWM task ID")
            continue
        numbers.append(int(path.stem.split("-")[1]))
        state = fields["State"]
        if state not in state_counts:
            errors.append(f"{path.relative_to(root)}: unknown state {state}")
        else:
            state_counts[state] += 1
        if fields["Blocked"] not in {"true", "false"}:
            errors.append(f"{path.relative_to(root)}: Blocked must be true or false")
        if fields["Blocked"] == "true" and fields["Blocked reason"] == "none":
            errors.append(f"{path.relative_to(root)}: blocked task has no reason")
        if fields["Current question"] != "none" and fields["Blocked"] != "true":
            errors.append(f"{path.relative_to(root)}: current question must block the task")
        budget_match = re.fullmatch(r"(\d+) minutes", fields["AI execution budget"])
        if not budget_match or not 1 <= int(budget_match.group(1)) <= 60:
            errors.append(f"{path.relative_to(root)}: invalid AI execution budget")

    if len(numbers) != len(set(numbers)):
        errors.append("Duplicate numeric AWM task IDs found")
    active_ids = {f"AWM-{n:03d}" for n in numbers}
    retired = registry.get("retired", {})
    if not isinstance(retired, dict):
        return errors + ["Invalid retirement ledger"]
    for source, target in retired.items():
        if not TASK_ID_PATTERN.fullmatch(source) or source in active_ids:
            errors.append(f"Invalid or still active retired task: {source}")
            continue
        number = int(source.split("-")[1])
        if number < 1 or source != f"AWM-{number:03d}" or not isinstance(target, str) or target not in active_ids:
            errors.append(f"Invalid retirement or missing target for {source}")
            continue
        numbers.append(number)
    last_allocated = registry.get("last_allocated")
    next_number = registry.get("next_number")
    first_number = registry.get("first_number")
    if isinstance(first_number, int) and isinstance(last_allocated, int):
        missing_numbers = sorted(set(range(first_number, last_allocated + 1)) - set(numbers))
        if missing_numbers:
            missing_ids = [f"AWM-{number:03d}" for number in missing_numbers]
            errors.append(f"missing persisted task IDs: {missing_ids}")
    expected_last = max(numbers) if numbers else last_allocated
    if numbers and last_allocated != expected_last:
        errors.append(
            f"task sequence last_allocated must be {expected_last}, found {last_allocated}"
        )
    if isinstance(expected_last, int) and next_number != expected_last + 1:
        errors.append(
            f"task sequence next_number must be {expected_last + 1}, found {next_number}"
        )
    for state, limit in WIP_LIMITS.items():
        if state_counts[state] > limit:
            errors.append(f"WIP limit exceeded for {state}: {state_counts[state]}/{limit}")
    return errors


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[2])
    subparsers = parser.add_subparsers(dest="command", required=True)

    allocate = subparsers.add_parser("allocate")
    allocate.add_argument("--title", required=True)
    allocate.add_argument("--owner", required=True)
    allocate.add_argument("--priority", default="MUST")
    allocate.add_argument("--class-of-service", default="STANDARD")
    allocate.add_argument("--dependencies", default="none")
    allocate.add_argument("--budget-minutes", type=int, required=True)
    allocate.add_argument(
        "--task-type",
        choices=("DECISION", "IMPLEMENTATION", "SPIKE", "REFINEMENT"),
        default="IMPLEMENTATION",
    )
    allocate.add_argument("--now", required=True)

    promote = subparsers.add_parser("promote", help="Continue a completed decision or refinement as implementation")
    promote.add_argument("task_id")
    promote.add_argument("--title", required=True)
    promote.add_argument("--owner", required=True)
    promote.add_argument("--budget-minutes", type=int, required=True)
    promote.add_argument("--dependencies", required=True)
    promote.add_argument("--scope", required=True, help="Approved implementation outcome or refinement link")
    promote.add_argument("--now", required=True)

    move = subparsers.add_parser("move")
    move.add_argument("task_id")
    move.add_argument("to_state", choices=STATES)
    move.add_argument("--actor", required=True)
    move.add_argument("--reason", required=True)
    move.add_argument("--now", required=True)
    move.add_argument("--definition-of-done-confirmed", action="store_true")

    ask = subparsers.add_parser("ask")
    ask.add_argument("task_id")
    ask.add_argument("--question-id", required=True)
    ask.add_argument("--owner", required=True)
    ask.add_argument("--question", required=True)
    ask.add_argument("--context", required=True)
    ask.add_argument("--options", required=True)
    ask.add_argument("--recommendation", required=True)
    ask.add_argument("--affected-docs", required=True)
    ask.add_argument("--reason", required=True)
    ask.add_argument("--now", required=True)

    answer = subparsers.add_parser("answer")
    answer.add_argument("task_id")
    answer.add_argument("--question-id", required=True)
    answer.add_argument("--answer", required=True)
    answer.add_argument("--updated-doc", action="append", required=True)
    answer.add_argument("--actor", required=True)
    answer.add_argument("--now", required=True)

    assign = subparsers.add_parser("assign-worktree")
    assign.add_argument("task_id")
    assign.add_argument("--branch", required=True)
    assign.add_argument("--worktree", required=True)
    assign.add_argument("--now", required=True)

    rebuild = subparsers.add_parser("rebuild")
    rebuild.add_argument("--now", required=True)
    subparsers.add_parser("validate")
    return parser


def main() -> int:
    args = _parser().parse_args()
    root = args.repo_root.resolve()
    if args.command == "allocate":
        print(
            allocate_task(
                root,
                title=args.title,
                owner=args.owner,
                priority=args.priority,
                class_of_service=args.class_of_service,
                dependencies=args.dependencies,
                budget_minutes=args.budget_minutes,
                now=args.now,
                task_type=args.task_type,
            )
        )
    elif args.command == "promote":
        promote_task(root, args.task_id, title=args.title, owner=args.owner,
                     budget_minutes=args.budget_minutes, dependencies=args.dependencies,
                     scope=args.scope, now=args.now)
    elif args.command == "move":
        move_task(
            root,
            args.task_id,
            to_state=args.to_state,
            actor=args.actor,
            reason=args.reason,
            now=args.now,
            definition_of_done_confirmed=args.definition_of_done_confirmed,
        )
    elif args.command == "ask":
        record_question(
            root,
            args.task_id,
            question_id=args.question_id,
            owner=args.owner,
            question=args.question,
            context=args.context,
            options=args.options,
            recommendation=args.recommendation,
            affected_docs=args.affected_docs,
            reason=args.reason,
            now=args.now,
        )
    elif args.command == "answer":
        record_answer(
            root,
            args.task_id,
            question_id=args.question_id,
            answer=args.answer,
            updated_docs=args.updated_doc,
            actor=args.actor,
            now=args.now,
        )
    elif args.command == "assign-worktree":
        assign_worktree(
            root,
            args.task_id,
            branch=args.branch,
            worktree=args.worktree,
            now=args.now,
        )
    elif args.command == "rebuild":
        rebuild_board(root, now=args.now)
    else:
        errors = validate_repository(root)
        if errors:
            for error in errors:
                print(f"- {error}")
            return 1
        print("Kanban validation: PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
