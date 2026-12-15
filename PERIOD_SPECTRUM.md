# Exactly which savings occur near the least expanded bit count?

Use [the paired QR Model 2 grammars](README.md) with the same
Unicode text, raw payload and correction level in each comparison.
Fix the count widths. A strict spelling must exist. Choose a
minimum-price expanded spelling that uses an incompatible Hanzi
cell, and let t ≥ 1 be its extra Byte bytes. Let X and Y be the
strict and expanded minima. Let P be the [least Y at t](PERIOD.md).

**If Y ≤ P + 18, the saving X−Y is at most 164 bits at versions
1–9 and at most 220 bits at both wider groups.** Both ceilings
are attained. Equivalently, a larger saving requires **Y ≥ P + 19**.
The threshold is a necessary condition. This result does not say
that larger savings are attained exactly at P + 19.

Only **P, P + 8, P + 11 and P + 16** can occur in this range.
See the [equality](PERIOD_FIT.md) and [second-price](PERIOD_TIER.md)
results for the first two cases. The tables below give all possible
X−Y at the other two prices. A dash means there is no such optimum.
For a version or bit capacity, discard any overflows.

## At Y = P + 11

| t | 1–9 | 10–26 | 27–40 |
|---|---|---|---|
| 1 | — | — | — |
| 2, 3 | 23 | — | — |
| 4 | 23, 116 | 156 | 156 |
| 5 | 23, 47, 140 | 5, 188 | 3, 188 |
| 6, 9, 12, … | 23, 140 | 5, 188 | 3, 188 |
| 7, 10, 13, … | 23, 140 | 188 | 188 |
| 8, 11, 14, … | 23, 47, 140, 164 | 5, 188, 220 | 3, 188, 220 |

## At Y = P + 16

| t | 1–9 | 10–26 | 27–40 |
|---|---|---|---|
| 1 | 2, 50, 74, 98 | 72, 104, 136 | 70, 102, 134 |
| 2 | 2, 26, 50, 74, 98, 119, 122 | 104, 136, 154, 168 | 102, 134, 156, 166 |
| 5, 8, 11, … | 26, 50, 74, 98, 122, 143, 146 | 104, 136, 168, 186, 200 | 102, 134, 166, 188, 198 |
| Remaining t ≥ 3 | 26, 74, 98, 122 | 104, 136, 168 | 102, 134, 166 |

## Proof

Use the [complete contact lists](PERIOD_STRICT.md) through
18 bits over P. The search uses the expanded price before
applying any strict-price tests, so even a very expensive strict
plan is covered. The inverse traversal, implicit check and first
ASCII rotation test already cover this range. There is no reverse
contact. The only forward crossings end on singleton page 13.
They cannot afford a new declared group to recover alignment.

The aligned paths start on 26 and end in Byte. Every final page
except 29 is single-byte. A 29 ending has retained count k = 2
or 3 and retained excess δ ≥ 11. Even one additional two-byte
word raises the excess by eight bits by the residue calculation,
to at least 19. A native body with its own header is too costly.
Thus every positive extra-byte count outside the interval comes
from the initial UTF-8 prefix. An undeclared Latin-1 start needs
at least 20 bits. A neutral segment within 18 bits can only be a
single narrow Numeric digit. The segment must be external. Its
digit can be attached to the adjacent Byte segment at eight bits
instead of 18, contradicting optimality.

Four narrow paths finish with 桎亥, encoded in Byte on 29 as
E8E4 BAA5. Their retained k is 3. Replacing that run with
ordinary Hanzi on 29 saves exactly two bits. No high suffix
or ASCII byte fits because at most seven bits remain. Any
UTF-8 prefix is retained under the same opening. These four
paths cannot minimize Y. This removes the apparent 71-bit
saving at P + 11, among other possibilities.

| Width | Crossings | Discarded | δ = 0 | δ = 3 | δ = 8 | δ = 11 | δ = 16 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1–9 | 112 | 4 | 2 | 1 | 5 | 41 | 39 |
| Each wider group | 32 | 0 | 2 | 0 | 5 | 31 | 31 |

The remaining paths have k from 1 to 5. Price the strict core
words at x by whole segments and the displayed expanded labels at
y. Write a, b, c for the numbers of two-, three- and four-byte
prefix words, s for the number of additional singletons at both
ends together, and h for the indicator of a high suffix singleton.
Let H be 24, 32 or 32 at the three widths. Then

    t = k + a + 2b + 3c
    Y = y + 8(2a + 3b + 4c + s)
    X − Y = x − y + H([t > k] + h).

Indeed the aligned prefix is forced word by word at maximal UTF-8
length, and high words need 26. The strict core starts on 24.
The aligned suffix consists only of singletons in either grammar.
Any high suffix requires a new opening after the final strict
word on 26, and it can all use the expanded last page. ASCII can
attach to adjacent Byte runs. Up to two ASCII digits cost less
in Byte than with their own neutral header. These arguments give
both a lower bound for the chosen optimal strict plan and a
matching upper bound by copying the exteriors onto the cheapest
strict spelling of the displayed words.

The two prices P(t) and P(k) differ by a multiple of eight.
Consequently Y−P(t) equals δ modulo eight. This excludes +17
and +18. For +11 and +16, at most 48 score points plus the
16-point maximum residue difference are available outside.
Thus 2a+b ≤ 8. Enumerate this triangle, infer c from t, then
s from Y, and try both indicators when s ≥ 1. Check s ≥ 0
and 8s ≤ Y−P(t)−δ. Discard a negative difference X−Y. The
result gives exactly the displayed sets. For t > 21 every
possible c is positive since k+a+2b ≤ 21. Increasing t by three
increments c by one without changing any other constraint.

## Attainment and actual version changes

For every entry the [checker](period_spectrum.py) finds a core
already at the desired excess. It prefixes forced four-byte
scalars and at most one forced two- or three-byte word. It
independently enumerates whole-segment prices and checks the
optimizer's mark and t. All 433 possibilities through t = 24
are witnessed. The last three values have nonempty forced
prefixes. Adding one more forced four-byte scalar then costs
32 bits on both sides and introduces no new core factorizations.

| Level | t | Excess | Strict → expanded bits | Versions | Grid saving |
|---|---:|---:|---:|---:|---:|
| H | 1 | 16 | [296](out/period-spectrum/16-1-H-strict.png) → [198](out/period-spectrum/16-1-H-expanded.png) | 5 → 3 | 38.6% |
| Q | 5 | 16 | 392 → 246 | 5 → 3 | 38.6% |
| Q | 95 | 11 | [1,447](out/period-spectrum/11-95-Q-strict.png) → [1,227](out/period-spectrum/11-95-Q-expanded.png) | 12 → 10 | 23.1% |
| H | 71 | 11 | 1,191 → 971 | 12 → 10 | 23.1% |
| L | 1,061 | 11 | 11,753 → 11,533 | 28 → 27 | 6.1% |

Run `python3 period_strict.py` to generate the contact lists or
use the lists in the private archive, then run
`python3 period_spectrum.py`. See the [replay](out/replay-period-spectrum.txt)
for eight pairs checked with both readers. Area excludes the quiet
zone. Historical priority remains unverified.
