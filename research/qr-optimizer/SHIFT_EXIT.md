# A sharp cost for crossing on Shift JIS

In the [forward interval](ONE_ASSIGNMENT.md) with one assignment
after shared Hanzi, suppose that final assignment supports multibyte
words. The comparison fixes text, concatenated bytes and correction
level under the [same two grammars](README.md). The following statements
apply to the interval ending on that assignment. Other labels can
occur after the interval.

* **Exact alignment is impossible** on any of the four multibyte pages.
* A crossing requires Shift JIS, ECI 20, and at least **20 units of
  non-native excess** on that assignment. This counts base bytes beyond
  one per scalar, discounting one for each eligible two-byte base word.
* At that minimum excess, the Shift JIS portion alone requires **426,
  440 and 440 bits** at the three count widths. These prices include
  its declaration and mode headers.
* A complete pair of symbols attains the excess and all three local
  prices. The lower bound is local. The entire example is separately
  optimal for its input at narrow widths.

## Five possible entry queues at equality

Let x and y be the base and expanded words of the same scalar. With
q pending expanded bytes and the new residual r, q+y=x+r.
Inverting this step from r requires that x+r end in y. Remove that
suffix. The replay includes the overlap case when only one byte
of a two-byte y survives in r. ASCII can rotate freely.

At alignment x=q+y. Inspecting the complete word catalogue, only
GB2312 and Shift JIS can do it. The possible nonempty queues obtained
by reversing the terminal and then **any number** of steps are

| Assignment | Terminal queue | Entire reverse closure |
|---|---|---|
| GB2312 | E4 | E4, D1 |
| Shift JIS | EF BD | EF BD, BD EF, EF BD BD EF |

An uncatalogued UTF-8 identity cannot close a nonempty queue. None of
these queues has either permitted form after S, namely an intact
A1 A4 followed by shared cells or rotations, or an initial A4 with
the [split-dot constraints](ROUND_PRICE.md).

At a crossing, x must have three bytes, with a one-byte y in the
middle and one pending byte on either side of the step. There is
only one rule. Halfwidth `ｽ` has x = EF BD BD and y = BD. The
pending expanded EF becomes a pending **base** BD. Charge two
units and run the same inverse search from EF, in order of total
excess. Each queue is expanded only at its lowest cost. This is
safe because the allowed earlier steps depend only on the queue.
All costs are nonnegative and each bucket is exhausted including
its zero-cost continuations. Each inverse move can increase length
by at most d plus one. Termination at this cap is certified directly
by the finite exhausted sets in the replay.

| Excess through | Distinct queues from the crossing | Possible entries |
|---:|---:|---:|
| 2 | 2 | 0 |
| 10 | 261 | 0 |
| 15 | 12,220 | 0 |
| 18 | 178,261 | 0 |
| 19 | 429,609 | 0 |
| 20 | 1,055,585 | 5 |

All five candidates end with A1 A4. The preceding bytes are

    B7 D4 B3 D7 E9 97 E9
    DC C4 BB 8B E6 B3 F3
    DC C4 BB 8B F5 B9 F3
    DC C4 BB C7 F8 B3 F3
    DC C4 BB D4 A2 B9 F3

## Turning excess into bits

Write D(q) for the least excess from q to the crossing. Any path
attaining 20 from an admissible entry must have D(q) = d + D(r)
at each step. Otherwise replacing its suffix by a cheaper one
would contradict the exclusion through 19. Traverse just these
edges in the forward direction. Use the state (queue, last mode)
and charge one declaration, Byte or Kanji headers at each change
and eight bits per byte or thirteen per native cell. Relax ASCII
rotations to zero cost, retaining the previous mode. A true crossing
ends the search. The first terminal cost is minimal by nonnegative
edge prices. Each band settles 222 nonterminal states.

## Physical example

The [replay](shift_witness.py) gives every word of both spellings.
It uses the fourth queue above after the dot. Its next 31 characters
have 51 Shift JIS bytes. At narrow widths use 30 Byte bytes,
ten Kanji cells and one Byte byte. The local cost is

    12 + (12 + 240) + (12 + 130) + (12 + 8) = 426.

At wider widths one Byte segment gives 12 + 20 + 408 = 440.
After the crossing, four more characters `НЭ葸ľ` restore alignment.
The first two use assignment 7, the third 29 and the fourth 26.
The expanded bytes are BD CD DD DF C4 BE and the base words
are CD, DD, DF C4 and BE. The extra BD comes from the crossing.

The complete input has 53 characters and 84 bytes. The optimizer
and the independent [projection](PROJECTION.md) agree on 1,075
expanded bits at narrow widths. Optimizing both spellings gives

| Level | Base version | Base bits | Expanded version | Expanded bits |
|---|---:|---:|---:|---:|
| L | 8 | 1,434 | 6 | 1,075 |
| M | 9 | 1,434 | 8 | 1,075 |
| Q | 13 | 1,663 | 10 | 1,206 |
| H | 15 | 1,663 | 12 | 1,206 |

Run `python3 shift_exit.py` and `python3 shift_witness.py`.
The latter renders both matched spellings and the optimized pairs
and checks both readers. Images are in `out/shift`. This derivation
has no verified historical priority.
