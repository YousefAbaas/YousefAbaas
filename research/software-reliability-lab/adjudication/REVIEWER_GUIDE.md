# Reviewer guide and operational labels

## Review objective

This guide standardizes labels for the current prototype. Review the exact pinned source revision and apply the implemented rule definitions, not a broader judgement about whether the code is generally safe.

## Rule-match labels

| Rule | Count as a rule match when… | Do not count as a match when… | Known scope boundary |
|---|---|---|---|
| SRL001 | A positional, positional-only, or keyword-only function parameter has a list/dict/set literal or direct `list()`, `dict()`, or `set()` call as its default. | The default is `None`, a tuple, a frozenset, a scalar, or another expression not covered by the implementation. | Lambda defaults, aliases, and more complex mutable expressions are outside the current implementation. |
| SRL002 | An `except` handler has no exception type (`except:`). | The handler names an exception class or tuple of exception classes, including `Exception`. | Re-raising or immediately propagating the exception is still a syntactic match; assess practical significance separately. |
| SRL003 | A call's callee is the direct name `eval` or `exec`. | The call is `ast.literal_eval`, a string/comment occurrence, or a differently named function. | Imported aliases, `builtins.eval`, reflection, and wrappers are outside the current implementation. |
| SRL004 | A direct call on the `subprocess` module uses one of the implemented methods and includes the literal keyword `shell=True`. | `shell=False`, no shell keyword, a non-literal value, or a different API is used. | Imported module aliases, imported function aliases, wrappers, and non-literal values are outside the current implementation. |

## Binary evaluation labels

- **TP:** the emitted finding matches the exact operational definition above.
- **FP:** the emitted finding does not match the operational definition.
- **FN:** a manually verified instance within the operational definition exists in a reviewed unit, but the prototype did not emit it.
- **TN:** a reviewed unit contains no instance within the operational definition and the prototype emitted no finding for that unit.
- **Uncertain / not assessable:** source context or parsing is insufficient; do not force a binary label.

Do not label a syntactically valid match as FP merely because it is intentional or low risk. Record practical significance in separate fields. Conversely, do not label a call as a security vulnerability merely because SRL003 or SRL004 matched.

## Context and risk assessment

For each candidate, record separately:
1. whether the source matches the rule;
2. whether the use is intentional or required by the framework;
3. who controls the relevant input or file;
4. whether the input crosses a trust boundary;
5. whether there is evidence of a concrete defect or exploitable path;
6. confidence and supporting source/documentation.

Use values such as `intentional`, `context-dependent`, `potentially hazardous`, `no concrete issue established`, or `uncertain`. These are qualitative context labels, not substitutes for TP/FP.

## Independent review

1. Reviewer 1 and Reviewer 2 should label cases independently and without seeing the other's proposed label.
2. Each reviewer records a short rationale and source evidence.
3. Preserve both original labels.
4. A third adjudication step resolves disagreements and records the reason.
5. Report agreement before adjudication; do not hide disagreements by reporting only final labels.

## Sampling and metrics

- A finding-only review can support a precision estimate if all emitted findings are reviewed under a defined sampling plan.
- Recall requires a defensible sample of unflagged code units and a search for missed in-scope instances.
- The current file-level audit queue is exploratory and cannot yet support recall estimates. It excludes files that contain any custom finding and does not sample functions or rule-specific code regions.
- Do not combine rule categories or unlike tool coverage into a single score without a justified method.

## Alias and multiline handling for this review

The operational definitions above determine the agreement labels. A construct is not an in-scope missed finding merely because a broader AST review can recognize it.

- **Multiline syntax is in scope** when the AST still has the exact supported form in the table above. Line breaks, parentheses, keyword order, and formatting do not change the rule match.
- **Aliases are exploratory only** when the current implementation explicitly excludes them. Examples include a variable alias used as an SRL001 default, `from builtins import eval as evaluate`, `builtins.exec`, an aliased `subprocess` module, or an imported subprocess function. Record such observations in the rationale/evidence fields, but do not label them `match_found` or `prototype_missed_it=yes` for the primary agreement calculation.
- For SRL001, a default that is a `Name` referring to a mutable object is outside the current direct-literal/direct-constructor rule, even if the reviewer can trace the binding.
- For SRL003, only a direct callee named `eval` or `exec` is in scope. Qualified or imported aliases are outside scope.
- For SRL004, only a direct call through the name `subprocess` with literal `shell=True` is in scope. Module aliases and imported function aliases are outside scope.

If a reviewer believes an excluded alias should become part of the rule, record it as a proposed future rule extension separately. Do not silently widen the current definitions during this review.
