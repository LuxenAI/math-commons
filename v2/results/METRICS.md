# Metrics

Headline: **tokens per verified result** (lower is better). all input (uncached, cache-write, cache-read) plus output tokens reported by the runtimes, over every counted run, divided by runs labelled verified.

| Track | Runs | Verified | Refuted | Unverified | Tokens | Tokens per verified result | Solve rate | Cache-read share | CLI-reported USD |
|---|---|---|---|---|---|---|---|---|---|
| benchmark | 3 | 3 | 0 | 0 | 932,066 | **310,689** | 100% | 80% | $0.22 (1 step) |
| open | 3 | 1 | 0 | 2 | 4,986,509 | **4,986,509** | 33% | 81% | $3.58 (7 steps) |
| all | 6 | 4 | 0 | 2 | 5,918,575 | **1,479,644** | 67% | 81% | $3.79 (8 steps) |

2 run(s) include a step with no reported usage (manual steps); their tokens are undercounted.

## Runs

| Problem | Run | Track | Label | Tokens | Why not verified |
|---|---|---|---|---|---|
| abundancy-3 | [20261130-042525-7802](../runs/abundancy-3/20261130-042525-7802/RESULT.md) | benchmark | verified | 384,735 |  |
| brenti-derangement-tn3 | [20261215-070105-b265](../runs/brenti-derangement-tn3/20261215-070105-b265/RESULT.md) | open | unverified | 636,774 | parked at screen: screen did not finish (over-budget); no Lean gate receipt; review missing; a step ran over budget |
| brenti-derangement-tn3 | [20261215-070438-74a0](../runs/brenti-derangement-tn3/20261215-070438-74a0/RESULT.md) | open | unverified | 2,931,583 | parked at attack: attack did not finish (over-budget: claude stopped at 2677537 tokens, over the 2500000-token budget); no Lean gate receipt; review missing; a step ran over budget |
| brenti-monotone-2 | [20261215-070105-0a82](../runs/brenti-monotone-2/20261215-070105-0a82/RESULT.md) | open | verified | 1,418,152 |  |
| frobenius-6-9-20 | [20261130-042510-4340](../runs/frobenius-6-9-20/20261130-042510-4340/RESULT.md) | benchmark | verified | 294,471 |  |
| frobenius-6-9-20 | [20261130-045646-6c56](../runs/frobenius-6-9-20/20261130-045646-6c56/RESULT.md) | benchmark | verified | 252,860 |  |
