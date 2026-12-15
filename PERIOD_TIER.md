# Strict prices one byte above the minimum

Use the [eight-bit gap theorem](PERIOD_GAP.md) with the same
assumptions. Fix t ≥ 1 and the count widths. Let P be the
[periodic minimum](PERIOD.md). Suppose an incompatible expanded
spelling minimizes the price of its own input at **Y = P + 8**.
Let X be the minimum strict price for that text and payload,
including all declarations and headers at the same widths.

**Exactly the following differences X − Y occur.** The table applies when Y fits the width band. X may exceed
capacity. When both symbols must fit, discard those pairs.

| t | Versions 1–9 | Versions 10–26 | Versions 27–40 |
|---|---|---|---|
| 1 | 50, 74 | 72, 104 | 70, 102 |
| 5, 8, 11, … | 74, 98, 122 | 104, 136, 168 | 102, 134, 166 |
| All other positive t | 74, 98 | 104, 136 | 102, 134 |

For example at t = 8 and Q, two copies of 😀 followed by
`ط··”¤§¤ГĆø` cost [392 bits at 5-Q](out/period-tier/Q-15-base.png)
and [270 bits at 3-Q](out/period-tier/Q-15-expanded.png). The H
example `߿ط·”¤§¤ГĆø` at t = 2 takes
[304 bits at 5-H](out/period-tier/H-15-base.png) and
[206 bits at 3-H](out/period-tier/H-15-expanded.png).
Each removes 528 of 1,369 modules, or **38.6%**. Replacing Ć
with Г gives a second example at each level. The two pages
give different text at byte C3. Each pair individually keeps
both text and bytes fixed. The [independent projection](PROJECTION.md)
proves all four expanded prices even allowing a broader grammar.

## Exhausting the contacts

Pair the chosen expanded optimum with a minimum strict spelling.
The [same residue argument](PERIOD_GAP.md) now leaves 24 spare
points. No additional header, declaration or native cell can
occur. A singleton Byte body costs all 24. If a free ASCII rotation
really occurred, the relaxed retained path would have to be an
equality path. The [first-rotation test](PERIOD_EARLY.md#the-first-ascii-rotation)
checks for a low byte even on partial paths that would require a
rotation to finish. None can afford it. An ASCII byte outside the interval remains
possible. The contribution in excess of the required residue
charge from omitted Byte bodies is a multiple of 24. Thus the
retained excess is 0 or 24 points.

Repeat the [inverse check](period.cpp) at ceilings 554, 632 and
638. All three reverse searches fail to reach entry. The implicit
searches through 638 have no marked join. Forward reconstruction
takes 2,138 calls at the narrow width and 1,100 at each other
width. Besides the narrow three-bit cases already excluded,
exactly seven paths occur at every width. They start aligned on
26 and end aligned on 15.

Start with `ط·”¤§¤Гø`. Write k for the number of consecutive
dots after ط. Each dot beyond the first inserts C2B7 in the
raw payload after D8B7. An optional extra letter immediately
before ø inserts byte C3. It may use page 15 for Ć or page 22
for Г. These are the seven cases.

| k | Inserted letter | Retained t | Retained price | Extra strict openings |
|---|---|---:|---:|---:|
| 1 | none | 1 | P(1) | 0 |
| 2 | none | 2 | P(2) | 1 |
| 3 | none | 3 | P(3) + 8 | 1 |
| 1 | Ć or Г | 1 | P(1) + 8 | 1 |
| 2 | Ć or Г | 2 | P(2) + 8 | 2 |

Each row has a unique strict word sequence. The whole-segment
replay computes X − Y on each core as D plus H times the last
column. D is 50, 72 or 70. H, the cost of a declaration plus
a Byte header, is 24, 32 or 32.

## What the exterior can change

Any prefix extends the first UTF-8 segment. Since both boundaries
align and UTF-8 words have maximum length for their scalars, the
strict prefix must match each word. Every non-ASCII UTF-8 identity
requires 26, checked by the catalogue. The strict core starts
on 24 with D8. Therefore a non-ASCII prefix adds exactly one H
beyond its data price. At most one ASCII byte can occur. It can
join a Byte segment on either side without a new header. A neutral
segment would cost more, even for a single digit.

The only possible suffix is one singleton on 15. A high byte must
add H on the strict side, whose final word C3B8 requires 26.
An ASCII suffix adds only data. The required strict alignment
here comes from the contact enumeration applied to the minimum
strict spelling itself. This avoids assuming that an arbitrary
change to the end would preserve the original factorization.

Let a, b, c count prefix words of two, three and four bytes and
let s indicate one extra singleton. Then

    t = k + a + 2b + 3c
    Y = retained price + 8(2a + 3b + 4c + s)
    16a + 8b ≤ 16 + 24.

Enumerate the seven rows with 2a+b ≤ 5 and with no singleton,
one ASCII byte or one high suffix byte. The strict opening count
is the last column plus one for a+b+c > 0 and one for a high
suffix. This excludes every difference outside the table. The finite check through 19 covers the whole sequence.
For t > 16, k+a+2b ≤ 13 forces c ≥ 2. Removing one four-byte word
preserves the opening count and decreases both prices and P by 32.
Adding it back preserves the same conditions.

The minimum difference is attained by appending lowercase a to
[the original example](period.py). To add one opening instead,
use that example without the a and insert Ć before ø. To reach
the third price for t = 3q+2, q ≥ 1, use q copies of 😀 and the
double-dot row with Ć. Each prefix is forced word by word and
the core check verifies every strict and expanded factorization.
Hence every listed difference occurs.

## A capacity consequence

At 26-L, 26-M and 26-Q, first exclude the largest t by the
[gap theorem](PERIOD_GAP.md). At the next smaller t the periodic
price leaves exactly eight bits. Both possible expanded prices
still force at least 104 more bits on the strict side. The new
upper bounds for two fitting symbols are respectively **1,007,
776 and 545**. They need not be sharp.

Run `python3 period_tier.py` after [setup](README.md).
The [log](out/replay-period-tier.txt) records the paths and
measurements. Historical priority remains unverified.
