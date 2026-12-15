# A 239-bit saving limit and two exact Q prices

Fix the Unicode text, concatenated raw bytes and correction level in
each comparison using the [paired Model 2 grammars](README.md). Use
narrow counts, require a strict spelling and let X be its minimum
unpadded price. Let Y be the price of an expanded plan with an
incompatible Hanzi cell. Sum length minus one over its Byte-mode
scalars to obtain t ≥ 1. With P(t) the [periodic minimum](PERIOD.md),
the following bound holds for every such plan.

    Y ≤ P(t) + 42  implies  Y ≥ X − 239.

The constant is sharp. At t=14 an example with [605 strict bits](out/period-q14/gain-14-strict.png)
uses [366 expanded bits](out/period-q14/gain-14-expanded.png).
At just one more bit of allowance over P, savings of 260 are
possible. Historical priority is unverified.

## Exact prices for 7-Q to 4-Q

With the same level Q in both encoders, require the first fitting
versions to be 7 and 4. Here Y is the minimum expanded price across
all plans for its input and t can come from any minimizing plan.
Both examples reduce the grid from 45×45 to 33×33, saving 46.22%
of the modules before the quiet zone.

| t | P(t) | Strict price | Least possible expanded price | Saving in the example |
|---:|---:|---:|---:|---:|
| 13 | 310 | [613](out/period-q14/13-strict.png) | [353](out/period-q14/13-expanded.png) | 260 |
| 14 | 326 | [629](out/period-q14/14-strict.png) | [369](out/period-q14/14-expanded.png) | 260 |

The [copying proof](PERIOD_Q15.md) forces an incompatible cell.
A price one bit below either row would be within 42 of P. Hence
X could be at most 352+239=591 or 368+239=607. Both fit version
6-Q, whose capacity is 608 bits. The table below tightens the first
estimate to 588. The [reader replay](out/replay-period-q14.txt)
also checks disjoint segment factorizations and the independent
projection. See [the 15 and 16 cases](PERIOD_Q15.md) for larger t.

## Maximum X−Y at Y ≤ P(t)+d

For d ≤ 35 use the [previous result](PERIOD_35.md). The new values
complete the narrow price model through d=42. As there, the model
ignores count limits for unbounded lengths. Examples whose prices
fit narrow symbols also respect their count limits.

| t | d = 35–39 | d = 40–42 |
|---|---:|---:|
| 1 | 146 | 170 |
| 2 | 191 | 194 |
| 3, 4 | 191 | 215 |
| 5 | 215 | 239 |
| ≥ 6, congruent to 1 modulo 3 | 236 | 236 |
| Other t ≥ 6 | 236 | 239 |

Run `python3 period_q14.py` after [setup](README.md) and the
earlier periodic checks. Add `--rebuild` to regenerate the
[full interval list](out/period-q14/paths.txt). The calculation
goes one bit beyond the table so the change at 43 is visible.

## Proof

Use score 3Y−32t. Apply the [two-sided bound](PERIOD_PHASE.md)
through 530+3·43=659. Implicit plans are excluded through 731.
The sweep examines 47,256,865 unmarked and 407,149 marked inverse
states forward, then 18,643,518 and 84,362 in reverse. It lists
58,631 and 608 paths. Restricting to d ≤ 39 gives exactly the
previous ordered lists in both directions.

For each retained interval write k,y,x for its extra byte count,
its expanded price and the least whole-segment strict price on
its displayed strict words. Let δ=y−P(k). Through δ=42 these
are the path counts.

| Reverse | Cross 13 | Cross 16 | Cross 20 | Aligned UTF-8 start | Aligned Big5 start |
|---:|---:|---:|---:|---:|---:|
| 132 | 5,294 | 460 | 125 | 12,472 | 4 |

All reverse paths start with the same UTF-8 deficit at δ ≥ 19.
No preceding UTF-8 word can create that deficit. The remaining
allowance is at most 23, below a change of assignment. Apply
the [crossing calculation](PERIOD_35.md) to the forward paths.

* On 16 and 20, δ ≥ 19 leaves less than a declared opening
  and less than the 25 bits for an additional Kanji segment.
* On 13, δ ≥ 3 leaves up to 39 bits. A new declared Kanji
  segment is now affordable. Its Shift JIS pair must start
  with 98. The same two matches as for Byte on 20 leave C4
  or F0. Neither can begin another Kanji, and a mode change
  cannot fit. If the 98 pair used declared Byte on 20, only
  the C4 repetition or the impossible EF step remains. A new
  singleton page cannot close the deficit.

An aligned exterior cannot have another incompatible cell.
It would need a disjoint marked interval. Each interval costs
at least 514 score points by the periodic proof. Even counting
a shared boundary opening of 84 only once gives 944, above 659.
Thus the [exterior copying argument](PERIOD_BUDGET.md) applies.
The four Big5 starts at δ=40 are new. Allow them a full extra
24-bit strict opening even if no preceding high word is needed.
On UTF-8 that opening is necessary only if t>k.

At the other end let v=1 if restoring the terminal assignment
costs an extra opening, otherwise v=0. A singleton page requires
eight data bits to need restoration. A Hanzi ending on 29 has
δ ≥ 32, so no extra cell or opening fits. A Byte ending on 29
has δ ≥ 11. If t=k, no further high Byte word is possible there.
Allow a Hanzi segment on 29 for at least 16+13 bits in this case.

Write F(k)=3P(k)−32k. Exterior extra bytes cost at least
r = [0,16,8] indexed by (t−k) modulo three. This gives the tests

    d ≥ δ + (F(k)+r−F(t))/3
          + 8v [end is singleton] + 29v [end on 29 and t=k]
    X−Y ≤ x−y + 24([t>k or Big5 start] + v).

The brackets in these tests are indicators. Maximizing x−y in
each class leaves 134 classes with 1 ≤ k ≤ 14. The replay checks
all eight budgets for t=1 through 17. For t>14 all terms in the
tests repeat every three counts, including the boundary terms.

## Attainment

At d=40 the first two counts use a final Cyrillic Т on page 7.
Counts 3 through 6 use a core ending on 22 with an optional final
Cyrillic В. The [witness generator](period_q14.py) supplies the
exact text and bytes. Counts congruent to 1 modulo three from 7
onward retain the [35-bit construction](PERIOD_35.md). The two
other classes repeat by prepending four-byte U+1F600 identities
to a nonempty UTF-8 prefix. This forces 32 more data bits in
both grammars without a new opening. For each class the first
instance with such a prefix is tested explicitly. The replay checks
the 17 initial counts with both readers.
