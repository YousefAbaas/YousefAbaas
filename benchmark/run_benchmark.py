#!/usr/bin/env python3
"""Deterministic labelled micro-benchmark for three Python static analysers."""
from __future__ import annotations

import hashlib
import json
import platform
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0, str(PROJECT))
from analyzer import analyse_source  # noqa: E402

# case_id, category, ground-truth label, source
CASES = [
    ("mut_pos_01", "SRL001", 1, "def collect(items=[]):\n    return items\n"),
    ("mut_pos_02", "SRL001", 1, "def configure(options=dict()):\n    return options\n"),
    ("mut_pos_03", "SRL001", 1, "def tags(values=set()):\n    return values\n"),
    ("mut_pos_04", "SRL001", 1, "def cache(items=list()):\n    return items\n"),
    ("mut_neg_01", "SRL001", 0, "def collect(items=None):\n    return [] if items is None else items\n"),
    ("mut_neg_02", "SRL001", 0, "def scale(value=3):\n    return value\n"),
    ("mut_neg_03", "SRL001", 0, "def pair(value=()):\n    return value\n"),
    ("mut_neg_04", "SRL001", 0, "def labels(value=frozenset()):\n    return value\n"),
    ("exc_pos_01", "SRL002", 1, "try:\n    work()\nexcept:\n    recover()\n"),
    ("exc_pos_02", "SRL002", 1, "try:\n    parse()\nexcept:\n    pass\n"),
    ("exc_pos_03", "SRL002", 1, "try:\n    connect()\nexcept:\n    close()\n"),
    ("exc_pos_04", "SRL002", 1, "try:\n    save()\nexcept:\n    log()\n"),
    ("exc_neg_01", "SRL002", 0, "try:\n    work()\nexcept ValueError:\n    recover()\n"),
    ("exc_neg_02", "SRL002", 0, "try:\n    parse()\nexcept Exception:\n    pass\n"),
    ("exc_neg_03", "SRL002", 0, "try:\n    connect()\nexcept OSError:\n    close()\n"),
    ("exc_neg_04", "SRL002", 0, "try:\n    save()\nfinally:\n    log()\n"),
    ("dyn_pos_01", "SRL003", 1, "result = eval(user_expression)\n"),
    ("dyn_pos_02", "SRL003", 1, "exec(source_text)\n"),
    ("dyn_pos_03", "SRL003", 1, "value = eval(input())\n"),
    ("dyn_pos_04", "SRL003", 1, "def run(code):\n    exec(code)\n"),
    ("dyn_neg_01", "SRL003", 0, "result = safe_eval(user_expression)\n"),
    ("dyn_neg_02", "SRL003", 0, "text = 'eval(user_expression)'\n"),
    ("dyn_neg_03", "SRL003", 0, "def execute_plan(plan):\n    return plan.run()\n"),
    ("dyn_neg_04", "SRL003", 0, "value = ast.literal_eval(serialized)\n"),
    ("sh_pos_01", "SRL004", 1, "import subprocess\nsubprocess.run(command, shell=True)\n"),
    ("sh_pos_02", "SRL004", 1, "import subprocess\nsubprocess.Popen(command, shell=True)\n"),
    ("sh_pos_03", "SRL004", 1, "import subprocess\nsubprocess.call(command, shell=True)\n"),
    ("sh_pos_04", "SRL004", 1, "import subprocess\nsubprocess.check_output(command, shell=True)\n"),
    ("sh_neg_01", "SRL004", 0, "import subprocess\nsubprocess.run(['git', 'status'], shell=False)\n"),
    ("sh_neg_02", "SRL004", 0, "import subprocess\nsubprocess.run(['git', 'status'])\n"),
    ("sh_neg_03", "SRL004", 0, "runner.run(command, shell=True)\n"),
    ("sh_neg_04", "SRL004", 0, "def shell(command):\n    return command\n"),
]

RUFF_RULES = {
    "SRL001": {"B006"}, "SRL002": {"E722"},
    "SRL003": {"S102", "S307"}, "SRL004": {"S602"},
}
BANDIT_RULES = {"SRL003": {"B102", "B307"}, "SRL004": {"B602"}}


def run_json(command):
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if not result.stdout.strip():
        raise RuntimeError("No JSON output from command: " + " ".join(command) + "\n" + result.stderr)
    return json.loads(result.stdout)


def calculate_metrics(labels, predictions):
    tp = sum(y == 1 and p == 1 for y, p in zip(labels, predictions))
    fp = sum(y == 0 and p == 1 for y, p in zip(labels, predictions))
    fn = sum(y == 1 and p == 0 for y, p in zip(labels, predictions))
    tn = sum(y == 0 and p == 0 for y, p in zip(labels, predictions))
    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None
    f1 = (2 * precision * recall / (precision + recall)
          if precision is not None and recall is not None and precision + recall else None)
    return {"TP": tp, "FP": fp, "FN": fn, "TN": tn,
            "precision": precision, "recall": recall, "f1": f1,
            "support_positive": sum(labels), "support_negative": len(labels) - sum(labels)}


def main():
    with tempfile.TemporaryDirectory(prefix="srl-benchmark-") as tmp:
        corpus = Path(tmp) / "corpus"
        corpus.mkdir()
        by_filename = {}
        for case_id, category, label, source in CASES:
            filename = case_id + ".py"
            (corpus / filename).write_text(source, encoding="utf-8")
            by_filename[filename] = (case_id, category, label)

        predictions = {
            "Software Reliability Lab": defaultdict(set),
            "Ruff": defaultdict(set),
            "Bandit": defaultdict(set),
        }

        for filename, (case_id, category, _) in by_filename.items():
            source = (corpus / filename).read_text(encoding="utf-8")
            if any(item.rule_id == category for item in analyse_source(source, filename)):
                predictions["Software Reliability Lab"][category].add(case_id)

        ruff_data = run_json([
            "ruff", "check", str(corpus), "--output-format", "json",
            "--select", "B006,E722,S102,S307,S602",
        ])
        for finding in ruff_data:
            filename = Path(finding.get("filename", "")).name
            if filename in by_filename:
                case_id, category, _ = by_filename[filename]
                if finding.get("code") in RUFF_RULES.get(category, set()):
                    predictions["Ruff"][category].add(case_id)

        bandit_data = run_json([
            "bandit", "-r", str(corpus), "-f", "json", "-q", "-t", "B102,B307,B602",
        ])
        for finding in bandit_data.get("results", []):
            filename = Path(finding.get("filename", "")).name
            if filename in by_filename:
                case_id, category, _ = by_filename[filename]
                if finding.get("test_id") in BANDIT_RULES.get(category, set()):
                    predictions["Bandit"][category].add(case_id)

        report = {
            "metadata": {
                "python": platform.python_version(),
                "ruff": subprocess.check_output(["ruff", "--version"], text=True).strip(),
                "bandit": subprocess.check_output(["bandit", "--version"], text=True).splitlines()[0],
                "case_count": len(CASES),
                "dataset_sha256": hashlib.sha256(
                    json.dumps(CASES, sort_keys=True).encode("utf-8")
                ).hexdigest(),
                "scope": "controlled labelled micro-benchmark; not a production-repository sample",
            },
            "results": {},
        }

        for tool_name, tool_predictions in predictions.items():
            report["results"][tool_name] = {}
            for category in ("SRL001", "SRL002", "SRL003", "SRL004"):
                if tool_name == "Bandit" and category not in BANDIT_RULES:
                    report["results"][tool_name][category] = {
                        "status": "not_comparable",
                        "reason": "No directly corresponding Bandit test is included.",
                    }
                    continue
                rows = [row for row in CASES if row[1] == category]
                labels = [row[2] for row in rows]
                predicted = [int(row[0] in tool_predictions[category]) for row in rows]
                report["results"][tool_name][category] = calculate_metrics(labels, predicted)

        (HERE / "results.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        lines = [
            "# Controlled benchmark results", "",
            "- Python: " + report["metadata"]["python"],
            "- " + report["metadata"]["ruff"],
            "- " + report["metadata"]["bandit"],
            "- Cases: 32 (4 categories; 4 positive and 4 negative per category)",
            "- Dataset SHA-256: " + report["metadata"]["dataset_sha256"],
            "- Scope: controlled labelled micro-benchmark, not production-repository performance.",
            "",
            "| Tool | Rule | TP | FP | FN | TN | Precision | Recall | F1 |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for tool_name, categories in report["results"].items():
            for category, result in categories.items():
                if result.get("status") == "not_comparable":
                    lines.append("| " + tool_name + " | " + category + " | N/A | N/A | N/A | N/A | N/A | N/A | N/A |")
                    continue
                def fmt(value):
                    return "—" if value is None else format(value, ".3f")
                values = [tool_name, category, str(result["TP"]), str(result["FP"]),
                          str(result["FN"]), str(result["TN"]), fmt(result["precision"]),
                          fmt(result["recall"]), fmt(result["f1"])]
                lines.append("| " + " | ".join(values) + " |")
        lines += [
            "", "## Interpretation limits", "",
            "These metrics describe only the labelled cases in this small curated corpus. "
            "They must not be interpreted as expected precision or recall on arbitrary projects. "
            "Bandit is marked N/A where this benchmark has no directly corresponding test. "
            "A future study should add independently reviewed real-repository samples and report "
            "the adjudication procedure.", "",
        ]
        (HERE / "RESULTS.md").write_text("\n".join(lines), encoding="utf-8")
        print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
