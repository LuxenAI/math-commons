# A five-bit gap in the four-d exit

In the [forward direct family](DIRECT_PRICE.md), allow four d
on the final single-byte assignment C. Limit greedy joins from
the shared Hanzi dot through alignment on C. This means counting
the successful intersections of successive base masks, starting
with the dot's mask and skipping ASCII, as in
[NOJOIN38.md](NOJOIN38.md). There is no cap on d before C or
joins before the dot. ASCII rotations are allowed throughout.

| Join allowance | Versions 1–9 | Versions 10–26 | Versions 27–40 |
|---|---:|---:|---:|
| 0, 1 or 2 | **292** | **315** | **321** |
| 3 or more | 287 | 315 | 317 |

These are sharp minimum unpadded prices of complete expanded
spellings in this family. The cheaper row comes from
[FOURTH_PRICE.md](FOURTH_PRICE.md). Both examples there use
three joins. Its middle-width bound already settles that column.

## One input attaining the first row

Use the [four-d example](ROTATED38.md) with text
`”±‘Ąˇ恣·эА€эР€§ЈВ»` and payload
`a1b1a1c0a1aea1b7eda7a1a4fdc088fdd088a7a3c2bb`.
The following prices include each ECI declaration.

| ECI and data | Narrow | Middle | Wide |
|---|---:|---:|---:|
| 29 Hanzi A1 B1 A1 C0 A1 AE | 67 | 69 | 71 |
| 4 Byte A1 B7 | 40 | 48 | 48 |
| 29 ED A7 | 40 | 43 | 45 |
| 30 shared Hanzi A1 A4 | 41 | 43 | 45 |
| 22 Byte FD C0 88 FD D0 88 A7 A3 C2 BB | 104 | 112 | 112 |

ED A7 switches from Byte to Hanzi above version 9. This opening
leaves B7 ED A7 before the dot and ED A7 A1 A4 entering C. The
dot and ten C words have zero joins. The strict prices are
560, 688 and 688 bits. At fixed text, bytes and level the
minimum version falls from 4 to 3 at L, 5 to 3 at M, 6 to 4 at Q
and 8 to 5 at H. At H, 292 misses the 4-H capacity by four bits.
The 287-bit example has different text and payload.

## Why two joins cannot improve this

Apply the [three-d minimum](THIRD_PRICE.md) to rule out spending
less than four d on C. As in [FOURTH_PRICE.md](FOURTH_PRICE.md),
only pages 7 and 22 survive the pair test. Enumerate every C
entrance with the synchronized reverse passes. Reserve at least
one earlier opening and word, a declared S dot and a declared C
header. The first departure requires Hanzi or a Byte word of at
least two bytes by the [opening catalogue](SHORT_LABELS.md).
Starting in S leaves AE or B1, requiring a different label before
the marked S. Thus 291 narrow bits leave at most 186 bits of C
data, and 320 wide bits leave at most 198. Only page 22 survives.

One queue needs a stronger price. Enter C with A7 A7 A1 A4 and
suppose the base dot word was B7. The final A1 A4 must be the
dot, with no subsequent S cells or rotations before C. The
pre-dot queue is B7 A7 A7. Ten non-ASCII C words are compulsory
by [ROUND_PRICE.md](ROUND_PRICE.md). At fewer than 85 bits
there is no room for an ASCII rotation either. Every low byte in
the C processing must ultimately be consumed by a base word of a
non-ASCII scalar, or it would never disappear. All such bytes in
the catalogue are at least 64, so at least five bits must be paid
for a rotation, even with a free Alphanumeric header.

For ten words, independently try every C rule with the required
initial base byte. Keep a rule exactly when its x matches the
beginning of q+y and the new d is at most four. Remove x to
obtain the next queue. There are 30 completions. The minimum
greedy join count on C alone is **two**. Including the B7 dot it
is **three**. Thus the C price under the stated join cap rises
from 80 to at least 85 at this one entrance with this dot spelling.

Compute the pre-dot allowances twice, with and without the raised
price. Use the new allowance only at B7 A7 A7. All other dot
spellings retain their original allowances. This keeps any other
possible derivation of B7 A7 A7, since both calculations maximize
over all derivations. The [two-sided prefix search](prefix_join.py)
excludes every remaining allowance, including a possible crossing
into a positive interval.

| Ceiling | C entrances | Pre-dot queues | Forward through | Forward states | Reverse states |
|---|---:|---:|---:|---:|---:|
| 291 narrow | 1,593 | 5,673 | 111 | 14,928 | 367,638 |
| 320 wide | 2,169 | 7,545 | 132 | 57,555 | 282,192 |

After the earlier proofs, run `python3 fourth_join.py`. The replay
checks both readers on minimum versions at every level and on
5-L, 10-L and 27-L, including the 321-bit spelling. It checks
packing bounds on both grammars and an independent projection on
the expanded one. See [the replay log](out/replay-fourth-join.txt)
and regenerated PNGs in `out/fourth-join/`. Priority is unverified.
