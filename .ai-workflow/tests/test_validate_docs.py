from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
VALIDATOR_PATH = REPO_ROOT / ".ai-workflow" / "scripts" / "validate_docs.py"


def load_validator_module():
    spec = importlib.util.spec_from_file_location("validate_docs", VALIDATOR_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load documentation validator")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class DocumentationLanguageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.validator = load_validator_module()

    def test_accepts_english_documentation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            (root / "docs/example.md").write_text(
                "# Example\n\nAll project documentation is written in English.\n",
                encoding="utf-8",
            )
            self.assertEqual([], self.validator.validate_docs(root / "docs"))

    def test_rejects_portuguese_documentation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            (root / "docs/example.md").write_text(
                "# Exemplo\n\nA decisão de segurança é obrigatória.\n",
                encoding="utf-8",
            )
            errors = self.validator.validate_docs(root / "docs")
            self.assertTrue(any("non-English" in error for error in errors), errors)


if __name__ == "__main__":
    unittest.main()
