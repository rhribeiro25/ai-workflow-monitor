#!/usr/bin/env python3
"""Fail closed when Markdown under docs contains Portuguese-language markers."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


NON_ENGLISH_PATTERNS = (
    re.compile(r"[À-ÖØ-öø-ÿ]"),
    re.compile(
        r"(?i)\b(?:decis[aã]o|seguran[cç]a|obrigat[oó]ri[oa]|refinamento|"
        r"primeiro release|menor custo|maior custo|pap[eé]is por projeto|"
        r"deve ser adotado|antes do|mantendo portas|qual modelo)\b"
    ),
)


def validate_docs(docs_root: Path) -> list[str]:
    if not docs_root.is_dir():
        return [f"Documentation root does not exist: {docs_root}"]
    errors: list[str] = []
    for path in sorted(docs_root.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        for line_number, line in enumerate(text.splitlines(), start=1):
            if any(pattern.search(line) for pattern in NON_ENGLISH_PATTERNS):
                errors.append(
                    f"{path}:{line_number}: non-English documentation marker detected"
                )
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--docs-root",
        type=Path,
        default=Path(__file__).resolve().parents[2] / "docs",
    )
    args = parser.parse_args()
    errors = validate_docs(args.docs_root.resolve())
    if errors:
        print("Documentation language validation: FAILED")
        for error in errors:
            print(f"- {error}")
        return 1
    print("Documentation language validation: PASSED (English)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
