# Project Portfolio Brief
## Software Reliability Lab — Explainable Static Analysis for Python

**Applicant:** Yousef Abbas  
**Discipline:** Informatics Engineering · Software Engineering and Information Systems  
**Project type:** Personal engineering study; research-stage software prototype  
**Technical area:** Python AST · Static Analysis · Secure Coding · Automated Testing

### 1. Research question

Can a lightweight, explainable Python analyser identify a small set of reliability- and security-relevant syntax patterns without executing the inspected source code?

### 2. Project implementation

The prototype uses Python's standard-library Abstract Syntax Tree (`ast`) parser and implements four explicit checks:

| Identifier | Detection target |
|---|---|
| SRL001 | Mutable list, dictionary, or set function defaults |
| SRL002 | Bare `except:` exception handlers |
| SRL003 | Direct calls to `eval()` and `exec()` |
| SRL004 | Selected `subprocess` calls with literal `shell=True` |

Each reported finding includes a rule identifier, source location, severity, and explanation. The analyser does not import or execute the inspected source files.

### 3. Evaluation performed

**Controlled benchmark.** A deterministic, hand-labelled micro-benchmark contains 32 cases: four positive examples and four negative controls for each rule. The prototype and Ruff each achieved F1 = 1.000 on every comparable rule in this small dataset. Bandit achieved F1 = 1.000 on the two comparable categories (dynamic execution and shell-enabled subprocess); it is marked not applicable for the other two categories because the benchmark has no directly corresponding Bandit checks.

These figures validate behaviour on the selected synthetic cases only. They are not estimates of performance on production code and do not establish superiority over existing tools.

**Exploratory real-code scan.** Three public repositories were scanned at recorded immutable commits:

| Repository | Prototype | Ruff | Bandit |
|---|---:|---:|---:|
| psf/requests | 0 | 0 | 0 |
| pallets/flask | 3 | 2 | 2 |
| pallets/click | 0 | 0 | 0 |

The three Flask outputs are candidate syntax matches, not confirmed bugs or vulnerabilities. The two dynamic-execution locations are also reported by Ruff and Bandit. The additional bare-except match is reported by the prototype under the selected rule mapping.

**Unflagged-file screen.** A reproducible sample of 30 unflagged Python files was parsed. The bounded AST screen recorded zero in-scope candidates and zero parse errors. Because alias resolution is limited, this result is not a recall estimate and does not prove that no false negatives exist.

### 4. Reproducibility record

- 11 unit tests passed in the recorded local run.
- The fixture smoke test produced the four expected findings and zero analysis errors.
- The 32-case benchmark was reproduced locally with the same dataset SHA-256 digest as the recorded CI run.
- Pinned repository revisions, tool versions, scripts, and output manifests are documented.
- [Latest main-branch GitHub Actions run 77](https://github.com/YousefAbaas/YousefAbaas/actions/runs/52407559863) completed successfully after the committee-facing portfolio update. The run compiled the scripts, passed the 11 unit tests, executed the fixtures and benchmarks, scanned the three pinned repositories, completed the bounded AST audit, and uploaded the result artifacts.

### 5. Skills demonstrated

The project provides evidence of practical work in AST-based program analysis, rule design, negative-control testing, benchmarking, tool integration, reproducibility, CI automation, and cautious interpretation of static-analysis findings.

### 6. Limitations and next step

The prototype is intentionally narrow. It does not perform comprehensive data-flow, control-flow, taint, type, or interprocedural analysis. A syntax match does not by itself establish a software defect or exploitable vulnerability.

The next validation step is blinded independent review of the prepared file-rule sample and Flask candidates, followed by transparent agreement and disagreement reporting. Real-world precision and recall will remain unreported until an appropriate review and sampling design is complete.

### 7. Integrity statement

This is a personal engineering study and research-stage prototype, not a peer-reviewed publication. AI-assisted tools supported selected implementation and editorial tasks. The applicant ran and checked the documented local workflows and is prepared to explain the implementation, evaluation design, results, and limitations.

**Source and supporting material:** [Project repository](https://github.com/YousefAbaas/YousefAbaas/tree/main/research/software-reliability-lab) · [Study note](STUDY.md) · [Benchmark protocol](benchmark/README.md) · [Reproduced results](benchmark/REPRODUCED_RESULTS.md)
