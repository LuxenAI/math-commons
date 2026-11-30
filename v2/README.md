# math-commons v2

A small harness that takes one math problem through **scout → screen → attack →
verify → write-up** with Claude Code and Codex workers. It counts a result only after
machine checks and a review by a different agent pass.

v2 lives inside [math-commons](https://github.com/g4nesh/math-commons) and builds on
its v1 discovery harness (`../harness/`). **Maintainers:** Ishaan
([@IshaanAyaan](https://github.com/IshaanAyaan)) and Ganesh
([@g4nesh](https://github.com/g4nesh)), co-maintainer and author of math-commons,
whose v1 design (statement-first Lean gate, hash-bound independent review) is the
core v2 keeps.

## What changed from v1

| | v1 | v2 |
|---|---|---|
| Coordination | leases, ledger, checkpoints | one file queue: `mc enqueue`, `mc work` |
| Spend | prompt budgets only | per-role token caps enforced while the worker streams, plus a per-problem cap |
| Context | capsule and packs | per-role packet built from files; no transcript passes between roles |
| Lean gate | optional | on whenever a statement exists: pinned, audited by the other runtime, no sorry/axioms/native_decide, exact type |
| Problems | one campaign at a time | a bank with a benchmark track (sealed answers, auto-scored) and an open track (prior-art screen first) |
| Metric | none | **tokens per verified result**, from runtime-reported usage |
| Cloud | local CLIs | CI with real Lean, a dispatchable Actions run, and an interactive path for cloud sessions |

The [landscape report](research/landscape.md) surveys outside work (Cinna Davis's
solved-conjectures, Left to Solve, X posts, Erdős and Lean projects, discovery
harnesses). It ends with the ranked ideas behind these choices. The
[design doc](docs/design.md) is the spec.

## Quick start

```bash
cd v2
node bin/mc.mjs doctor                 # claude, codex, lake, bank
node bin/mc.mjs bank list
node bin/mc.mjs run frobenius-6-9-20   # author claude, reviewer codex (config.json)
node bin/mc.mjs metrics                # writes results/METRICS.md
node --test test/*.test.mjs            # offline suite; Lean tests skip without lake
```

`claude-opus-5-5` needs Claude Code 2.1.280 or newer. To use another binary or model on
one machine, set `runtimes.claude.bin` (or `model`) in `config.local.json`, which is
gitignored.

Interactive or cloud sessions use `mc step <id>` and `mc record <id> answer.json --as NAME`;
see [docs/cloud.md](docs/cloud.md). For several workers, `mc enqueue <id...>` then
`mc work --sync` on each machine.

## How a result gets verified

1. **Scout** pins the exact statement (hash).
2. **Screen**: open problems need a recorded prior-art search (≥3 queries, ≥3 sources,
   fixed venue list) with verdict `eligible`. If a Lean statement exists, the other
   runtime audits it against the informal text, and the audit is bound to the
   statement's fingerprint.
3. **Attack** writes `PROOF.md` (claims table), optional certificates and
   `lean/Proof.lean`. Its answer is scored against a salted hash, so neither the bank
   nor any packet holds the plaintext. An attack whose transcript touches the
   commitment file or an earlier run of the same problem is disqualified.
4. **Verify**: the answer check, then independent exact-arithmetic checkers that the
   other runtime writes from the data format alone, then the Lean gate, then a
   review by the other runtime. The review is bound to the hashes of `PROOF.md` and
   `ANSWER.json`.
5. **Write-up** generates `RESULT.md` and the metrics from the receipts. The label
   (`verified`, `refuted`, `unverified`) is computed, never written by a model.

## Results so far

First end-to-end runs (2026-11-29), all on the benchmark track:

| Problem | Label | Attack | Lean gate | Review | Tokens |
|---|---|---|---|---|---|
| [frobenius-6-9-20](runs/frobenius-6-9-20/20261130-045646-6c56/RESULT.md) | verified | Claude `claude-opus-5-5` | pass (propext, Quot.sound) | pass, Codex | 252,860 |
| [frobenius-6-9-20](runs/frobenius-6-9-20/20261130-042510-4340/RESULT.md) | verified | Codex `gpt-6.1-sol` | pass (propext, Quot.sound) | pass, Claude (manual path) | 294,471 |
| [abundancy-3](runs/abundancy-3/20261130-042525-7802/RESULT.md) | verified | Codex `gpt-6.1-sol` | pass (no axioms) | pass, Claude (manual path) | 384,735 |

Headline: **310,689 tokens per verified result** (3 of 3 verified; [results/METRICS.md](results/METRICS.md)).

Three caveats:

- Only the first row uses the default routing (Claude attacks, Codex reviews). The Claude
  CLI's login had expired for the other two, so Codex attacked and each review ran on the
  manual path (`mc resume --reviewer manual`, then `mc record`), done by a fresh Claude
  Code subagent that saw only the review packet.
- Manual steps report no usage to the harness, so the headline undercounts. The Agent
  tool reported 113,431 and 111,196 tokens for the two manual reviews; with them the
  figure would be 385,564.
- Three runs on two easy, well-known problems are a smoke test of the pipeline, not a
  benchmark score.

## Honest limits

- The gates check structure, hashes, arithmetic and Lean. A wrong informal proof can
  still pass if the reviewer misses it. Lean closes that gap only where a pinned
  statement exists, and statement fidelity rests on the audit.
- The bank's sealed answers keep answers out of the packets, but public problems may
  be in a model's training data. Benchmark scores measure verified solving, not
  novelty.
- Committed runs record solved answers, so only a problem's first run is blind. A later
  attack is disqualified if its transcript touches an earlier run, but a model that
  remembers the answer trips nothing.
- Codex reports usage only at the end of a step, so its budget is enforced at the end
  plus a wall-clock timeout. Claude is stopped mid-stream.
- The formal-conjectures items in the bank need Mathlib for the Lean gate, which is not
  built by default, so for now they are scored by answer and review only.

## License

MIT for everything under `v2/` ([LICENSE](LICENSE)). Bank records derived from
google-deepmind/formal-conjectures keep its Apache-2.0 terms ([bank/NOTICE.md](bank/NOTICE.md)).
