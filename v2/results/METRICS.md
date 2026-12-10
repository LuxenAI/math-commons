# Metrics

Headline: **tokens per verified result** (lower is better). all input (uncached, cache-write, cache-read) plus output tokens reported by the runtimes, over every counted run (failed and unfinished runs included), divided by runs labelled verified.

| Track | Runs | Verified | Strictly verified | Refuted | Unverified | Incomplete | Tokens | Tokens per verified result | Tokens per strictly verified result | Solve rate | Cache-read share | CLI-reported USD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| benchmark | 15 | 11 | 0 | 0 | 2 | 2 | 2,273,635 | **≥ 206,694** | n/a | 73% | 75% | $4.80 (13 steps) |
| open | 3 | 0 | 0 | 0 | 3 | 0 | 2,261,933 | **n/a** | n/a | 0% | 90% | $0.32 (1 step) |
| all | 18 | 11 | 0 | 0 | 5 | 2 | 4,535,568 | **≥ 412,324** | n/a | 61% | 82% | $5.12 (14 steps) |

## By tag

| Tag | Runs | Verified | Strictly verified | Refuted | Unverified | Incomplete | Tokens | Tokens per verified result | Tokens per strictly verified result | Solve rate |
|---|---|---|---|---|---|---|---|---|---|---|
| r1-baseline | 4 | 3 | 0 | 0 | 1 | 0 | 1,393,090 | **≥ 464,363** | n/a | 75% |
| r2-closed | 3 | 2 | 0 | 0 | 1 | 0 | 298,483 | **≥ 149,242** | n/a | 67% |
| r3-open | 1 | 0 | 0 | 0 | 1 | 0 | 1,247,428 | **n/a** | n/a | 0% |
| r3-sig-control | 3 | 2 | 0 | 0 | 1 | 0 | 405,042 | **≥ 202,521** | n/a | 67% |
| r3-sig-lessons | 3 | 1 | 0 | 0 | 0 | 2 | 259,459 | **≥ 259,459** | n/a | 33% |

Strictly verified: labelled under a policy that required a different runtime, reviewed from a different runtime, and no same-runtime, declared-runtime or every-claim-cited note (a run labelled before the policy was recorded does not count).

8 verified run(s) were labelled with a same-runtime review allowed (`--allow-same-runtime`).

## Machine checks on verified runs

| Track | Verified | Certificates checked | Lean passed | Either or both | Answer only | Incomplete certificates |
|---|---|---|---|---|---|---|
| benchmark | 11 | 4 | 3 | 7 | 4 | 0 |
| open | 0 | 0 | 0 | 0 | 0 | 0 |

These counts describe stored receipts. They preserve historical labels. A certificate checks its stated claim only. Answer only means the commitment matched without a certificate or a passing Lean gate. Reviewer independence is counted separately.

15 run(s), 10 of them verified, include a step with no reported usage (a manual step, or a runtime step stopped before it reported usage); their tokens are undercounted, so the per-result figures are lower bounds (≥). Fully metered runs only: 2,514,793 tokens, 1 verified, 2,514,793 tokens per verified result.

2 run(s) are unfinished (running, waiting on a manual step, or abandoned): their tokens count and they stay in the solve-rate denominator, but none counts as verified.

## Runs

| Problem | Run | Track | Tag | Label | Tokens | Minutes | Lessons in packets | Why not verified / notes |
|---|---|---|---|---|---|---|---|---|
| abundancy-3 | [20261130-042525-7802](../runs/abundancy-3/20261130-042525-7802/RESULT.md) | benchmark |  | verified (not strict) | 384,735 (+1 manual) | 15 | 0 |  |
| degree-sensitivity-c37 | [20261207-055536-c98f](../runs/degree-sensitivity-c37/20261207-055536-c98f/RESULT.md) | open | r3-open | unverified | 1,247,428 | 25 | 13 | parked at attack: attack did not finish (timeout: claude timed out after 1500000 ms); review missing |
| fc-erdos-1080 | [20261207-052943-ef3e](../runs/fc-erdos-1080/20261207-052943-ef3e/RESULT.md) | benchmark | r2-closed | verified (not strict) | 152,028 (+1 manual) | 23 | 8 | review came from the same runtime (allowed by policy for this label); boolean answer: the commitment check alone has a 50% guess rate |
| fc-erdos-24 | [20261207-052942-0e4d](../runs/fc-erdos-24/20261207-052942-0e4d/RESULT.md) | benchmark | r2-closed | unverified | 49,143 (+3 manual) | 17 | 8 | certificate check-n1: error; review came from the same runtime (allowed by policy for this label); boolean answer: the commitment check alone has a 50% guess rate; 1 of 4 claims are cited, not proved here |
| fc-erdos-240 | [20261207-052944-1ef4](../runs/fc-erdos-240/20261207-052944-1ef4/RESULT.md) | benchmark | r2-closed | verified (not strict) | 97,312 (+1 manual) | 14 | 8 | review came from the same runtime (allowed by policy for this label); boolean answer: the commitment check alone has a 50% guess rate; 1 of 5 claims are cited, not proved here |
| fc-erdos-307 | [20261207-050656-4b5e](../runs/fc-erdos-307/20261207-050656-4b5e/RESULT.md) | open | r1-baseline | unverified | 1,014,505 | 30 | 0 | parked at attack: attack did not finish (timeout: claude timed out after 1680000 ms); review missing |
| fc-erdos-473 | [20261207-050650-34eb](../runs/fc-erdos-473/20261207-050650-34eb/RESULT.md) | benchmark | r1-baseline | verified (not strict) | 198,255 (+2 manual) | 20 | 0 | review came from the same runtime (allowed by policy for this label); boolean answer: the commitment check alone has a 50% guess rate |
| fc-erdos-540 | [20261207-050654-1e96](../runs/fc-erdos-540/20261207-050654-1e96/RESULT.md) | benchmark | r1-baseline | verified (not strict) | 65,337 (+1 manual) | 11 | 0 | review came from the same runtime (allowed by policy for this label); boolean answer: the commitment check alone has a 50% guess rate |
| fc-erdos-823 | [20261207-050652-55ae](../runs/fc-erdos-823/20261207-050652-55ae/RESULT.md) | benchmark | r1-baseline | verified (not strict) | 114,993 (+1 manual) | 11 | 0 | review came from the same runtime (allowed by policy for this label); boolean answer: the commitment check alone has a 50% guess rate |
| frobenius-6-9-20 | [20261130-042510-4340](../runs/frobenius-6-9-20/20261130-042510-4340/RESULT.md) | benchmark |  | verified (not strict) | 294,471 (+1 manual) | 15 | 0 |  |
| frobenius-6-9-20 | [20261130-045646-6c56](../runs/frobenius-6-9-20/20261130-045646-6c56/RESULT.md) | benchmark |  | verified (not strict) | 252,860 | 2 | 0 |  |
| sig-u-discrete-chebyshev-6-14 | [20261207-055617-9218](../runs/sig-u-discrete-chebyshev-6-14/20261207-055617-9218/RESULT.md) | benchmark | r3-sig-lessons | verified (not strict) | 70,774 (+2 manual) | 6 | 17 | review came from the same runtime (allowed by policy for this label) |
| sig-u-gallai-trees-9 | [20261207-055618-b3c3](../runs/sig-u-gallai-trees-9/20261207-055618-b3c3/RESULT.md) | benchmark | r3-sig-control | verified (not strict) | 284,446 (+2 manual) | 25 | 4 | review came from the same runtime (allowed by policy for this label); 1 of 7 claims are cited, not proved here |
| sig-u-goodman-k10-extremal | [20261207-055619-2385](../runs/sig-u-goodman-k10-extremal/20261207-055619-2385/state.json) | benchmark | r3-sig-lessons | incomplete | 88,528 (+1 manual) | n/a | 18 | unfinished: running at verify, waiting on a manual review |
| sig-u-kneser-z60-deficient | [20261207-055620-5df7](../runs/sig-u-kneser-z60-deficient/20261207-055620-5df7/RESULT.md) | benchmark | r3-sig-control | unverified | 70,147 (+2 manual) | 28 | 3 | review fail; review came from the same runtime (allowed by policy for this label); 1 of 3 claims are cited, not proved here |
| sig-u-lym-divisor-weight | [20261207-055621-261c](../runs/sig-u-lym-divisor-weight/20261207-055621-261c/state.json) | benchmark | r3-sig-lessons | incomplete | 100,157 (+1 manual) | n/a | 18 | unfinished: running at verify, waiting on a manual review |
| sig-u-rsk-involution-shapes | [20261207-055622-62ea](../runs/sig-u-rsk-involution-shapes/20261207-055622-62ea/RESULT.md) | benchmark | r3-sig-control | verified (not strict) | 50,449 (+2 manual) | 13 | 3 | review came from the same runtime (allowed by policy for this label); 4 of 6 claims are cited, not proved here |
| ternary-legendre-119-275 | [20261210-010912-c549](../runs/ternary-legendre-119-275/20261210-010912-c549/RESULT.md) | open |  | unverified | 0 (+3 manual) | 3 | 10 | certificate pairs: not-independent; review skipped; full resolution not confirmed by review |
