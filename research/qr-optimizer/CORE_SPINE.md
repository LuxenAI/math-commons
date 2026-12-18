# What every one-lead core must contain

In the [declared clean BMP word model](CORE.md), consider a single
core in which the completed C++ lead never exceeds one. Require at
least one *uncopyable* JS word. This means that the JS scalar and its
raw bytes have no positive aligned offer in the earlier table.
The condition places no restriction on where that word occurs, which
assignment or mode it uses, or how long the core can be.

**Exactly one word is uncopyable. It has bytes `81 61` on ECI 20,
in Byte or Kanji mode.** It is the whole declaration block. The lead
is one and C++ has no unfinished prefix at both boundaries of this
block. The queued scalar changes from ∥ to ‖. No occurrence of that
particular event is assumed in the search.

Every such core also contains the same **44 ordered pairs** of JS
scalar and raw word as a subsequence. If only the scalar matters,
the common subsequence grows to **46 characters**. Both lengths are
best possible. These statements allow insertions anywhere in the
subsequence, with arbitrary gaps. They concern one core in this
model, with no historical priority claim.

## Finding the common sequence

Use the [49-word reference](out/core-spine/49-words.txt). Each line
gives one scalar, assignment, mode and hexadecimal word. When
comparing pairs, ignore the assignment and mode. Number the words
from zero. Only the following five pairs are optional.

| Index | Scalar | Bytes |
|---:|---|---|
| 11 | ∩ | 81 BF |
| 30 | 鞅 | F7 B1 |
| 31 | 貪 | E6 C3 |
| 32 | 宴 | D1 E7 |
| 33 | ﾑ | D1 |

Delete all five for the common 44 pairs. To read off the common
text, delete only positions 31–33 from the reference text. The
[67-word witness](out/core-spine/67-words.txt) changes the spelling
of 鞅 and omits the following three scalars. The
[76-word witness](out/core-spine/76-words.txt) changes the spelling
of ∩. The [94-word witness](out/core-spine/94-words.txt) does both.

## Exact cost of avoiding a subsequence

Call the reference F. Let A be the 48 pairs left after deleting index
11 and B the 45 left after deleting indices 30–33. Avoiding a sequence
means that no increasing selection of positions matches all its pairs.

| Condition | Scalars | Raw bytes | Bits 1–9 | Bits 10–26 | Bits 27–40 | First L image |
|---|---:|---:|---:|---:|---:|---|
| No extra condition | 49 | 94 | 1,517 | 1,617 | 1,685 | [8-L](out/core-spine/49-8-L.png) |
| Avoid F, or separately avoid A | 67 | 130 | 2,135 | 2,267 | 2,367 | [11-L](out/core-spine/67-11-L.png) |
| Avoid B | 76 | 146 | 2,450 | 2,610 | 2,722 | [12-L](out/core-spine/76-12-L.png) |
| Avoid both A and B | 94 | 182 | 3,068 | 3,260 | 3,404 | [13-L](out/core-spine/94-13-L.png) |

Each quantity is minimized separately. One witness per row realizes
all five minima together. Bit prices are unpadded and refer to a
width schedule even when that entire band is too small to hold the
data. Both readers also verified each witness at 27-L. The bottom
row equals the sum of the two middle rows less the first row in
every price column. This equality follows from the computed optima.

For example, among all these cores through 66 scalars the full 49
pairs are common. Raising the cap to any value from 67 through 75
leaves exactly 45 pairs common. At 76 or higher there are exactly 44.
Through 93 scalars every *individual* core still contains A or B.
Avoiding both first becomes possible at 94.

## Why the finite search suffices

The [checker](core_spine.py) uses the endpoint and inactive-scalar
arguments from [CORE.md](CORE.md) and the word tables from
[CORE_BITS.md](CORE_BITS.md). The first JS word is ” as `A1 B1`
on 15 and leaves ± waiting. Keep the incomplete C++ prefix and its
assignment, and either one queued scalar or none. Only an unfinished
prefix requires retaining the assignment for reachability. Exclude
states where the count of inactive queued scalars differs from the
indicator of an unfinished Shift JIS prefix. That difference cannot
decrease and must be zero at both endpoints.

Generate all changes from reachable states and stop on the first
return to simultaneous alignment. Starting from this final state,
trace predecessor edges to remove states that cannot finish.
There are 2,199 reachable nonterminal states. Of those, 493 can
finish, with 710 labeled edges among them or into the final state.
The only two uncopyable edges have the same source and target and
differ only in their mode. There is no path from the target back
to the source. No adjacent edge uses ECI 20, and the copy table
contains no aligned ECI 20 spelling of either boundary scalar.
This proves uniqueness and isolation after removing any empty
declarations and empty data segments.

An aligned copy at a complete singleton boundary can be dropped.
It leaves the entire reader state unchanged and has an aligned
offer. Deletion cannot create a forbidden subsequence. It cannot
increase any price, since the declaration and header charge for
joining two labels is at most the charge via an intermediate label.
Thus omitting these loops is safe for the lower bounds. Every
minimizing path used for equality is checked in the original readers.

For each sequence to avoid, add a counter for the length of its
longest prefix already found as a subsequence. Advance exactly when
the next pair matches the next desired pair. Choosing the earliest
match leaves every later position available. Discard the path if
any counter finishes. Run Dijkstra's algorithm with these counters,
a flag for the uncopyable event, and the last assignment and mode.
All surviving changes use Byte, Kanji or Hanzi. For bit prices,
charge the actual payload, 12 bits when the assignment changes, and
the destination header when the assignment or mode changes.

Avoiding the specified 44 pairs is impossible, as is avoiding the
46-scalar text sequence in the corresponding character search.
For the upper bounds on common subsequence length, every common
sequence must occur in F itself. Its 49 scalars are distinct.
The 67- and 76-word witnesses remove the five listed pairs between
them, and the 67-word witness lacks three entire scalars of F.

At lead at most two, the [first different uncopyable pair](CORE_SPINE_TWO.md) needs 79 scalars.

## Replay

With the [pinned dependencies](CORE.md), run the following from
the QR lab root.

    PYTHONPATH=.deps:. python3 -B core_spine.py

The [replay log](out/replay-core-spine.txt) records the graph counts,
prices and rendered versions. Word tables, text/hex input pairs and
eight verified images are under `out/core-spine/`.
