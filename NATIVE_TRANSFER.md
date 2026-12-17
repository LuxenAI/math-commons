# Transferring QR shift certificates across widths

Use the [same declared comparison](NATIVE_CUT_FOUR.md) with 13,977
eligible native cells in QR Model 2. Each comparison fixes Unicode
text, raw C++ bytes and correction level. These are sufficient
**strict coverage targets**, conditional on unrestricted
[coverage](NATIVE_COVER.md) through the indicated thresholds.

The [full searches](NATIVE_FLAG.md) now certify D below 7,482 and E
below 42,113. Together they meet all four targets in this table.

For middle-width proposals, use either D or A. The rightmost A
column in the comparison below uses the additional shift test proved
here. Wide proposals require E as well. The [53 rows](out/native-cut/prices.csv)
cover aligned versions 28–40 plus the exact overflow comparison at L.

| Goal | D | A by arithmetic | A with shift test | E |
|---|---:|---:|---:|---:|
| All 52 ordinary version minima | 7,301 | 63,000 | 62,917 | 39,157 |
| All 52 ordinary bit minima | 7,452 | 64,326 | 64,218 | 42,113 |
| Exact one-bit overflow from 39-L, minimum version | 6,042 | 52,244 | 52,172 | — |
| Same overflow, minimum price | 7,482 | 64,664 | 64,556 | — |

The [108 starts at versions 1–27](NATIVE_BANDS.md) use the same A.
For the 45 ordinary high starts with middle destinations, A coverage
to 63,663 alone suffices for 24 bit prices, and 64,000 suffices for
41. Applying the shift test raises those counts to **28 and 43**.
The remaining two at 64,000 are 31-L and 36-M.

## Prices of a common path

Use unpadded prices and the [normalization](NATIVE_RESIDUE.md)
at middle and wide widths. Byte segments may be converted to native
segments. Ignore count overflow for formal repricing. Let n count cells,
r aligned segments and k aligned Kanji segments. The aligned optimum
uses one declaration per segment, with each Kanji mode run on 20
and minimum assignment runs on 29 and 30 inside each Hanzi mode run.
The same choices work at both widths. In the competitor let s count
segments, j Kanji segments and e declarations including the first.

    X    = 13n + 32r − 4k       wide aligned
    Xmid = X − 2r               middle aligned
    Y    = 13n + 18s − 4j + 12e middle competitor
    W    = Y + 2s               wide competitor
    D = 5Y − 2X       A = 43Y − 18Xmid       E = 27W − 11X

Then X ≡ W modulo four and X ≡ Y modulo two. Direct substitution gives

    8A + 36(j − k) + 108(s − e) = 40D + 5E.

For the [523-cell example](out/native-cut/L-40.txt), X = 22,507,
Y = 10,475 and W = 10,727 give D = 7,361, A = 63,047 and E = 42,052.
The identity alone cannot transfer every wide case to the middle
checks. For example the aggregate counts (n,r,k,s,j,e) =
(295,166,2,46,3,45) give X = 9,139 and W = 5,283, in the range
of a hypothetical 39-H improvement. D = 7,677 and A = 64,687
both exceed even the overflow price targets while E = 42,112.
Actual decodability of those counts is unknown.

## Four trials per score

Take x equal to capacity at the preceding version plus one. The
aligned price is at least x, with equality imposed on the extra row.
At most 45 aligned bits per cell give n ≥ ceil(x/45). The payload
alone excludes versions 1–9 in every row. For an improvement in
version take y equal to capacity just below the achieved version.
For fewer bits take the achieved price less one. Test middle
proposals through min(y, capacity at version 26). When the target
allows a wide version test E through y as well. At each allowed
residue maximize the competing price and minimize X for D and E.

Any improvement requires a shift. This entails e ≥ 2 from the
opener on 15 and closer on 26. Cell modes are fixed. There are at
least k−1 Hanzi segments and j ≥ k. Put a = n−r. Extra Kanji splits
satisfy j−k ≤ a. Consequently

    Y ≥ 13n + 32k + 6
    Y + 8X ≥ 373r + 117a + 6.

For a trial X = u, Y = b, put r₀ = floor((b+8u−6)/373).
At r = r₀ only a = (u−r₀) mod 4 is possible, since the remaining
slack is less than 373 and X = 45r + 13a − 4k. Check this a fits
the slack. Recover n and k and test whether the least nonnegative
residue of (b−13n−14k)/2 modulo three is at most a. Indeed this
residue equals j−k modulo three. If either test fails, reduce the
upper bound on r by one. The resulting A bound is 43b−18u+36r.

For each parity try the highest b and least matching u and also
u+2 when X is variable. Before the one-step refinement, lowering b
by two loses at least 86. Increasing u by two never increases the
bound, and increasing by four loses at least 36 because the floor
can rise at most once. Thus omitted trials cannot beat the refined
first one. The same reasoning holds with the further floor below.

A successful unrestricted cutoff covers each constituent shift
because the scores are nonnegative on shifts and on aligned intervals.
The first assertion follows from coverage and the corresponding
positive floor in the candidate graph. The latter follows from each
aligned segment costing at least 41 wide bits. Competing declarations
cannot merge at shift boundaries. Separate aligned prices can only
overestimate X and Xmid, so the score of the whole plan is at least
the sum. Every shift in a strict improvement therefore stays at
lead three, contradicting the [earlier minimum](NATIVE_CUT.md).

## A lower bound on shift overhead

Define T on any nonempty path by

    T = 117(n−r) + 14 extra Kanji splits + 18 extra Hanzi splits + 12(e−1).

Extra splits are assignment changes inside a single mode run. All
terms are superadditive at concatenation. In particular r for the
whole path is at most the sum of the two separate aligned run counts.
T is zero for one cell. On adjoining a cell in either direction, add
117 if it merges into the aligned boundary run. An undecided Hanzi
boundary takes the neighboring forced page, or stays undecided if
both sides permit either. A competing assignment change contributes
12 and, for unchanged mode, the corresponding 14 or 18 split charge.

Use the [exact bidirectional search](NATIVE_CARRY.md) with this edge
cost, all potentials zero and thresholds 610 and 745. It stores
8,658,306 forward and 11,785,995 reverse labels. None of the
13,073,393 distinct forward exit fingerprints occurs among retained
suffixes. At the
first exit along any complete shift, its actual prefix has T ≥ 610.
If total T were below 1,355 its suffix would have T below 745 by
superadditivity, contradicting the disjointness test. No lead bound
is imposed.

Let t count endpoints of the whole plan in Kanji mode. Its number
of Hanzi mode runs is k+1−t. A shift begins and ends in Hanzi.
Thus each Kanji endpoint forces a separate assignment change outside
a chosen shift. The global T exceeds or equals the isolated shift T
plus 12t. For any plan containing a shift,

    Y + 8X = 373r + 30 − 18t + T ≥ 373r + 18 + 1,355.

This supplies the additional upper bound on r in the verifier.

## Replay

Use the [pinned dependencies](CORE_ORDER.md#replay), and C++17 for
the third command. The second command checks 47,270 short split
patterns and the five saved segment pairs. It tests both directions
of the overhead update against direct assignment minimization for
all boundary types through length five. It also independently scans
every possible aligned price in the 53 rows to check the improved
thresholds. The third command proves the overhead bound with no
limit on completed lead. It uses under one GiB on the tested system.

    PYTHONPATH=.deps:. python3 -B native_transfer.py
    PYTHONPATH=.deps:. python3 -B test_native_transfer.py
    PYTHONPATH=.deps:. python3 -B native_transfer_runs.py
