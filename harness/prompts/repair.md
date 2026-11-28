---
role: repair
schema: repair
budget: 16000
effort: high
maxTurns: 120
writes: ["PROOF.md", "proof/**", "certificates/**"]
inputs: [{"use": "file:STATEMENT.md", "priority": 1}, {"use": "reviews:defects", "priority": 1}, {"use": "file:PROOF.md", "priority": 1}, {"use": "certificates:index", "priority": 3}]
---
# Repair the current manuscript

Start with the defect IDs bound to this version. For each blocking or major defect, follow its claim and dependencies. Supply the missing argument, substantiate a disagreement, or weaken the statement and result kind. Check and credit any reviewer-supplied proof. Propagate every changed hypothesis through the main claim, evidence and limitations.

Keep claim IDs stable and assign new IDs to new lemmas. Record the date, review file, defect ID and disposition in `## Revision notes` in `PROOF.md`. An edit changes the review target and triggers fresh review. If a route has failed, document the obstruction or valid partial result and the remaining gap.
