"""Structural guard against direct or indirect access to governed AUREA Core."""

from __future__ import annotations

import ast
import os
import re
import tempfile
import unittest
from dataclasses import dataclass
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SCANNED_CODE_DIRECTORIES = ("src", "experiments")
FORBIDDEN_IMPORT_ROOTS = frozenset({"aurea", "aurea_core", "src"})
FORBIDDEN_COPIED_DIRECTORY_NAMES = frozenset(
    {"aurea", "aurea-core", "aurea_core", "aurea core"}
)
SUBPROCESS_APIS = frozenset(
    {
        "os.popen",
        "os.system",
        "subprocess.call",
        "subprocess.check_call",
        "subprocess.check_output",
        "subprocess.Popen",
        "subprocess.run",
    }
)
GOVERNED_PATH_MARKERS = (
    "data/runtime",
    "canonical_seed",
    "canonical-seed",
    "canonical/seeds",
    "seeds/canonical",
)


@dataclass(frozen=True)
class Violation:
    path: Path
    line: int
    rule: str
    detail: str

    def __str__(self) -> str:
        return f"{self.path}:{self.line}: {self.rule}: {self.detail}"


def _qualified_name(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        prefix = _qualified_name(node.value)
        return f"{prefix}.{node.attr}" if prefix else node.attr
    return ""


def _literal_text(node: ast.AST) -> str:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        return " ".join(filter(None, (_literal_text(item) for item in node.elts)))
    if isinstance(node, ast.Dict):
        values = [*_literal_texts(node.keys), *_literal_texts(node.values)]
        return " ".join(values)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        return f"{_literal_text(node.left)}{_literal_text(node.right)}"
    if isinstance(node, ast.JoinedStr):
        return "".join(_literal_text(value) for value in node.values)
    if isinstance(node, ast.FormattedValue):
        return _literal_text(node.value)
    if isinstance(node, ast.Call):
        return " ".join(_literal_texts(node.args))
    return ""


def _literal_texts(nodes: list[ast.AST | None]) -> list[str]:
    return [text for node in nodes if node is not None if (text := _literal_text(node))]


def _normalized(value: str) -> str:
    return re.sub(r"/+", "/", value.replace("\\", "/").casefold())


def _is_forbidden_import(module_name: str) -> bool:
    root = module_name.casefold().split(".", 1)[0]
    return root in FORBIDDEN_IMPORT_ROOTS


def _mentions_core_location(value: str) -> bool:
    segments = [segment for segment in _normalized(value).split("/") if segment]
    return any(segment in FORBIDDEN_COPIED_DIRECTORY_NAMES for segment in segments)


def _mentions_governed_path(value: str) -> bool:
    normalized = _normalized(value)
    return any(marker in normalized for marker in GOVERNED_PATH_MARKERS)


def _looks_like_core_bypass_command(value: str) -> bool:
    normalized = _normalized(value)
    return (
        _mentions_core_location(value)
        or _mentions_governed_path(value)
        or " -m src." in f" {normalized}"
    )


class CoreBoundaryVisitor(ast.NodeVisitor):
    def __init__(self, path: Path) -> None:
        self.path = path
        self.violations: list[Violation] = []

    def _record(self, node: ast.AST, rule: str, detail: str) -> None:
        self.violations.append(
            Violation(self.path, getattr(node, "lineno", 1), rule, detail)
        )

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            if _is_forbidden_import(alias.name):
                self._record(
                    node,
                    "PROHIBITED_CORE_IMPORT",
                    f"import of {alias.name!r}",
                )
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        if node.level == 0 and node.module and _is_forbidden_import(node.module):
            self._record(
                node,
                "PROHIBITED_CORE_IMPORT",
                f"import from {node.module!r}",
            )
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        call_name = _qualified_name(node.func)
        argument_text = " ".join(
            [*_literal_texts(node.args), *_literal_texts([kw.value for kw in node.keywords])]
        )

        if call_name in {"__import__", "importlib.import_module"}:
            if _is_forbidden_import(argument_text.strip()):
                self._record(
                    node,
                    "DYNAMIC_CORE_IMPORT",
                    f"dynamic import of {argument_text!r}",
                )

        if call_name in {"sys.path.append", "sys.path.extend", "sys.path.insert"}:
            if _mentions_core_location(argument_text) or _mentions_governed_path(
                argument_text
            ):
                self._record(
                    node,
                    "SYS_PATH_CORE_BYPASS",
                    f"sys.path mutation targets {argument_text!r}",
                )

        if call_name in SUBPROCESS_APIS and _looks_like_core_bypass_command(
            argument_text
        ):
            self._record(
                node,
                "SUBPROCESS_CORE_BYPASS",
                f"command targets governed Core: {argument_text!r}",
            )

        self.generic_visit(node)

    def visit_Assign(self, node: ast.Assign) -> None:
        if any(_qualified_name(target) == "sys.path" for target in node.targets):
            value = _literal_text(node.value)
            if _mentions_core_location(value) or _mentions_governed_path(value):
                self._record(
                    node,
                    "SYS_PATH_CORE_BYPASS",
                    f"sys.path assignment targets {value!r}",
                )
        self.generic_visit(node)

    def visit_AugAssign(self, node: ast.AugAssign) -> None:
        if _qualified_name(node.target) == "sys.path":
            value = _literal_text(node.value)
            if _mentions_core_location(value) or _mentions_governed_path(value):
                self._record(
                    node,
                    "SYS_PATH_CORE_BYPASS",
                    f"sys.path extension targets {value!r}",
                )
        self.generic_visit(node)

    def visit_Constant(self, node: ast.Constant) -> None:
        if isinstance(node.value, str) and (
            _mentions_core_location(node.value)
            or _mentions_governed_path(node.value)
        ):
            self._record(
                node,
                "GOVERNED_CORE_PATH",
                f"hard-coded governed path {node.value!r}",
            )


def scan_python_source(path: Path, source: str) -> list[Violation]:
    try:
        tree = ast.parse(source, filename=str(path))
    except SyntaxError as error:
        return [
            Violation(
                path,
                error.lineno or 1,
                "PYTHON_SYNTAX_ERROR",
                error.msg,
            )
        ]

    visitor = CoreBoundaryVisitor(path)
    visitor.visit(tree)
    return visitor.violations


def find_copied_core_directories(repository_root: Path) -> list[Violation]:
    violations: list[Violation] = []
    for current_root, directory_names, _ in os.walk(repository_root):
        directory_names[:] = [name for name in directory_names if name != ".git"]
        current_path = Path(current_root)
        for directory_name in directory_names:
            if directory_name.casefold() in FORBIDDEN_COPIED_DIRECTORY_NAMES:
                copied_path = current_path / directory_name
                violations.append(
                    Violation(
                        copied_path,
                        1,
                        "COPIED_CORE_DIRECTORY",
                        "directory name indicates copied governed Core source",
                    )
                )
    return violations


def scan_repository(repository_root: Path) -> list[Violation]:
    violations = find_copied_core_directories(repository_root)
    source_paths = list(repository_root.glob("*.py"))
    for directory_name in SCANNED_CODE_DIRECTORIES:
        source_directory = repository_root / directory_name
        if source_directory.exists():
            source_paths.extend(source_directory.rglob("*.py"))

    for path in sorted(set(source_paths)):
        violations.extend(scan_python_source(path, path.read_text(encoding="utf-8")))
    return violations


class CoreBoundaryTests(unittest.TestCase):
    def test_repository_respects_core_boundary(self) -> None:
        violations = scan_repository(REPOSITORY_ROOT)
        self.assertEqual([], violations, "\n".join(map(str, violations)))

    def test_fires_control_detects_synthetic_bypasses(self) -> None:
        source = """
import subprocess
import sys
import src.internal.engine
from aurea.runtime import store

sys.path.insert(0, "../Aurea")
runtime_state = "../Aurea/data/runtime/state.json"
subprocess.run(["python", "../Aurea/src/runner.py"], check=True)
"""
        rules = {
            violation.rule
            for violation in scan_python_source(Path("synthetic_violation.py"), source)
        }
        self.assertTrue(
            {
                "PROHIBITED_CORE_IMPORT",
                "SYS_PATH_CORE_BYPASS",
                "GOVERNED_CORE_PATH",
                "SUBPROCESS_CORE_BYPASS",
            }.issubset(rules),
            f"fires-control did not trigger every required rule: {sorted(rules)}",
        )

    def test_fires_control_detects_copied_core_directory(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            copied_core = Path(temporary_directory) / "Aurea" / "src"
            copied_core.mkdir(parents=True)
            rules = {
                violation.rule
                for violation in find_copied_core_directories(
                    Path(temporary_directory)
                )
            }
        self.assertIn("COPIED_CORE_DIRECTORY", rules)

    def test_candidate_runtime_subprocess_is_not_overblocked(self) -> None:
        source = """
import subprocess

subprocess.run(["ollama", "run", "candidate-model"], check=True)
"""
        self.assertEqual(
            [], scan_python_source(Path("legitimate_runtime.py"), source)
        )


if __name__ == "__main__":
    unittest.main()
