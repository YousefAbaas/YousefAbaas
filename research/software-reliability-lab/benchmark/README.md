# Benchmark protocol

## Purpose
This benchmark compares the Software Reliability Lab prototype with Ruff and Bandit on a small, labelled, deterministic set of Python source cases.

It is a controlled micro-benchmark, not a representative sample of real-world repositories. Its purpose is to verify implemented rules against explicit positive and negative examples and make tool-coverage differences visible.

## Dataset
The runner generates 32 isolated Python files:
- 8 cases for mutable defaults (4 positive, 4 negative).
- 8 cases for bare exception handlers (4 positive, 4 negative).
- 8 cases for direct dynamic execution (4 positive, 4 negative).
- 8 cases for selected subprocess calls with shell=True (4 positive, 4 negative).

Each case contains one target pattern or negative control. Labels and source snippets are declared in run_benchmark.py. The script prints a SHA-256 digest of the canonical case list.

## Compared tools and rule mapping
- Software Reliability Lab: SRL001-SRL004.
- Ruff 0.17.8: B006, E722, S307, S602 respectively.
- Bandit 1.9.4: B307 and B602 for dynamic execution and shell-enabled subprocess. Bandit is marked not comparable for the other categories rather than treating missing rule coverage as a false negative.

These mappings are benchmark-specific; they do not imply identical tool scope or semantics.

## Reproduce
From the repository root:

    python -m pip install -r research/software-reliability-lab/benchmark/requirements.txt
    python research/software-reliability-lab/benchmark/run_benchmark.py

The script writes results.json and RESULTS.md beside itself. GitHub Actions runs the same command and uploads both result files as a build artifact.

## Metrics
For each comparable tool/rule pair, the runner reports TP, FP, FN, TN, precision, recall, and F1. Each category has only four positive and four negative examples, so metrics are descriptive and highly sensitive to individual cases. No confidence interval or generalisation claim is made.

## Validity and next study
Labels are hand-authored expected outcomes, not independent expert adjudications. Cases are small and synthetic, so they do not capture aliases, context, interprocedural flows, framework behaviour, or project-level configuration. A stronger follow-up should sample real repositories at pinned commit hashes, pre-register inclusion criteria, and have reviewers independently adjudicate findings before calculating project-corpus metrics.
