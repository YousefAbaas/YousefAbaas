# Study Note: An Explainable Static-Analysis Prototype for Python

## 1. Motivation
Static analysis can inspect source code without executing it, making it useful in development and continuous integration. A small analyser is also a practical way to study how syntax-level patterns relate to software quality.

## 2. Research question
How far can a small set of explainable Python AST rules detect selected reliability and security-relevant coding patterns while remaining understandable and reproducible?

This is narrower than claiming that static analysis can establish software security.

## 3. Design
The prototype parses source with Python's standard-library Abstract Syntax Tree module. Four local rules are implemented:

- **SRL001 — Mutable defaults:** list, dictionary, and set literals or direct list(), dict(), and set() calls used as positional or keyword-only function defaults.
- **SRL002 — Bare exception handlers:** except handlers with no exception type.
- **SRL003 — Dynamic execution:** direct calls to the built-in names eval and exec.
- **SRL004 — Shell-enabled subprocess:** selected direct calls on the subprocess module with a literal shell=True keyword.

Each finding includes a relative path, line number, stable rule identifier, severity, and explanation. The analyser does not import or execute inspected files.

## 4. Verification strategy
Unit tests cover positive examples for all rules, negative controls, keyword-only defaults, syntax-error handling, JSON output, and CLI exit behaviour. Fixtures are controlled examples for checking implementation behaviour, not a representative sample of production software.

## 5. Empirical evaluation protocol
Before making claims about detection quality, a future evaluation should:

1. Select Python repositories with compatible licences and record exact commit hashes.
2. Define inclusion and exclusion criteria before scanning.
3. Have two reviewers independently label candidate instances for each rule and resolve disagreements.
4. Run the analyser on the selected corpus without changing its rules.
5. Compare findings with reviewed labels and report precision, recall, and F1 per rule, with false-positive and false-negative examples.
6. Record repository count, file count, lines of code, runtime environment, tool version, and exclusions.
7. Publish the corpus manifest and scripts needed to reproduce measurements, subject to licence constraints.

The controlled benchmark reports precision, recall, and F1 only for its 32 hand-authored cases. These are implementation-check metrics, not estimates of performance on real projects. The exploratory real-repository scan reports descriptive findings only; it does not yet provide adjudicated real-world precision or recall.

## 6. Threats to validity and limitations
- **Construct validity:** a syntax pattern is only a proxy for a defect. eval() may be used with trusted fixed input; unsafe dynamic execution may also occur through aliases this prototype misses.
- **Internal validity:** tests and implementation may share assumptions. Independent review and mutation testing would strengthen confidence.
- **External validity:** four narrow rules and synthetic fixtures do not represent the diversity of Python applications.
- **Detection scope:** aliases, wrappers, reflection, data flow, control flow, type information, and interprocedural behaviour are outside scope.
- **Severity:** all findings are warnings; the tool does not estimate exploitability or business impact.

A finding is a prompt for human review, not proof of a vulnerability. Absence of findings is not proof of safety.

## 7. Next steps
Potential extensions include alias-aware name resolution, additional carefully tested rules, suppression configuration, SARIF output, and evaluation on a responsibly selected, manually labelled repository corpus.

## 8. References
- Python documentation, ast: https://docs.python.org/3/library/ast.html
- Python documentation, subprocess: https://docs.python.org/3/library/subprocess.html
- Python documentation, built-in functions: https://docs.python.org/3/library/functions.html
- Python documentation, compound statements: https://docs.python.org/3/reference/compound_stmts.html

## 9. Research integrity
This is a personal engineering prototype and study note. AI-assisted tools supported selected implementation and editorial tasks. It does not claim novelty, peer review, or validation on production repositories. The applicant has run and checked the documented local workflows and should be prepared to explain the implementation, tests, fixtures, and limitations.

## 10. Controlled benchmark and tool comparison

A reproducible, labelled micro-benchmark is provided in the benchmark directory. It generates 32 isolated Python source cases: four positive and four negative controls for each of the four implemented rule categories. The runner compares the prototype with pinned versions of Ruff and Bandit, using explicit rule mappings and reporting TP, FP, FN, TN, precision, recall, and F1 where a direct comparison is available. The Ruff mapping includes both S102 (exec) and S307 (eval) for SRL003; both must be enabled for a fair comparison.

The benchmark deliberately marks Bandit comparisons as not comparable for mutable defaults and bare except handlers, rather than counting missing Bandit rule coverage as a miss. The case-list SHA-256 digest, tool versions, raw JSON metrics, and a Markdown table are written by the runner. GitHub Actions is configured to run the tests and benchmark and upload the generated result files.

This is an empirical test on a controlled, hand-labelled micro-benchmark. It is not yet a real-repository evaluation. The sample is small, labels are author-defined, and results cannot be generalised to arbitrary codebases. The next research phase should select public repositories at immutable commit hashes, define inclusion criteria before scanning, independently adjudicate findings, and report project-level limitations and metrics. See benchmark/README.md for the full protocol.

## 11. Exploratory real-repository scan

To complement the controlled micro-benchmark, the benchmark directory also contains an exploratory scan of three public Python repositories at pinned commit hashes: psf/requests, pallets/flask, and pallets/click. The script checks out each immutable revision and records findings from the prototype, Ruff, and Bandit, along with tool versions, per-rule counts, sample findings, runtimes, and parser errors.

This real-code scan is descriptive, not a labelled accuracy study. No findings have been independently adjudicated, so counts cannot be used to calculate precision or recall or to claim that one analyser is better. The pinned revisions and execution instructions are documented in benchmark/README.md. GitHub Actions is configured to run both the controlled labelled benchmark and this exploratory scan, then upload the outputs.
