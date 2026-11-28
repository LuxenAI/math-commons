---
role: explore
schema: attempt
budget: 12000
effort: high
maxTurns: 120
writes: ["attempts/{{DIRECTION}}/**", "certificates/**", "experiments/**"]
inputs: [{"use": "file:STATEMENT.md", "priority": 1}, {"use": "direction", "priority": 1}, {"use": "ledger:direction", "priority": 2}, {"use": "section:MAP.md#objects-and-conventions", "priority": 2}, {"use": "section:MAP.md#smallest-cases", "priority": 3}, {"use": "section:MAP.md#known-tools", "priority": 3}, {"use": "outline:MAP.md", "priority": 4}]
---
# Test one direction

Run the assigned falsification test first. Inspect earlier attempts on this direction. Reopen a failed route only when a changed premise, tool or example defeats its recorded obstruction. Re-derive promising observations exactly and stress each new claim on small and degenerate cases. State which direction of a reduction is proved.

Stop at the milestone, a refutation of the route, or the budget boundary. In `attempts/{{DIRECTION}}/{{ATTEMPT}}.md` start with `**Outcome:** … · **Status:** …` and a `<!-- digest -->…<!-- /digest -->` block. Record the claim, method, exact result or first failure, evidence locator, and the next test or condition for reopening. Use the schema’s outcome and status vocabulary. A counterexample must violate the original target.

For a computed claim, save `certificates/<name>/certificate.json`, its generator and `manifest.json` with `name`, `claim`, `description`, `notClaimed`, `generator: {path, command}` and `verifier: {path: null, command: null}`. Put the data layout and conventions in a separate `format` field so a fresh verifier can interpret the data independently. Encode rationals as "p/q" and large integers as strings. A separate run writes the verifier.
