# Reproduced experimental results

## Run provenance

- GitHub Actions workflow: [run 42](https://github.com/YousefAbaas/YousefAbaas/actions/runs/52362935598)
- Run ID: `52362935598`
- Scanned source commit: `889408a8feada3e0ef4aa59d1e256af175447783`
- Artifact ID: `18077688006`
- Artifact SHA-256: `2dd4634f786f4f8acd03eecd07d4f0e474901fbdcb58dd90b0a6923793de8670`
- Environment: Python 3.11.18, Ruff 0.17.8, Bandit 1.9.4
- Controlled corpus: 32 cases; dataset SHA-256 `2a14bf3cfb4e49a4672188b57b64dddcc5afa34705a08f0cde121b25ec2f27b2`

## Controlled micro-benchmark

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

Bandit is not comparable for SRL001 and SRL002 because the benchmark does not include directly corresponding Bandit checks. The benchmark command now enables Ruff S102 (exec) as well as S307 (eval). An earlier run omitted S102 and produced an artificially lower SRL003 recall for Ruff; run 42 is the corrected run.

These perfect scores apply only to eight hand-authored examples per rule (four positive and four negative). They are not estimates of accuracy on arbitrary codebases and are not evidence of superiority.

## Exploratory scan of pinned real repositories

| Repository | Tool | SRL001 | SRL002 | SRL003 | SRL004 | Runtime (s) |
|---|---|---:|---:|---:|---:|---:|
| psf/requests | Software Reliability Lab | 0 | 0 | 0 | 0 | 0.094 |
| psf/requests | Ruff | 0 | 0 | 0 | 0 | 0.012 |
| psf/requests | Bandit | N/A | N/A | 0 | 0 | 0.550 |
| pallets/flask | Software Reliability Lab | 0 | 1 | 2 | 0 | 0.127 |
| pallets/flask | Ruff | 0 | 0 | 2 | 0 | 0.012 |
| pallets/flask | Bandit | N/A | N/A | 2 | 0 | 0.671 |
| pallets/click | Software Reliability Lab | 0 | 0 | 0 | 0 | 0.223 |
| pallets/click | Ruff | 0 | 0 | 0 | 0 | 0.015 |
| pallets/click | Bandit | N/A | N/A | 0 | 0 | 1.217 |

Pinned commits:
- `psf/requests`: `0829e2000fcdc6d2a9874b0d6810d597ae8aeae0`
- `pallets/flask`: `49943b5a94413a530761350f04e896f76e8d620e`
- `pallets/click`: `fb0a8e1a6283e5267478120a6cc0a01909fff3b0`

The three Flask candidates are documented in `../adjudication/flask_findings.csv`. The two dynamic-execution locations are also reported by Ruff and Bandit. The bare-except finding is reported only by the prototype under the selected mapping. These are candidate findings, not adjudicated defects or vulnerabilities.

## Unflagged-file audit queue

The same run generated a reproducible, stratified file sample:
- `psf/requests`: 36 eligible unflagged files; 10 selected.
- `pallets/flask`: 77 eligible unflagged files; 10 selected.
- `pallets/click`: 125 eligible unflagged files; 10 selected.

Each sample contains up to five files from `src/` and up to five from tests/docs/examples. The manifest includes source hashes and line counts. A first-pass literal-pattern screen found no obvious direct textual matches in the 30 selected files, but this is not an AST/context adjudication and no true-negative labels have been assigned. See `../adjudication/UNFLAGGED_SAMPLE_SCREENING.md`.

## Interpretation

The study now has a reproducible controlled comparison, a pinned real-repository scan, and a traceable manual-review queue. It still does **not** have independently adjudicated real-repository ground truth. Real-world precision, recall, F1, false-positive rate, and claims of comparative superiority must remain unreported until independent review and a defensible rule-specific sampling design are completed.


## Additional local reproduction record

A Windows PowerShell rerun of the unit tests, fixture smoke test, controlled benchmark, pinned repository scan, and AST sample screen is documented separately. See [LOCAL_REPRODUCTION_2026-12-28.md](LOCAL_REPRODUCTION_2026-12-28.md) for environment details, local outputs, scope limitations, and the pending independent-review status.
