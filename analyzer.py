#!/usr/bin/env python3
"""A small AST-based analyser for selected Python code patterns."""
from __future__ import annotations

import argparse
import ast
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True, order=True)
class Finding:
    path: str
    line: int
    rule_id: str
    severity: str
    message: str


class ReliabilityVisitor(ast.NodeVisitor):
    SUBPROCESS_FUNCTIONS = {"run", "Popen", "call", "check_call", "check_output"}

    def __init__(self, relative_path: str) -> None:
        self.relative_path = relative_path
        self.findings: list[Finding] = []

    def add(self, node: ast.AST, rule_id: str, message: str) -> None:
        self.findings.append(Finding(
            self.relative_path, getattr(node, "lineno", 1),
            rule_id, "warning", message
        ))

    @staticmethod
    def is_mutable_default(node: ast.AST) -> bool:
        if isinstance(node, (ast.List, ast.Dict, ast.Set)):
            return True
        return (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id in {"list", "dict", "set"}
        )

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        positional = list(node.args.posonlyargs) + list(node.args.args)
        defaults = list(node.args.defaults)
        if defaults:
            for argument, default in zip(positional[-len(defaults):], defaults):
                if self.is_mutable_default(default):
                    self.add(default, "SRL001",
                             f"Mutable default argument: '{argument.arg}'.")
        for argument, default in zip(node.args.kwonlyargs, node.args.kw_defaults):
            if default is not None and self.is_mutable_default(default):
                self.add(default, "SRL001",
                         f"Mutable keyword-only default: '{argument.arg}'.")
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self.visit_FunctionDef(node)

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:
        if node.type is None:
            self.add(node, "SRL002",
                     "Bare except handler catches every exception, including system-exiting exceptions.")
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        if isinstance(node.func, ast.Name) and node.func.id in {"eval", "exec"}:
            self.add(node, "SRL003",
                     f"Direct call to {node.func.id}(): review input trust and execution boundaries.")

        if (isinstance(node.func, ast.Attribute)
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id == "subprocess"
                and node.func.attr in self.SUBPROCESS_FUNCTIONS):
            shell_true = any(
                kw.arg == "shell"
                and isinstance(kw.value, ast.Constant)
                and kw.value.value is True
                for kw in node.keywords
            )
            if shell_true:
                self.add(node, "SRL004",
                         f"subprocess.{node.func.attr}() uses shell=True; review command construction.")
        self.generic_visit(node)


def analyse_source(source: str, relative_path: str = "<memory>") -> list[Finding]:
    tree = ast.parse(source, filename=relative_path)
    visitor = ReliabilityVisitor(relative_path)
    visitor.visit(tree)
    return sorted(visitor.findings)


def discover_python_files(target: Path) -> Iterable[Path]:
    if target.is_file():
        if target.suffix != ".py":
            raise ValueError(f"Expected a .py file, got: {target}")
        yield target
        return
    if not target.is_dir():
        raise ValueError(f"Path does not exist or is not accessible: {target}")
    excluded = {".git", ".venv", "venv", "__pycache__", "node_modules"}
    for path in sorted(target.rglob("*.py")):
        if not any(part in excluded for part in path.parts):
            yield path


def analyse_path(target: Path) -> tuple[list[Finding], list[str]]:
    findings: list[Finding] = []
    errors: list[str] = []
    base = target if target.is_dir() else target.parent
    for source_path in discover_python_files(target):
        try:
            source = source_path.read_text(encoding="utf-8")
            findings.extend(analyse_source(source, source_path.relative_to(base).as_posix()))
        except (OSError, UnicodeError, SyntaxError) as exc:
            errors.append(f"{source_path}: {exc}")
    return sorted(findings), errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Find selected Python reliability/security patterns using AST parsing."
    )
    parser.add_argument("path", type=Path, help="Python file or directory to analyse")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)
    try:
        findings, errors = analyse_path(args.path)
    except ValueError as exc:
        parser.error(str(exc))
    if args.format == "json":
        print(json.dumps({
            "findings": [asdict(item) for item in findings],
            "errors": errors,
            "summary": {"finding_count": len(findings), "error_count": len(errors)},
        }, indent=2))
    else:
        for item in findings:
            print(f"{item.path}:{item.line}: {item.rule_id} [{item.severity}] {item.message}")
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        print(f"Summary: {len(findings)} finding(s), {len(errors)} error(s)")
    if errors:
        return 2
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
