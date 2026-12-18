# Which combinations of byte and character counts fit?

Apply the [exact joint bound](JOINT_LENGTHS.md) at all 160
version and correction-level pairs. Require a declared paired
plan whose readers end at least one scalar at different byte
positions. Count distinct pairs of lengths, irrespective of how
many messages have those lengths. Different rows may use different
inputs. The result concerns the two pinned readers.

At 10-M and a fixed difference of 72 between raw bytes and Unicode
scalars, **69 scalars fit, 70 through 74 fail and 75 fit**.

| Scalars | Bytes | Minimum bits | Capacity 1,728 |
|---:|---:|---:|---|
| 69 | 141 | 1,726 | [Fits](out/joint-lengths/69-141-10-M.png) |
| 70 | 142 | 1,729 | Over by 1 |
| 71 | 143 | 1,732 | Over by 4 |
| 72 | 144 | 1,736 | Over by 8 |
| 73 | 145 | 1,739 | Over by 11 |
| 74 | 146 | 1,742 | Over by 14 |
| 75 | 147 | 1,728 | [Fits exactly](out/joint-lengths/75-147-10-M.png) |

The first six minima use fourteen four-byte UTF-8 characters
and an increasing number of digits after the seed. At 75 scalars
it becomes possible to use a single Kanji segment of 42 copies.
It pays just 14 + 42 × 13 bits above the seed's 1,168.

## All holes at fixed scalar count

For fixed version, level and scalar count, a hole is a nonempty
interval of impossible byte counts with a possible count on both
sides. The following **eight** holes are the entire list. In
every case just one byte count is missing. Its optimum was
rendered at the next version with unchanged count widths.

| QR | Scalars | Last fit | Miss | Next fit | Capacity |
|---|---:|---:|---:|---:|---:|
| 10-Q | 37 | 69 | [70](out/joint-lengths/37-70-11-Q.png) | 71 | 1,232 |
| 12-H | 39 | 73 | [74](out/joint-lengths/39-74-13-H.png) | 75 | 1,264 |
| 14-H | 63 | 121 | [122](out/joint-lengths/63-122-15-H.png) | 123 | 1,576 |
| 10-M | 75 | 145 | [146](out/joint-lengths/75-146-11-M.png) | 147 | 1,728 |
| 15-H | 79 | 153 | [154](out/joint-lengths/79-154-16-H.png) | 155 | 1,784 |
| 13-Q | 92 | 179 | [180](out/joint-lengths/92-180-14-Q.png) | 181 | 1,952 |
| 11-M | 98 | 191 | [192](out/joint-lengths/98-192-12-M.png) | 193 | 2,032 |
| 17-H | 116 | 227 | [228](out/joint-lengths/116-228-18-H.png) | 229 | 2,264 |

Holding byte count fixed gives 13 holes in scalar count.
Holding their difference fixed gives another 22. The widest is
the five-count hole at 10-M above. The [gap table](out/length-gaps.csv)
uses m for fixed scalars, n for fixed bytes and k for fixed difference.
Both readers passed all 74 distinct symbols used for these tests.

## Independent count

The [C++ replay](length_pairs.cpp) builds all possible extensions
of the 33-scalar seed, allowing every split between copies, UTF-8
and digits. Put t = m − 33, d = n − m − 30. A copy contributes at
least 13 bits for one scalar, a Byte word at least eight, and a
digit at least 10/3 on average. Per unit of d even the densest
choice costs at least 32/3 bits. The two exceptions satisfy both
bounds as well. For largest capacity P in the band it therefore
suffices to enumerate

    0 ≤ t ≤ floor(3(P − A)/10),
    0 ≤ d ≤ min(3t, floor(3(P − A)/32)).

Start with the copy cost at d = t. To append a UTF-8 scalar, add
one to t and k to d for k in 0 through 3, charging 8(1+k) plus
the Byte header when opening. Numeric digits use one of three
initial lengths. Each further triple adds ten bits. Their d stays
fixed. This exhausts all valid lengths by induction. At every
pair, compare the result to the two-candidate formula before
applying the exceptional prices. Finally histogram the costs
and sum up to each capacity. The largest number of pairs in
each band is 7,733, 1,339,838 and 7,053,963 respectively.

A scan in increasing t, then d, visits each of the three kinds
of slices in order. For each slice remember the preceding price
and the smallest price seen. A new connected component starts
exactly when the current price fits, the preceding price exceeds
capacity and an earlier price fits. This counts all internal
holes, including those spanning several integers. Recover the
endpoints independently in Python and verify their physical
symbols. After [setup](README.md) run
`PYTHONPATH=.deps:. python3 -B -u length_pairs.py`. See the
[capacity table](out/length-pairs.csv) and
[replay](out/replay-length-pairs.txt).
