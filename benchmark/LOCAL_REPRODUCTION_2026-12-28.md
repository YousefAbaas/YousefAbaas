# Local reproduction record — 28 December 2026

## Environment

- Operating system / shell: Windows, PowerShell.
- Project directory: `D:\\YousefAbaas\\research\\software-reliability-lab`.
- Python: CPython 3.14 is indicated by pip selecting the `cp314` Windows wheel; an explicit `python --version` transcript was not retained in the supplied log.
- Ruff: 0.17.8.
- Bandit: 1.9.4.
- The local dependency installation completed successfully.

## Unit tests and fixture smoke test

The local command `python -m unittest discover -s tests -v` completed with:

- 11 tests run.
- 11 tests passed.
- Result: `OK`.

The local command `python analyzer.py fixtures` emitted the four expected fixture findings:

| Rule | Fixture pattern | Result |
|---|---|---|
| SRL001 | Mutable default argument | 1 finding |
| SRL002 | Bare `except` | 1 finding |
| SRL003 | Direct `eval()` | 1 finding |
| SRL004 | `subprocess` with `shell=True` | 1 finding |

Summary: 4 findings, 0 analysis errors. The non-zero finding count is expected because the fixtures intentionally contain these patterns.

## Controlled labelled micro-benchmark

The local run reproduced the same 32-case dataset digest recorded by GitHub Actions:

`2a14bf3cfb4e49a4672188b57b64dddcc5afa34705a08f0cde121b25ec2f27b2`.

The local output reported the following metrics:

| Tool | Rule | TP | FP | FN | TN | Precision | Recall | F1 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Software Reliability Lab | SRL001 | 4 | 0 | 0 | 4 | 1.000 | 1.000 | 1.000 |
| Software Reliability Lab | SRL002 | 4 | 0 | 0 | 4 | 1.000 | 1.000 | 1.000 |
| Software Reliability Lab | SRL003 | 4 | 0 | 0 | 4 | 1.000 | 1.000 | 1.000 |
| Software Reliability Lab | SRL004 | 4 | 0 | 0 | 4 | 1.000 | 1.000 | 1.000 |
| Ruff | SRL001 | 4 | 0 | 0 | 4 | 1.000 | 1.000 | 1.000 |
| Ruff | SRL002 | 4 | 0 | 0 | 4 | 1.000 | 1.000 | 1.000 |
| Ruff | SRL003 | 4 | 0 | 0 | 4 | 1.000 | 1.000 | 1.000 |
| Ruff | SRL004 | 4 | 0 | 0 | 4 | 1.000 | 1.000 | 1.000 |
| Bandit | SRL003 | 4 | 0 | 0 | 4 | 1.000 | 1.000 | 1.000 |
| Bandit | SRL004 | 4 | 0 | 0 | 4 | 1.000 | 1.000 | 1.000 |

Bandit remains not comparable for SRL001 and SRL002 because no directly corresponding Bandit checks were included. Each rule has only four positive and four negative synthetic cases. These perfect scores describe this controlled micro-benchmark only; they are not real-world accuracy estimates and do not establish superiority.

## Exploratory scan of pinned real repositories

The local scan was run against the same pinned repository commits used by the project. The supplied local output excerpt contains complete Flask and Click tool summaries, but begins partway through the Requests record; consequently, this record does not claim a full local Requests comparison.

### Flask

Pinned commit: `49943b5a94413a530761350f04e896f76e8d620e`.

| Tool | SRL001 | SRL002 | SRL003 | SRL004 | Total findings | Runtime |
|---|---:|---:|---:|---:|---:|---:|
| Software Reliability Lab | 0 | 1 | 2 | 0 | 3 | 0.830 s |
| Ruff | 0 | 0 | 2 | 0 | 2 | 0.050 s |
| Bandit | N/A | N/A | 2 | 0 | 2 | 1.070 s |

The three prototype candidates were reported at:

- `src/flask/app.py:1662` — SRL002.
- `src/flask/cli.py:1022` — SRL003.
- `src/flask/config.py:209` — SRL003.

These remain candidate rule matches. The scan does not establish that they are defects or vulnerabilities.

### Click

Pinned commit: `fb0a8e1a6283e5267478120a6cc0a01909fff3b0`.

| Tool | SRL001 | SRL002 | SRL003 | SRL004 | Total findings | Runtime |
|---|---:|---:|---:|---:|---:|---:|
| Software Reliability Lab | 0 | 0 | 0 | 0 | 0 | 1.373 s |
| Ruff | 0 | 0 | 0 | 0 | 0 | 0.057 s |
| Bandit | N/A | N/A | 0 | 0 | 0 | 1.640 s |

The local scan's tool-version record confirms Ruff 0.17.8 and Bandit 1.9.4. Runtime figures are specific to this local Windows environment and should not be interpreted as a controlled cross-platform performance comparison.

## AST-aware second-pass screen

The local command `python .\\benchmark\\ast_review_sample.py` completed with:

- Files parsed: 30.
- AST candidates: 0.
- Candidates not emitted by the prototype: 0.
- Parse errors: 0.

This is a bounded screen of the deterministic 30-file unflagged sample. The implementation resolves only imports and simple module-level aliases; it does not comprehensively resolve function-local aliases, control-flow changes, wrappers, reflection, dynamic imports, or interprocedural data flow. These results therefore do not prove the absence of false negatives in the repositories.

## Independent review status

The second-person review remains pending:

- 30 files × 4 rules = 120 file-rule review units.
- 3 Flask candidate findings.
- No second-review labels have been received.
- No raw inter-rater agreement or Cohen's kappa has been calculated.
- No disagreements have been adjudicated.

Do not report real-repository precision, recall, F1, false-positive rate, or comparative superiority until independent review and a defensible sampling/adjudication design are complete.

## Reproduction status

This record documents the local outputs supplied on 28 December 2026. The prior GitHub Actions controlled benchmark used Python 3.11.18; the local environment was Windows and used the CPython 3.14 wheel build. The matching dataset digest and metric table support reproduction of the controlled benchmark across these environments. They do not by themselves establish equivalence of all runtime behaviour or compatibility across every Python version.
