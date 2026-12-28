import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analyzer import analyse_source, analyse_path


class RuleTests(unittest.TestCase):
    def rule_ids(self, source):
        return [finding.rule_id for finding in analyse_source(source)]

    def test_mutable_positional_default(self):
        findings = analyse_source("def collect(items=[]):\\n    return items\\n")
        self.assertEqual([item.rule_id for item in findings], ["SRL001"])
        self.assertEqual(findings[0].line, 1)

    def test_mutable_keyword_only_default(self):
        self.assertEqual(self.rule_ids(
            "def collect(*, options=dict()):\\n    return options\\n"), ["SRL001"])

    def test_immutable_default_is_ignored(self):
        self.assertEqual(self.rule_ids(
            "def f(value=3, label='ok', enabled=False):\\n    return value\\n"), [])

    def test_bare_except(self):
        self.assertEqual(self.rule_ids(
            "try:\\n    work()\\nexcept:\\n    recover()\\n"), ["SRL002"])

    def test_typed_except_is_ignored(self):
        self.assertEqual(self.rule_ids(
            "try:\\n    work()\\nexcept ValueError:\\n    recover()\\n"), [])

    def test_eval_and_exec(self):
        self.assertEqual(self.rule_ids("x = eval(text)\\nexec(code)\\n"),
                         ["SRL003", "SRL003"])

    def test_subprocess_shell_true(self):
        self.assertEqual(self.rule_ids(
            "import subprocess\\nsubprocess.run(command, shell=True)\\n"), ["SRL004"])

    def test_subprocess_shell_false_is_ignored(self):
        self.assertEqual(self.rule_ids(
            "import subprocess\\nsubprocess.run(['echo'], shell=False)\\n"), [])

    def test_other_runner_is_ignored(self):
        self.assertEqual(self.rule_ids("runner.run(command, shell=True)\\n"), [])

    def test_syntax_error_is_captured(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "broken.py"
            path.write_text("def broken(:\\n", encoding="utf-8")
            findings, errors = analyse_path(path)
            self.assertEqual(findings, [])
            self.assertEqual(len(errors), 1)


class CliTests(unittest.TestCase):
    def test_json_output_and_exit_code(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.py"
            path.write_text("def f(value=[]):\\n    return value\\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(ROOT / "analyzer.py"), str(path), "--format", "json"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 1)
            payload = json.loads(result.stdout)
            self.assertEqual(payload["summary"]["finding_count"], 1)
            self.assertEqual(payload["findings"][0]["rule_id"], "SRL001")


if __name__ == "__main__":
    unittest.main()
