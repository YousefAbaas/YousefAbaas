# Independent second-review form

**Purpose:** independent, blind review of the 30-file unflagged sample and the three Flask candidates. This form is intentionally separate from the author's provisional labels.

## Reviewer instructions

- Record your decisions before seeing `flask_findings.csv` or the author's screening notes.
- Use the exact pinned commits and verify each file's SHA-256 against `benchmark/UNFLAGGED_SAMPLE.json`.
- Review the full file, not just text-search hits. Use Python's AST (or an equivalent parser) and inspect surrounding control/data flow.
- Apply the operational definitions in `REVIEWER_GUIDE.md`. Do not broaden the rules silently.
- Keep **rule-match validity** separate from **defect/security significance**.
- Do not infer a vulnerability merely from `eval`/`exec`, and do not infer safety merely because a use appears intentional.
- Preserve uncertain / not-assessable decisions. Do not force a binary label.

## Part A — unflagged sample review

Complete one row per file and rule. In the CSV column `reviewer_label`, use exactly one of: `match_found`, `no_match_found`, `uncertain`, `not_assessable`. These are the agreement categories consumed by `calculate_agreement.py`. For this unflagged sample, `match_found` means a manually verified in-scope construct that the prototype did not report (a candidate false negative); `no_match_found` means no in-scope construct was found in the reviewed file for that rule. Do not write TP/TN into this column.

| Repository | Pinned commit | File path | Source SHA-256 verified? | Rule | AST construct / line(s) | Alias or multiline form? | Prototype missed it? | Reviewer label | Evidence / rationale |
|---|---|---|---|---|---|---|---|---|---|
| | | | | SRL001 | | | | | |
| | | | | SRL002 | | | | | |
| | | | | SRL003 | | | | | |
| | | | | SRL004 | | | | | |

### AST inspection checklist

- **SRL001:** inspect positional, positional-only, keyword-only, and async function defaults. Check list/dict/set literals, constructors, aliases bound earlier in the module, and multiline expressions. Record whether the alias is actually mutable at function definition time. Do not count unsupported expressions as matches without an explicit rule change.
- **SRL002:** inspect every `ast.ExceptHandler`, including nested handlers and multiline bodies. Distinguish bare handlers from typed handlers; record immediate `raise`, conditional re-raise, suppression, logging, and cleanup separately.
- **SRL003:** inspect direct `eval`/`exec`, imported aliases (e.g. `from builtins import eval as evaluate`), module-qualified calls (e.g. `builtins.exec`), and multiline call expressions. Record binding/provenance evidence; do not treat arbitrary wrappers or similarly named functions as confirmed aliases without tracing them.
- **SRL004:** inspect imports and aliases for `subprocess` and its functions, module aliases, multiline calls, keyword order, and literal `shell=True`. Record whether the command is a string/list, where it originates, and whether `shell` is statically known. Keep dynamic values as uncertain unless resolved by evidence.

## Part B — Flask candidate review

Review each candidate without seeing the primary review labels. For each, answer both the syntactic and contextual questions.

| Finding ID | Exact commit/path/line | Rule match? (TP/FP/uncertain) | Intended framework behaviour? | Input/config provenance | Trust boundary | Concrete defect/vulnerability evidenced? | Context label | Confidence | Source evidence and rationale |
|---|---|---|---|---|---|---|---|---|---|
| FLASK-001 | pallets/flask @ 49943b5a94413a530761350f04e896f76e8d620e; src/flask/app.py:1662 | | | | | | | | |
| FLASK-002 | pallets/flask @ 49943b5a94413a530761350f04e896f76e8d620e; src/flask/cli.py:1022 | | | | | | | | |
| FLASK-003 | pallets/flask @ 49943b5a94413a530761350f04e896f76e8d620e; src/flask/config.py:209 | | | | | | | | |

## Part C — reviewer declaration

- Reviewer identifier (or pseudonym):
- Date:
- Python version / parser:
- Review environment:
- Were the primary labels hidden until submission? yes / no
- Files not reviewed and reason:
- Conflicts of interest / prior familiarity with the code:
- Signature or confirmation:

## Submission and analysis

Return a completed copy of `SECOND_REVIEW_SAMPLE.csv` and `SECOND_REVIEW_FLASK.csv` as separate files, together with this declaration. Keep the original templates unchanged. In the sample CSV, preserve the supplied `unit_id` values and fill `reviewer_label` using the exact categories above; in the Flask CSV, fill `rule_match_label` with `TP`, `FP`, or `uncertain`. Include evidence and rationale for every non-empty decision. The coordinator will preserve both raw reviews, calculate pre-adjudication agreement, then create a separate adjudication record for disagreements. Do not send the completed forms to the primary reviewer before both independent reviews are locked.

## Important scope clarification: multiline syntax vs aliases

The review checklist asks you to inspect aliases and multiline forms so that they are not overlooked. Apply this distinction when filling the CSV:

- **Multiline forms remain in scope** if their parsed AST matches the exact operational rule in `REVIEWER_GUIDE.md`. A line break or parenthesized call does not make a direct supported call out of scope.
- **Aliases excluded by the current rule definitions are exploratory observations, not missed findings.** For example: a mutable object referenced through a variable in a default, `from builtins import eval as evaluate`, `builtins.exec`, an aliased `subprocess` module, or an imported subprocess function. Record them in `evidence`/`rationale`, but do not mark `prototype_missed_it=yes` or `reviewer_label=match_found` solely for these excluded forms.
- Do not change the operational definitions while reviewing. If you recommend supporting an alias in a future version, describe that separately as a proposed extension.

The agreement calculation uses only the fixed operational scope. This keeps the independent review from changing the target after the prototype has been evaluated.
