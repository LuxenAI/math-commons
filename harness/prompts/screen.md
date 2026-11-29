---
role: screen
schema: screen
budget: 8000
effort: high
maxTurns: 80
writes: ["SCREEN.md", "STATEMENT.md", "sources/**"]
inputs: [{"use": "file:STATEMENT.md", "priority": 1}]
---
# Decide whether to open the campaign

1. Pin the primary source in `STATEMENT.md#exact-statement`. Preserve the wording, quantifiers and conventions. Add the version, statement number and page or section under `## Source`. In `## Scope` distinguish full resolution from useful partial results. Return `needs-clarification` for an ambiguity that changes the theorem.
2. Check the exact statement, aliases and stronger results that could imply it. Search the source’s citing literature, preprints, scholarly indexes, surveys, problem databases, MathOverflow/Math StackExchange, formal libraries, public agent repositories and local results. For a plausible match, compare the hypotheses and conclusion. Record queries, sources read and inaccessible searches separately. Bound any novelty statement by that coverage.
3. Decide `prior-resolution` for a settled target, `low-impact` for an insufficient payoff, or `eligible` for a significant target with a credible attack. For eligibility, give one to three attacks, each with a cheap first test.

Write `SCREEN.md` beginning `**Decision:** <verdict> (<date>)`. Use headings `## Exact target`, `## Prior-resolution search` (query | where | result), `## Sources read`, `## Search failures`, `## Significance`, `## Full vs partial`, `## Attacks`. Keep any cited excerpts in `sources/` short.
