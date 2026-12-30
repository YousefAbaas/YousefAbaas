# Real-repository finding adjudication

## Purpose

This directory records human review of candidate findings from the pinned real-repository scan. The scan output is not ground truth. Do not convert raw finding counts into precision/recall until the candidates and a defensible sample of non-findings have been reviewed.

## Two separate questions

Reviewers must keep these questions separate:

1. **Rule-match validity:** Does the source construct match the rule's documented syntactic definition? This is the binary TP/FP question for the current prototype.
2. **Defect or security significance:** Does the matched construct create a concrete reliability or security problem in its actual context? A valid syntactic match may be intentional, constrained, or harmless. It is not automatically a vulnerability.

For example, executing a Python configuration file is a real `exec` call, but the existence of that call alone does not establish an exploitable vulnerability. Record the trust boundary and intended behaviour.

Use `REVIEWER_GUIDE.md` for operational TP/FP/FN/TN definitions and rule-specific scope boundaries.

## Independent reviewer package

- `INDEPENDENT_REVIEW_INVITATION.md` — scope, reviewer profile, independence requirements, and deliverables.
- `SECOND_REVIEW_FORM.md` — blind-review instructions and declaration.
- `SECOND_REVIEW_SAMPLE.csv` — 120 file-by-rule review units from the 30-file sample.
- `SECOND_REVIEW_FLASK.csv` — three contextual candidates.
- `calculate_agreement.py` — pre-adjudication raw agreement, Cohen's kappa, and confusion matrices.

The CSV templates are blank by design. Do not populate them on behalf of an independent reviewer.

## Review protocol

1. Use the exact repository commit, path, and line recorded in the CSV.
2. Read enough surrounding code and relevant documentation/tests to understand the execution path and input provenance.
3. Apply only the rule definition in `STUDY.md`; do not silently broaden or narrow it during review.
4. Record rule-match validity, contextual significance, evidence, and uncertainty separately.
5. A second reviewer should independently review each candidate without seeing the first review's proposed conclusion.
6. Resolve disagreements in a separate adjudication step and preserve both initial decisions.
7. For recall estimates, also sample code locations or functions not flagged by the tool. Reviewing only emitted findings can estimate precision, but cannot estimate false negatives or recall.

## Status of the initial Flask review

`flask_findings.csv` contains three candidate findings from the pinned Flask commit. The first-pass notes are provisional and were written by the prototype author. They are **not independent adjudications** and must not be used as final evaluation labels. A second reviewer and final decision are pending.

## Reporting

Report at least:
- candidate findings reviewed and sampling method;
- independent reviewer agreement and disagreement resolution;
- TP/FP for rule-match validity;
- contextual/intentional-use counts separately;
- any sampled unflagged cases and resulting FN estimates;
- limitations, exclusions, and exact commit hashes.

Do not claim a security vulnerability, defect prevalence, or tool superiority from syntax-match labels alone.
