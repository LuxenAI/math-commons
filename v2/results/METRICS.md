# Metrics

Headline: **tokens per verified result** (lower is better). all input (uncached, cache-write, cache-read) plus output tokens reported by the runtimes, over every counted run, divided by runs labelled verified.

| Track | Runs | Verified | Refuted | Unverified | Tokens | Tokens per verified result | Solve rate | Cache-read share | CLI-reported USD |
|---|---|---|---|---|---|---|---|---|---|
| benchmark | 11 | 10 | 0 | 1 | 1,730,357 | **173,036** | 91% | 73% | $3.38 (9 steps) |
| open | 1 | 0 | 0 | 1 | 1,014,505 | **n/a** | 0% | 83% | $0.32 (1 step) |
| all | 12 | 10 | 0 | 2 | 2,744,862 | **274,486** | 83% | 77% | $3.70 (10 steps) |

## By tag

| Tag | Runs | Verified | Refuted | Unverified | Tokens | Tokens per verified result | Solve rate |
|---|---|---|---|---|---|---|---|
| r1-baseline | 4 | 3 | 0 | 1 | 1,393,090 | **464,363** | 75% |
| r2-closed | 3 | 2 | 0 | 1 | 298,483 | **149,242** | 67% |
| r3-sig-control | 1 | 1 | 0 | 0 | 50,449 | **50,449** | 100% |
| r3-sig-lessons | 1 | 1 | 0 | 0 | 70,774 | **70,774** | 100% |

7 verified run(s) were labelled with a same-runtime review allowed (`--allow-same-runtime`).

10 run(s) include a step with no reported usage (manual steps); their tokens are undercounted.

## Runs

| Problem | Run | Track | Tag | Label | Tokens | Minutes | Lessons in packets | Why not verified / notes |
|---|---|---|---|---|---|---|---|---|
| abundancy-3 | [20261130-042525-7802](../runs/abundancy-3/20261130-042525-7802/RESULT.md) | benchmark |  | verified | 384,735 (+1 manual) | 15 | 0 |  |
| fc-erdos-1080 | [20261207-052943-ef3e](../runs/fc-erdos-1080/20261207-052943-ef3e/RESULT.md) | benchmark | r2-closed | verified | 152,028 (+1 manual) | 23 | 8 | review came from the same runtime (allowed by policy for this label); boolean answer: the commitment check alone has a 50% guess rate |
| fc-erdos-24 | [20261207-052942-0e4d](../runs/fc-erdos-24/20261207-052942-0e4d/RESULT.md) | benchmark | r2-closed | unverified | 49,143 (+3 manual) | 17 | 8 | certificate check-n1: error; review came from the same runtime (allowed by policy for this label); boolean answer: the commitment check alone has a 50% guess rate; 1 of 4 claims are cited, not proved here |
| fc-erdos-240 | [20261207-052944-1ef4](../runs/fc-erdos-240/20261207-052944-1ef4/RESULT.md) | benchmark | r2-closed | verified | 97,312 (+1 manual) | 14 | 8 | review came from the same runtime (allowed by policy for this label); boolean answer: the commitment check alone has a 50% guess rate; 1 of 5 claims are cited, not proved here |
| fc-erdos-307 | [20261207-050656-4b5e](../runs/fc-erdos-307/20261207-050656-4b5e/RESULT.md) | open | r1-baseline | unverified | 1,014,505 | 30 | 0 | parked at attack: attack did not finish (timeout: claude timed out after 1680000 ms); review missing |
| fc-erdos-473 | [20261207-050650-34eb](../runs/fc-erdos-473/20261207-050650-34eb/RESULT.md) | benchmark | r1-baseline | verified | 198,255 (+2 manual) | 20 | 0 | review came from the same runtime (allowed by policy for this label); boolean answer: the commitment check alone has a 50% guess rate |
| fc-erdos-540 | [20261207-050654-1e96](../runs/fc-erdos-540/20261207-050654-1e96/RESULT.md) | benchmark | r1-baseline | verified | 65,337 (+1 manual) | 11 | 0 | review came from the same runtime (allowed by policy for this label); boolean answer: the commitment check alone has a 50% guess rate |
| fc-erdos-823 | [20261207-050652-55ae](../runs/fc-erdos-823/20261207-050652-55ae/RESULT.md) | benchmark | r1-baseline | verified | 114,993 (+1 manual) | 11 | 0 | review came from the same runtime (allowed by policy for this label); boolean answer: the commitment check alone has a 50% guess rate |
| frobenius-6-9-20 | [20261130-042510-4340](../runs/frobenius-6-9-20/20261130-042510-4340/RESULT.md) | benchmark |  | verified | 294,471 (+1 manual) | 15 | 0 |  |
| frobenius-6-9-20 | [20261130-045646-6c56](../runs/frobenius-6-9-20/20261130-045646-6c56/RESULT.md) | benchmark |  | verified | 252,860 | 2 | 0 |  |
| sig-u-discrete-chebyshev-6-14 | [20261207-055617-9218](../runs/sig-u-discrete-chebyshev-6-14/20261207-055617-9218/RESULT.md) | benchmark | r3-sig-lessons | verified | 70,774 (+2 manual) | 6 | 17 | review came from the same runtime (allowed by policy for this label) |
| sig-u-rsk-involution-shapes | [20261207-055622-62ea](../runs/sig-u-rsk-involution-shapes/20261207-055622-62ea/RESULT.md) | benchmark | r3-sig-control | verified | 50,449 (+2 manual) | 13 | 3 | review came from the same runtime (allowed by policy for this label); 4 of 6 claims are cited, not proved here |
