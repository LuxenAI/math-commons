# An exact five-extra-byte bound with only sixteen equality prices

In the [paired QR Model 2 grammars](README.md) fix Unicode text and
the entire raw payload. Let X be the least strict price and Y the
unpadded price of **any** expanded plan, both at version 1–9 widths
with count overflow relaxed. Assume a strict spelling exists. Let t
be the sum of length minus one over the expanded plan's Byte-mode
scalars.

For **t=5 and X ≥ 357**,

    4Y − X ≥ 535.

Equality is possible **exactly at Y = 577, 585, …, 697**, in steps
of eight. All sixteen prices are attained by plans that minimize Y
for their respective inputs, even when competing plans may have other
counts. For example, X=1,773 requires at least 577 bits at t=5,
sixteen more than [the unrestricted lower bound](STAIRCASE.md).
These are synthetic inputs. Historical priority is unverified.

The extra three points above 532 come from an isolated first Kanji
in **every** surviving strict spelling in the search. The word
E9 AC represents 鬯 in Shift JIS. Its strict Byte cost would be
40 bits. Kanji costs 37. The expanded first word for the same
character is UTF-8 E9 AC AF. That one-byte difference is followed
by three more UTF-8 words before the first change of assignment
in the examples.

## Proof

For a [copyable plan](V1.md) we have X ≤ 8Y/5, so 4Y−X ≥ 3X/2 > 535.
For an [incompatible implicit plan](V10_LOWER.md) the lower bound
is 720. It remains to analyze a declared plan with an exceptional
middle dot in assignment-30 shared Hanzi.

Assume 4Y−X ≤ 535. Take a [positive interval](BOUND224.md) around
the dot in either orientation. Use the strict Byte allocation G,
charging eight bits per expanded payload byte, 24 per greedy run
on the strict masks inside the interval and 24 per non-ASCII
scalar outside. The total strict and expanded payload lengths
agree. Assigning the declared pages this way shows G ≥ X. Since
G is a multiple of eight, 4Y−G is a multiple of four and at most 532.

Write p for the retained price, u for the interval's share of G
and k for its retained count. The ordinary score 4p−u charges
four per opening bit, 12 per native cell, 24 per greedy join and
24 per extra Byte byte. Each extra Byte byte outside the retained
part also adds 24. ASCII adds nonnegative score even in Numeric
mode. Thus at every step

    (4p−u) + 24(5−k) ≤ 4Y−G ≤ 532.

Use [the folded search](STAIRCASE.md) with ordinary score cap 534,
equivalent to 532 here by divisibility. The optional QR_FIVE check
reserves the missing count as above. Before the dot also reserve
12 score units for its native data and 96 for a necessary later
declaration. An additional 112 are required unless assignment 30
is already active, by [the exit argument](BOUND352.md). Retain
k in the state. The exact price is kept through 800 bits, followed
by residues modulo eight. At the same state and retained price
or residue, the smaller score dominates every continuation.

Set a flag when the first pair of words is E9 AC and E9 AC AF
on expanded assignment 26. This opening costs 48 bits. The next
retained non-ASCII step clears the flag if its strict mask has a
common page with the first. All later retained steps have positive
price and folding starts well above 48. The remaining flag therefore
certifies a separate first greedy run. The search includes the flag
in both state equality and terminal summaries.

The sweep visits 4,772,630 forward and 6,395,957 reverse states.
All twelve terminal summaries are forward with aligned Byte
endpoints, k=5, the first-run flag set and 4p−u=532. Their prices
are precisely

    p = 577 + 32i + 8j,    0 ≤ i ≤ 3,    0 ≤ j ≤ 2.

There are no summaries at the folding threshold or beyond. These
are therefore exact prices. As 4Y−G ≤ 532, no score remains for
any omitted header, ASCII Byte or extra native cell. Every omitted
word is a non-ASCII singleton. No leading singleton fits the initial
UTF-8 assignment. The first strict run is therefore physically first.
Replace it by a declared Kanji segment. This saves three bits without
changing the strict payload or disturbing any later run. A following
U+FEFF could not have depended on E9 AC as a UTF-8 predecessor,
since its preceding scalar 鬯 was encoded in Shift JIS. Hence

    X ≤ G−3 = 4Y−535.

Two or more omitted singletons would all follow the aligned end on
the final Byte page. Copying them in one strict run saves at least
24 additional bits. Equality thus requires Y=p or Y=p+8, producing
exactly the stated set of sixteen candidate prices.

## Construction and physical checks

A forward trace keeping the missing-count reserve gave the opening
鬯ЏŴŹ. The pending bytes after it are C5 B4 C5 B9. Enumerating
singleton words on assignment 4 with disjoint successive strict
masks gave four paths of lengths 30, 34, 38 and 42 to residual
A1 B1 B7 A5. Then § on 4 and · in shared Hanzi leave A5 A7 A1 A4.
The assignment-22 endings have 18 through 21 scalars. The last
extends the third by one singleton after alignment. All words and
hexadecimal payloads can be generated with
`period_five.example(y)`.

For these examples the middle-width strict price is Z=5Y−686.
For an actual version at least 10 the strict symbol uses Z in this
table. The theorem always uses the narrow-width X. Each entry gives
the first strict and expanded versions at the same correction level.
In every row the expanded symbol uses Y.

| Y | X | Z | L | M | Q | H |
|---:|---:|---:|---|---|---|---|
| 577 | 1773 | 2199 | [9→4](out/period-five/577-L-expanded.png) | 12→5 | 15→6 | 17→8 |
| 585 | 1805 | 2239 | 9→4 | 12→5 | 15→6 | 17→8 |
| 593 | 1837 | 2279 | 9→4 | 12→5 | 15→6 | 18→8 |
| 601 | 1869 | 2319 | 11→4 | 12→5 | 15→6 | 18→8 |
| 609 | 1901 | 2359 | 11→4 | 13→5 | 15→7 | 18→8 |
| 617 | 1933 | 2399 | 11→4 | 13→5 | 16→7 | 18→8 |
| 625 | 1965 | 2439 | 11→4 | 13→5 | 16→7 | 18→8 |
| 633 | 1997 | 2479 | 11→4 | 13→5 | 16→7 | 18→8 |
| 641 | 2029 | 2519 | 11→5 | 13→5 | 16→7 | 19→8 |
| 649 | 2061 | 2559 | 11→5 | 13→5 | 16→7 | 19→8 |
| 657 | 2093 | 2599 | 12→5 | 13→5 | 16→7 | 19→8 |
| 665 | 2125 | 2639 | 12→5 | 13→5 | 17→7 | 19→8 |
| 673 | 2157 | 2679 | 12→5 | 14→5 | 17→7 | 19→8 |
| 681 | 2189 | 2719 | 12→5 | 14→5 | 17→7 | 19→8 |
| 689 | 2221 | 2759 | 12→5 | 14→6 | 17→7 | 20→9 |
| 697 | 2253 | 2799 | 12→5 | 14→6 | 17→7 | [20→9](out/period-five/697-H-expanded.png) |

Run `python3 period_five.py` after [setup](README.md) and the linked
prerequisites. The [replay](out/replay-period-five.txt) regenerates
the bounds and checks all 128 symbols with the two readers.
Independent [packing bounds](cuts.py) certify X, Y and Z for each
input. The [projection](PROJECTION.md) also certifies Y.
