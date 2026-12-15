# The first H reduction with a full pulse needs 174 bytes

For a declared paired route containing a whole [pulse in any
phase](PULSE_REACH.md), the sharp byte threshold for a grid
reduction at correction H is **174**. The other three levels
start at 173. At H this example shrinks
[version 21](out/pulse-high/first-H-previous.png) to
[version 20](out/pulse-high/first-H-paired.png), from 3,085
to 3,017 unpadded bits. The 101² to 97² module change saves
7.76% without quiet zones.

The two symbols encode the same 92 Unicode scalars at H. Both
pinned readers recover them and C++ recovers all 174 prescribed
bytes. Compared with the 172-byte pulse input, the
[plan](out/pulse-high/first-H-paired.txt) duplicates 藩 in the
entry text and inserts C3 BF. In the paired plan the inserted
Byte segment on 28 follows Hanzi on 28, adding only 20 + 16
bits. In the expanded plan it splits Hanzi on 29. The extra
Byte segment costs 12 + 20 + 16 and resuming Hanzi costs
12 + 18 more. This adds 78 bits to X and 36 to Y.

The [91-scalar proof](PULSE_COMPACT.md) shows H cannot shrink
at that scalar count before 178 bytes. Thus the two minimal
length pairs for H are **91 scalars and 178 bytes** or **92
scalars and 174 bytes**. Every H reduction using a full pulse
requires at least as many scalars and bytes as one of these.
The proof assumes the
same clean declared grammar and pulse definition as the
[shortest-input proof](PULSE_REACH.md). It allows arbitrary
completed lead and interrupted C++ characters on both flanks.
Historical priority remains unverified.

## One extra byte

The earlier proof excludes all savings in grid area up to 172
bytes. At 173 there is just one spare byte. For a pulse in phase
j, prepend the j steps starting at ·← to its exit, spelling each
dot as B7. This extended exit has at most 106 bytes by the entry
length bound 43+b(j), the 24 pulse bytes and the b(j) bytes just
prepended.

Repeat the [unbounded-lead search](pulse_reach.cpp) at scale 16
using the byte potential, threshold 106, forward budget 576 and
reverse budget 1,119. There are 28,610,868 forward and
21,304,814 reverse keys, with 14 contacts on the crossing
edge. For recovery allow one byte of slack. In either distance
table, starting at a contact endpoint v of distance d, follow
every predecessor u of charge w satisfying

    distance(u) + w ≤ d + 1.

This includes all paths up to 106. Indeed, replacing any
suboptimal prefix or suffix of such a path by a cheaper one
cannot save more than one byte, since the earlier certificate
excludes even relaxed paths of length below 105. At the budget
crossing, cheaper prefixes to its two endpoints still make
the edge a contact. The search tests that edge even if it would
fit the forward budget from a cheaper prefix. The recovery rule
may overinclude paths by allowing repeated slack. Reapplying
the true byte budget after restoring all labels is sufficient.

This yields 227 keys with completed lead at most three. Restore
all 1,007 labels as in the [minimum scalar proof](PULSE_COMPACT.md),
including dropped singleton rotations and the final triple.
The only move from ·← again consumes a Hanzi dot on 15.
Hence no B7 was prepended and j = 0. The original entry uses
at most 44 bytes. If it had an interrupted character, advancing
six steps with one-byte dots would give an interrupted entry to
·⊥ in at most 53 bytes. The [entry proof](PULSE_HEAD.md)
excludes everything below 67 in that case.

## Capacity test

On the complete entry graph and the restored exit graph use
the same assignment, mode and aligned copy vectors as the
[91-scalar proof](PULSE_COMPACT.md). Retain the largest copy
price and the least paired price separately at each state and
byte count. All transitions increase the count. Discard a
state if even a shortest remaining path would exceed the byte
budget. The pulse is included in the first two price rows.

| Part | Bytes | Maximum copy | Minimum paired |
|---|---:|---:|---:|
| Entry and pulse | 43 + 24 | 1,509 | 1,301 |
| Entry and pulse | 44 + 24 | 1,549 | 1,244 |
| Exit | 105 | 1,498 | 1,671 |
| Exit | 106 | 1,506 | 1,614 |

The spare byte can also occur outside the excursion. One
exterior byte necessarily spells a common scalar and can be
copied for at most 40 bits, with 12 for a declaration, 20 for
a Byte header and eight for data. Removing it cannot raise
the paired cost of the excursion. A leading exterior word can
pay the initial declaration itself, and a one-byte word cannot
share the opening Hanzi segment.

Combining the three allocations at middle widths gives X ≤ 3,047
and Y ≥ 2,915, with X the expanded minimum and Y the competing
paired pulse route. Narrow Y is at least 2,915 − 8·173 = 1,531,
above 9-H. Since 19-H holds 2,728 and 20-H holds 3,080, the
paired symbol needs at least version 20 while the expanded
symbol fits by version 20. This closes the last byte gap.

Run `PYTHONPATH=.deps:. python3 -B -u pulse_high.py` in the
pinned environment with a little-endian C++20 compiler. The
[verifier](pulse_high.py) also checks both fixed-input minima
at every width and re-reads both symbols. See the
[recorded replay](out/replay-pulse-high.txt).
