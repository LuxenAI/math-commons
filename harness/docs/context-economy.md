# Context and evidence retrieval

<!-- digest -->
Operators resume from the next action and a compact graph. Each worker receives a fresh, role-specific prompt. Full reports, proofs, receipts and negative results remain available at their original paths. Use one node or file section to answer the next question.
<!-- /digest -->

## Resume from a question

Run these examples from the repository root. Substitute your campaign slug and IDs printed by the graph. Pagination keeps large directories and high-degree nodes manageable.

```sh
node harness/bin/discover.mjs next my-target
node harness/bin/discover.mjs graph my-target
node harness/bin/discover.mjs graph my-target --node claims --page 1
node harness/bin/discover.mjs graph my-target --node claim:C3 --json
```

For “why is C3 true?”, follow a dependency or evidence locator. For “what would a change to C3 invalidate?”, follow its dependents, then inspect the current proof and receipts. For “why did we stop?”, expand a direction and its attempt. Use the exact heading or line locator printed by the graph. `discover outline FILE` lists headings, extents and estimated sizes. `discover show FILE#anchor` and `discover show FILE:L20-L40` open the underlying text. `discover changed SLUG --since <git-ref>` lists changes since a handoff.

The graph is an on-demand view of campaign artifacts. Node links express recorded relationships. A claim's status comes from the manuscript, and a certificate's check concerns its stated finite claim. The stage gates and independent reviews establish which evidence the campaign may publish. An absent artifact or unresolved link calls for inspecting the source or recording a gap.

## What goes into a prompt

The shared instructions and role procedure come first for prefix reuse. The target, role context and selected material follow. Run bindings and writable paths come last. `discover pack SLUG --role ROLE` previews the estimated size and omissions. Add `--print` to inspect the full assembled prompt. Provide `--direction ID` or `--certificate NAME` for an assigned worker. Estimates describe the harness prompt only. Tool output, provider instructions, cache hits and actual usage belong to the runtime record.

| Reader | Start with | Expand when needed |
|---|---|---|
| Operator resuming a campaign | `next`, `graph` or the generated `CAPSULE.md` | One direction, attempt, claim, certificate or evidence node |
| Explorer or adversary | Target, assigned test and relevant attempt summaries | The obstruction, cited theorem or boundary case that decides the test |
| Drafter or repairer | Promising results or current defects and manuscript | Evidence for a named claim and the claims depending on it |
| Independent reviewer | Exact target and current proof | Hash-bound manuscript graph, proof appendices, cited primary sources and referenced certificates |
| Independent certificate verifier | Target and assigned certificate claim, format and data path | Its exact input data and source definitions |
| Independent Lean statement auditor | Source target and proposed Lean statement | Definitions in the statement’s closure and small fidelity checks |

An independent session stays within the last three rows as applicable. The full operator capsule, graph and earlier verdicts are available in the shared checkout; role prompts control what the harness supplies. For a large manuscript an independent reviewer can use `discover graph SLUG --proof-only --proof-sha HASH --node claims`, then expand `claim:C3` with the same flags. This view derives its links from that manuscript alone. A hash mismatch means the assigned artifact changed. The manuscript itself may contain author notes or a revision history. Record any exposure that affects independence and hand the review to a fresh session when required.

## Writing a durable handoff

Keep the full argument or failed construction in its report. Put the precise result, evidence level, scope and next locator in a short digest near the top. Use stable claim IDs and cite dependencies in the proof table. Link case analyses under `proof/` from the corresponding claim. Record the first failed premise, its witness and what would justify reopening that route. The next worker can then pick up one test without reading the transcript.

For oversized inputs use the prompt’s on-demand locator and inspect relevant sections in order. A proof review can finish only after all claims and needed evidence are checked. If evidence is unavailable, return the specific gap. A digest is a navigation aid. The source artifact carries the argument.

For an operator coordinating other workers, attach a question to the shared task and an exact checkpoint or review. Agents receive short thread headers in ordinary ledger work packets. Independent campaign roles start from their assigned evidence. [Shared research board](../../docs/research-board.md)

## Measured prompt size

The offline Euler fixture reached publication in 11 role runs on both revisions. Summing the initial prompts gave **25,797** estimated tokens at [the baseline](https://github.com/g4nesh/math-commons/commit/2760f57ef530c37acaae56d94b52c49e8c5a8f2e) and **13,910** with this design, a **46.1% reduction**. The two reviews went from 5,497 combined to 3,062. These counts cover assembled prompts. Tool reads during real research, provider billing and proof quality require separate measurement.

To repeat in each checkout, keep the generated campaign and sum its per-run estimates. The harness estimates a prompt as its UTF-8 byte length divided by four, rounded up.

```sh
fixture_dir=$(mktemp -d)
DISCOVER_FORCE_FAKE_LAKE=1 DISCOVER_TEST_KEEP="$fixture_dir" node --test \
  --test-name-pattern 'a fixture campaign runs from screening to publication' harness/test/pipeline.test.mjs
python3 - "$fixture_dir" <<'PY'
import json, pathlib, sys
runs = sorted(pathlib.Path(sys.argv[1]).glob("**/.runs/*/meta.json"))
print(len(runs), "runs,", sum(json.loads(p.read_text())["promptTokens"] for p in runs), "estimated tokens")
PY
```
