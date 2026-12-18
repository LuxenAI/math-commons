# Exact limits for a one-version reduction

In the [paired QR Model 2 grammars](README.md), require the strict
minimum version to be v+1 and the expanded minimum version to be v.
Hold text, raw bytes and error-correction level fixed. At the expanded
width require a minimum-bit spelling with an incompatible Hanzi cell.
As in the [periodic bound](PERIOD.md), let t ≥ 1 count its extra
Byte-mode bytes. The following gives the **maximum possible t** for
each of the 156 choices of v and level.

Let C be the data capacity of version v at that level, B = 182, 208
or 210 at its widths and D = C−B.

* If D is negative there is no such input. This covers all of version 1
  and levels Q and H of version 2 as the smaller symbol.
* Otherwise write D = 32q+r, with 0 ≤ r < 32.
  The maximum is **3q + 1 + [r ≥ 16] + [r ≥ 24]**, where each bracket
  is 1 if true and 0 otherwise.
* The one exception is **7-H to 6-H**, where the maximum is **27**
  in place of 28.

This is an upper bound over all inputs with these requirements.
The 150 positive maxima are attained. Each pair is a different
comparison. No transformation of the input within a pair is allowed.

## Proof

Inverting [the least expanded price](PERIOD.md) gives the formula
immediately as an upper bound. For 149 pairs use its single-dot
construction at the last admissible t. The [driver](period_step.py)
checks that it first fits version v at price P, and that the strict
spelling first fits v+1. The optimizer selects the proper widths at
each version, including a fresh price computation across 9/10 and
26/27. Both readers verify the rendered symbols.

For the remaining pair the capacities are 480 and 528 bits. At
t = 28, P = 470. From [the first three prices](PERIOD_JOINT.md)
the optimum must be 470 or 478, since the third price 481 misses by
one bit. At both of these prices the strict cost is at least 74 bits
higher by the [equality](PERIOD_FIT.md) and [second-price](PERIOD_TIER.md)
proofs. Both exceed 528. At t = 27 use the narrow construction with
P = 462 and prices X = P + 34, Y = P + 11. This gives
[496 bits at 7-H](out/period-step/7-H-strict.png) and
[473 at 6-H](out/period-step/7-H-expanded.png). The grid shrinks
from 45×45 to 41×41, saving 344 modules.

## Selected examples

| Versions | Level | t | Strict bits | Expanded bits | Expanded capacity |
|---|---|---:|---:|---:|---:|
| 3 to 2 | L | 9 | 344 | 270 | 272 |
| 3 to 2 | M | 4 | 288 | 214 | 224 |
| 4 to 3 | H | 3 | 280 | 206 | 208 |
| 7 to 6 | H | 27 | 496 | 473 | 480 |
| 27 to 26 | L | 1,009 | 11,064 | 10,960 | 10,960 |
| 27 to 26 | M | 778 | 8,600 | 8,496 | 8,496 |

For instance the first two rows each save 216 of 841 modules,
**25.7%**, excluding the quiet zone. See the
[full table](out/period-step/steps.csv) and [render checks](out/replay-period-step.txt).
Run `python3 period_step.py` after [setup](README.md). The C++ reader
checks the exact raw bytes and both readers check Unicode and level.
Historical priority has not been established.
