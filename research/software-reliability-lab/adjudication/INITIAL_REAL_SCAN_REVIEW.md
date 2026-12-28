# First real-repository scan: observations and review queue

## Run provenance

- Workflow run: 18
- Run ID: 52360176938
- Artifact: `software-reliability-lab-benchmark`
- Artifact SHA-256: `113a5782a800c709b1bf85809b991dfc641e6ae1643595b022b07da77275c251`
- Python: 3.11.18
- Ruff: 0.17.8
- Bandit: 1.9.4

The artifact was downloaded and inspected. The figures below are the recorded output of that run, not hand-estimated values. The run predates the later change that adds Ruff `--isolated` to the real-repository scanner, so these results should be treated as the initial baseline and regenerated with the current script.

## Observed finding counts

| Repository | Tool | SRL001 | SRL002 | SRL003 | SRL004 | Parse errors |
|---|---|---:|---:|---:|---:|---:|
| psf/requests | Software Reliability Lab | 0 | 0 | 0 | 0 | 0 |
| psf/requests | Ruff | 0 | 0 | 0 | 0 | — |
| psf/requests | Bandit | N/A | N/A | 0 | 0 | — |
| pallets/flask | Software Reliability Lab | 0 | 1 | 2 | 0 | 0 |
| pallets/flask | Ruff | 0 | 0 | 2 | 0 | — |
| pallets/flask | Bandit | N/A | N/A | 2 | 0 | — |
| pallets/click | Software Reliability Lab | 0 | 0 | 0 | 0 | 0 |
| pallets/click | Ruff | 0 | 0 | 0 | 0 | — |
| pallets/click | Bandit | N/A | N/A | 0 | 0 | — |

These are raw findings, not accuracy metrics. In particular, zero findings in a repository does not establish that no target patterns exist or that the tools have high recall.

## Flask candidate review queue

All three prototype findings are syntactic matches to the currently implemented rules. The surrounding code changes the interpretation of their practical significance:

1. `src/flask/app.py:1662` — SRL002. A bare handler captures the current exception and immediately re-raises it. This is a rule match, but it does not swallow the exception in the shown control flow. A reviewer should decide whether the rule is intentionally broad or whether SRL002 should distinguish re-raising handlers.
2. `src/flask/cli.py:1022` — SRL003. `eval(compile(...))` executes the configured `PYTHONSTARTUP` script in an interactive shell context. This is intentional interpreter functionality. Risk depends on who controls the startup file and the trust boundary.
3. `src/flask/config.py:209` — SRL003. `exec(compile(...))` loads a Python configuration file. This is intentional configuration behaviour. Risk depends on the provenance and permissions of the configuration file.

Ruff and Bandit also reported both SRL003 locations in this run. They did not report the bare-except case under the selected mapped rules. This overlap shows agreement on the two dynamic-execution locations, not that those uses are defects or vulnerabilities.

## Interpretation and next steps

- Keep rule-match validity separate from defect/security significance.
- Obtain a second independent review before final labels.
- Inspect project documentation and call sites to establish input provenance and intended behaviour.
- Sample unflagged files/functions using a documented random or stratified method. Without reviewing unflagged code, false negatives and real-world recall cannot be estimated.
- Re-run the scan after the `--isolated` Ruff change and preserve the new artifact as a separate run.
- Do not aggregate raw counts across unlike rule coverage or describe count differences as tool superiority.

## Correction note

The controlled benchmark artifact reports SRL001 and SRL002 for Ruff as 1.000 precision/recall/F1, SRL003 as precision 1.000, recall 0.500, F1 0.667, and SRL004 as 1.000 across all three metrics. Bandit is not comparable for SRL001 and SRL002 and scores 1.000 on the included SRL003 and SRL004 cases. The SRL003 Ruff result was caused by the benchmark command not enabling Ruff's S102 (`exec`) rule even though the mapping listed it. The benchmark command has now been corrected to enable S102; regenerate the artifact before reporting updated controlled metrics.


## Corrected reproducible rerun

The current scanner was rerun with Ruff `--isolated` and the corrected controlled-benchmark rule selection in GitHub Actions run 42 (ID `52362935598`). Artifact ID: `18077688006`; artifact SHA-256: `2dd4634f786f4f8acd03eecd07d4f0e474901fbdcb58dd90b0a6923793de8670`.

The corrected controlled benchmark now reports 1.000 precision, recall, and F1 for the prototype and Ruff on all four synthetic rule categories; Bandit reports the same for SRL003 and SRL004 and remains N/A for SRL001/SRL002. The real-repository scan retained the same finding counts under isolated Ruff configuration: Requests 0, Flask prototype 3 / Ruff 2 / Bandit 2, Click 0. See `../benchmark/REPRODUCED_RESULTS.md` for the full table and limitations.

The run also generated a stratified audit queue of 30 unflagged files (10 per repository, up to five production-source files and five tests/docs/examples files). A first-pass literal screen found no obvious direct textual matches in those files. This is not an independent AST/context review and no true-negative labels or real-world recall estimate have been assigned. See `UNFLAGGED_SAMPLE_SCREENING.md`.
