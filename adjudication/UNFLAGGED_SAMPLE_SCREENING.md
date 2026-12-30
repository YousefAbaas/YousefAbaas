# First-pass screen of the deterministic unflagged-file sample

## Provenance

- GitHub Actions run: 42 (run ID `52362935598`)
- Scanned source commit: `889408a8feada3e0ef4aa59d1e256af175447783`
- Artifact ID: `18077688006`
- Artifact SHA-256: `2dd4634f786f4f8acd03eecd07d4f0e474901fbdcb58dd90b0a6923793de8670`
- Repositories: `psf/requests`, `pallets/flask`, `pallets/click`
- Sample: 10 files per repository, stratified into up to 5 production-source files and up to 5 tests/docs/examples files.

## First-pass screen

The 30 sampled files were screened for obvious, direct textual forms of the four current rule families:
- direct `eval(` and `exec(` calls;
- bare `except:` handlers;
- simple same-line mutable-default signatures using list/dict/set literals or constructors;
- simple same-line `subprocess.*(..., shell=True)` calls.

No obvious literal matches were found in this first-pass screen.

## What this does and does not establish

This is **not** an independent AST-level adjudication and does not establish that the 30 files are true negatives. The quick screen can miss multiline constructs, aliases, imported names, wrappers, unusual formatting, and context-dependent cases. It also cannot discover patterns outside the current rule definitions. No FN count, recall estimate, or TN label is assigned from this screen.

The sample manifest records each exact repository commit, path, source SHA-256, line count, and stratum. A second reviewer should independently inspect the same immutable files, then the team should use an AST-aware review checklist to record per-rule candidate instances and any missed detections.

## Review status

- First-pass literal screen: completed by the prototype author.
- Independent second review: pending.
- AST/context review: pending.
- Adjudicated true-negative labels: none assigned.
- Real-repository precision/recall: not yet estimable.

The next step is to review each sampled file for all four rule families using the exact rule definitions in `STUDY.md`, not merely search for literal strings.
