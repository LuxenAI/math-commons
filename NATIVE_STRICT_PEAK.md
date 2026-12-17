# Sharp strict prices at completed lead two

The [160 price records](out/native-strict-peak.csv) minimize first
the QR version and then the unpadded number of bits at that version.
Each row fixes the minimum aligned starting version and correction
level. The [archive](out/native-strict-peak.zip) contains the input for
every row plus all 320 images and segment lists. The [offline
explorer](out/native-strict-prices.html) shows these pairs alongside
[unrestricted bounds](NATIVE_STRICT_GRID.md).

Use the 13,976 strict Kanji and Hanzi cells from [the strict
comparison](NATIVE_STRICT.md). Each cell fixes its Unicode scalar and
two C++ bytes. Both readings must declare an assignment. At every JS
boundary, the aligned reading must finish the same characters and
bytes. The competitor may lead by up to two completed characters.
Both readers must finish in agreement.

**97 of 160 starts admit a smaller version.** The largest area savings
and version drops coincide with the [earlier lead-two examples](NATIVE_PEAK.md)
for the larger alphabet. The table below compares bit prices across
different inputs with the same starting version and correction level.
Each pair of images in the archive uses one fixed input.

| Start | Smallest version | Earlier witness bits | Minimum bits | Cells |
|---|---|---:|---:|---:|
| 28-L | 24-L | 9,380 | 9,380 | 288 |
| 29-M | 25-M | 7,831 | 7,742 | 236 |
| 36-Q | 32-Q | 8,819 | 8,770 | 254 |
| 38-H | 34-H | 7,591 | 7,572 | 220 |
| 40-L | 35-L | 18,438 | 18,312 | 584 |
| 30-L | 26-L | 10,960 | 10,359 | 317 |

The earlier 30-L example filled both capacities. This optimization
allows any aligned bit count requiring 30-L. The new input needs
13,061 aligned bits, 13 above 29-L. None of these minima is claimed
sharp for competitors with unrestricted lead. Historical priority
is unverified.

## Price graph

Begin with the [exact queue search](NATIVE_LIMIT.md). Its 45,281
viable residuals include every strict path at completed lead two.
Discard every transition using or emitting the middle dot, including
a match at an empty queue. Repeat reachability in both directions.
Including a separate source gives 45,083 viable residuals. The
[builder](native_strict_peak.py) adds the preceding effective
assignment and native mode, yielding 130,521 states and 378,347
edges for one shift.

At middle and wide widths, Byte can always be replaced by the
corresponding native spelling. Every strict Kanji cell aligns on 20,
every strict Hanzi on 29. These pages are disjoint, so one declaration
per native mode run minimizes aligned cost. A page-30 alternative on
some Hanzi cannot reduce that count. For each cell charge X a payload
of 13 plus the mode header and a declaration exactly when a new mode
run begins. Charge Y the same payload, a header whenever the mode or
assignment changes, and a declaration whenever the assignment changes.
Count both on the first cell.

The [search](native_strict_peak.cpp) adds four vertices for aligned
stretches before and after the first shift. A representative cell of
each mode suffices because cost depends only on the modes there.
A shift can start again after a complete return. The opener on 15
and closer on 26 cannot share a declaration with aligned neighbors
or with each other. The aligned mode run may extend across the same
join. The graph charges these cases separately and permits arbitrarily
many shifts. Acceptance requires at least one shift.

## Sharing searches across version thresholds

For each width pair, compute a lower bound g on remaining aY − bX.
Check g ≤ 0 at all accepting states and g(i) ≤ ay − bx + g(j) for
every edge i to j of price increments x,y. A second check with a=1
and b=0 bounds remaining Y. Both follow by summing the inequalities.
The initial values recover the three [lead-two bounds](NATIVE_PEAK.md).

| X widths | Y widths | a | b | Initial g | Score cutoff C | Y cap | Labels |
|---|---|---:|---:|---:|---:|---:|---:|
| Middle | Middle | 191 | 143 | 136,410 | 189,090 | 10,000 | 931,522 |
| Wide | Middle | 200 | 143 | 143,951 | 216,000 | 10,960 | 1,652,380 |
| Wide | Wide | 25 | 19 | 17,958 | 30,750 | 18,500 | 5,902,237 |

Keep prefixes whose score plus g does not exceed C and whose Y can
finish within the cap. Visit them in increasing Y. Every step adds
13 to 45 bits, so 46 reusable buckets suffice. At equal state and Y
keep the largest X. A previously visited prefix with at least that X
and no larger Y also dominates, because every continuation is common
and both pruning tests only improve. Thus the first accepting label
meeting an X threshold supplies the minimum Y inside both limits.
Parents recover the actual sequence of cells. The table counts visits
after dominance, across all starts combined.

For a start v ≥ 11 set x = capacity(v − 1) + 1. Price X at the widths
of v − 1. First test middle destinations, then wide if necessary.
To reject all paths with X ≥ x and Y ≤ t it suffices to cover
a t − b x ≤ C and t no greater than the Y cap. The checker requires
both inequalities for every rejected budget. Use the highest allowed
capacity when no fit was found, or one bit below the candidate
minimum when a fit was found. Searching without an upper bound on X
can only enlarge the candidate set. The witnesses separately verify
each exact starting version.

## Unshifted prices and checks

The [narrow bound](NATIVE_FAST.md) precludes shifts ending in versions
1–9 from improving an aligned price. For starts 1–10 a separate
aligned dynamic program tries both modes at every narrow price through
1,900 bits. Keep the least middle price per last mode and singleton
flag. Refund the one-bit narrow Byte discount when a Hanzi singleton
extends to a second cell. Every selected price is below 1,900 and
middle prices are at least their narrow prices. For a start of 10,
the middle aligned price is at least x. The middle-to-middle score
bound excludes cheaper shifted plans there as well.

For starts 11–26 an unshifted plan costs at least x. When needed,
alternating singleton runs followed by repeats attain x. Every start
above 26 already has a verified reduction. Formal prices outside a
band ignore count overflow. The payload floor of 13 bits per cell
ensures that any actual fit respects the count widths.

For all 160 reconstructed inputs the replay reruns the independent
fixed-input solver, both aligned and with no lead cap. It verifies
the actual versions, bit streams and winning peak. All 320 images
pass both pinned readers. The regression test
reprices the archived inputs using the joint three-width solver.

    PYTHONPATH=.deps:. python3 -Bu native_strict_peak.py
    PYTHONPATH=.deps:. python3 -B -m unittest test_native_strict_peak

## Additional reader checks

All 320 images passed six [additional reader builds](out/replay-native-strict-readers.txt),
bringing the total to eight. All builds recovered the text and
correction level. The four C++ builds also returned the exact raw
bytes. This includes both Java versions that changed the middle dot
on the larger alphabet. These results apply to the 160 tested inputs.

For the controls use Linux x86-64 with CPython 3.12, OpenJDK 21
and Node. The first command fetches the [pinned packages](reader_prior.py)
and checks their digests. The other commands use the local archive.

    PYTHONPATH=.deps:. python3 -B reader_prior.py fetch
    PYTHONPATH=.deps:. python3 -B native_strict_readers.py
    PYTHONPATH=.deps:. python3 -B native_strict_atlas.py
