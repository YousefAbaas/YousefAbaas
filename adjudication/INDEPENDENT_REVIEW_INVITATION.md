# Independent reviewer invitation

## Study
**Software Reliability Lab: a small Python static-analysis prototype**

We are seeking an independent reviewer to assess a limited, reproducible evaluation of four prototype rules:

- SRL001 — mutable function defaults (within the documented implementation scope)
- SRL002 — bare `except:` handlers
- SRL003 — direct `eval` / `exec` calls
- SRL004 — direct `subprocess` calls with literal `shell=True`

## Requested review

1. **Unflagged-code sample:** 30 files (10 each) from three public Python repositories at pinned commits, with four rule-level decisions per file (120 review units). The purpose is to look for in-scope constructs missed by the prototype. This is a preliminary file-level sample, not a representative function-level recall study.
2. **Flask contextual candidates:** three flagged locations. Assess syntactic rule matching separately from intended behaviour, input/configuration provenance, trust boundary, and evidence of a concrete defect or vulnerability.

## Reviewer profile

Ideally, the reviewer has practical Python experience and familiarity with AST-based static analysis, code review, or software security. Prior familiarity with these exact candidate labels is not required. Please disclose prior involvement with the project or repositories.

## Independence and blinding

- Complete the review without seeing the author's provisional labels or notes.
- Use the exact pinned commits and verify source hashes against the supplied sample manifest.
- Apply the operational definitions in `adjudication/REVIEWER_GUIDE.md`; record out-of-scope constructs separately rather than silently changing the rules.
- Preserve uncertainty and explain evidence.
- Return completed copies of the two CSV templates and the reviewer declaration.
- Do not coordinate labels with the primary reviewer before submission.

## Analysis plan

After both reviews are locked, the coordinator will calculate pre-adjudication raw agreement and Cohen's kappa separately for the unflagged sample and Flask rule-match labels. Confusion matrices and category prevalence will be reported. Disagreements will then be adjudicated in a separate record while preserving both original labels.

Agreement is not ground truth, and kappa is not evidence of accuracy. No real-world precision/recall claim will be made unless the sampling and adjudication evidence support it.

## Reproducibility

The repositories, commits, file paths, review templates, operational rule definitions, AST audit, and benchmark scripts are documented in this repository. The reviewer should record Python version, parser, environment, review date, and any files that could not be assessed.

## Expected time and scope

Please estimate your availability before starting. The requested scope is deliberately bounded, but reviewers should inspect full files and relevant surrounding context rather than rely only on keyword search.

Thank you for considering an independent methodological review.