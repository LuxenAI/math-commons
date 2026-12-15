# Metrics

Headline: **tokens per verified result** (lower is better). all input (uncached, cache-write, cache-read) plus output tokens reported by the runtimes, over every counted run, divided by runs labelled verified.

| Track | Runs | Verified | Refuted | Unverified | Tokens | Tokens per verified result | Solve rate | Cache-read share | CLI-reported USD |
|---|---|---|---|---|---|---|---|---|---|
| benchmark | 3 | 3 | 0 | 0 | 932,066 | **310,689** | 100% | 80% | $0.22 (1 step) |
| open | 7 | 1 | 0 | 6 | 15,968,532 | **15,968,532** | 14% | 86% | $9.67 (20 steps) |
| all | 10 | 4 | 0 | 6 | 16,900,598 | **4,225,150** | 40% | 85% | $9.88 (21 steps) |

2 run(s) include a step with no reported usage (manual steps); their tokens are undercounted.

## Runs

| Problem | Run | Track | Label | Tokens | Why not verified |
|---|---|---|---|---|---|
| abundancy-3 | [20261130-042525-7802](../runs/abundancy-3/20261130-042525-7802/RESULT.md) | benchmark | verified | 384,735 |  |
| brenti-derangement-tn3 | [20261215-070105-b265](../runs/brenti-derangement-tn3/20261215-070105-b265/RESULT.md) | open | unverified | 636,774 | parked at screen: screen did not finish (over-budget); no Lean gate receipt; review missing; a step ran over budget |
| brenti-derangement-tn3 | [20261215-070438-74a0](../runs/brenti-derangement-tn3/20261215-070438-74a0/RESULT.md) | open | unverified | 5,448,869 | parked at attack: attack did not finish (over-budget: claude stopped at 2517286 tokens, over the 2500000-token budget); no Lean gate receipt; review missing; a step ran over budget |
| brenti-derangement-tn3 | [20261215-080800-f44a](../runs/brenti-derangement-tn3/20261215-080800-f44a/RESULT.md) | open | unverified | 295,551 | parked at screen: screen verdict uncertain: I found no source that proves or refutes total nonnegativity of order 3 for the derangement–excedance triangle d. The nearby literature has moved, though. A 2026 preprint, Jianxi Mao's "Eulerian triangle is totally positive of order 3" (arXiv 2608.29224, found only through search snippets), claims that every admissible minor of order at most 3 of the Eulerian triangle E is strictly positive. It credits GPT-5.6 Sol and Rethlas for computer assistance. If that holds, Brenti's order-3 conjectures for E, which the problem gives as its motivation, are already covered. That would remove most of the "why it matters" argument. It would not settle the d-statement, because E = P·d does not imply total nonnegativity of d. Mao's route to E is unknown to me, since I could not read the paper. It may go through d or a similar factorization, and it may prove d TN3 along the way. I could not fetch arXiv full texts (the proxy refused the connections), so I could not check whether Mao treats d, or whether E = P·d appears there. I found no entry for d in a tracker, MathOverflow, or Zenodo, and found no source calling d's order-3 conjecture open or resolved. The problem is well posed and nontrivial. The recurrence matches OEIS A046739 and the stated rows. As a check I computed all 132,496 3×3 minors for rows and columns 0..13 using the stated recurrence. None was negative, so there is no small counterexample. Treat this as uncertain, leaning eligible. First read Mao's paper to see whether it proves TN3 for d. If it does, the status is known. Order 2 for d is known (Gu–Wang).; no Lean gate receipt; review missing |
| brenti-monotone-2 | [20261215-070105-0a82](../runs/brenti-monotone-2/20261215-070105-0a82/RESULT.md) | open | verified | 1,418,152 |  |
| brenti-monotone-3 | [20261215-071239-647a](../runs/brenti-monotone-3/20261215-071239-647a/RESULT.md) | open | unverified | 3,652,603 | Lean gate missing; a step ran over budget |
| brenti-order5 | [20261215-073521-c4e1](../runs/brenti-order5/20261215-073521-c4e1/RESULT.md) | open | unverified | 1,795,026 | Lean gate missing; review fail |
| brenti-order5 | [20261215-081123-41c0](../runs/brenti-order5/20261215-081123-41c0/RESULT.md) | open | unverified | 2,721,557 | parked at attack: attack did not finish (over-budget: claude stopped at 2537788 tokens, over the 2500000-token budget); no Lean gate receipt; review missing; a step ran over budget |
| frobenius-6-9-20 | [20261130-042510-4340](../runs/frobenius-6-9-20/20261130-042510-4340/RESULT.md) | benchmark | verified | 294,471 |  |
| frobenius-6-9-20 | [20261130-045646-6c56](../runs/frobenius-6-9-20/20261130-045646-6c56/RESULT.md) | benchmark | verified | 252,860 |  |
