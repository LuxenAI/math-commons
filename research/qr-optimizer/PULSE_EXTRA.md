# A one-scalar increase changes the attainable grids

At **92 Unicode scalars** a declared paired route containing any
rotation of the [pulse](PULSE_REACH.md) can save at most **422
bits** at version 10–26 widths. The sharp paired minimum is
2,634 bits. Both Q and H can drop by two versions, compared with
one at the [91-scalar minimum](PULSE_COMPACT.md). These are the
best possible grid reductions in the 92-scalar class.

| Level | Bytes | Expanded → paired | Unpadded bits | Area saved |
|---|---:|---|---|---:|
| L | 184 | [13](out/pulse-extra/medium-L-previous.png) → [12](out/pulse-extra/medium-L-paired.png) | 3,060 → 2,666 | 11.26% |
| M | 184 | [15](out/pulse-extra/medium-M-previous.png) → [13](out/pulse-extra/medium-M-paired.png) | 3,060 → 2,666 | 19.70% |
| Q | 191 | [19](out/pulse-extra/quartile-Q-previous.png) → [17](out/pulse-extra/quartile-Q-paired.png) | 3,177 → 2,807 | 16.46% |
| H | 184 | [21](out/pulse-extra/saving-H-previous.png) → [19](out/pulse-extra/saving-H-paired.png) | 3,125 → 2,703 | 15.21% |

L and M use one input. Q and H each require another. **At
least three distinct inputs** are needed to attain the four
maxima, even if each level can choose a separate pulse plan
for a fixed input.

Each row preserves text, raw bytes and correction level. Every
rendered pair passes both pinned readers. Area counts modules
without quiet zones. The [H plan](out/pulse-extra/saving-H-paired.txt)
attains the maximum bit saving. Other inputs attain the
[paired minimum](out/pulse-extra/minimum-M-paired.png) at
2,960 → 2,634 bits and the [expanded maximum](out/pulse-extra/maximum-Q-previous.png)
at 3,229 → 3,131 bits. Historical priority remains unverified.

## At most one extra step

Use the clean declared grammar and pulse of the [length
proof](PULSE_REACH.md). X is the minimum expanded cost and Y the
price of a pulse route. Both use middle-width counts. The
competing route may have arbitrary completed lead, interrupted
C++ characters and any of the twelve starting phases.

For a start in phase j prepend the j canonical steps to the
exit with a B7 dot first if j is positive. The resulting
exit has at most 54 scalars, since entry requires 26+j and
the pulse uses twelve. Repeat the [two-sided search](pulse_reach.cpp)
with scale 24, threshold 54, and [one unit of slack](PULSE_HIGH.md).
Forward budget 446 explores 12,212,134 keys and reverse budget
849 explores 13,382,152. There are fourteen contacts inside the
budget and eighteen on the crossing edge. Recovery leaves 229
keys with completed lead at most three. Restoring labels gives
1,018 moves including singleton rotations and the ending triple.
The only first step from ·← is Hanzi on 15. Therefore j = 0.

The entry has 26 or 27 scalars. Extending to ·⊥ adds six,
still below the [37-scalar threshold](PULSE_HEAD.md) for an
interrupted C++ character. Reuse the complete entry graph and
the [aligned-copy product](PULSE_COMPACT.md). Allow a path of
length at most one above the respective minimum on each side.
Keep separate states for each scalar count and raw length.
Prune only when even a shortest remaining path exceeds the
limit or another prefix at the same state has at least as much
copy cost and no more paired cost.

There are 152 entry and 56 exit price records. Combining them
at the fixed pulse boundary gives 3,934 pairs with one extra
interior scalar, and 1,113 pairs at the minimum scalar count.
For an extra interior scalar the [verifier](pulse_extra.py) gives

    X ≤ 3,229,    Y ≥ 2,634,    X − Y ≤ 422.

## An exterior scalar

The remaining case is a minimal 91-scalar excursion plus
a single exterior scalar, before or after it. Both decoders
must be aligned on that scalar. Its word can be copied at
a cost of at most 64 bits, allowing 12 for an assignment, 20
for a Byte header and four bytes of data. An existing Byte
word uses the same declared spelling, a Kanji word can use
assignment 20 and a Hanzi word can use 29 or 30. The checker
verifies that none of the twelve Hanzi words missing from
this aligned alphabet decodes to its JS character on any
admitted assignment. A packed ASCII word can use a 40-bit
standalone Byte segment.

The paired price increases by at least the payload. Removing
a leading assignment simply restores the original declaration
at the first Hanzi segment. Each excursion starts and ends
in Hanzi. An exterior word either pays a separate header or
shares a Hanzi segment and adds thirteen bits. Thus the paired
price increases by at least thirteen. The increase in X − Y
relative to the copy bound is at most 36 bits. Byte, Kanji
and Hanzi copies need at most 32 overhead bits, while the
40-bit ASCII option credits at least four bits of paired data.

Applying these increments to the [91-scalar bounds](PULSE_COMPACT.md)
gives X ≤ 3,207, Y ≥ 2,648 and X − Y ≤ 416. This preserves
all three inequalities for the interior case. At narrow
widths Y is at least 2,634 − 8·92 = 1,898, above 9-L. Taking
the first versions that fit the upper bound for X and the lower
bound for Y gives the first table. The witnesses certify that
both limits on version are simultaneously attainable for each
level.

## Why three inputs are necessary

The M maximum requires Y ≤ 2,672. At that cutoff the interior
frontier gives X ≤ 3,060. With an exterior scalar, the underlying
91-scalar route must cost at most 2,659. There the frontier
gives a gap of at most 354, so X ≤ 2,672 + 354 + 36 = 3,062.
The H maximum requires X ≥ 3,081, ruling out a shared M and H
input. The Q maximum requires X ≥ 3,177. Sharing its input
with H or M would need Y ≤ 2,728, a gap of at least 449.
The 422-bit bound precludes this. For any fixed text and
prescribed bytes X is independent of level.

Run `PYTHONPATH=.deps:. python3 -B -u pulse_extra.py` with
the pinned dependencies and a little-endian C++20 compiler.
The [replay](out/replay-pulse-extra.txt) checks all fixed-input
prices at every width independently of the frontier and reads
all twelve PNGs.
