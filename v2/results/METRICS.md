# Metrics

Headline: **tokens per verified result** (lower is better). all input (uncached, cache-write, cache-read) plus output tokens reported by the runtimes, over every counted run, divided by runs labelled verified.

| Track | Runs | Verified | Refuted | Unverified | Tokens | Tokens per verified result | Solve rate | Cache-read share | CLI-reported USD |
|---|---|---|---|---|---|---|---|---|---|
| benchmark | 3 | 3 | 0 | 0 | 932,066 | **310,689** | 100% | 80% | $0.22 (1 step) |
| open | 1 | 0 | 0 | 1 | 636,774 | **n/a** | 0% | 51% | $0.52 (1 step) |
| all | 4 | 3 | 0 | 1 | 1,568,840 | **522,947** | 75% | 68% | $0.74 (2 steps) |

2 run(s) include a step with no reported usage (manual steps); their tokens are undercounted.

## Runs

| Problem | Run | Track | Label | Tokens | Why not verified |
|---|---|---|---|---|---|
| abundancy-3 | [20261130-042525-7802](../runs/abundancy-3/20261130-042525-7802/RESULT.md) | benchmark | verified | 384,735 |  |
| brenti-derangement-tn3 | [20261215-070105-b265](../runs/brenti-derangement-tn3/20261215-070105-b265/RESULT.md) | open | unverified | 636,774 | parked at screen: screen did not finish (over-budget); no Lean gate receipt; review missing; a step ran over budget |
| frobenius-6-9-20 | [20261130-042510-4340](../runs/frobenius-6-9-20/20261130-042510-4340/RESULT.md) | benchmark | verified | 294,471 |  |
| frobenius-6-9-20 | [20261130-045646-6c56](../runs/frobenius-6-9-20/20261130-045646-6c56/RESULT.md) | benchmark | verified | 252,860 |  |
