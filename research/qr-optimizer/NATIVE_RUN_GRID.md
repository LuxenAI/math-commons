# A five-bit exclusion for 36-M to 30-M

For the [13,976 strict native cells](NATIVE_COSTCUTS.md) an aligned
input requiring version 36-M **cannot fit 30-M**, regardless of the
reader lead. It would need at least 10,989 bits against 10,984
available. The corresponding 28-Q to 23-Q lower bound improves to
**4,914 bits**, two above capacity. Neither lower bound is claimed
attainable.

The number of proposals surviving the necessary tests falls from
424 to 406, including 19 possible six-version drops instead of 20.
The [area ceilings](NATIVE_COSTCUTS.md) stay the same. The
[log](out/replay-native-run-grid.txt) lists the 18 additional
exclusions and the remaining six-version candidates.
A [stronger unrestricted bound](NATIVE_STRICT.md) subsequently
removes another 11 proposals and leaves 16 six-version candidates.

## A second cost on each shift

Use the same fixed text, exact raw bytes and correction level. Both
readings declare an ECI. A shift starts at a departure from a common
boundary and ends at the first complete return. In the competing
reading let e count runs of constant effective assignment and t
count assignment changes within a native mode run. The
[search](native_costcuts.cpp) proves

    e + t ≥ 33.

Reuse the [exact queue search](NATIVE_COSTCUTS.md#separating-the-two-searches).
The optional third argument of 1 charges one for the opener,
one for each changed page, and one more for a page change within
the same mode. There are zero-cost transitions, which are expanded
before moving to the next integer price. Keep the minimum for each
full queue, UTF-8 prefix, page and mode. The forward search at costs
below 17 retains 1,263,580 labels, none terminal. The reverse search
at internal costs below 16 retains 3,493,054. The 1,997,249 distinct
residual fingerprints from forward crossings are disjoint from the
reverse search. A collision could only add a meeting.

Indeed any shift costing less than 33 must leave the retained
forward set. Consider the first such edge. Even at its predecessor's
minimum cost the edge reaches at least 17, so the successor's
fingerprint was recorded. Its remaining suffix has internal cost
below 16, even if the joining boundary is ignored. The reverse
search must therefore reach that same residual, a contradiction.

## From shifts to the complete symbol

For the entire stream let n count cells, r count maximal native
mode runs, and δ be the number of Hanzi runs minus the number of
Kanji runs. Put d = n − r and let h be the Hanzi share of the t
within-mode splits. Thus 0 ≤ h ≤ t ≤ d. The possible δ are
−1, 0 and 1, with r + δ even. The number o = 1 − δ counts
Kanji endpoints.

A version saving requires a shift. Every shift starts in Hanzi
on 15 and ends in Hanzi on 26. Each Kanji endpoint therefore
requires a nonempty aligned stretch outside the shifts. With two
such endpoints the stretches are distinct. Adjacent aligned words
can use only 20, 29 or 30. Consequently an aligned stretch cannot
share the opening or closing assignment, and two adjacent shifts
cannot share one either. Every outside stretch adds at least one
assignment run. At joins d counts an additional boundary if the
mode stays the same, and that boundary can only add to the split
charges. Internal costs of each piece survive even when mode runs
coalesce. Using one mandatory shift and the [earlier
cost](NATIVE_COSTCUTS.md), the whole stream satisfies

    e + t ≥ 33 + o,
    91d + 258e + 301t + 86h ≥ 11,852 + 258o,
    e ≥ 1 + t.

## Integral prices, including narrow counts

For a proposed v to u reduction take x = capacity(v − 1) + 1 and
y = capacity(u). In narrow, middle and wide bands respectively use
A = 39, 41, 43 for v − 1 and B = 27, 29, 31 for u. The
[run identity](NATIVE_LIFT.md) gives necessary conditions

    A r + 13d + 2δ ≥ x,
    B r + 13d + 2δ + 12e + (B − 15)t + 4h − rebate ≤ y.

The first expression prices an aligned native plan on 20 and 29
with one declaration per mode run. A cheaper Byte option can only
strengthen the necessity. If this price fit the smaller version,
counts would fit too since even the first native count overflow
in each band exceeds its largest capacity at 13 bits per cell.

For the second expression charge each native header and each
declaration. The extra headers cost B − 15 for Kanji and four
more for Hanzi. At middle and wide widths Byte never improves
the native price and rebate is zero. At narrow widths Byte on
29 can save one bit on a singleton Hanzi piece. A longer piece
of the same mode and page costs at least the native price, even
if split, since Byte payload costs three more bits per cell and
its header is only four bits cheaper. Byte on 20 never improves
Kanji. Hence allowing one bit for every Hanzi piece is safe,
giving rebate = (r + δ)/2 + h at narrow widths.

The [driver](native_run_grid.py) applies the earlier capacity test,
then loops over δ and d through the largest possible cell count.
For each pair it uses the smallest positive r satisfying the first
price constraint and parity. A larger r increases the second
price even after rebates. For each t and h take the least integer
e satisfying all three bounds. Larger t can be skipped once
12 + 24t reaches the best additional charge, by e ≥ 1 + t and
the minimum extra header of 12 bits. The resulting minimum is a
lower bound because the search permits unrealizable counts.

## Replay

Use C++17 and the [pinned setup](CORE_ORDER.md#replay).

    PYTHONPATH=.deps:. python3 -B native_costcuts.py
    PYTHONPATH=.deps:. python3 -B native_run_grid.py
