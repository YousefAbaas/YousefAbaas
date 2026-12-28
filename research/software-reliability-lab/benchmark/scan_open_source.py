#!/usr/bin/env python3
"""Exploratory static-analysis scan of pinned public Python repositories.

This produces descriptive findings, not precision/recall: findings have not
been independently adjudicated against ground truth.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0, str(PROJECT))
from analyzer import analyse_path  # noqa: E402

REPOSITORIES = [
    {
        "name": "psf/requests",
        "commit": "0829e2000fcdc6d2a9874b0d6810d597ae8aeae0",
        "license": "Apache-2.0",
    },
    {
        "name": "pallets/flask",
        "commit": "49943b5a94413a530761350f04e896f76e8d620e",
        "license": "BSD-3-Clause",
    },
    {
        "name": "pallets/click",
        "commit": "fb0a8e1a6283e5267478120a6cc0a01909fff3b0",
        "license": "BSD-3-Clause",
    },
]
RUFF_MAP = {
    "B006": "SRL001", "E722": "SRL002",
    "S102": "SRL003", "S307": "SRL003", "S602": "SRL004",
}
BANDIT_MAP = {"B102": "SRL003", "B307": "SRL003", "B602": "SRL004"}


def command_json(command):
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if not result.stdout.strip():
        raise RuntimeError(
            "No JSON output from " + " ".join(command) + "\n" + result.stderr[-4000:]
        )
    return json.loads(result.stdout), result.returncode


def checkout_repository(repository, destination):
    url = "https://github.com/" + repository["name"] + ".git"
    subprocess.run(["git", "init", str(destination)], check=True, capture_output=True, text=True)
    subprocess.run(["git", "-C", str(destination), "remote", "add", "origin", url],
                   check=True, capture_output=True, text=True)
    subprocess.run(["git", "-C", str(destination), "fetch", "--depth", "1", "origin", repository["commit"]],
                   check=True, capture_output=True, text=True)
    subprocess.run(["git", "-C", str(destination), "checkout", "--detach", "FETCH_HEAD"],
                   check=True, capture_output=True, text=True)


def count_custom(root):
    findings, errors = analyse_path(root)
    counts = Counter(item.rule_id for item in findings)
    return {
        "total_findings": len(findings),
        "by_rule": {rule: counts.get(rule, 0) for rule in ("SRL001", "SRL002", "SRL003", "SRL004")},
        "analysis_errors": len(errors),
        "error_examples": errors[:10],
        "examples": [
            {"path": item.path, "line": item.line, "rule": item.rule_id, "message": item.message}
            for item in findings[:20]
        ],
    }


def count_ruff(root):
    data, exit_code = command_json([
        "ruff", "check", str(root), "--output-format", "json",
        "--select", "B006,E722,S102,S307,S602", "--isolated",
    ])
    counts = Counter()
    examples = []
    for item in data:
        code = item.get("code")
        if code in RUFF_MAP:
            counts[RUFF_MAP[code]] += 1
            if len(examples) < 20:
                examples.append({
                    "path": str(Path(item.get("filename", "")).relative_to(root)),
                    "line": item.get("location", {}).get("row"),
                    "tool_rule": code,
                    "mapped_rule": RUFF_MAP[code],
                    "message": item.get("message"),
                })
    return {
        "exit_code": exit_code,
        "total_mapped_findings": sum(counts.values()),
        "by_rule": {rule: counts.get(rule, 0) for rule in ("SRL001", "SRL002", "SRL003", "SRL004")},
        "examples": examples,
    }


def count_bandit(root):
    data, exit_code = command_json([
        "bandit", "-r", str(root), "-f", "json", "-q", "-t", "B102,B307,B602",
    ])
    counts = Counter()
    examples = []
    for item in data.get("results", []):
        code = item.get("test_id")
        if code in BANDIT_MAP:
            counts[BANDIT_MAP[code]] += 1
            if len(examples) < 20:
                examples.append({
                    "path": str(Path(item.get("filename", "")).relative_to(root)),
                    "line": item.get("line_number"),
                    "tool_rule": code,
                    "mapped_rule": BANDIT_MAP[code],
                    "message": item.get("issue_text"),
                })
    return {
        "exit_code": exit_code,
        "total_mapped_findings": sum(counts.values()),
        "by_rule": {rule: (counts.get(rule, 0) if rule in BANDIT_MAP.values() else None) for rule in ("SRL001", "SRL002", "SRL003", "SRL004")},
        "examples": examples,
    }


def main():
    report = {
        "scope": "exploratory scan of pinned public repositories; findings are not adjudicated ground truth",
        "repositories": [],
        "ruff_configuration": "isolated; repository-specific Ruff configuration is ignored for cross-project consistency",
        "tool_versions": {
            "ruff": subprocess.check_output(["ruff", "--version"], text=True).strip(),
            "bandit": subprocess.check_output(["bandit", "--version"], text=True).splitlines()[0],
        },
    }
    with tempfile.TemporaryDirectory(prefix="srl-open-source-") as tmp:
        base = Path(tmp)
        for index, repository in enumerate(REPOSITORIES):
            root = base / ("repo-" + str(index))
            started = time.perf_counter()
            checkout_repository(repository, root)
            checkout_seconds = time.perf_counter() - started

            started = time.perf_counter()
            custom = count_custom(root)
            custom_seconds = time.perf_counter() - started

            started = time.perf_counter()
            ruff = count_ruff(root)
            ruff_seconds = time.perf_counter() - started

            started = time.perf_counter()
            bandit = count_bandit(root)
            bandit_seconds = time.perf_counter() - started

            report["repositories"].append({
                **repository,
                "checkout_seconds": round(checkout_seconds, 3),
                "tools": {
                    "Software Reliability Lab": {**custom, "runtime_seconds": round(custom_seconds, 3)},
                    "Ruff": {**ruff, "runtime_seconds": round(ruff_seconds, 3)},
                    "Bandit": {**bandit, "runtime_seconds": round(bandit_seconds, 3)},
                },
            })

    (HERE / "OPEN_SOURCE_SCAN.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Exploratory scan of pinned public repositories", "",
        "This is a descriptive scan, not an accuracy benchmark. Findings have not been independently labelled or adjudicated; raw counts must not be interpreted as precision, recall, or comparative quality.",
        "",
        "| Repository | Commit | Tool | SRL001 | SRL002 | SRL003 | SRL004 | Runtime (s) |",
        "|---|---|---|---:|---:|---:|---:|---:|",
    ]
    for repo_data in report["repositories"]:
        for tool, data in repo_data["tools"].items():
            counts = data.get("by_rule", {})
            lines.append(
                "| " + repo_data["name"] + " | " + repo_data["commit"][:10] + " | " + tool
                + " | " + ("N/A" if counts.get("SRL001") is None else str(counts.get("SRL001")))
                + " | " + ("N/A" if counts.get("SRL002") is None else str(counts.get("SRL002")))
                + " | " + ("N/A" if counts.get("SRL003") is None else str(counts.get("SRL003")))
                + " | " + ("N/A" if counts.get("SRL004") is None else str(counts.get("SRL004")))
                + " | " + str(data["runtime_seconds"]) + " |"
            )
    lines += [
        "", "## Interpretation", "",
        "The three repositories are pinned to immutable commit hashes. Counts show how many findings each tool reports under the listed rule mapping. Different tools implement different heuristics and scopes, so count differences are not evidence that one tool is more accurate. Review the JSON examples and independently adjudicate them before making accuracy claims.",
        "",
    ]
    (HERE / "OPEN_SOURCE_SCAN.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
