---
name: context-economy
description: Navigate a Math Commons discovery campaign by evidence node, keep role context small, and hand off exact results without reopening a transcript.
---

# Context economy

Use `node harness/bin/discover.mjs` from the repo root for the commands below.

| Next question | Smallest relevant read |
|---|---|
| What should the operator resume? | `next SLUG`; `graph SLUG` for the evidence overview |
| What does one claim need, or what uses it? | `graph SLUG --node claim:C3`; follow one linked ID or file locator |
| What happened on a direction? | Expand its direction node, then the attempt that names the obstruction |
| Where is the full argument? | `outline FILE` for exact anchors; `show FILE#anchor` or `show FILE:L30-L50` |
| What will this worker receive? | `pack SLUG --role ROLE`, with `--direction ID` or `--certificate NAME` when applicable |

A worker begins with the assigned prompt. Independent reviewers, statement auditors and certificate verifiers follow only the sources named by their role. For a long proof the reviewer can use `graph SLUG --proof-only --proof-sha HASH --node claims`, then expand a claim with the same flags. Reserve the unrestricted graph, previous verdicts and cross-direction history for coordination.

Put full proofs, scripts and reports at stable paths. Give a long artifact a `<!-- digest -->…<!-- /digest -->` of at most ten lines covering result, evidence level, scope and next locator. On handoff record the first unresolved claim or failed premise and the next decisive test. Revisit a killed direction when you can state what has changed. The orchestrator refreshes the capsule from recorded artifacts.
