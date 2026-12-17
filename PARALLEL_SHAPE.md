# A width pattern that cannot reach 28-L

In the [yen construction](PARALLEL_SEAM.md), keep the byte count
of each old and new word and the central 49-word encoding. Allow
**all outer characters and both byte streams to change together**.
Even ignoring the old bit price, every resulting new route costs
at least **12,414 wide bits**, 166 above the capacity of 28-L.
The [existing 29-L example](out/parallel-seam/yen-new.png) makes
29-L the minimum version at level L for this family.

| Version band | Prefix runs at least | Prefix bits | Remainder bits | Bound after join |
|---|---:|---:|---:|---:|
| 1–9 | 52 | 4,176 | 5,378 | 9,542 |
| 10–26 | 89 | 5,776 | 6,552 | 12,316 |
| 27–40 | 89 | 5,776 | 6,650 | 12,414 |

These are lower bounds on the construction route. A different
segmentation for a substituted input or a change of word widths
falls outside this result. The 12,597-bit yen price remains the
lowest verified example here. Its [fixed-input proof](PARALLEL_SEAM.md)
allows other segmentations.

## Family

There are 684 clean BMP scalars, excluding U+FFFD. Each scalar c
has an old word x and a new word y. Require the concatenated old and
new bytes to coincide. Both have length 828. The two digit strings
in the [certificate](parallel_shape.json) give the respective lengths
of x and y at every position. The first 366 scalars use 460 old bytes
and 366 new bytes. The next 49 use 91 old bytes and 94 new bytes.

An aligned word has a positive assignment in
`optimize.offers(c,True)`. Every x must be aligned. Each outer y
uses any such aligned offer. Packed ASCII is also allowed. For the
49 central positions fix c, y, assignment and mode as listed in the
certificate, the [parallel-sign core](out/core/segments.txt).
The old aligned spellings of these 49 scalars remain free within their
individual byte lengths.

Even when the raw bytes are fixed to the yen example, multiplying
the independent scalar counts at each position gives more than
10¹⁵⁸ text choices in this spelling table. This counts formal choices.
It makes no claim that the earlier route needs 40-L or that both
readers accept every substitution.

## Certifying a whole family

The [checker](parallel_shape.py) lists the possible triples (c,x,y)
at each position. Start with all byte values available at every raw
offset. Remove a triple if either spelling needs an unavailable value
or the two spellings disagree on an overlapping offset. Intersect the
possible bytes with the values supplied by the remaining triples.
Repeat until stable. Every coherent choice survives by induction.
The prefix retains 33,130 triples, the remainder 8,550.

Now allow different words to disagree about bytes at the same offset.
Give each offset j and byte b an integer weight W(j,b), zero when
absent from the file. Multiply the bit charge by 1,000. Add W(j,b)
for each new byte at its absolute position and subtract it for
each old byte. These adjustments cancel on a coherent choice.
They even cancel separately on the two sides of the cut after
366 scalars, since weights at offsets 366 through 459 are all zero.

Minimize adjusted price independently on each side, keeping the
last assignment and mode. Charge 12 bits on assignment changes,
including the first, and the destination header whenever assignment
or mode changes. Charge 8 bits per Byte octet and 13 per native cell.
Relax packed data to 3 bits per character on any supported page.
The first surviving new byte never equals the first scalar value.
Consequently a Latin-1 prefix before the central declarations cannot
apply.

All surviving prefix spellings use Byte mode. In the wide band
the adjusted prefix lower bound before rounding is 5,757.782 bits.
A prefix with r assignment runs needs at least 2,928 + 32r bits.
With count limits relaxed, a single segment per run realizes that
formula, so every feasible prefix needs at least 89 runs. The
remainder lower bound rounds up from 6,649.824 bits. At the join
the first Hanzi word always needs a fresh mode header. A shared
assignment can save at most 12 bits. This gives 5,776 + 6,650 − 12.

I found the weights using linear programming on fractional word
choices with equal byte frequencies at each offset. Only the supplied
integers enter the proof. From the QR lab root run

    PYTHONPATH=.deps:. python3 -B parallel_shape.py

The [replay](out/replay-parallel-shape.txt) checks all three bands
and the size of the family. No optimization library is needed.
