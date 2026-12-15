# Shortest inputs with a strict paired saving

Compare the [declared paired search](paired.py) to the [expanded
optimizer](optimize.py) on the **same Unicode text, raw bytes and
correction level**. Use the [pinned readers and grammar](QUEUE_MEET.md),
including all five modes and arbitrary completed lead. The global
minima are simultaneous.

| Improvement | Least Unicode scalars | Least raw bytes | Verified example |
|---|---:|---:|---|
| Fewer bits at fixed count widths | 42 | 80 | 1349 → 1329, 1477 → 1457, 1521 → 1513 |
| Smaller minimum Model 2 version | 43 | 82 | [15-H](out/short-input/43-H-previous.png) → [14-H](out/short-input/43-H-paired.png), 1582 → 1532 bits |

The first input also maximizes the saving under either limit,
42 scalars or 80 bytes. It saves 20, 20 or 8 bits across the three
widths. The second reduces the grid from 77×77 to 73×73. These
claims concern the specified optimizer comparison. Other reader
contracts and historical priority remain unverified.

## Shortest version wins by correction level

These are all minimal pairs of lengths. At M the shortest text
requires four additional bytes compared with the shortest raw
payload. Every example reaches the [smallest possible destination
version](EARLIEST.md) at that level.

| Level | Scalars | Bytes | Expanded → paired versions | Bits at those versions |
|---|---:|---:|---:|---:|
| L | 45 | 86 | [9](out/short-input/45-L-previous.png) → [8](out/short-input/45-L-paired.png) | 1554 → 1487 |
| M | 43 | 87 | [10](out/short-input/43-M-previous.png) → [9](out/short-input/43-M-paired.png) | 1618 → 1454 |
| M | 44 | 83 | [10](out/short-input/44-M-previous.png) → [9](out/short-input/44-M-paired.png) | 1634 → 1444 |
| Q | 44 | 83 | [13](out/short-input/44-Q-previous.png) → [12](out/short-input/44-Q-paired.png) | 1652 → 1644 |
| H | 43 | 82 | [15](out/short-input/43-H-previous.png) → [14](out/short-input/43-H-paired.png) | 1582 → 1532 |

## Ruling out larger leads

Use the [two-direction search](MULTI_LEAD.md), with all 1,203,932
audited edges and no charge for assignments or segment openings.
Measure once by scalar count and once by raw bytes. Each word
costs one scalar. For a byte bound charge one byte for packed words
and single-byte spellings, two for native or longer Byte words.
For a copying rotation, charge one byte if any one-byte spelling
is possible and two otherwise. Deleting singleton rotations can
only decrease either measure. The opening ” costs one scalar or
two bytes, and the terminal triple costs three or six.

| Metric | Limit | Forward | Reverse | Forward keys | Reverse keys | Common | Common with lead ≥2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Scalars | 44 | 17 | 27 | 742744 | 1041186 | 21 | 0 |
| Bytes | 85 | 32 | 54 | 1375621 | 1149659 | 21 | 0 |

Choose the last cut within the forward budget F, keeping the
terminal triple intact. If this cut immediately precedes that
triple, the reverse budget B suffices. Otherwise the next charge
is at most M, one scalar or two bytes. The prefix costs at least
F+1−M. Since the limit is F+B+1−M, the suffix costs at most B.
Any excursion reaching lead two would give a common key with
the flag set on at least one side. Neither terminal triple reaches
lead two. The tables therefore allow only lead zero or one.

## Bounding the gap and both prices

Use [the one-lead transitions and aligned copy](EARLIEST.md).
Filter by shortest lengths to and from each state, retaining
3,887 edges through 44 scalars or 3,858 through 85 bytes. Each
retained word admits a declared aligned copy and none is U+FEFF.
The shortest divergent interval needs at least 33 scalars or
63 bytes. Either limit thus permits at most one such interval.
With none, the paired plan already has an aligned copy.

Let Y be the standalone paired cost of the interval, C the cheapest
aligned copy matching each JavaScript word on the same bytes.
At every step update the normalized aligned cost row. Record the
increase in C and the increment δ of C−Y. At fixed paired state,
row and remaining length, maximize the sum of further increments
by taking the best outgoing δ plus its recursively computed
continuation. The terminal value is zero. Every step consumes
positive length.

With j nonempty sides outside the interval, reserve at least j
units of length. As in [the join proof](EARLIEST.md), no mode
opening is shared across either end. At most j declarations of
12 bits are lost when copying the interval. The full saving is
at most C−Y+12j. Maximizing over j from zero to two gives

| Inclusive length bound | Widths 1–9 | 10–26 | 27–40 |
|---|---:|---:|---:|
| 41 scalars | −18 | −22 | −36 |
| 42 scalars | 20 | 20 | 8 |
| 79 bytes | −6 | −10 | −24 |
| 80 bytes | 20 | 20 | 8 |

These bounds apply to plans with a divergent interval. For a
strict winner require C−Y ≥ 1−12j. Retain this minimum as one
extra integer in the recursion, subtracting δ after each step.
Reject when the maximum future gap falls short. Minimize the
remaining Y and add at least 18 bits per nonempty side for an
opening and payload. This gives paired lower bounds of 1329,
1457 and 1513 bits under both search limits.

Use the same condition when maximizing C. When j is zero, there
are no outside costs. Otherwise, at the terminal state, charge
all unused units including those reserved for the j sides. Each
outside word can afford its own declaration and header. A scalar
costs at most 56 bits at narrow widths or 64 otherwise, since
a Byte spelling has at most four bytes. Per raw byte the bounds
are 32 or 40, also covering packed modes and two-byte native
cells. For a joint limit, track both remaining lengths and take
the smaller outside allowance. At wide widths simply charge
the per-unit maximum for the entire input.

| Inclusive length limits | Narrow aligned upper | Middle | Wide | Levels excluded |
|---|---:|---:|---:|---|
| 42 scalars | 1373 | 1520 | 2688 | All |
| 43 scalars | 1461 | 1622 | 2752 | Q |
| 43 scalars and 86 bytes | 1456 | 1614 | 2752 | M |
| 44 scalars | 1546 | 1720 | 2816 | L |
| 81 bytes | 1417 | 1576 | 3240 | All |
| 82 bytes | 1449 | 1616 | 3280 | M, Q |
| 85 bytes | 1549 | 1736 | 3400 | L |

A version improvement requires capacity at least the paired
lower bound and strictly below the aligned upper bound. The
checker tries all 40 capacities per listed level and none
qualifies. In particular 14-H holds exactly 1576 bits and 9-M
holds 1456. At M this leaves at least 87 bytes for a 43-scalar
winner, and at least 83 bytes for any longer winner.

## Replay

Run `PYTHONPATH=.deps:. python3 -B short_input.py` from this
directory. The [replay](short_input.py) regenerates both
transition tables, builds the [C++ checker](multi_lead.cpp),
verifies the bounds, [checks every witness](earliest.py)
including implicit alternatives and renders the PNGs and traces
in `out/short-input`.
