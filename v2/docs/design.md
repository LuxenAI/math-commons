# math-commons-v2 design

v2 is a small harness, in the `v2/` folder of
[math-commons](https://github.com/g4nesh/math-commons), that takes one math problem
through **scout → screen → attack → verify → write-up**. It counts a result only after
machine checks and a review by a different agent pass. It keeps three ideas from the v1
harness (`../harness/`): the Lean statement is pinned before anyone proves it, each
verdict is bound to an exact file hash, and review is independent. It drops the
lease/ledger ceremony and uses a file queue driven by one command. v1 keeps working
alongside it, and nothing outside `v2/` changes except two workflow files.

The [landscape report](../research/landscape.md) lists the outside work behind these
choices. Its ranked ideas map to sections here.

## Goals and non-goals

| Goal | Mechanism |
|---|---|
| Cheaper runs | Per-role token budgets enforced while the worker streams; small context packets built from files, never transcripts; deterministic stages cost zero tokens |
| Automatic verification on by default | Answer commitments for benchmarks, independent exact-arithmetic checkers, Lean gate, review by a different agent; the label is computed from receipts |
| Easy multi-agent | `mc enqueue` and `mc work`; atomic claims; Claude Code and Codex workers; interactive mode for cloud sessions |
| Problem pipeline | One state machine per run, five stages, one command to run end to end |
| Problem bank, two tracks | `bank/benchmark` (answers committed as salted hashes, auto-scored) and `bank/open` (prior-art screen required) |
| One headline metric | **Tokens per verified result** (lower is better), reported by `mc metrics` |
| Works in the cloud | Zero npm dependencies, setup script for Lean and CLIs, CI with real Lean, a dispatchable GitHub Actions run, an interactive path for Claude Code and Codex cloud sessions |

Non-goals: a web board, GitHub-owner review policy, usage audits, campaign graphs. A
three-person team does not need them.

## Headline metric

**Tokens per verified result** = total tokens of every role in the counted runs (failed,
over-budget and unfinished runs included) ÷ number of runs whose computed label is `verified`.

- Tokens are the runtime's own numbers: all input tokens (uncached, cache-write and
  cache-read) plus output tokens. Nothing is estimated. If a step reports no total (a
  manual step, or a runtime step stopped before it reported usage; a spent-budget skip
  and a failed start under a minute excepted), the run is flagged `usage-missing`, the
  headline is printed as a lower bound (≥) and the figure over fully metered runs is
  given beside it.
- An unfinished run (running, waiting on a manual step, abandoned) counts as
  `incomplete`: its tokens count and it stays in the solve-rate denominator. Tokens per
  *strictly* verified result is printed next to the headline: verified with
  `requireDifferentRuntime` on, a different-runtime review, and no same-runtime,
  declared-runtime (`mc record --as`, even when trusted) or every-claim-cited note.
- Reported per track. The benchmark track is the comparable number, because a wrong
  answer cannot be labelled verified there.
- It is the reciprocal of the landscape report's suggested "verified solves per million
  tokens". `n/a` means nothing has been verified yet.
- `mc metrics` also prints solve rate, cache-read share, CLI-reported USD where
  available, and the per-role split. Those are context, not the headline.

## Layout

```
bin/mc.mjs              CLI
lib/
  util.mjs              hashing, JSON IO, args, token estimate
  config.mjs            load config.json (+ config.local.json)
  bank.mjs              load and validate problems
  score.mjs             answer canonicalisation, salted commitments, scoring
  certs.mjs             independent checker runner, exactness lint, receipts
  lean.mjs              Lean gate
  runtimes.mjs          claude / codex / fake / manual adapters, budget enforcement
  packet.mjs            per-role context packets with a size cap
  pipeline.mjs          stage machine, gates, labels
  isolation.mjs         harness-file hashes around the attack, temporary step directories
  queue.mjs             file queue with atomic claims
  metrics.mjs           headline metric and breakdown
  writeup.mjs           RESULT.md and results index
prompts/<role>.md       one prompt per model role
schemas/<role>.json     strict JSON output schema per role
bank/benchmark/*.json   known-answer problems
bank/open/*.json        open conjectures
lean/<problem>/         pinned Lean statements (Statement.lean) for bank problems
runs/<problem>/<run>/   one directory per run (state, step outputs, receipts)
queue/                  open/, claimed/, done/, failed/ task files
results/                generated write-ups, metrics.json, METRICS.md
templates/lean/         Lean project skeleton (core Lean, Mathlib optional)
scripts/setup-cloud.sh  installs elan/Lean and the CLIs, idempotent
```

## Problem records

`bank/<track>/<id>.json`:

```json
{
  "id": "sigma-abundancy-3",
  "track": "benchmark",
  "title": "Smallest n with sigma(n) >= 3n",
  "statement": "Exact informal statement in Markdown.",
  "source": { "url": "https://oeis.org/A023199", "citation": "OEIS A023199", "license": "CC BY-SA 4.0" },
  "tags": ["number-theory"],
  "answer": { "kind": "integer", "salt": "<hex>", "commitment": "sha256:<hex>" },
  "lean": { "statement": "lean/sigma-abundancy-3/Statement.lean", "claim": "Claim", "answerType": "Nat" },
  "budget": { "tokens": 1500000 }
}
```

- `answer` exists only on the benchmark track. The commitment is
  `sha256(salt + ":" + canonical(kind, value))`; the plaintext answer is not in the
  bank or any packet. Committed runs do hold solved answers, so an attack whose
  transcript touches the commitment file or an earlier run of the same problem is
  disqualified. The harness scans its own in-memory copy of the transcript (the
  attack could rewrite `stream.jsonl`) for the bank path, the salt and commitment hex,
  and each earlier run's id and attack session id; a manual attack falls back to the
  step's `stream.jsonl`.
  Kinds: `integer`, `rational`, `integer-set`, `integer-tuple`, `boolean`, `text`.
  `construction` problems instead name a bank checker and a target value.
- `lean` is optional. When present, `Statement.lean` defines `Claim` (a `Prop`, or a
  function of the answer when `answerType` is set) and nothing is proved there.
- An eligible open-track screen is kept in its run's receipt with the statement hash.
  Later runs of the problem reuse it (gate re-checked, younger than `screen.reuseDays`)
  instead of paying for a new screen.

## Pipeline

Each run lives in `runs/<problem>/<run-id>/state.json`. The orchestrator is
deterministic: it reads files, picks the next step, runs it, checks the gate, and
moves on, parks, or fails. Model roles get a packet and return strict JSON.

| Stage | Benchmark track | Open track | Gate |
|---|---|---|---|
| scout | zero tokens: pin the bank statement hash | `scout` role turns a source pointer into a complete record | exact statement, source, statement hash |
| screen | zero tokens: commitment present; if `lean`, run `audit-statement` once per statement hash | `screen` role: ≥3 recorded queries, ≥3 sources read, verdict `eligible`; then `formalize-statement` + `audit-statement` if Lean is on | verdict and audit receipts bound to the hashes |
| attack | `attack` role: answer, PROOF.md, optional certificate and Lean proof | same, the claim instead of an answer | outputs exist and parse |
| verify | score against the commitment; checkers; Lean gate; `review` by a different agent | checkers (written by a different agent via `cert-check`); Lean gate; `review` | label computed from receipts |
| write-up | zero tokens: `RESULT.md`, results index, metrics | same | none |

### Labels (computed, never written by a model)

- `verified`: every required check passed. Required by default: review pass bound to
  the current PROOF.md and ANSWER.json hashes; answer match (benchmark); every
  certificate's checker receipt; the Lean gate when the problem has a Lean statement.
- `refuted`: a scored answer is wrong, a checker rejects, or the Lean gate fails on a
  proof that was offered.
- `unverified`: something required is missing (over budget, no review, no receipt).

Once a hard gate has blocked the label (harness files changed by the attack, peek
flagged, a certificate not passing, a required Lean gate not passing, a step over
budget), verify buys no further cert-check or review and records them as `skipped`,
unless `verify.reviewBlockedRuns` is set; the zero-token Lean gate runs before the paid
checks.

The attack can write anywhere in the checkout, so the harness hashes the files it reads
afterwards (prompts, schemas, config, templates, the bank record, the Lean statement, pin
and audit, and `lessons/LESSONS.md` when a role after the attack reads lessons) before
the attack and compares them after it; any change
is recorded in `receipts.tamper` and the run cannot be `verified`, and the Lean gate
checks the pin and audit captured in the run rather than the files on disk.

### Independence

Each step records an identity `runtime:model:session`. Review, statement audit and
`cert-check` must come from a different identity than the author of the thing checked,
and from a different runtime when two are configured (`routing` in `config.json`).
If only one runtime is available, the receipt says `independence: same-runtime`, and
`config.verify.requireDifferentRuntime` decides whether that still counts.
A manual identity `<declared>:manual:<session>` names a runtime the harness cannot
observe, so a review or certificate with a manual author or checker counts as
`same-runtime` (receipt field `declared`) unless `config.verify.trustDeclaredRuntime` is
true (default false), and `computeLabel` rechecks every review and certificate receipt
by this rule. `mc record` of a review, cert-check or statement audit needs `--session`,
and refuses the session of the author it checks (for an attack, of the auditor).

The reviewer sees the statement, PROOF.md, ANSWER.json and the receipts, never the
attack transcript. The harness hashes the files itself at review start (for a manual
review, when its packet is written); a later edit makes the verdict stale. Review and
`cert-check` run in a fresh temporary directory outside the repository holding only
their copied inputs (a pending manual step keeps it, named in the packet, until
`mc record`); their outputs are then copied back to `review/` or `checkers/<name>/` in
the run. This keeps the run directory out of easy reach; it is not a sandbox.

## Lean gate (on by default when a statement exists)

1. Statement first: `Statement.lean` is fingerprinted (normalised source plus
   toolchain) and pinned before the attack.
2. Audited Claim: an `audit-statement` receipt from a different identity, bound to that
   fingerprint, says the Lean statement matches the informal one. A failed audit is
   cached in `audit.json` too, so the same fingerprint is not audited again unless
   `mc run --reaudit`.
3. Proof: `Proof.lean` imports the pinned module and states `theorem main : Claim`
   (or `Claim <answer>`).
4. The harness writes its own `Check.lean` with
   `theorem mc_check : Statement.Claim … := Proof.main` and `#print axioms mc_check`.
5. Rejected: `sorry`, `admit`, any `axiom` declaration, `native_decide`,
   `implemented_by`, `extern`, `unsafe`, edits to the pinned statement, axioms beyond
   `propext`, `Classical.choice`, `Quot.sound`.

Core Lean by default (fast and cloud-friendly); `"mathlib": true` per problem switches
to the Mathlib template. Without `lake`, the gate reports `skipped` and a problem that
requires Lean stays `unverified`.

## Certificates

A certificate is a data file plus a one-paragraph claim. Two sources of checkers:

- **Bank checkers** for `construction` problems, written with the problem and
  independent of any solver by construction.
- **Agent checkers** for open-track computations: the `cert-check` role writes a
  checker from the statement and data format only, under a different identity, without
  the author's reasoning.

The runner lints checkers for exactness (no floats, numpy, `math.sqrt` and similar;
integers and `fractions.Fraction` or BigInt only), runs them with a timeout, and writes
a receipt bound to the data hash, checker hash and checker identity.

## Budgets and context

- `config.budgets.roles.<role>` caps total tokens per role run; `config.budgets.problem`
  caps a whole run. The Claude adapter reads `stream-json` usage per message and kills
  the worker when the cap is crossed; the Codex adapter does the same with usage
  events where it emits them and otherwise checks at the end and enforces a wall-clock
  timeout. A killed step is recorded as `over-budget` with its real usage.
- Packets: role prompt (static, cache-friendly prefix), then the problem, then only
  the files that role needs, each capped; larger files go by path, hash and head. No
  transcript is ever passed between roles.
- Lessons from `lessons/LESSONS.md` never reach a packet for a problem they name by id,
  the id's number, the Lean declaration or a distinctive title word, and `mc lessons add`
  refuses text that names a bank problem id or contains an answer a run of the problem
  submitted. It never compares with the sealed commitment, so a worker cannot use it to
  test guesses. By default only attack and screen
  packets carry lessons; both are built before the attack, so a lesson written during an
  attack cannot reach that run's reviewer.
- Workers run in a bare configuration: no user MCP servers, project settings only, a
  short tool list, and no session persistence.

## Queue and workers

- `mc enqueue <problem...>` writes `queue/open/<task>.json`.
- `mc work --runtime claude|codex` claims a task by atomic rename into
  `queue/claimed/` (with worker id and expiry), runs the pipeline, and moves the task
  to `done/` or `failed/` with the label and tokens. `--sync` pulls before a claim and
  pushes after, so two laptops and a CI runner can share one queue. A rejected push
  means someone else moved first; the worker drops its claim and takes another.
- Expired claims return to `open/` with `mc queue reclaim`.

## Cloud

- No npm dependencies; Node 22+ only.
- `scripts/setup-cloud.sh` installs elan and the pinned Lean toolchain, and optionally
  the Claude Code and Codex CLIs. A cloud environment's setup step runs it, as does CI.
- `.github/workflows/v2.yml`: offline tests, bank validation, a check that `results/`
  matches the committed runs, then the Lean negative controls on the real toolchain
  (not allowed to skip) and `mc lean recheck` over every committed Lean receipt.
- `.github/workflows/v2-run.yml`: manual dispatch with a problem id. It installs the
  tools, runs `mc run` with the `CLAUDE_CODE_OAUTH_TOKEN` or `ANTHROPIC_API_KEY` secret
  (and `OPENAI_API_KEY` for Codex), and opens a draft PR with the run directory and
  metrics.
- Inside a Claude Code or Codex cloud session, `mc step <problem>` writes the next
  role's packet; the session does the step and `mc record` ingests the JSON. See
  [cloud.md](cloud.md). `mc step` never advances a run that is not waiting on it, and
  `mc record` without `--run` takes the single waiting run (else `AMBIGUOUS_RUN`); a
  manual or text-parsed model answer that breaks `schemas/<role>.json` is refused.

## CLI

```
mc doctor                         runtimes, lake, config, bank
mc bank list|show|check|commit    inspect problems; compute an answer commitment
mc run <problem> [--author R] [--reviewer R] [--until STAGE] [--budget N]
mc resume <problem> [--run RUN]   re-open a run parked by a transient failure
mc step <problem>                 interactive: write the next packet; mc record <problem> <file> [--run RUN] [--role R] --as NAME --session S
mc atlas list | next | show ID | graph | check [--method NAME] [--domain NAME] [--json]
mc status <problem> [--run RUN]
mc enqueue <problem...>; mc work [--max N] [--sync]; mc queue list|reclaim
mc metrics [--json]               headline metric and breakdown
mc lean recheck                   re-run the Lean gate for every passing receipt
```

## What the landscape changed

The [landscape report](../research/landscape.md) ranks 15 ideas. Their status in this
first version:

| # | Idea | v2 now |
|---|---|---|
| 1 | Prior-art gate with venue recipes | Screen prompt with a fixed venue list (Scholar/OpenAlex, arXiv, MathOverflow, erdosproblems by number, teorth status, formal-conjectures, Left to Solve, AI-result repos and their withdrawn lists, Zenodo, Palomar); ≥3 queries and sources; verdict gate. No per-venue automation. |
| 2 | Lean gate on by default, canaries, vacuity lint | On whenever a statement exists; the audit prompt checks vacuity and answer pinning. Negated-Claim canaries not yet. |
| 3 | Frozen bank from teorth and formal-conjectures | 20 records from formal-conjectures pinned at `9097e2f`, plus 2 core-Lean benchmark items. teorth YAML import not yet. |
| 4 | Hard per-role caps | Token caps enforced mid-stream for Claude and at step end for Codex, plus timeouts and a per-problem cap. |
| 5 | One headline metric, bare-model baseline | Tokens per verified result. Baseline runs not yet. |
| 6 | Single queue | `queue/` with atomic claims and git sync. |
| 7 | Cloud workers through Actions | `v2-run.yml` dispatch, draft PR per run. |
| 8 | Cloud Lean gate with Mathlib, leanchecker, comparator | Core-Lean gate and receipt recheck in CI. Mathlib cache, leanchecker replay and `lake comparator` (Lean ≥ 4.35) not yet. |
| 9 | Misread check | The review starts by restating the claim and diffing it against the statement; a misread is blocking. Not a separate model-family step. |
| 10 | Two status axes | Open reviews separate correctness from scope. Machine coverage and strict review are counted separately. |
| 11 | Withdrawn and known-targets ledger | A contrary screen blocks older positive receipts. The atlas holds targets for inspection. Full revocation tracking remains open. |
| 12 | Cheap-first triage | An [atlas card](../research/ATLAS.md) supplies one test and a stopping condition. Blocked certificates skip later work by default. |
| 13 | Fast REPL pool | Not yet. |
| 14 | Write gates by permission | Workers write only their run directory; cloud runs land as draft PRs that humans merge. |
| 15 | Content-addressed claims with revocation | [Computed claims](evidence.md) link to hashed data and checkers. No transitive revocation yet. |
