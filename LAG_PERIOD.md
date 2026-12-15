# A sharp bound at every scalar lag for Hanzi periods

Fix one width band in the [paired-reader model](README.md) and a positive
integer q. Consider a nonempty cyclic list of N Hanzi cells. Each cell
encodes one JavaScript scalar and the C++ decoder reads that same pair of
bytes as exactly one scalar under its active assignment. The output on
the C++ side must equal the JavaScript list rotated left by q places.
Thus a queue of the first q scalars of the repeated list returns to its
original contents after one period.

Let Y be the bit cost per period of this declared plan, with adjacent
equal assignments combined across the seam. A constant assignment has
no recurring opening cost. Let X be the limiting cost per period of the
previous optimizer on the same text and bytes, with a single initial
euro marker (U+20AC, byte 80 hex) to force declaration. More precisely,
use the limsup of that cost divided by the number of repeats. One marker
or a bounded number of additional openings has no effect on the bound.
These are mathematical prices at fixed widths with count overflow
relaxed. The marker is used only to define X. A physical symbol needs a
separate way to establish and clear the queue.

Write r = floor(q/2), h = 28, 30 or 32 according to the band, and
d = max(0,3r−q) at narrow widths and zero otherwise. The sharp bound is

    X/Y ≤ (13q + 2hr − d) / (13q + 2hr/6).

| q | Narrow X / Y | Middle X / Y | Wide X / Y |
|---:|---:|---:|---:|
| 1 | 1 | 1 | 1 |
| 2 | 486 / 212 | 516 / 216 | 540 / 220 |
| 3 | 570 / 290 | 594 / 294 | 618 / 298 |
| 4 | 972 / 424 | 1,032 / 432 | 1,080 / 440 |
| 5 | 1,056 / 502 | 1,110 / 510 | 1,158 / 518 |

In particular, **no larger lag improves the ratio at q=2** under these
assumptions. All positive even lags tie. The theorem concerns Hanzi-only
periods and scalar boundaries coinciding with byte-pair boundaries.
Other modes, a changing lag, and arbitrary entry and exit costs lie
outside the result. Historical priority is unverified.

## The character graph

Take all 7,117 [JavaScript Hanzi cells](mappings.py). For each legal
effective declaration, put an arc from the cell to the character read
by [C++](source_eci.py) when this is a single character in the same
set. There are 11,911 arcs, counting labels. Every used arc must
belong to a directed cycle because translation by q permutes the
positions of the period.

Exactly 7,218 arcs are loops, comprising the ordinary table under
assignment 29 and the shared table under 30. The only other arcs on
cycles form the four rings below. Each line goes left to right on 30
and returns from its last symbol to its first on 28.

    ⊥ ￥ ＄ ← ∩ ℃
    ↓ ∨ ∴ □
    ∪ ″
    祛 溢

The [verifier](lag_period.py) checks the loops and rings directly.
Contract each ring and drop the listed arcs. Topological sorting
removes every remaining vertex, so there is no other possible return.
In particular all recurring cells lie in the ordinary table or are
the middle dot ·. All nontrivial rings consist of ordinary cells
outside the shared table.

## Counting openings

Each middle dot stays a middle dot under translation by q and must
use assignment 30. A character outside the shared table also stays
outside it. Both sets of positions therefore have period dividing q
on the infinite repeated word.

With no middle dots the old plan can simply use 29 throughout.
With only dots it can use 30. Otherwise take each maximal non-dot
block between dots. Call a block active if it contains a cell outside
the shared table. Inactive blocks can be copied on 30. Write R for
the number of active blocks per N cells. Every active block requires
at least one non-dot and one separating dot. Since the set of starts
has period dividing q, it follows that

    R/N ≤ floor(q/2)/q.

In detail, a density measured over a common multiple of N and q is
the same in either period. A cyclic interval of length q can contain
at most floor(q/2) nonadjacent starts.

Copy active blocks on 29 and all else on 30. Each active block costs
two openings of h bits beyond the 13 bits per cell. At narrow widths
an ordinary singleton can use Byte on 29 for one bit less. There are
at least max(0,3R−N) such blocks, because each nonsingleton uses at
least two cells besides its separating dot. This bounds X from above.

Translation by q permutes the active blocks. Mark the first cell
outside the shared table in each. Marks move to marks. Along each
orbit of marks, at least one assignment per six marks differs from
30. Indeed, a loop on a marked cell uses 29, and at most five
successive arcs on any nontrivial ring can use 30. Each marked
non-30 assignment forces at least two openings in the shifted plan
between its enclosing dots, one to leave 30 and one to return.
These charges belong to disjoint blocks. Consequently

    Y ≥ 13N + 2hR/6.

The ratio of these bounds increases with R/N. Before the singleton
deduction this follows from 2h > 2h/6. After the deduction at narrow
widths it follows from 13(2h−3) > 14(2h/6). Substituting r/q proves
the claim.

## Equality

For q at least two, take a tile of q characters, alternating · and x,
starting with ·. If q is odd, double the last x, giving exactly
max(0,3r−q) singleton non-dot blocks per tile. Use six successive
tiles with x running along the first ring. All cells use Hanzi on
30 except ℃, which uses Hanzi on 28. The C++ output is exactly
one tile ahead. There are 2r recurring openings across six tiles.
The constant word ⊥ on 29 suffices for q=1.

In the previous optimizer the initial euro byte forces a declaration.
The verifier checks that each of the seven characters used in the
construction has just one possible raw word compatible with the
remaining prefix. This proves alignment by induction. The dot must
use shared Hanzi on 30. The other six must use Hanzi or Byte on 29.
For an ordinary run of n cells Byte minus Hanzi costs

    Byte header − Hanzi header + 3n.

Splitting such a run cannot help, since after the first segment
Hanzi has the cheaper body and another segment incurs an opening.
The minimum thus matches the copy price exactly. Only isolated
ordinary cells at narrow widths benefit from Byte. This proves
equality for each q.

Run `python3 lag_period.py` after setup. The [replay](out/replay-lag-period.txt)
checks the graph, the price inequalities, assignment uniqueness and
13 sample periods in all three width bands. It is independent of
any search for physical entries and exits.
