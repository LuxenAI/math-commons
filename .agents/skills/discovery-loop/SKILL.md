---
name: discovery-loop
description: Start, resume or inspect a Math Commons mathematical discovery campaign with harness/bin/discover.mjs, using Claude Code, Codex or one manual role at a time.
---

# Discovery loop

**Operator.** From the repo root use `npm run --silent discover -- next SLUG` to see the next action. The CLI examples below abbreviate this prefix to `discover`. On a handoff, inspect `discover graph SLUG` and follow one relevant node. The full reports stay in the campaign. For new work, run `discover reconcile` first, then `discover new SLUG --title "…" --source URL` and fill `STATEMENT.md`.

**Worker.** Start from your assigned step prompt. Test one direction’s falsifier, save the evidence or first obstruction, and name the next action. Draft and review follow the proof’s claim dependencies. A fresh reviewer, certificate verifier or statement auditor reads only its role inputs and the evidence they reference. Use a fresh session with an eligible identity for independent work.

**Run.** `discover pack SLUG --role ROLE` previews context without a model. For manual work, `discover step SLUG --runtime manual --as ID` assigns the next action. If it produces a run, use its `prompt.md` and `schema.json`, write only the assigned artifacts and `.runs/RUN/answer.json`, then `discover record SLUG RUN`. For an authorized autonomous run, set a stage and step bound, e.g. `discover run SLUG --until review --max-steps 20`.

**Resume or stop.** Check `discover next SLUG` for pending work and `discover gate SLUG` for the failing condition. Finish a pending manual run before starting another. A parked campaign keeps its reports and recorded reason. After resolving the cause an operator can use `discover set SLUG stage STAGE --reason "…"`. The orchestrator owns campaign state, ledgers and receipts.
