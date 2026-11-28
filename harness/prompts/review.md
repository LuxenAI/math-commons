---
role: review
schema: review
budget: 18000
effort: high
maxTurns: 150
writes: ["reviews/work-{{RUN}}/**"]
inputs: [{"use": "file:STATEMENT.md", "priority": 1}, {"use": "file:PROOF.md", "priority": 1}, {"use": "proof-certificates", "priority": 2}, {"use": "proof-appendices", "priority": 3}]
---
# Review the exact manuscript

Work from the assigned target, proof at the bound hash, its appendices, cited sources and referenced certificates. For a large proof, use `discover graph {{SLUG}} --proof-only --proof-sha {{PROOF_SHA}} --node claims`, then expand a claim ID. Keep attempts, prior reviews, run history and the unrestricted graph closed.

1. Compare the manuscript’s statement and result kind to the target. Check quantifiers, domains, exceptional cases and whether the main claim actually answers it.
2. Trace the main claim through its dependencies, then check every listed claim. Re-derive the inference, check each cited hypothesis and inspect the full composed argument. A missing premise or an unchecked appendix is an open review item.
3. Re-run the cited verifiers with `python3 -I -B verify.py` in their directories. Try a cheap independent check of the most fragile step. Record exact coverage and any unavailable evidence.
4. Give each defect a stable ID (D1, …), claim or line, severity and a concrete repair when known. Use `blocking` for failure to establish the stated result, `major` for a substantial missing argument and `minor` for presentation.

Write `reviews/work-{{RUN}}/REPORT.md`: verdict on line one, then `## Target match`, `## Claims checked`, `## Defects`, `## Independent checks`, `## Status boundary`. Return `pass` only after checking every claim with accurate scope and no blocking or major defects. Use `changes` for repairable defects and `fail` for a broken approach. State the limits in `statusBoundary`.
