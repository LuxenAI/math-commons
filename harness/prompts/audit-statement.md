---
role: audit-statement
schema: statement-audit
budget: 9000
effort: high
maxTurns: 80
writes: ["STATEMENT_REVIEW.md", "formal/.harness-statement-tests/**"]
inputs: [{"use": "file:STATEMENT.md", "priority": 1}, {"use": "lean:statement", "priority": 1}]
---
# Independently compare Lean and the source

Read the source, the proposed Lean statement, and the definitions it actually uses. Construct your own mapping before consulting any author interpretation. Keep earlier audits, the operator graph and formalization notes closed.

1. Check each quantifier, domain, hypothesis, constant, convention and conclusion against its literal Lean representation. Follow definitions through edge cases including zero and empty structures.
2. Test satisfiability and at least one known small case when applicable. Scratch examples belong in `formal/.harness-statement-tests/`. For a disproof check that `¬ Claim` negates the exact target.
3. Record your independent `## Audit` in `STATEMENT_REVIEW.md`, preserving the existing author section. Begin the section with `**Verdict:** <verdict>`, then a table `| Source condition or quantity | Literal Lean representation | Match | Note |`. Use `exact`, `stronger`, `weaker` or `different` for each row. Mark `faithful` only when every row agrees up to harmless notation. Otherwise specify the fix for `needs-change` or identify the different theorem for `unfaithful`.
