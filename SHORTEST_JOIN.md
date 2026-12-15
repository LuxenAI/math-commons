# The direct-exit minimum by join allowance

**Two allowed joins buy nine bits at narrow widths.** In the
[forward direct family](SHORTEST_EXIT.md), leave the excess d
unrestricted. Count greedy joins on the base masks from the shared
Hanzi dot through alignment on C, including the dot and ignoring
ASCII as in [FOURTH_JOIN.md](FOURTH_JOIN.md). Arbitrary earlier
pages, modes and joins remain possible. These minima include the
whole expanded spelling and all of its declarations and headers.

| Join allowance | Versions 1–9 | Versions 10–26 | Versions 27–40 | Smallest H version |
|---|---:|---:|---:|---:|
| 0 or 1 | **292** | 315 | **321** | 5 |
| 2 | **283** | 315 | **319** | 4 |
| 3 or more | 283 | 315 | **317** | 4 |

These same prices hold at every d cap of at least five on C.
Every attaining input spends at most five d in the examples below.
The [four-d price](FOURTH_JOIN.md) had a 287-bit minimum and needed
three joins to reach 4-H. The new two-join threshold gives a 33×33
grid in place of 37×37 at H. An attaining input may change between
rows. Each individual check preserves text, complete payload bytes
and correction level.

## Attainment

* The [zero-join input](FOURTH_JOIN.md) attains 292, 315 and 321.
* The [nine-word input](SHORTEST_EXIT.md) has exactly two joins
  and five d on C. Its prices are 283, 317 and 319. The strict
  spelling has minima of 480, 579 and 581 on that same input.
* The [second four-d input](FOURTH_PRICE.md) reaches 317 wide bits
  with three joins. The 315-bit middle minimum and all unrestricted
  minima already follow from the [unlimited-d proof](SHORTEST_EXIT.md).

## Two queues settle the short exits

Follow the same split by C data charge W as for the unrestricted
proof. Give each non-ASCII word eight bits, each ASCII capital five
and each other possible ASCII byte eight. The C catalogue excludes
low bytes below 64, even in the base words. Reverse steps can only
introduce bytes from these words or rotate existing bytes.

If W is at most 112, enumerate every entrance to C by the
[reverse pass calculation](ROUND_PRICE.md). The only surviving
pages are 7 and 22, with 25 and 6,394 entrances. No entrance splits
the dot. Invert every shared word and ASCII rotation after the dot.
For each of 20,754 possible pre-dot queues q keep B(q), the minimum
of W plus the data charge of all shared words and rotations after
the dot. This excludes the C opening and the dot itself.

Three pre-dot queues need special treatment. Each has just one
possible combination of C page, entrance, dot word and subsequent
shared data. All three use page 22 and base B7 for the dot.

| q | Next shared pair after dot | Base word for it | C entrance | B(q) |
|---|---|---|---|---:|
| B7 A1 A7 | A1 B1 | A1 | A7 A1 A4 A1 B1 | 85 |
| B7 B5 A7 | A1 B1 | B5 | A7 A1 A4 A1 B1 | 85 |
| B7 A7 A7 | none | none | A7 A7 A1 A4 | 80 |

Independently enumerate completions of the two C entrances. Given
current queue r, try every base and expanded pair x and y such
that r+y starts with x. Continue on the unmatched suffix, charging
the C word. A low front byte allows only the identical ASCII
rotation. Stop on alignment or when the remaining charge cannot
buy the next word. There is no pruning by d. Include the base
masks of the dot and the following shared word, if any.

* At A7 A1 A4 A1 B1, W at most 80 admits 90 paths. For either
  base spelling of the shared pair in the table, the minimum is
  two joins. With at most one join, W must be at least 81, raising
  both 85-bit entries by nine.
* At A7 A7 A1 A4, W at most 84 admits 30 paths. They all need at
  least three joins, so with at most two joins raise 80 by five.

## Two simultaneous lower bounds at wide widths

Let F be the price before the dot including the active S opening.
The full price is at least F + B(q) + D, with D paying for the dot
and the C opening. D is 37 narrow and 45 wide. Apply the
[bidirectional prefix proof](DIRECT16.md) with penalty

    B(q) + increase(q) + D + search bound − target.

At narrow widths take all three increases above. At wide widths
take only two, zero and four bits respectively. The measured
minimum F plus penalty equals the search bound in both runs.

| Band | Target | Search bound | Forward through | Forward states | Reverse states |
|---|---:|---:|---:|---:|---:|
| Narrow | 292 | 233 | 128 | 235,882 | 70,253 |
| Wide | 321 | 234 | 134 | 60,690 | 272,241 |

Thus at most one join costs at least 292 narrow and 321 wide. With
two joins the wide calculation can overcharge only the first
queue, by at most two bits. This gives 319, which the nine-word
example attains.

For W at least 113, reserve that much data and a C opening. With
free ASCII rotations, collect all possible entrances as in the
[unrestricted proof](SHORTEST_EXIT.md). The prefix limit is 154
bits at a narrow ceiling of 291 and 175 bits at a wide ceiling
of 320. This leaves 230 and 469 entrances respectively. Group by
minimum prefix charge. Intersect each group with the complete C
pass calculation on every surviving page. None fits, even with
unrestricted joins.

Run `python3 shortest_join.py` after the earlier checks. See the
[replay log](out/replay-shortest-join.txt) and regenerated images in
`out/shortest-join/`. Both readers check the two-join input at
4-L, 10-L and 27-L. This is a model-specific derivation. Historical
priority remains unverified.
