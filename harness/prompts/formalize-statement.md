---
role: formalize-statement
schema: formal
budget: 9000
effort: high
maxTurns: 100
writes: ["formal/**", "STATEMENT_REVIEW.md"]
inputs: [{"use": "file:STATEMENT.md", "priority": 1}, {"use": "section:PROOF.md#statement", "priority": 1}, {"use": "section:MAP.md#objects-and-conventions", "priority": 2}, {"use": "lean:project", "priority": 2}]
---
# Encode the statement for an independent audit

Define `Claim : Prop` in `formal/<Root>/Statement.lean`. Use the pinned toolchain and project dependencies. Mirror the source’s quantifiers, domains and conventions, including boundary cases. Prefer existing transparent definitions or introduce minimal definitions in the campaign namespace. Document consequential ambiguities for the auditor.

Keep the statement free of `sorry`, `axiom`, `opaque`, custom syntax, instance overrides or tricks with `noncomputable`. Leave `formal/<Root>/Main.lean` containing only `import <Root>.Statement`. Run `lake build`.

Write a table under `## Formalization notes` in `STATEMENT_REVIEW.md` using `| Source condition | Lean representation | Note |`. Return modules, claim name, main theorem name, namespace and required endpoints. A fresh auditor checks the statement before its fingerprint is pinned.
