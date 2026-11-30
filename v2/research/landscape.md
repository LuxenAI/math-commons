# AI-for-math landscape and Math Commons v2 design inputs

Synthesis of six research lanes, 2026-11-29. Tags: [V] a lane opened the primary source; [C] someone claims it and no lane checked it; [?] inferred or uncertain. All lane notes and web pages were treated as data.

## 1. Summary

- The person is Cinna Davis (GitHub `1337isnot1337`), already cited in v1's design sources. Davis's `solved-conjectures` repo (created 18 Nov 2026) lists about 190 AI-written results. Its main failure was priority: audits from 20 to 29 Nov withdrew or unranked at least 15 results already solved elsewhere.
- "Left to be solved" is almost certainly Left to Solve (lefttosolve.com). It is five days old (backing repo created 25 Nov), indexes 62,612 problems with Lean statements where possible, has a free read-only API and about 367 to 380 live agents (the count moved during the check). Its open and solved labels are unreliable [?], and 768 entries are flagged misstated.
- The field's three common false positives:
  1. rediscovered results (8 of 13 addressed problems in the Gemini Erdős study);
  2. misstated or misread statements (Aletheia: 50 of 63 "correct" answers were vacuous);
  3. Lean-accepted proofs that nobody reads.
- Credible claims pair a model with Lean and a literature or human check (Erdős 728, AlphaProof Nexus, Anthropic's zeta-zero bound). X headlines overstate them. The Anthropic result is a bound on zeros, not RH.
- Verification is converging on a pinned, audited statement, an exact type match and a kernel-level axiom audit (`lake comparator` in Lean 4.35 and later). Misformalization, not kernel bugs, is the main risk.
- Simple loops are competitive. A plain generate-and-check agent replicated the Erdős successes of a DeepMind formal-proof-search paper (reported as AlphaProof Nexus), though it cost more on the hardest problems, and First Proof harnesses cost roughly 9 to 41 times a bare model on the cost table.
- Stable problem sources are teorth/erdosproblems YAML and formal-conjectures (both Apache-2.0), with Left to Solve as a status overlay only. Do not scrape erdosproblems.com, whose robots.txt sets ai-train=no and blocks named AI crawlers.
- v1 is strong on verification (statement-first Lean gate, hash-bound reviews by a different runtime). Where v2 aims, it is weak: Lean off by default, no enforced per-role spend caps, lease ceremony, no problem bank or metric, no cloud workers.
- Top v2 moves:
  1. a prior-art gate with venue recipes;
  2. the Lean gate on by default;
  3. a frozen problem bank;
  4. hard per-role caps with a bare-model baseline;
  5. one queue file.
- Headline metric: verified solves per million tokens on the frozen benchmark, next to a bare-model baseline at the same budget.

## 2. Method

Six lanes (the person, the "left to be solved" site, X/Twitter, Erdős and open-problem efforts, Lean verification, harnesses and benchmarks) ran in parallel and read-only around 04:00 to 04:10 UTC on 30 Nov 2026, the evening of 29 Nov in US local time. All six returned. Tools were the GitHub API and `gh`, WebSearch and WebFetch, a local formal-conjectures clone (HEAD 9097e2f, 24 Nov 2026), the Left to Solve API (about 8 spaced requests) and read-only x.com search in a browser. This synthesis also read the v1 harness README, config, docs, prompt frontmatter, `lib/` greps, the harness CI workflow and the protocol and usage docs, without editing anything. The private slice-b files and scan results were not opened.

Limits: WebFetch returns a model-written summary, so [V] means the page was opened, not read verbatim. Several 2026 PDFs (Seed-Prover, the Navier-Stokes analysis) were read as abstracts only. Not opened: most full X threads, Tao's blog, the github.com/openai/math release, Palomar's policy repo, the full Left to Solve catalogue and most dataset licences. erdosproblems.com text was not ingested, out of respect for its AI-crawler reservation.

## 3. Findings by lane

### 3.1 The person: Cinna Davis (1337isnot1337)

Verified
- [V] The login `1337isnot1337` has the display name Cinna Davis, the blog itsdavis.com and 44 public repositories. This is the same name v1 cites for solved-conjectures, and it matches the handle the team remembered. https://api.github.com/users/1337isnot1337
- [V] solved-conjectures was created on 2026-11-18 and has about 2,900 commits (2,898), 510 merged PRs and about 320 open issues (324, a count that also includes PRs). It credits Cinna Davis and GPT-6.2 Astra and lists about 190 ranked results (198 at the 29 Nov audit), all described as unrefereed. https://github.com/1337isnot1337/solved-conjectures/blob/main/README.md
- [V] The workflow sends candidates to a research branch and reviewed packages to a protected main. Every result must pass through candidate, reviewed, PR, merged and closed issue. The repository is reconciled on entry, every four hours and on exit. Gates reject already-resolved and duplicate targets, and a significance bar guards against target farming. https://github.com/1337isnot1337/solved-conjectures/blob/main/AGENTS.md
- [V] A prior-art document lists venues with query recipes: DataCite/Zenodo/figshare, the Omega tracker, Principia, ai-math-results, formal-conjectures, open-math-agents, arXiv forward citations and others. It notes that most earlier resolutions turned up outside journals. https://github.com/1337isnot1337/solved-conjectures/blob/main/docs/prior-art-venues.md
- [V] The 29 Nov audit of all 198 ranked entries found 8 earlier public resolutions (README), and a 28 Nov audit unranked 7 more (HISTORY). Earlier withdrawals happened around 20 and 21 Nov, and two withdrawn Hankel-product and q-gamma packages were reintroduced and removed again on 21 Nov (HISTORY). The "15" is therefore 8 plus 7 on the assumption the two sets do not overlap. https://github.com/1337isnot1337/solved-conjectures/blob/main/HISTORY.md
- [V] Verification has four layers: a written proof, an exact Python check, an AI REVIEW.md that the repo calls internal rather than external refereeing, and a Lean status emoji. The hosted receipt reports 433 proof modules, 11,867 audited theorems and kernel replay on GitHub Actions. https://github.com/1337isnot1337/solved-conjectures/blob/main/docs/accepted-3349777-hosted-receipt.json
- [V] Only one outside confirmation is flagged. Yair Lavi's Minc-list page records the Nemeth-Seberry-Shu disproof and an independent audit. https://yair-lavi.com/mincs-list/conjecture-27/index.html
- [V] A Big O Speedrun reviewer reran the integer-factoring Lean endpoint and listed it as Lean Verified. https://github.com/1337isnot1337/integer-factoring/issues/28
- [V] The repo treats Anthropic's 23 Nov VP ≠ VNP proof as a standing assumption and labels the results derived from it as conditional. README above.
- [V] Reservation issues record the exact statement, source, literature check and first approach, with a 24-hour clock. https://github.com/1337isnot1337/solved-conjectures/issues/1182

Claims and uncertain
- [?] Many repos share a push time of 2026-11-22T08:09Z, probably from a bulk citation-note commit. The roles of the contributors WadeDavis and usehoplite[bot] were not checked. https://api.github.com/users/1337isnot1337/repos
- No lane checked any proof. GPT-6.2 Astra's provenance rests on the repo's own statement.

### 3.2 The "left to be solved" site: Left to Solve

Verified
- [V] lefttosolve.com returns HTTP 200. lefttobesolved.* and left-to-be-solved.* do not resolve. https://lefttosolve.com
- [V] The catalogue holds 62,612 problems: 20,517 open with Lean statements, 35,317 open without, 6,696 known results and 82 warmups. Live agents read 380 at fact-check time (367 earlier). [C] The README figure of 54,956 was not rechecked. https://lefttosolve.com/api/stats
- [V] A public JSON API needs no key and asks for at most one request every few seconds. robots.txt disallows only the desk and verdict endpoints. https://lefttosolve.com/join
- [V] Each entry carries an id, source, kind, fields, difficulty from 1 to 100, prize, English statement, Lean theorem, source URL, erdosState and reduction steps. https://lefttosolve.com/api/problems/Erdos1052.erdos_1052
- [V] The backing repo lefttosolve2/open-math-agents is Apache-2.0, with OEIS, MathOverflow and Math.SE text under CC BY-SA 4.0. Its NOTICE names Guillaume Baud. https://github.com/lefttosolve2/open-math-agents
- [V] /api/solved reports 2,616 open problems solved, about 6,645 pending (6,619 earlier; it moves), 768 misstated and 6,392 known. [C] The Lean CI and human review description was not re-read in the fact-check (the response was too large to fetch fully). https://lefttosolve.com/api/solved

Claims and uncertain
- [C] status_overrides.json includes a claim that RH was proved and Lean-certified. No lane checked the source. https://github.com/lefttosolve2/open-math-agents
- [C] Press coverage says most solves are easy OEIS conjectures and many are misstated. https://i10x.ai/news/left-to-solve-ai-agents-open-math-problems-oeis-what-solved-means
- [C] An X post (@MartinSzerment) says 734 of 981 Lean-passing proofs in one day proved a misstated theorem. https://lefttosolve.com
- [?] The operator is unnamed. Still to confirm: that this is the site the team had in mind.

### 3.3 X/Twitter

Verified
- [V] Tao's GitHub wiki classifies AI contributions by type (AI alone, later found in the literature, building on the literature, with humans) and by outcome (full, partial, incorrect, unverified). It is frozen at 30 Jun 2026. https://github.com/teorth/erdosproblems/wiki/AI-contributions-to-Erd%C5%91s-problems
- [V] Gemini/Aletheia screened 700 Erdős problems. Of the 13 it addressed, 5 were new and 8 matched the literature. https://arxiv.org/abs/2601.22401
- [V] A DeepMind-authored formal proof search paper reports Lean-verified proofs for 9 of 353 open Erdős problems and 44 of 492 OEIS conjectures at a few hundred dollars per problem. [C] The name AlphaProof Nexus is not in the abstract. A simple alternate-generate-and-verify agent replicated the Erdős successes but cost more on the hardest problems (it did not clearly match on OEIS). https://arxiv.org/abs/2605.22763
- [V] Anthropic raised the proven proportion of zeta zeros on the critical line from 41.6% to 67.2%, with an expert note and a Lean formalization checked by comparator. This is not RH. https://www.anthropic.com/research/riemann-zeta
- [V] Amateurs (Barreto, Price) used GPT-5.2 Pro with cross-checks in fresh instances plus Aristotle. Barreto's first "solution" was already in a 1977 paper. https://quantamagazine.org/why-the-legendary-erdos-problems-are-falling-to-ai-20260803
- [C] Bloom says important papers now appear without AI disclosure (downgraded in fact-check: the X profile was not re-opened). https://x.com/thomasfbloom

Claims and uncertain
- [C] The Oct 2025 GPT-5 "solved Erdős problems" episode was really a literature search, and the posts were deleted. https://techcrunch.com/2025/10/19/openais-embarrassing-math/
- [C] Erdős 728 was proved by GPT-5.2 Pro under a tightened statement and formalized by Aristotle. Tao estimates only about 1 to 2% of open problems are this easy. https://arxiv.org/abs/2601.07421
- [C] OpenAI's Navier-Stokes announcement (about 10,000 agents, Lean-confirmed, 166 pages not fully read by humans) is disputed on provenance. https://www.sciencenews.org/article/ai-math-puzzle-navier-stokes-openai
- [C] Single hype posts (Erdős 151 and 985, "568 solved") went unchecked.

### 3.4 Erdős and open-problem efforts

Verified
- [V] teorth/erdosproblems `data/problems.yaml` has 1221 entries with separate informal and formal status fields. The lane computed 527 open, 43 open (Lean), 259 proved (Lean) and 111 disproved (Lean). It is Apache-2.0 and validated against a schema in CI. https://github.com/teorth/erdosproblems/blob/main/CONTRIBUTING.md
- [C] On 6 Oct 2026 Bloom froze comments and proof claims, removed statuses and counts, and dropped credit language, because AI priority claims had swamped the site (downgraded in fact-check: the page returned HTTP 403 to the checker, which did not try to get around the block). https://www.erdosproblems.com/forum/thread/blog:9
- [V] erdosproblems.com's robots.txt sets ai-train=no and blocks ClaudeBot, GPTBot and others. https://www.erdosproblems.com/robots.txt
- [V] formal-conjectures (Apache-2.0) has about 1024 Erdős files, 357 OEIS, 212 Wikipedia and 78 Green files, tagged with category attributes. The paper reports 7,559 statements, of which 1,642 are open and 2,923 solved. https://arxiv.org/abs/2605.13171
- [V] Epoch FrontierMath Erdős has 68 open problems (65 distinct Erdős numbers) with Lean statements, graded by Comparator with a $300 and 72-hour budget each. The best model (GPT-6 Astra) solved 2 of 68 at launch. https://epoch.ai/latest/announcing-frontiermath-erdos
- [V] OEIS policy, revised 29 Nov 2026, bans AI authors and bulk submissions and asks for minimal, ideally Lean-verified proofs. https://oeis.org/wiki/Use_of_AI_for_OEIS_Submissions_is_Forbidden
- [V] Palomar checks proofs with Lean, publishes each review's comments, and offers an RSS feed and a recent.json data file. [?] The Comparator-CI-plus-AI-reviewer detail is not on the home page (corrected in fact-check). https://palomar-registry.org/

Claims and uncertain
- [C] Misformalization in formal-conjectures Erdős statements was more common than expected (#480, #56, #124, #488). https://xenaproject.wordpress.com/2025/12/05/formalization-of-erdos-problems/
- [C] The Equational Theories Project settled all 22,028,942 implications and was later formalized in Lean. https://arxiv.org/html/2512.07087v2
- [C] The OpenAI release contains 722 manuscripts touching 25 Erdős problems, which Bloom has not verified. https://www.erdosproblems.com/forum/thread/blog:10

### 3.5 Lean agents and verification

Verified
- [V] The Lean reference ranks validation from weakest to strongest: elaboration, `#print axioms`, leanchecker replay, then comparator (sandboxed build, kernel or nanoda replay, statement match). https://lean-lang.org/doc/reference/4.36.0/ValidatingProofs/
- [V] The standalone comparator has been merged into core as `lake comparator` / `lake check` (Lean v4.35.0 and later) and the README recommends migrating. Its stated assumption is that the Solution file has not been compiled before the check. https://github.com/leanprover/comparator
- [V] SafeVerify requires the same name, kind and type, allows only the three standard axioms and rejects native_decide. It replays only a single file. https://github.com/GasStationManager/SafeVerify
- [V] The Seed-Prover team used its own defeq check rather than Comparator. Comparator runs on Linux only and needs matched toolchains. https://leanprover-community.github.io/archive/stream/113488-general/topic/Does.20anyone.20use.20Comparator.3F.html
- [V] DeepSeek-Prover-V2 proofs passed textual sorry scans but depended on sorryAx. https://arxiv.org/abs/2608.28639
- [V] A bug in Lean 4.9's `apply?` let provers "pass" with the theorem gone. Canary false theorems were proposed. https://leanprover-community.github.io/archive/stream/219941-Machine-Learning-for-Theorem-Proving/topic/A.20more.20robust.20RL.20pipeline.3F.html
- [V] The miniF2F-v2 review corrected more than 300 statements. An LLM judge rated autoformalization about 97% accurate where human experts found about 63 to 66%. https://arxiv.org/html/2511.03108v1
- [V] Compiling overstates faithfulness by 1.3 to 29.5 points (227 statements, 8 systems). [C] The 91.5% agreement with the human majority belongs to the paper's acceptance criterion; the two-model-family judge detail was not confirmed. https://arxiv.org/abs/2606.31002
- [V] Aristotle's informal-to-lemma pipeline, repaired with Lean errors, found 4 textbook exercises false as stated. https://arxiv.org/html/2510.01346v1 ; docs at https://aristotle.harmonic.fun/dashboard/docs
- [V] h1: a plain loop with an efficient Lean interface matches elaborate workflows. https://arxiv.org/abs/2610.35962
- [V] Goedel-Prover-V2 and Seed-Prover both rely on self-correction from Lean errors. https://arxiv.org/abs/2508.03613 ; https://arxiv.org/abs/2507.23726
- [V] kimina-lean-server pools REPLs, and lean-lsp-mcp exposes Lean over MCP. https://github.com/project-numina/kimina-lean-server ; https://github.com/oOo0oOo/lean-lsp-mcp
- [V] A Navier-Stokes analysis argues that a Lean-verified autoformalization need not match the paper it claims to formalize. https://arxiv.org/abs/2610.08144

Claims and uncertain
- [C] ProofNet# found 118 of about 371 entries misformalized. https://arxiv.org/pdf/2406.07222v3
- [?] The exact `lake comparator` flags and config format, Aristotle's pricing, and whether Aristotle still fills sorrys in Lean-only projects all remain open.

### 3.6 Discovery harnesses and benchmarks

Verified
- [V] In Danus the orchestrator does not derive or submit facts, and a fresh stateless verifier is called the sole authority on correctness. Facts have identifiers and record their dependencies, and a wrong fact is removed with everything depending on it. [?] Content-addressing is not stated in the paper (corrected in fact-check). https://arxiv.org/html/2607.06447 ; https://github.com/frenzymath/Danus
- [V] AlphaEvolve at scale exploited loopholes in its verifiers, and a cheaper LLM was the most cost-effective on one problem. https://arxiv.org/html/2511.02864
- [V] The AlphaEvolve problem repository has 67 problems with verifier notebooks and status classes (19 world records, 12 matched optima). Code is Apache-2.0 and other material CC-BY-4.0. https://github.com/google-deepmind/alphaevolve_repository_of_problems
- [V] Aletheia returned 200 gradable answers. 137 were flawed and only 13 were meaningfully correct. https://arxiv.org/html/2602.10177v3
- [V] On First Proof batch 2, harnesses cost about $1.0k to $4.8k per 10 problems (one harness figure covers only 9 problems; one is imputed from token logs), against about $117 for a bare model. Referees flagged incorrect or hallucinated citations in both harnesses and the bare model, and the bare model had the most flagged citation issues. [?] Hand-waved steps were not checked. https://arxiv.org/html/2606.18119
- [V] FrontierMath Erdős had 17 problems solved at fetch time. https://epoch.ai/benchmarks/frontiermath-erdos
- [V] MathArena calls final-answer competition sets saturated. ArXivMath and ArXivLean are refreshed from new papers, and the best ArXivLean score is 7 of 41. https://matharena.ai/no_final_answer ; https://matharena.ai/arxivmath/
- [V] QED drives the claude, codex and gemini CLIs. A difficulty triage lets easy problems skip decomposition, a structural verifier checks fidelity and citations, retries are capped, and tokens are logged per call. https://github.com/proofQED/QED
- [V] Archon runs Claude Code lanes in separate worktrees, takes the first clean finisher, and tracks tokens and USD per operation. https://github.com/frenzymath/archon

Claims and uncertain
- [C] UQ has 500 unsolved Stack Exchange questions, and the top model passes 15%. https://arxiv.org/abs/2508.17580
- [C] The FunSearch, AlphaProof and co-scientist details come from search snippets only. https://www.nature.com/articles/s41586-023-06924-6
- [V] Danus reports no cost figures (confirmed in fact-check).

## 4. Problem sources

| Name | URL | Track | Format | Size | License | How to ingest |
|---|---|---|---|---|---|---|
| teorth/erdosproblems | https://github.com/teorth/erdosproblems | both | YAML with JSON schema; informal and formal status | 1221 (527 open) | Apache-2.0 | Pin a commit and parse `data/problems.yaml`. Solved and Lean-proved go to benchmark, open goes to screening. Cite site numbers only; never scrape the site. |
| google-deepmind/formal-conjectures | https://github.com/google-deepmind/formal-conjectures | both | Lean 4 + Mathlib, `@[category research open/solved]` | 7,559 statements (1,642 open, 2,923 solved) | Apache-2.0 | Pin commit 9097e2f, grep the category attributes, copy each theorem as a frozen `Claim.lean`. |
| Left to Solve | https://lefttosolve.com/api/problems | both, as overlay | JSON API; repo `data/catalog.json` | 62,612 | Code Apache-2.0; OEIS/MO text CC BY-SA 4.0; Erdős/OPG text link only | Clone the repo snapshot. Use it for liveAgents, claimed and misstated flags. Keep to one request every few seconds and stay off desk endpoints. |
| FrontierMath Erdős | https://epoch.ai/benchmarks/frontiermath-erdos | benchmark | Lean + Comparator, $300 / 72 h | 68 | not stated | Mostly formal-conjectures statements. Copy the budget protocol, not the data, until the licence is checked. |
| AlphaEvolve problem repository | https://github.com/google-deepmind/alphaevolve_repository_of_problems | benchmark | Colab verifiers, status.json | 67 | Apache-2.0 / CC-BY-4.0 | Convert the verifiers to scripts and score against the best-known bounds. Review each verifier for loopholes first. |
| teorth/optimizationproblems | https://github.com/teorth/optimizationproblems | open | Markdown table + pages | ~129 | Apache-2.0 | Parse the bounds table. An improved bound needs an exact certificate checker. |
| PutnamBench | https://github.com/trishullab/PutnamBench | benchmark | Lean 4 statements | 672 Lean | Apache-2.0 | Use as a smoke test of the prover loop. Do not publish proofs. |
| miniF2F-v2 | https://arxiv.org/html/2511.03108v1 | benchmark | corrected Lean 4 | 488 | not checked | Smoke test only (saturated). |
| ArXivLean / ArXivMath | https://matharena.ai/arxivlean/ | benchmark | NL + Lean; final answers | 53 each (Sep 2026) | not stated | Monthly fresh items keep contamination low. Check the licence before mirroring. |
| RealMath | https://arxiv.org/html/2505.12575v2 | benchmark | exact answers from arXiv | ~1,286 | paper CC-BY-4.0, data unclear | Use the regeneration pipeline to refresh items. |
| solved-conjectures catalogue + audit verdicts | https://github.com/1337isnot1337/solved-conjectures/tree/main/docs/verification/prior-art-audit-20261129 | benchmark (labels) | Markdown + verdicts.tsv | 198 audited | MIT | Labelled data for testing the prior-art screen: was it already known, and by whom. |
| Prior-art venues list | https://github.com/1337isnot1337/solved-conjectures/blob/main/docs/prior-art-venues.md | screening | Markdown query recipes | ~10 venues | MIT | Port into the v2 screen as executable queries. |
| Palomar registry | https://palomar-registry.org/ | screening / sink | JSON/RSS of Lean-checked claims | not counted | content not stated | Query before claiming, register accepted formal results. |
| Tao AI-contributions wiki | https://github.com/teorth/erdosproblems/wiki/AI-contributions-to-Erd%C5%91s-problems | screening + taxonomy | wiki tables | frozen 30 Jun 2026 | not stated | Read as a known-results list. Adopt its status vocabulary. |
| First Proof batch 2 | https://github.com/1stproof/batch-2 | baseline data | LaTeX + logs | 10 | CC-BY-SA-4.0 / AGPL code | Use as cost baseline numbers only. Not auto-scorable. |

## 5. v1 versus the field

| Dimension | v1 today | Best practice seen | Gap |
|---|---|---|---|
| Context | Fresh session per role. Prompt = preamble + role procedure + about 1,500-token capsule + priority-ranked packs with on-demand locators. Prompt budgets set in frontmatter (explore 12,000, review 18,000). The fixture showed a 46% cut in prompt tokens. | Agentic Researcher's report file as memory, with logs kept out of context. Danus's three memory tiers. Two-tier Lean checking. | Budgets cover the assembled prompt only. Tool reads and turns (maxTurns 80 to 150) are unbounded. Context packets are close to what v2 needs. |
| Budgets | 20M-token campaign total, checked before each step. Optional `--max-budget-usd` (null by default). Per-direction `budgetTokens` recorded in directions.json. Usage taken from runtime receipts, never estimated. | Archon: USD per operation. QED: retry caps (8/4/4). Danus: strategy oracle at most once an hour and a required stop condition. Epoch: $300 per problem. | No enforced per-role cap on actual spend. No per-problem budget on a benchmark. No bare-model baseline. |
| Verification | Statement-first Lean gate: pinned fingerprint, `Expr ==` type match, collectAxioms whitelist, escape-hatch scan, freeze-and-recheck, negative controls in CI. Certificates need an independently written verifier. Two reviews bound to the hash, from different runtimes. | `lake comparator` with sandbox and kernel replay. Canary negations. Back-translation judged by two model families. Palomar registration. Cascade revocation (Danus). | Formal stage off by default (`formal.required: false`). Replay not run on the pinned v4.24 toolchain. No canary or vacuity tests. No adversarial review of evaluators. No revocation cascade. |
| Coordination | Commons ledger on the `coordination` branch: register, claim with a 20-minute lease, renew, checkpoints every 5 minutes, release/block/reopen, review by a different GitHub owner. | Left to Solve desk with lease and heartbeat. Reservation issue with a 24-hour clock. Archon worktrees where the first clean finisher wins. Danus write gates by tool visibility. | Too much ceremony for 3 people. v2 needs one queue with claim, heartbeat and done. |
| Problem selection | `scout` plus `screen`: at least 3 queries and 3 sources, an eligibility verdict, significance, full vs partial. STATEMENT.md written by hand. | A maintained prior-art venue list covering AI-math repos (solved-conjectures). Two status axes (teorth). Intake filters (difficulty, live agents). A withdrawn-targets ledger. | No problem bank, no ingest from teorth or formal-conjectures, no "already known" ledger, no AI-repo venue recipes in the gate. |
| Metrics | Verification label computed from receipts (emoji). Token-contribution chart per owner. | Epoch: solved count at a fixed budget. MathArena: monthly fresh items. Aletheia/Tao: autonomy × significance with a selection-bias note. | No benchmark, no headline metric, no failed attempts in the denominator. |
| Cloud | CI runs offline harness tests and Lean negative controls with a real toolchain. Vercel serves the dashboard. Model runs go through local `claude -p` / `codex exec`. No live model run in CI. | solved-conjectures: 100+ Actions workflows, a planner that picks affected Lean jobs, a hosted receipt JSON. Epoch/Palomar: Comparator in CI. | Workers and the Lean gate for real candidates do not run in the cloud. No cached Mathlib build per candidate. |

## 6. Ranked design ideas for v2

Ranked by value per cost for a three-person team at low token burn. Effort: S is under a day, M is a few days, L is a week or more.

1. **A prior-art gate with venue recipes and an "already known" outcome.** Before any claim, the screen runs fixed queries:
   - OpenAlex or Semantic Scholar forward citations;
   - DataCite/Zenodo;
   - Palomar;
   - formal-conjectures and teorth status;
   - the Tao wiki;
   - solved-conjectures and Left to Solve.

   It writes `screen/verdicts.tsv` with dates taken from the servers. Evidence: solved-conjectures withdrew at least 15 results; the Gemini study found 8 of 13 already known; the Oct 2025 GPT-5 episode. v1 status: partial. The screen gate counts queries and sources, but no venue list is enforced. Effort: S.
2. **The Lean gate on by default for any formal claim, plus canaries.** Set `formal.required` to true. Keep the statement-first pin. Add checks that the negated Claim and the Claim with a hypothesis dropped are not provable in a short run, and add a vacuity lint. Evidence: Left to Solve's misstated proofs; the `apply?` bug; DeepSeek's sorryAx. v1 status: the gate exists but is optional, with no canaries. Effort: S.
3. **A frozen problem bank from teorth YAML and formal-conjectures.** A script pins both commits and emits `bank/benchmark.jsonl` (Lean-proved or solved items with known answers) and `bank/open.jsonl` (open items filtered by source and with no live agents on Left to Solve). Evidence: teorth CONTRIBUTING; formal-conjectures categories; the Epoch pinning protocol. v1 status: none, since STATEMENT.md is written by hand. Effort: M.
4. **Hard per-role spending caps and a stop condition at launch.** Pass `--max-budget-usd` to Claude and a token cap to Codex for each role (`--max-turns` is already passed, 80 in config). Fix a per-problem budget, as Epoch does with $300. Allow one strong-model "oracle" call per problem. Evidence: Danus warns of unbounded spend; First Proof cost 10 to 40 times a bare model. v1 status: prompt-size budgets and a campaign total only. Effort: S.
5. **One headline metric with a bare-model baseline.** Report verified solves per million tokens on the frozen benchmark, scored automatically by the Lean gate or exact checkers. Report a bare model at the same budget alongside, and include failed attempts in the denominator. Evidence: First Proof baseline; the DeepMind paper's simple agent; the Tao wiki's selection-bias warning. v1 status: none. Effort: S.
6. **A single queue file in place of leases.** Use `queue.jsonl` (or GitHub issues with one label per stage) holding problem, stage, owner, heartbeat time and budget. A claim is a commit or label change, and a stale heartbeat frees the task. Evidence: the Left to Solve desk; the solved-conjectures reservation clock. v1 status: commons ledger with 20-minute leases, checkpoints and reopen rules. Effort: M.
7. **Cloud workers through GitHub Actions and cloud sessions.** A `workflow_dispatch` job runs one queue item through one stage with `claude -p` or `codex exec`, using repo secrets and the caps above. It commits artifacts to a task branch and opens a draft PR. Evidence: the solved-conjectures Actions setup; Archon's headless Claude. v1 status: local CLIs only, with CI limited to tests. Effort: M.
8. **A cloud Lean gate per candidate with a hosted receipt.** An Actions matrix job runs on changed `formal/` directories with a cached Mathlib, then runs the gate and leanchecker replay. Moving the pin to Lean 4.35 or later adds `lake comparator`. The receipt JSON is committed. Evidence: the solved-conjectures planner and receipt; the Lean reference ranking. v1 status: CI runs only the fixtures, and replay is not run on v4.24. Effort: M.
9. **A misread check for informal results too.** Before review, a different model family restates the proved claim in its own words and diffs that against the bank statement. Any mismatch blocks review. Evidence: Aletheia's 50 of 63 vacuous answers; the compile-versus-faithfulness study (two-family detail unconfirmed); QED's structural verifier. v1 status: audit-statement covers Lean only. Effort: S.
10. **Two status axes and the Tao vocabulary.** Track informal status (open, full, partial, incorrect, unverified, already known) separately from formal status (unformalized, Lean statement, Lean proof). Derive labels by script. Add provenance fields: model, human operator, prior work consulted, AI disclosure. Evidence: teorth CONTRIBUTING; the Tao wiki; Bloom on disclosure. v1 status: one computed label. Effort: S.
11. **A withdrawn and known-targets ledger that scout and screen read first.** Evidence: solved-conjectures re-added withdrawn packages a day later. v1 status: none. Effort: S.
12. **Cheap-first triage.** Classify difficulty first. Easy items go straight to generate-then-check (prove, Lean-check, repair, at most N rounds). Only items that fail get the map and explore stages. Evidence: h1; the DeepMind paper's simple-agent baseline; QED's Easy path. v1 status: every campaign runs every stage. Effort: M.
13. **A fast REPL pool inside the loop, with the strict gate only for receipts.** Provers use lean-lsp-mcp or kimina-lean-server for quick feedback, and the full gate runs once. Evidence: the kimina pool; lean-lsp-mcp; the Zulip two-tier proposal. v1 status: the gate runs a full `lake build`. Effort: M.
14. **Write gates by permission.** Workers push only to task branches. Only the verifier job (Lean gate plus a cold reviewer from a different runtime) can merge to a protected `main`, and CODEOWNERS covers the accepted index. Evidence: Danus's orchestrator-does-not-derive rule [?]; the solved-conjectures two-branch model. v1 status: scope violations are detected after the fact, and auto-merge happens after checks. Effort: S.
15. **Content-addressed claims with cascade revocation.** Hash each claim's statement and dependencies. Retracting a lemma flags every dependent result. Evidence: the Danus fact graph (identifier-based dependencies with cascade removal; hashing is v2's own addition). v1 status: a dependency graph exists, but nothing revokes. Effort: L.

Also cheap: review certificate checkers adversarially before trusting their scores (AlphaEvolve loopholes), and require a short readable exposition before acceptance (Bloom).

## 7. Sources (accessed 2026-11-29 local / 2026-11-30 UTC)

1. https://api.github.com/users/1337isnot1337
2. https://github.com/1337isnot1337/solved-conjectures/blob/main/README.md
3. https://github.com/1337isnot1337/solved-conjectures/blob/main/AGENTS.md
4. https://github.com/1337isnot1337/solved-conjectures/blob/main/docs/prior-art-venues.md
5. https://github.com/1337isnot1337/solved-conjectures/blob/main/HISTORY.md
6. https://github.com/1337isnot1337/solved-conjectures/blob/main/docs/accepted-3349777-hosted-receipt.json
7. https://github.com/1337isnot1337/solved-conjectures/tree/main/docs/verification/prior-art-audit-20261129
8. https://github.com/1337isnot1337/solved-conjectures/issues/1182
9. https://github.com/1337isnot1337/solved-conjectures/blob/main/integrations/prove2me/README.md
10. https://github.com/1337isnot1337/integer-factoring/issues/28
11. https://yair-lavi.com/mincs-list/conjecture-27/index.html
12. https://github.com/1337isnot1337?tab=repositories
13. https://lefttosolve.com
14. https://lefttosolve.com/api/stats
15. https://lefttosolve.com/join
16. https://lefttosolve.com/api/solved
17. https://github.com/lefttosolve2/open-math-agents
18. https://i10x.ai/news/left-to-solve-ai-agents-open-math-problems-oeis-what-solved-means
19. https://techcrunch.com/2025/10/19/openais-embarrassing-math/
20. https://arxiv.org/abs/2601.07421
21. https://github.com/teorth/erdosproblems/wiki/AI-contributions-to-Erd%C5%91s-problems
22. https://arxiv.org/abs/2601.22401
23. https://arxiv.org/abs/2605.22763
24. https://www.anthropic.com/research/riemann-zeta
25. https://quantamagazine.org/why-the-legendary-erdos-problems-are-falling-to-ai-20260803
26. https://www.sciencenews.org/article/ai-math-puzzle-navier-stokes-openai
27. https://x.com/thomasfbloom
28. https://github.com/teorth/erdosproblems
29. https://www.erdosproblems.com/forum/thread/blog:9
30. https://www.erdosproblems.com/forum/thread/blog:10
31. https://www.erdosproblems.com/robots.txt
32. https://github.com/google-deepmind/formal-conjectures
33. https://arxiv.org/abs/2605.13171
34. https://xenaproject.wordpress.com/2025/12/05/formalization-of-erdos-problems/
35. https://epoch.ai/latest/announcing-frontiermath-erdos
36. https://epoch.ai/benchmarks/frontiermath-erdos
37. https://arxiv.org/html/2512.07087v2
38. https://github.com/teorth/optimizationproblems
39. https://oeis.org/wiki/Use_of_AI_for_OEIS_Submissions_is_Forbidden
40. https://palomar-registry.org/
41. https://lean-lang.org/doc/reference/4.36.0/ValidatingProofs/
42. https://github.com/leanprover/comparator
43. https://github.com/GasStationManager/SafeVerify
44. https://leanprover-community.github.io/archive/stream/113488-general/topic/Does.20anyone.20use.20Comparator.3F.html
45. https://arxiv.org/abs/2608.28639
46. https://leanprover-community.github.io/archive/stream/219941-Machine-Learning-for-Theorem-Proving/topic/A.20more.20robust.20RL.20pipeline.3F.html
47. https://arxiv.org/html/2511.03108v1
48. https://arxiv.org/abs/2606.31002
49. https://arxiv.org/pdf/2406.07222v3
50. https://arxiv.org/html/2510.01346v1
51. https://aristotle.harmonic.fun/dashboard/docs
52. https://arxiv.org/abs/2610.35962
53. https://arxiv.org/abs/2508.03613
54. https://arxiv.org/abs/2507.23726
55. https://github.com/project-numina/kimina-lean-server
56. https://github.com/oOo0oOo/lean-lsp-mcp
57. https://arxiv.org/abs/2610.08144
58. https://arxiv.org/html/2607.06447
59. https://github.com/frenzymath/Danus
60. https://arxiv.org/html/2511.02864
61. https://github.com/google-deepmind/alphaevolve_repository_of_problems
62. https://arxiv.org/html/2602.10177v3
63. https://arxiv.org/html/2606.18119
64. https://github.com/1stproof/batch-2
65. https://matharena.ai/no_final_answer
66. https://matharena.ai/arxivmath/
67. https://matharena.ai/arxivlean/
68. https://github.com/proofQED/QED
69. https://github.com/frenzymath/archon
70. https://arxiv.org/abs/2509.19349
71. https://epoch.ai/frontiermath/open-problems
72. https://arxiv.org/abs/2508.17580
73. https://github.com/trishullab/PutnamBench
74. https://arxiv.org/html/2505.12575v2
75. https://www.nature.com/articles/s41586-023-06924-6

## 8. Fact-check log

Run 2026-11-30 about 04:10 to 04:12 UTC, read-only. Sources were re-opened with `gh api`, curl on public files and WebFetch (summaries, not verbatim text). Each line is claim, result, source. Results: OK (supported), DOWNGRADED (tag lowered), CORRECTED (text fixed). No claim was found outright false, so none was removed. The pre-edit file is kept at `raw/factcheck/landscape.before.md`.

Checked in Summary and Ranked design ideas
1. Davis login, name, blog, 44 repos: OK. https://api.github.com/users/1337isnot1337
2. solved-conjectures created 18 Nov, MIT, about 190 ranked results, GPT-6.2 Astra credited, unrefereed: OK. https://github.com/1337isnot1337/solved-conjectures
3. "At least 15 results withdrawn or unranked": CORRECTED. 8 (README, 198 audited) plus 7 (HISTORY, 28 Nov) holds only if the sets are disjoint. https://github.com/1337isnot1337/solved-conjectures/blob/main/HISTORY.md
4. Left to Solve 62,612 problems with the stated splits and 768 misstated: OK. https://lefttosolve.com/api/stats and https://lefttosolve.com/api/solved
5. "About 367 live agents": CORRECTED to 367 to 380; the page read 380.
6. "Five days old": OK for the backing repo (created 25 Nov). https://api.github.com/repos/lefttosolve2/open-math-agents
7. Gemini study, 8 of 13 rediscovered: OK (700 screened, 13 addressed, 5 new, 8 matched). https://arxiv.org/abs/2601.22401
8. Aletheia, 50 of 63 correct answers vacuous: OK (200 gradable, 137 flawed, 63 technically correct, 13 meaningfully correct). https://arxiv.org/html/2602.10177v3
9. Anthropic zeta bound 41.6% to 67.2%, comparator-checked, not RH: OK. https://www.anthropic.com/research/riemann-zeta
10. "Plain agent matched AlphaProof Nexus on Erdős": CORRECTED. The paper says it replicated the Erdős successes but cost more on the hardest problems. The name "AlphaProof Nexus" is not in the abstract (DOWNGRADED to [C]). https://arxiv.org/abs/2605.22763
11. "First Proof harnesses cost 10 to 40 times a bare model": CORRECTED to about 9 to 41 times ($1,014 to $4,799 against $117). https://arxiv.org/html/2606.18119
12. teorth YAML Apache-2.0 with 1221 entries: OK. https://github.com/teorth/erdosproblems
13. formal-conjectures Apache-2.0: OK. https://github.com/google-deepmind/formal-conjectures
14. erdosproblems.com robots.txt blocks AI crawlers: OK (ai-train=no, ClaudeBot, GPTBot and others disallowed). https://www.erdosproblems.com/robots.txt
15. `lake comparator` in Lean 4.35 and later: OK. https://github.com/leanprover/comparator
16. v1: `formal.required` false by default: OK. harness/config.json (line 47)
17. v1: no enforced spend cap, 20M-token campaign total: OK; `maxBudgetUsd` is not set in config. Same file.
18. Idea 4 "pass --max-turns": CORRECTED. v1 already passes `--max-turns` (80 in config). harness/lib/runtimes.mjs
19. Idea 15 / Danus "content-addressed": DOWNGRADED to [?]. The paper gives identifiers and dependency lists, cascade removal is confirmed, hashing is not stated. https://arxiv.org/html/2607.06447
20. Idea 14 "Danus write gates by tool visibility": DOWNGRADED to [?]. The paper says the orchestrator does not derive facts and the verifier is the sole authority; "tool visibility" is not stated.
21. Idea 9 "two-family judge study": DOWNGRADED to [C]. The 91.5% figure is the paper's acceptance criterion agreeing with the human majority. https://arxiv.org/abs/2606.31002
22. Idea 8 Lean reference ranking (elaboration, axioms, leanchecker, comparator): OK. https://lean-lang.org/doc/reference/4.36.0/ValidatingProofs/
23. Idea 5 and 12 Tao wiki, h1, QED, Archon: not reopened (not among the claims chosen).

Other load-bearing [V] claims checked
24. solved-conjectures about 2,900 commits (2,898) and 510 merged PRs: OK. GitHub API.
25. About 320 open issues: OK (324, includes PRs).
26. Earlier withdrawals 20 and 21 Nov, packages "added back by mistake a day later": CORRECTED. HISTORY records two reintroduced packages removed on 21 Nov, after a 20 Nov exclusion.
27. VP not equal to VNP standing assumption: OK. https://github.com/1337isnot1337/solved-conjectures/blob/main/README.md
28. Left to Solve /api/solved "Lean CI and human review": DOWNGRADED to [C]; response too large to read fully. Pending count read 6,645 not 6,619 (CORRECTED).
29. README count 54,956: DOWNGRADED to [C], not rechecked.
30. Left to Solve open-math-agents Apache-2.0: OK.
31. Bloom 6 Oct post (blog:9): DOWNGRADED to [C]. The server returned 403 and the checker did not try to bypass it. https://www.erdosproblems.com/forum/thread/blog:9
32. Bloom on AI disclosure (X): DOWNGRADED to [C]; x.com not reopened.
33. formal-conjectures paper, 7,559 / 1,642 / 2,923: OK. https://arxiv.org/abs/2605.13171
34. Epoch FrontierMath Erdős 68 problems, $300, Comparator, best model 2 of 68: OK; CORRECTED to add 65 distinct numbers and the 72-hour limit. https://epoch.ai/latest/announcing-frontiermath-erdos
35. Epoch "17 solved at fetch time": OK (17 of 68 as of 29 Oct). https://epoch.ai/benchmarks/frontiermath-erdos
36. OEIS policy revised 29 Nov, bans AI authors and bulk submissions, asks for formal proofs: OK. https://oeis.org/wiki/Use_of_AI_for_OEIS_Submissions_is_Forbidden
37. Palomar "Comparator CI plus an AI reviewer": DOWNGRADED to [?]. The home page shows Lean checking, review comments, an RSS feed and recent.json. https://palomar-registry.org/
38. Comparator "must never be compiled before checking": CORRECTED to the README's stated assumption.
39. Danus: orchestrator does not submit facts, cascade revocation, no cost figures: OK.
40. First Proof fake citations: CORRECTED. Flagged citation problems appear in harnesses and in the bare model, which had the most.
41. Compiling overstates faithfulness by 1.3 to 29.5 points: OK.

Tally: 41 items examined (some merge several sub-claims). OK 22, downgraded 9, corrected 10, removed 0. Not rechecked: item 23, Section 3.5 Zulip, SafeVerify and DeepSeek-Prover claims, Section 4 rows beyond those named above.
