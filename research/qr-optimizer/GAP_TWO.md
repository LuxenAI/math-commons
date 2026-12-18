# Minimum excess bytes for a two-version reduction

Let K be raw bytes minus Unicode scalars. Among fixed inputs on
which the declared paired optimizer saves **at least two QR Model 2
versions** over the expanded optimizer, the smallest K values are
39, 41, 42 and 39 at L, M, Q and H respectively.

| Level | Least K | Scalars | Bytes | Versions | Bits at these versions | Paired spare |
|---|---:|---:|---:|---|---:|---:|
| L | 39 | 61 | 100 | [11](out/gap-two/L-previous.png) → [9](out/gap-two/L-paired.png) | 2,197 → 1,855 | 1 |
| M | 41 | 47 | 88 | [11](out/gap-two/M-previous.png) → [9](out/gap-two/M-paired.png) | 1,735 → 1,454 | 2 |
| Q | 42 | 129 | 171 | [15](out/gap-two/Q-previous.png) → [13](out/gap-two/Q-paired.png) | 2,091 → 1,933 | 19 |
| H | 39 | 666 | 705 | [28](out/gap-two/H-previous.png) → [26](out/gap-two/H-paired.png) | 5,025 → 4,767 | 1 |

Each row uses one Unicode string, one prescribed raw byte sequence
and one correction level. All eight symbols passed both pinned
readers. The H example exceeds the capacity of 27-H by just one
bit. Its extra saving comes from changes to 69 packed segment
headers. There is no claim these examples minimize the text or
payload length separately.

Use the clean alphabet, five modes, pinned readers and definitions
of X and Y in the [single-version result](GAP_SAVINGS.md).
The proof compares minimum grammar versions. A decoder failure
on a competing image cannot establish a price bound. Other reader
contracts and historical priority are unverified.

## Exhausting the destinations

Let B(v) be capacity at the given level. If the paired plan fits
v and the expanded plan first fits at v+2 or later, then

    Y ≤ B(v)    and    X ≥ B(v+1) + 1

using the respective headers of v and v+1. The [onset](EARLIEST.md)
and the limit v ≤ 38 leave 113 destinations. In 107 of them
the widths agree. For every K below the claimed threshold the
[fixed-width maximum](GAP_SAVINGS.md) is no larger than
B(v+1) − B(v). This excludes all 107.

To handle a change of widths take a = 4 at v = 9 and a = 20
at v = 26. Put b = a + 1. A necessary condition is

    aX − bY ≥ a(B(v+1) + 1) − bB(v).

For every smaller K there is just one interval of disagreement.
Compute the largest aC − bY inside it by the [normalized cost
recurrence](gap_savings.py), with the aligned copy C priced at
the larger width. The table below includes the exterior allowances
proved next and maximizes over every permitted interior charge h
and whole-input charge K below the claimed threshold.

| Level | v | Largest upper bound | Required |
|---|---:|---:|---:|
| L | 9 | −614 | −508 |
| M | 9 | −367 | −364 |
| L | 26 | 115 | 4,740 |
| M | 26 | 1,471 | 2,084 |
| Q | 26 | 2,205 | 2,628 |
| H | 26 | 115 | 372 |

In particular the one-bit strict miss in the inequality matters
at M. The [log](out/replay-gap-two.txt) gives all interior maxima.

## Exterior at the 9 to 10 boundary

Copy the prefix and suffix outside the disagreement using their
own declarations and aligned modes. When the prefix ends on
assignment 15, the first interval declaration may already have
been counted. Allow 5 × 12 = 60 for this overlap in Y. A suffix
requiring the previous assignment 26 can restore it at a cost
of 4 × 12 = 48 in X. The endpoints cannot share native headers
with either exterior.

The remaining exterior charge is 4 times the middle cost minus
5 times the narrow cost. Each declaration contributes −12.
A Byte segment of n bytes contributes 20 − 8n, at most 12.
Native segments and packed segments of at least two characters
contribute at most −12. Here packed means Numeric or Alphanumeric.

Fold a one-character packed segment just before a Byte segment
into that Byte segment. Every Byte assignment accepts its ASCII
byte. Drop or move a declaration used only for the packed word.
This reduces the narrow price, so an upper bound against the
reduced price suffices. Merge adjacent Byte segments on the same
assignment. Packed declarations can always be delayed to the
next word requiring them.

Charge each Byte segment to a preceding declaration if immediately
available, otherwise to its preceding non-Byte segment. Every such
pair has nonpositive charge. Only a first Byte segment with no
declaration can lack a partner, giving at most 12 per side.
This proves the allowance 60 + 48 + 24 = 132 when h < K.

If h = K only single-byte words occur outside. The prefix allowance
is at most 60. Indeed without a reused declaration it needs at
most 12. With reuse there is at least one prefix declaration.
Whenever an undeclared ASCII Byte segment is immediately
followed by a declared Byte segment, move the declaration before
the ASCII and merge the segments. This works for every undeclared
Byte segment, including one following packed words. All 95 clean
ASCII characters have their literal bytes on every Byte assignment.
Now each chain of consecutive Byte segments needs at most one
12-unit credit after paying its internal declarations. The
non-Byte separators pay all but the first credit. The first
declaration cannot be internal to any chain and pays that credit.

In the suffix, initial ASCII under 26 can use 29 instead. If the
first segment is an unpaid Byte segment, it can join the last
aligned 亥 on 29. Even if that last word was Hanzi, it occupies a
segment by itself since the preceding 比 on 94 E4 cannot use that
label. Changing 亥 to Byte costs at most five bits at middle widths
and saves the entire 20-bit Byte header. This covers the 12 weighted
units. Thus the suffix contributes at most zero and the total
allowance for h = K is 60.

## Exterior at the 26 to 27 boundary

Now charge 20 times the wide price minus 21 times the middle
price. Byte segments contribute at most −28 and native segments
at most 13. Declarations have nonpositive charge. Each uninterrupted
stretch of packed modes contributes at most 20 after normalization.

To prove the last assertion, move any declarations inside the
stretch to its end, retaining only the final required assignment.
Coalesce equal neighboring modes. Absorb an end Numeric segment
of up to seven digits into an adjacent Alphanumeric segment.
Absorb an internal Numeric segment of up to fourteen digits into
its two Alphanumeric neighbors, joining them. For n digits the
increase in the Alphanumeric body over their Numeric price is at
most ceil(11n/2) − ceil(10n/3). The respective middle headers
saved are 16 and 31, which cover these increases. Repeat to
stability. The paired cost has only fallen.

A lone Numeric segment contributes at most 20. In a mixed stretch
end Numeric segments now contribute at most zero, and internal
ones at most −20 since they contain at least fifteen digits.
An Alphanumeric segment contributes at most 19. Pair each internal
Numeric segment with a following Alphanumeric one. This leaves
at most one unpaid Alphanumeric segment in the stretch.

A Byte segment more than covers another stretch. A native segment
could add 13 plus 20 for the next stretch, but consumes at least
one unit of K − h. For h < K the total allowance is at most

    2 × 21 × 12 + 2 × 20 + 33(K − h).

For h = K no suffix declaration needs to be restored and the
allowance is 21 × 12 + 40 = 292.

## Matching examples and replay

The [checker](gap_two.py) constructs each input from an optimizing
interval with a specified prefix. For Q add 82 zero digits. For
H append 34 copies of seventeen zero digits followed by A, then
ten more zero digits. The latter suffix costs 3,246 bits at
middle widths and 3,384 at wide widths.

Both letters in the suffix have only their ASCII spelling in the
expanded and JavaScript tables. There is one byte per suffix scalar. The
C++ suffix cannot start later and the checker excludes every
C++ word for A or zero straddling the cut. It also cannot start
earlier and hit the cut exactly with an extra suffix scalar,
since neither letter ends on A5. The verifier checks the core prices
with [cuts](cuts.py) and the independent [reader block
search](transfer_floor.py). A separate dynamic program tries every
packed and Byte partition of the suffix, even granting a first
Byte segment a free header. The actual stream matches this lower
bound and the checker excludes every earlier version.

After [setup](README.md) and [the gap replay](GAP_SAVINGS.md)
run `python3 -B gap_two.py`. The input and segment bytes are
saved next to each PNG, including the [H plan](out/gap-two/H-paired.txt).
