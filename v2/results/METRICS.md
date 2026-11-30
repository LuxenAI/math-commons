# Metrics

Headline: **tokens per verified result** (lower is better). all input (uncached, cache-write, cache-read) plus output tokens reported by the runtimes, over every counted run, divided by runs labelled verified.

| Track | Runs | Verified | Refuted | Unverified | Tokens | Tokens per verified result | Solve rate | Cache-read share | CLI-reported USD |
|---|---|---|---|---|---|---|---|---|---|
| benchmark | 2 | 2 | 0 | 0 | 679,206 | **339,603** | 100% | 81% | n/a |
| open | 0 | 0 | 0 | 0 | 0 | **n/a** | n/a | n/a | n/a |
| all | 2 | 2 | 0 | 0 | 679,206 | **339,603** | 100% | 81% | n/a |

2 run(s) include a step with no reported usage (manual steps); their tokens are undercounted.

## Runs

| Problem | Run | Track | Label | Tokens | Why not verified |
|---|---|---|---|---|---|
| abundancy-3 | [20261130-042525-7802](../runs/abundancy-3/20261130-042525-7802/RESULT.md) | benchmark | verified | 384,735 |  |
| frobenius-6-9-20 | [20261130-042510-4340](../runs/frobenius-6-9-20/20261130-042510-4340/RESULT.md) | benchmark | verified | 294,471 |  |
