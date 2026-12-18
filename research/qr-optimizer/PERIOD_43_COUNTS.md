# Exact savings by count through 43 bits of excess

Fix the text, raw bytes and level in the [paired Model 2
grammars](README.md). Take the strict minimum X and a qualifying
expanded price Y, using narrow counts without overflow limits.
Require a strict spelling, an incompatible Hanzi cell in the
expanded plan, and Y ≤ [P(t)](PERIOD.md)+43. Count t ≥ 1 by
summing length minus one over the plan's Byte-mode scalars.

**Each table entry B is the smallest possible constant in
Y ≥ X−B for that row and column.** A minimizing plan competes
against every expanded plan for the input, including other counts.
The table sharpens the [uniform bounds](PERIOD_43.md). Priority
is unverified.

| t | Any qualifying plan | Minimizing plan |
|---|---:|---:|
| 1 | 170 | 170 |
| 2 | 194 | 194 |
| 3, 4 | 215 | 215 |
| 5, 6 | 239 | 239 |
| 7 | 239 | 236 |
| 8 | 263 | 263 |
| ≥9, remainder 0 or 1 modulo 3 | 263 | 260 |
| ≥11, remainder 2 modulo 3 | 287 | 263 |

For example at t=16 a 648-bit strict input admits a 385-bit
expanded plan. Moving A1 B1 into Hanzi decreases t to 15 and
gives the exact optimum 382. This takes [version 5-Q](out/period-43-counts/before.png)
to [version 4-Q](out/period-43-counts/after.png), saving 280 of
1,369 modules with both payload checks intact. The new plan is
outside the 43-bit allowance at its new count. A different
input at t=16 attains the second column's bound at X=645, Y=385.

## Upper bound on X−Y

Apply the [crossing exclusions](PERIOD_43.md). For the 192
aligned reverse paths, put the strict words back in physical
order and optimize whole segments. Even allowing 24 bits for
both boundaries separately, each gain is at most 167.

For the 35,905 forward alignments retain the previous
[exterior calculation](PERIOD_Q14.md). Write k for the retained
count, y for its expanded cost, δ = y−P(k), and x for its
strict whole-segment cost at the displayed words. Let
F(j) = 3P(j)−32j and R(j) = [0,16,8] indexed by j modulo three.
For t ≥ k permit a possible final reopening v in {0,1}.
A native ending forbids v=1. A singleton ending needs eight
body bits for v=1. On 29 with t=k allow a whole new Hanzi
segment for 29 bits, and otherwise charge zero. Write A for
this charge when v=1. Test

    δ + (F(k) + R(t−k) − F(t))/3 + v A ≤ 43
    X−Y ≤ x−y + 24([t>k or Big5 start] + v).

These tests overestimate the gain when the two ends compete
for the same extra bytes. The examples below attain the maximum
even with this relaxation.

For the minimizing column exclude just four paths. They have
δ=43 and x−y>215. A shared dot is followed immediately by
A1 B1 then A1 E8 in Byte on 29. At most 16 score points
remain outside the recorded path, ruling out intervening ASCII
or another mode. Moving the first pair decreases the cost by
three and leaves both headers in place.

Grouping by k, δ, ending type, starting page and the four-path
flag leaves 164 classes. Only the largest x−y in each class
matters. The largest k is 17, so t=18,19,20 represent every
larger count via periodicity. Maximizing over classes gives the
table.

## Equality and replay

Through six and for the minimizing case at seven, take the
[earlier examples](PERIOD_Q14.md). For the remaining rows,
`source` in [the checker](period_43_counts.py) constructs a
forced UTF-8 prefix followed by one of the quote or Cyrillic
examples. The checker verifies equality through 20. For each
of the two kinds of plan at 9, 10 and 11, the first word is
already forced UTF-8. Prepending U+1F600 then increases both
prices by exactly 32 and the count by three. Every spelling
must encode its four bytes on 26, and the mandatory first word
of the existing prefix already pays that opening. The core has
no implicit factorization. This extends equality to all t in
the price model. Physical symbols require their actual widths.

Run `python3 period_43_counts.py` after [the 43-bit replay](PERIOD_43.md).
The [log](out/replay-period-43-counts.txt) includes the 28 new
checks. The two readers, independent whole-segment minima and
projection all agree on the expanded optima.
