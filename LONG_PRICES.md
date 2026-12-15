# Sharp bounds across the Model 2 header changes

Fix text, payload and error correction as in README.md. Let X be the
optimal base price with version 27–40 widths. Use Y₀ and Y₁ for the
expanded prices at widths 1–9 and 10–26, respectively. As in STAIRCASE.md,
these numerical prices relax count overflow, and every fitting price is
checked again in its actual band.

For **X ≥ 1,265**, set n = ceil((X+16)/40). Then

    Y₀ ≥ 8n + 113
    Y₁ ≥ 8n + 139.

Both constants and every price step are sharp. This proof replaces the
conditional numerical reduction in ENVELOPE.md. None of its outstanding
structural hypotheses is required.

## Two price bands, one finite graph

For each band let b be 113 or 139 respectively. If Y ≤ t with t ≥ b+256,
write n = floor((t−b)/8). We will prove

    X ≤ 40n−16
    X−Y ≤ 32n−16−b.

For a copyable plan all nonneutral requests can be transferred as in
V1.md. Even paying an extra declaration and the wider header on **every**
segment, each price at most doubles. The largest overhead is 20 for
a Byte (original price at least 20), 16 for Kanji or Hanzi (at least
25), and 4 for an ASCII mode (at least 18). This is enough for both
bounds at the first eight ceilings and their subsequent slopes.

For an incompatible implicit plan apply the independent queue and byte
weight checks of IMPLICIT_GLOBAL.md. The mixed and middle settings
certify 5Y−X of at least 625 and 751, respectively.

For incompatible declared plans, follow the positive interval proof of
STAIRCASE.md. Pay 32 per base Byte opening and 8 per payload byte.
Track f=5p−u. A fresh singleton with no header contributes zero before
base joins, a Byte word of length l contributes 32(l−1), a native cell
contributes 17, and an additional base join contributes 32. All
contributions are nonnegative. Exact matching makes the use of expanded
lengths in this global allocation legal even across sign flips.

Let c = 5b+16. A violation of either bound requires 5Y−X ≤ c+34. Thus
use score limits 615 and 745 for the two computations. The code keeps
the appropriate expanded header widths. A change to an explicit
non-G assignment now needs at least 12 plus the shortest native header,
and entering the unmarked Latin-1 prefix in reverse needs the Byte header.
A G segment costs its Hanzi header plus the declaration. The earlier
reverse lower bounds remain safe since all headers used to build those
tables are at most the new widths. Once prices are folded the only
price-independent uses are terminal labels, the no-direct-Latin-1 test,
and fixed-page reachability.

| Calculation | Forward visits | Reverse visits | Surviving summaries |
|---|---:|---:|---:|
| Y₀, fold at 369 | 103,936 | 152,098 | 16 |
| Y₁, fold at 395 | 4,570,242 | 9,038,079 | 16 |

Every surviving terminal is forward, starts and ends aligned, and has
Byte mode at both ends. Its score is c, c+17 or c+32. Both computations
retain exact prices until the stated fold point and then retain the
residue modulo eight. At the fold point and beyond, the price residue
is always b modulo eight. This statement also holds at all earlier
terminal prices except those with score c+17.

At most 34 score remains for omitted events. Both retained endpoints are Byte, so any omitted native
material needs a new header. A new header costs at least 60 score and a neutral segment also costs more than 34. Thus
only Byte continuations are possible, preserving the residue. At
residue b we get Y ≤ 8n+b, which together with 5Y−X ≥ c proves both
claims. Exceptions at c+17 have at most 17 spare score. No ASCII or
multibyte continuation is possible. Only non-ASCII singletons on the
final page remain. Two would already give another base join worth 32.
Adding at most one to each exceptional price still leaves it below
the first fold point with X < 1,264 and gain less than the first
step's gain. This proves the bounds.

Below the fold point an incompatible declaration has X ≤ 5Y−c ≤ 1,259,
and the other cases have smaller limits. Inverting the result proves
the stated inequalities. For sharpness, the prefix and repeated block
in the proof of STAIRCASE.md now cost 368 and 160 base bits. The four
tails give 40n−16 for `cycle(n)`. Its expanded spellings cost 8n+b.
The same reasoning gives 40n−16 at middle base widths for each actual
witness, checked separately by the optimizer and the cuts verifier.

One short threshold is needed below the formula. At Y₀ ≤ 349, X ≥ 1,121
would require 5Y₀−X ≤ 624. The finite search in `long_prices.py`
finds only twelve terminal summaries, all aligned Byte endpoints and
score at least 598. At most 26 score remains. Thus at most one extra
non-ASCII suffix singleton matters. The script tests both possibilities,
getting X ≤ 1,112 for those candidates. The implicit and copyable
branches cannot violate the 1,120 threshold either.

## From prices to physical versions

Let C(v) be a level's data capacity. For any base minimum v ≥ 11,
the base fails at both version 9 and version v−1. Consequently its
narrow base price exceeds C(9) and its wide base price exceeds C(v−1).
The latter follows because wider headers never reduce the minimum.
The narrow inequality is needed even across the change at version 10.
Use both tests, then compare Y₀ with the first nine capacities. If
these all fail, compare Y₁ with the middle capacities. Expanded
prices at still wider widths cannot decrease.

The candidate in `long_versions.py` takes the larger of

    ceil((C(v−1)+17)/40) and ceil((C(9)+9)/32)

as the cycle parameter. It tests the exact prices and versions instead
of assuming these two failures suffice for a fit. For 11-Q the narrow
test alone supplies the required lower bound of 385. At 11-H the
narrow table through 325 caps the base at 800, giving at least 326
expanded bits. At 12-H the 1,120 test above gives at least 350.
The latter two cells use shorter witnesses from frontier_m.py.

All 120 cells, base versions 11–40 at L, M, Q and H, attain both the
minimum bit price and the minimum version in this comparison. The
separate projection certifies every expanded witness price against
the broader reader model. The across-input statement retains the
comparison grammars of README.md.

## Replay

```sh
python3 implicit_global.py --mixed
python3 implicit_global.py --wide
python3 long_prices.py
python3 long_versions.py
```

The last command generates a CSV with literal text and exact hex
payloads and 240 PNGs in `out/long-versions`. Every image is decoded.
