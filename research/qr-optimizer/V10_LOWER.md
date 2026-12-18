# Implicit Hanzi at the version 10 boundary

Fix the Unicode string, concatenated payload bytes and correction level.
Assume the reversible grammars in README.md and a base spelling. Let X be
the minimum base price with version 1–9 widths, relaxing count overflow.
Let Y be the price of **any expanded spelling with no ECI declaration
and at least one Hanzi cell outside the strict base table**, at the same
widths. Then

    4Y − X ≥ 720.

In fact, if G is the greedy base Byte cover price defined below,

    4Y − G ≥ 720.

The second result strengthens the earlier 704 threshold by 16.
Since G is a multiple of eight and G ≥ X, this gives
Y ≥ 2 ceil(X/8) + 180. At each version boundary here this contributes
one more bit than directly rounding (X + 720)/4.

The estimate applies at all lengths in this price model. For a physical
base version 10, X exceeds version 9 capacity. A price fitting version 9
cannot overflow a narrow count in any mode. The bound therefore gives
the following consequences for this branch alone.

| Level | Version 9 capacity | Required expanded bits | Version 4 capacity |
|---|---:|---:|---:|
| L | 1,856 | 646 | 640 |
| M | 1,456 | 546 | 512 |
| Q | 1,056 | 446 | 384 |
| H | 800 | 382 | 288 |

At H this branch also misses version 5, which holds 368 bits. Expanded
plans with declarations or only strict cells need separate bounds. No
sharpness or priority claim is made for the constant.

The [mode-dependent calculation](IMPLICIT_PRICES.md) strengthens
720 to 780 under these assumptions.

## Why a finite calculation suffices

Use the [implicit reduction](IMPLICIT_GLOBAL.md) with base words x
and expanded words y. The driver regenerates all pairs, including all
allowed implicit byte guesses. UTF-8 has only 14 and 17 reachable
positive residuals in the two orientations, with no incompatible cell.
For Latin-1 and Shift JIS, a positive expanded lead can grow by at most
one byte per scalar. A negative lead cannot return to zero, since the
tables exclude any longer y ending in x. Hence a marked cell must lie
between two alignments with strictly positive expanded lead inside.
For pending bytes q the step to r satisfies

    q + y = x + r.

ASCII rotates q when possible. Erase ASCII prices and keep every such
rotation. The three possible positive starts have x = A1 and y among
A1 A6, A1 AE and A1 B1 in hex. All open Hanzi. Reserve 64 units of score
for this initial header. Keeping that full header is valid even if the
retained interval starts partway through a segment.

Cover base non-ASCII words by the fewest contiguous runs sharing a Byte
assignment. Intersecting the masks and opening on the first empty
intersection is optimal by the longest-prefix argument. Attach ASCII to
neighboring runs. Neither surviving guess permits U+FEFF. At narrow widths
the cover costs at most eight bits per raw byte and 24 bits per opening.
Allocate the raw-byte term by y, since both concatenations agree. Then
4Y minus this upper bound on X charges at least

* 12 for each native cell or 24 times the excess bytes over one for
  a non-ASCII Byte word,
* 24 per saved opening in the greedy cover,
* four times the header width at each mode change, giving 64 when
  entering Hanzi and 48 otherwise.

ASCII contributes nonnegative score even at the Numeric rate. For Latin-1
add three times the byte-weight difference w(x)−w(y) from envelope.py.
This sums to zero on an aligned interval. The table check in
implicit_global.py verifies that all adjusted unit charges stay
nonnegative. Omitting the exterior of the interval is safe. Saved
openings on disjoint intervals sum to at most those on the whole string,
since concatenating their individual covers is feasible.

## The threshold test

A counterexample would leave at most 655 units after the first header.
Given a forward cap L, stop at the first step crossing L. If there is
no crossing, the forward search must see a marked return to alignment.
Otherwise the remaining suffix has score at most 654−L. Run it backward,
swapping x and y and reversing both words for matching. Keep the original
unit charges. Charge a mode change by the width of the mode entered in
the forward direction. Reversal preserves the minimum run count. Dropping
the mode change and any extra saved opening across the cut can only
decrease the combined score. The pending bytes immediately after the
crossing must equal a suffix residual in reverse byte order.

The search key includes pending bytes, current mode, assignment
intersection and whether a marked cell has appeared. A cheaper visit to
the exact same key admits every subsequent transition at the same extra
cost. If the replacement delays the crossing, the same suffix yields
either a later crossing within the threshold test or an early alignment.
An evicted cache entry merely permits repeated work. The suffix table
keeps signatures of reachable residuals with an OR of their marked flags.
Hash collisions admit extra possible joins. They cannot hide one. A
possible join, early marked alignment or table overflow fails the replay.

Run `python3 -B v10_lower.py` after the setup in README.md. The script
compiles v10_lower.cpp with a C++20 compiler and constructs temporary
tables locally. Neither orientation admits a marked join.

| Guess | Forward cap | Reverse cap | Reverse signatures | Bridge tests |
|---|---:|---:|---:|---:|
| Shift JIS | 318 | 336 | 76,817 | 41,317,912 |
| Latin-1 | 306 | 348 | 43,308,996 | 517,313,635 |

The counts describe the local replay. Cache collisions and traversal
order may change the work done on another implementation.
