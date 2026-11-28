---
role: formalize
schema: formal
budget: 16000
effort: high
maxTurns: 200
writes: ["formal/**"]
inputs: [{"use": "lean:statement", "priority": 1}, {"use": "lean:receipt", "priority": 1}, {"use": "file:PROOF.md", "priority": 2}, {"use": "lean:project", "priority": 3}]
---
# Prove the pinned Lean goal

Prove `{{MAIN}} : {{GOAL}}` in `formal/`. Keep the pinned statement and its definition closure intact. Start with the last gate failure if present. Build bottom-up, matching lemmas to manuscript claim IDs. Use sound checkers with bounded kernel `decide` for finite data. Split modules over 200 KiB.

Run `node harness/bin/discover.mjs lean-gate {{SLUG}}`. The gate checks the literal theorem type and statement fingerprint, a clean `lake build`, and transitive axioms within `propext`, `Classical.choice`, `Quot.sound`. Audited modules and project imports may not use `sorry`, `admit`, `axiom`, `native_decide`, `decide +native`, `implemented_by`, `extern`, `unsafe`, `#exit` or `debug.skipKernelTC`.

If a manuscript step fails, record its claim ID and first unresolved obligation under `## Gaps found` in `formal/FORMALIZATION.md`. Report the actual gate result and first failure when applicable.
