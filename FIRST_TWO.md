# The first two-version reduction, over all input lengths

**45 Unicode scalars and 87 raw bytes are both necessary.** A single
input attains both minima. Among 45-scalar inputs, 1,455 bits is the
least paired price allowing such a reduction at any level.

| Fixed input at M | Bits before padding | First version | Grid |
|---|---:|---:|---:|
| [Expanded](out/first-two/45-M-previous.png) | 1,733 | 11 | 61 × 61 |
| [Declared paired](out/first-two/45-M-paired.png) | 1,455 | 9 | 53 × 53 |

This saves 912 modules, or 24.51% before the quiet zone. Both
readers returned the same text from each image, and the C++ reader
returned the same 87 bytes. The input is synthetic. See the
[text, bytes and segments](out/first-two/45-M-paired.txt).

The question is whether the minimum Model 2 version for the expanded
grammar exceeds that for declared paired plans by at least two,
keeping the correction level, text and complete bytes fixed. Use the
[clean alphabet and five modes](GAP_SAVINGS.md) and
[pinned readers](README.md). The byte excess K is unrestricted.
The result does not cover arbitrary scanners or reader behavior beyond
the stated grammars. [Historical priority](PRIOR.md) remains open.

## Three inequalities for a disagreement interval

At each JavaScript word boundary let the lead be the number of
additional Unicode scalars already completed by the C++ reader.
Consider one interval between successive joint alignments, with
a disagreement and lead at most one. Write n for its scalar count,
y for its standalone declared price at widths 1–9 and C for the
minimum aligned copy price on the **same JavaScript word bytes**
at widths 10–26. Charge both initial declarations. Then

    C ≤ 86n − 2028
    C ≤ 64n − 927
    y ≥ C − 32n + 1162.

These hold for every walk in the [one-lead model](EARLIEST.md),
without a search depth or price cutoff. Prices use merged segments
and ignore count overflow, which cannot occur at feasible prices
in the corresponding version band. The example attains the third
bound with C = 1733 and y = 1455.

Start with the full productive graph. Extend each vertex with the
[normalized row of copy prices](ONE_AREA.md). This gives 16,705
reachable vertices and 112,645 edges. For each edge let dx be the
change in minimum copy price, dy the paired cost. The opening word
has (dx, dy) = (43, 41). For the three bounds use (s, t) equal to
(86, 0), (64, 0) and (32, 1), respectively. Assign weight

    w = s − dx + t dy.

The replay computes a potential D by reverse shortest paths, then
checks D = 0 on every terminal and D(u) ≤ w + D(v) on **every**
edge u → v. Summing gives s n − C + t y ≥ s − 43 + 41t + D(start).
The checked right sides are 2028, 927 and 1162.

## Why 44 scalars cannot work

Let m be the full length. A version win implies a strict price win
at the destination widths. For m < 60 the [lead bound](SHORT_LEAD.md)
excludes a peak of two or more. Every aligned word admits a copy, so
there must be a disagreement. Each interval needs [33 scalars](SHORTEST.md),
leaving just one. Each exterior scalar has a declared aligned copy
costing at most 64 bits, including any opening. Thus the full expanded
price X at middle widths satisfies X ≤ 86m − 2028. Narrow widths
cannot cost more. At wide widths use 64m.

Let B(v) be the capacity of a destination v at the chosen level.
We need the expanded price at the widths of v+1 to exceed B(v+1).
Try all v through 38, starting at [8-L, 9-M, 12-Q or 14-H](EARLIEST.md).
Through m = 44 only 9-M remains. This requires X ≥ 1729, while the
full narrow paired price Y must be at most 1456.

By the [join proof](EARLIEST.md) no data header is shared across
either end of the interval. Copy exterior labels unchanged and
widen headers by at most eight bits per scalar. Replacing the interval
can also cost one extra 12-bit declaration per nonempty side.
For r exterior scalars the third inequality now gives

    X − Y ≤ 32(m − r) − 1162 + 20r.

At m ≤ 44 this is at most 246, below the required 273. Even at m = 45,
one exterior scalar would cap the difference at 266.

## The last five bits

At m = 45 the capacity test leaves 9-M and 14-H. At 14-H the
[onset price](EARLIEST.md) is already 1457. At 9-M we have only
the standalone interval and at most 278 − 273 = 5 bits of slack
in the third inequality. After i words with prices a and b at
vertex u, discard the prefix if b exceeds 1456 or

    32i − a + b + D(u) > 32 × 45 − 273.

For each (i, u, b) keep the largest a, since increments depend
only on u and the next edge. The replay retains 1,376 labels after
the opening. The surviving terminal pairs (b, maximum a) are

    (1432, 1705)   (1443, 1718)   (1447, 1725)
    (1450, 1725)   (1451, 1726)   (1455, 1733).

Only the last reaches 1729. The [independent price checks](earliest.py)
on the witness certify both optima, including alternative expanded
factorizations and all paired routes. The paired image has one bit
to spare.

## Why 86 bytes cannot work

The [minimum K values](GAP_TWO.md) are 39, 41, 42 and 39 at
L, M, Q and H. Through 87 bytes this leaves 45 ≤ m ≤ 48 and
K ≤ 42. At the minimum K apply the respective
[minimum lengths](GAP_LENGTHS.md) of 58, 46, 53 and 489.
For every surviving pair try every destination as above. Also use
X ≤ 40m + 8K and, if the two widths agree, the
[maximum possible gain](GAP_SAVINGS.md) of at most 158 bits.
Only (45, 87) and (46, 87) at 9-M survive. Both occur.

## Replay

After [setup](README.md), run
`PYTHONPATH=.deps:. python3 -B first_two.py`. The
[checker](first_two.py) rebuilds the graph and verifies all three
potentials, the capacity and length exclusions, and both PNGs.
The earlier onset, lead and gap theorems used as lemmas have
separate replays linked above. See the [log](out/replay-first-two.txt).
