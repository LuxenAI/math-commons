# Sharp area savings with at most one completed character ahead

The greatest grid reduction over the [expanded optimizer](optimize.py)
with a completed reader lead of at most one is **27.065907%**.
This comparison keeps the same Unicode text, raw bytes returned by
C++ and correction level. Count Model 2 modules before the quiet zone.

| Level | Expanded → paired | Expanded → paired bits | Retained area | Greatest saving | Spare bits |
|---|---|---:|---:|---:|---:|
| L | [30](out/one-area/L-expanded.png) → [25](out/one-area/L-paired.png) | 13,346 → 10,206 | 13689/18769 | 27.065907% | 2 |
| M | [30](out/one-area/M-expanded.png) → [25](out/one-area/M-paired.png) | 10,325 → 7,999 | 13689/18769 | 27.065907% | 1 |
| Q | [28](out/one-area/Q-expanded.png) → [24](out/one-area/Q-paired.png) | 6,683 → 5,311 | 12769/16641 | 23.267832% | 1 |
| H | [31](out/one-area/H-expanded.png) → [26](out/one-area/H-paired.png) | 5,980 → 4,768 | 14641/19881 | 26.356823% | 0 |

Use the [paired declared grammar](paired.py) and the two pinned readers
as in [the first-saving result](EARLIEST.md). At every JS word boundary
C++ has completed at most one additional Unicode scalar. An unfinished
scalar is not counted. The lead may vary, and a C++ scalar can straddle
JS words or segments. Allow any number of returns to alignment and
all five data modes. No restriction on the completed lead is imposed
when separately proving the displayed inputs' minimum prices in the
[pinned block model](TRANSFER_FLOOR.md). Historical priority and results
for other scanners are unverified.

Run `PYTHONPATH=.deps:. python3 -B one_area.py`. The [driver](one_area.py)
builds the [budget calculation](one_area.cpp) with a C++17 compiler.
See the [replay](out/replay-one-area.txt), [version tests](out/one-area/rejections.csv)
and [raw traces and PNGs](out/one-area/).

## Reducing the problem to excursions

Suppose the expanded optimizer needs version a and a paired candidate
fits version b < a. Set i to the count-width band of a−1 and j to
the band of b. Write P and Q for the capacities of a−1 and b at this
correction level. To exclude this pair it suffices to construct an
expanded spelling costing at most P in band i whenever the paired
candidate costs at most Q in band j. Relax count overflow during
the price bound as in [the optimizer proof](README.md).

Cut at simultaneous text and byte alignments. Call an interval between
two successive cuts an excursion when at least one scalar ends at a
different byte offset in the two readings. Every other word can be
copied at its actual assignment and mode. In particular the implicit
initial ASCII prefix can use the Latin-1 prefix, and every matching
native word has an aligned label by the [endpoint checks](OFFSET_COST.md).
With no excursion a paired spelling already has an expanded copy at
band j, excluding a version improvement.

Price each excursion independently, including a fresh declaration and
header at its start. It begins with ” in Hanzi on assignment 15 and
ends with 亥 in Hanzi on 26. No synchronous Hanzi can share either
of these boundary segments at those assignments. Two adjacent
excursions also change assignment. Charge each initial 15 declaration
to its actual earlier occurrence. Different excursions cannot charge
the same one because each finishes on 26.

## Exact profile of aligned copies

Use the [one-lead graph and copy rules](earliest_dp.py). The graph
retains the current paired label, unfinished bytes and completed
queue, which has length zero or one. Packed data cannot occur in
a successful excursion by the [ASCII argument](EARLIEST.md).
The graph permits the full native catalogue. A separate check on
all surviving edges verifies that every JS word in the excursion
admits an aligned declared spelling on its exact raw bytes.

Add a row of minimum expanded copy prices indexed by the most recent
aligned assignment and mode. Subtract the row minimum from every
entry and record the subtracted amount separately. A label trailing
the minimum by its header plus 12 or more can be discarded. Its
maximum saving on the next word is the cost of opening it afresh.
Each edge now has a positive paired charge dy and a nonnegative
aligned increment dx. The latter depends only on the normalized row
and current JS word. Thus every walk ends with the exact minimum
price of this particular aligned copy strategy. The expanded optimum
can only cost less.

At every integer paired budget t retain the greatest accumulated
aligned price at each product state. A no-dearer paired history with
at least as high an aligned price dominates for all extensions.
When a walk finishes an excursion, also allow restarting from the
first word of another. Pay the new standalone charges and **add
24 bits to the aligned price** for possible extra declarations in
the intervening synchronous gap. Postponing packed-mode declarations
to the next dependent word cannot increase the price. The gap may
need one change to restore the original assignment after the first
excursion and one replacement for the declaration charged to the
next excursion. Even an empty gap is allowed this upper estimate.

The C++ recurrence keeps a circular array one row longer than the
largest dy or restart charge. Every destination is strictly later
and is reached before that row can be overwritten. Keep record
pairs (y,x) whenever a completed walk improves the greatest aligned
price seen. This includes all numbers of excursions and all aligned
restart allowances. The largest product graph uses 18,845 states
and 127,001 edges. For the wide-to-middle test it gives 3,347
record pairs through budget 10,960.

## Counting the remaining words

Let z = Q − y. This covers all synchronous data and all paired
charges left after paying for the standalone excursions. For each
mode m let Hᵢ(m) and Hⱼ(m) denote its two headers. Minimum bodies
d(m) of a nonempty Numeric, Alphanumeric, Byte, Kanji or Hanzi
segment are 4, 6, 8, 13 and 13 bits, respectively. Set

    R = max over modes of (Hᵢ(m) + d(m)) / (Hⱼ(m) + d(m))
    D = min over Byte, Kanji and Hanzi of Hⱼ(m) + d(m).

The aligned cost of the remaining words, before extra declarations,
is at most floor(R z). Longer bodies only reduce the header ratio
and an unchanged declaration costs the same at both widths.
Interior gap allowances are already included in x.

The external prefix and suffix can each need one extra declaration.
A part containing only packed modes cannot need it. These modes
copy independently of the assignment, so the declaration can be
postponed or omitted. Every exterior part that might need the extra
12 bits therefore accounts for at least D bits in z. Consequently
the entire expanded price is at most the following maximum over
the retained pairs with y ≤ Q.

    x + floor(R z) + 12 min(2, floor(z / D)).

This expression is nondecreasing in the unused budget z, justifying
the use of record pairs alone. At 29-L to 24-L the capacities are
P = 12,248 and Q = 9,392. The maximum occurs at (9,345, 12,179).
Here R = 11/10 and D = 27. The 47 remaining bits allow only one
extra exterior declaration. The bound is 12,179 + 51 + 12 =
12,242, excluding this grid by six bits.

## Checking every version and the witnesses

For each source version and level check all strictly better retained
area ratios than the table's witness. Use the largest candidate
budget separately in each count-width band, since changing bands
also changes the graph charges. This reduces 2,644 pairs of versions
to 301 tests. Every bound fits its source's preceding capacity or
there is no affordable excursion. The closest price margin is six.

For each witness the driver reconstructs text and bytes, checks the
[aligned price proof](cuts.py), excludes implicit decoding, and
computes the [independent whole-input paired bound](transfer_floor.py).
It checks all smaller versions with their own widths, verifies the
actual paired plan's completed lead at every word, then renders and
decodes both PNGs. The L and M examples repeat a ten-word pattern.
The Q and H examples repeat a six-word pattern, with the H example
using all 4,768 available bits.
