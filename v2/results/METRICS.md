# Metrics

Headline: **tokens per verified result** (lower is better). all input (uncached, cache-write, cache-read) plus output tokens reported by the runtimes, over every counted run, divided by runs labelled verified.

| Track | Runs | Verified | Refuted | Unverified | Tokens | Tokens per verified result | Solve rate | Cache-read share | CLI-reported USD |
|---|---|---|---|---|---|---|---|---|---|
| benchmark | 6 | 6 | 0 | 0 | 1,310,651 | **218,442** | 100% | 77% | $1.15 (4 steps) |
| open | 0 | 0 | 0 | 0 | 0 | **n/a** | n/a | n/a | n/a |
| all | 6 | 6 | 0 | 0 | 1,310,651 | **218,442** | 100% | 77% | $1.15 (4 steps) |

3 verified run(s) were labelled with a same-runtime review allowed (`--allow-same-runtime`).

5 run(s) include a step with no reported usage (manual steps); their tokens are undercounted.

## Runs

| Problem | Run | Track | Tag | Label | Tokens | Minutes | Lessons in packets | Why not verified / notes |
|---|---|---|---|---|---|---|---|---|
| abundancy-3 | [20261130-042525-7802](../runs/abundancy-3/20261130-042525-7802/RESULT.md) | benchmark |  | verified | 384,735 (+1 manual) | 15 | 0 |  |
| fc-erdos-473 | [20261207-050650-34eb](../runs/fc-erdos-473/20261207-050650-34eb/RESULT.md) | benchmark |  | verified | 198,255 (+2 manual) | 20 | 0 | review came from the same runtime (allowed by policy for this label); boolean answer: the commitment check alone has a 50% guess rate |
| fc-erdos-540 | [20261207-050654-1e96](../runs/fc-erdos-540/20261207-050654-1e96/RESULT.md) | benchmark |  | verified | 65,337 (+1 manual) | 11 | 0 | review came from the same runtime (allowed by policy for this label); boolean answer: the commitment check alone has a 50% guess rate |
| fc-erdos-823 | [20261207-050652-55ae](../runs/fc-erdos-823/20261207-050652-55ae/RESULT.md) | benchmark |  | verified | 114,993 (+1 manual) | 11 | 0 | review came from the same runtime (allowed by policy for this label); boolean answer: the commitment check alone has a 50% guess rate |
| frobenius-6-9-20 | [20261130-042510-4340](../runs/frobenius-6-9-20/20261130-042510-4340/RESULT.md) | benchmark |  | verified | 294,471 (+1 manual) | 15 | 0 |  |
| frobenius-6-9-20 | [20261130-045646-6c56](../runs/frobenius-6-9-20/20261130-045646-6c56/RESULT.md) | benchmark |  | verified | 252,860 | 2 | 0 |  |
