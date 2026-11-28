---
role: adversary
schema: attempt
budget: 10000
effort: high
maxTurns: 120
writes: ["attempts/{{DIRECTION}}/**", "certificates/**", "experiments/**"]
inputs: [{"use": "file:STATEMENT.md", "priority": 1}, {"use": "direction", "priority": 1}, {"use": "ledger:direction", "priority": 2}, {"use": "section:MAP.md#where-it-should-break", "priority": 2}, {"use": "section:MAP.md#smallest-cases", "priority": 2}, {"use": "section:MAP.md#objects-and-conventions", "priority": 3}]
---
# Stress the target

Start with the assigned falsification test. Check the conventions and enumerate the cheapest small or degenerate cases. For larger searches choose a justified structured family or optimize the violation margin. Record the exact search domain, completeness, seeds and iterations as applicable.

For a violation, minimize the example, recheck it exactly against every hypothesis, and identify the conclusion it violates. Save the data in `certificates/<name>/certificate.json` and a manifest with the precise claim, limits, generator and a `format` field describing the data layout and conventions. Leave the verifier to its own run. Without a violation, report the exact coverage, best near miss and next boundary worth testing.

Write `attempts/{{DIRECTION}}/{{ATTEMPT}}.md` with first line `**Outcome:** … · **Status:** …`, a `<!-- digest -->…<!-- /digest -->` block, evidence locators and the next action. A failed attack on a lemma kills only the route that relies on it.
