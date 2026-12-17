# A sharp cyclic saving at constant lead three

For a periodic shift with constant completed C++ lead q ≥ 1, the
saving over aligned declarations at equal middle or wide count widths
is at most

    12 × 4q / (4q + 1) bits per cell.

At q = 3 the bound is **144/13 bits per cell**. A closed 78-cell
period achieves it, saving 864 bits. The opener and closer also
respect peak three.

Use the [declared native model](NATIVE_EXACT.md) on the 13,976 cells
admitting a standard aligned reading on 20 for Kanji or 29 for Hanzi.
This leaves out the middle dot and twelve cells lacking any aligned
declaration. Both sides must declare an ECI. Hold the raw bytes and
text fixed. Count changes cyclically, including the last-to-first
edge. Equivalently, compare the linear terms for repeated periods
under the formal tariffs, before imposing QR capacity. The bound
covers the period. It leaves open variable-lead cycles and maximum
area savings on whole inputs.

## Why the run length matters

With q fixed, C++ must finish exactly one character on every JS word.
The [transition analysis](CORE_NATIVE_SHIFT.md) leaves UTF-8 as
the only page that can carry a pending prefix. A fresh two-byte word
cannot complete a non-ASCII character and also start a prefix. Thus
either no prefix occurs or one is pending throughout the period,
forcing page 26 everywhere.

In the latter case every output must use exactly two UTF-8 bytes,
since the average is two and ASCII is absent. A pending prefix p
must be one byte. For a JS cell (c,w) the output d has bytes
p followed by the first byte of w. The second byte becomes the
next prefix r. Enumerate every such transition with both c and d
two-byte UTF-8 characters. A cycle uses the same set of incoming
and outgoing prefixes and the same set of input and output scalars.
Deleting rows whose endpoints lack their counterpart reduces the
candidate set from 16 to 1 to 0.

With no pending prefix, each permitted word on a page producing one
character d gives an arc c → d. The fixed JS boundaries and target
text force d at position i to equal the input scalar at i + q in the
infinite periodic sequence. Advancing q positions at a time therefore
traces a directed cycle. Keep only arcs within strongly connected
components. Of 26,255 distinct scalar, mode and page transitions,
15,957 remain.

For each remaining page, the [checker](native_period.py) verifies
integer ranks such that along every retained arc on that page

    rank(d) ≥ rank(c) + 1 if the indicated mode occurs,
    rank(d) ≥ rank(c)     otherwise.

| Page | Arcs | Mode counted | Largest rank, starting at zero |
|---|---:|---|---:|
| 20 | 7,796 | Hanzi | 2 |
| 25 | 1 | Kanji | 1 |
| 28 | 5 | Kanji | 0 |
| 29 | 8,028 | Kanji | 2 |
| 30 | 127 | Kanji | 1 |

In a run of one page, split the positions by residue modulo q. Each
subsequence is a directed path on that page, so the indicated mode
occurs at most twice on each. In total it occurs at most 2q times.
With a single page for the entire period, arbitrarily many repetitions
force the indicated mode to be absent, giving no cyclic saving.

## Charging changes

Use the ordinary native aligned spelling on 20 and 29 as an upper
bound on aligned cost. Middle and wide widths never favor Byte over
the native mode for these cells. At a change of page in the shifted
reading, the shifted cost already includes a declaration and header,
so the gain is nonpositive. Within a run on one shifted page, each
mode change saves at most 12 bits and unchanged modes save nothing.

For a run of length k, the number of internal mode changes is at most
k − 1 and at most 4q, since each of the at most 2q counted cells
touches at most two changes. Thus its contribution is at most

    12 × min(k − 1, 4q) ≤ k × 12 × 4q / (4q + 1).

Sum over the cyclic runs.

## Attainment and finite examples

The [78-cell template](native_period_78.txt) begins the period with
the queue 怫圉衢 and returns to that same queue. Native modes alternate
at every step. The checker finds a unique aligned page for each cell.
The shifted plan changes pages only six times per 78 cells, achieving
12 × (78 − 6) = 864 cyclic bits saved. The
[18-cell template](native_period_18.txt) returns to 筵瑾魍, saving
192 bits in 18 cells. Its shorter frame gives the larger finite
version reduction of these examples.

| Period and repeats | Aligned L | Best declared L |
|---|---:|---:|
| [18 × 24](out/native-period/18.txt) | [40, 22,499 bits](out/native-period/18-aligned.png) | [36, 19,335 bits](out/native-period/18-best.png) |
| [78 × 4](out/native-period/78.txt) | [39, 21,984 bits](out/native-period/78-aligned.png) | [38, 21,132 bits](out/native-period/78-best.png) |

The whole-input prices use the exact solver without a lead cap on
the best declared side. Opening and closing overhead reduces finite
savings. Neither example improves the [28-L to 24-L area result](NATIVE_PEAK.md).
All four images pass the eight tested reader builds. The examples
also avoid the disputed Kanji 81 5C.

With the [pinned dependencies](CORE_ORDER.md#replay), run from the lab root.

    PYTHONPATH=.deps:. python3 -B native_period.py

The [replay](out/replay-native-period.txt) records the rank checks,
cycle counts, price triples and image checks. The [additional reader
checks](out/replay-hanzi-readers.txt) use the cached reader packages
with `hanzi_readers.py`.
