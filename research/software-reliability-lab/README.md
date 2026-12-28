# Software Reliability Lab: A Lightweight Python Static Analyser

**Author:** Yousef Abbas  
**Area:** Software Engineering · Static Analysis · Secure Coding · Automated Testing  
**Status:** Research/engineering prototype

## Research question
Can a small, explainable AST-based analyser identify selected Python reliability and security hazards without executing inspected code?

## Implemented checks

| Rule | ID | Detection |
|---|---|---|
| Mutable function defaults | SRL001 | List, dictionary, or set defaults shared across calls |
| Bare exception handler | SRL002 | except: without an exception type |
| Dynamic code execution | SRL003 | Direct calls to eval() or exec() |
| Shell-enabled subprocess | SRL004 | Selected subprocess APIs with literal shell=True |

The analyser uses Python's standard-library ast module. It never imports or executes target files.

## Run locally
Requires Python 3.10+; no third-party runtime dependencies.

    python -m unittest discover -s research/software-reliability-lab/tests -v
    python research/software-reliability-lab/analyzer.py research/software-reliability-lab/fixtures

Analyse another directory:

    python research/software-reliability-lab/analyzer.py path/to/project --format json

Exit codes: 0 means no findings, 1 means findings were reported, and 2 means an input or analysis error occurred.

## Study design
See STUDY.md for the research question, rule rationale, test strategy, empirical evaluation protocol, and validity threats. A labelled comparison benchmark against Ruff and Bandit is available in benchmark/; its protocol and reproducible commands are documented in benchmark/README.md. Reproduced controlled results, descriptive real-repository scan counts, and review-sample provenance are summarized in benchmark/REPRODUCED_RESULTS.md.

## Limitations
These are syntax-level heuristics, not proofs of defects or vulnerabilities. The prototype does not perform control-flow, data-flow, taint, type, or interprocedural analysis. Aliases and wrappers may be missed. A clean result does not mean code is secure.

## Reproducibility and integrity
The project uses only the Python standard library. Unit tests use controlled examples and run without external datasets. GitHub Actions runs tests on pushes and pull requests.

This is an independently developed educational engineering prototype and study note—not a peer-reviewed publication. Controlled micro-benchmark metrics are reported only for 32 hand-authored cases; real-repository scan counts and runtimes are descriptive, not accuracy metrics. No independently adjudicated real-world precision or recall is claimed. Any stronger empirical claim must be supported by independent review and a documented sampling design.
