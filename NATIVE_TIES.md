# Which inputs reach the minimum QR price?

[All 102 reductions](out/native-ties.csv) · [233 examples with both symbols and segment lists](out/native-ties.zip) · [Forward enumeration](out/replay-native-ties.txt) · [Reverse count](out/replay-native-ties-audit.txt)

In the [declared native model](NATIVE_RECORDS.md), 102 of 160 starting
version and level pairs admit a smaller symbol. For **79** of these
we can now count the winning inputs without limiting reader lead.
**42** of those 79 have just one winner. For 22 more the count holds
through a lead of four completed characters. At 13-L it holds through
a lead of three. The CSV specifies the scope for each count.

| Start | Destination | Previous cells | Fewest cells at minimum price | Aligned bits on shorter input | Minimum bits | Winning inputs |
|---|---|---:|---:|---:|---:|---:|
| 35-H | 26-H | 195 | 193 | 7,693 | 4,547 | 3 |
| 35-Q | 25-Q | 243 | 241 | 9,853 | 5,411 | 3 |

Both counts in the table hold at any lead. The first example in
each group saves two cells at the same minimum price. The earlier
input and the shorter input are distinct. Within each comparison
the Unicode text, raw C++ bytes and correction level are fixed.
A winner is a distinct pair of text and bytes, regardless of how many
segmentations or masks encode it. Across the 102 rows there are 220
different inputs and 233 row and input pairs.

| Number of winning inputs | 1 | 2 | 3 | 4 | 5 | 8 |
|---|---:|---:|---:|---:|---:|---:|
| Starts at the indicated lead limits | 52 | 21 | 2 | 14 | 9 | 4 |

## Why the search covers ties

Use the 13,977 aligned cells, including the middle dot, in one Model 2
symbol with explicit ECI. An aligned path agrees in both readers after
every cell. A competing path must agree at the end. Let v be the
aligned version, u the minimum version and y the minimum price at u.
Use the widths of v − 1 to price alignment X, and the widths of u for
the competing price Y. Let x be one bit above capacity at v − 1.
A tie has X ≥ x and Y = y. Round x up to agree with y modulo two,
or modulo four if both width bands are wide. Call the result k.
The score bY − aX cannot exceed b × y − a × k, using the coefficients below.

| Aligned widths | Competing widths | a | b | Minimum shift score | Highest tie ceiling | Starts | Any lead |
|---|---|---:|---:|---:|---:|---:|---:|
| Middle | Middle | 18 | 43 | 62,129 | 63,705 | 50 | 49 |
| Wide | Middle | 2 | 5 | 7,263 | 7,454 | 45 | 26 |
| Wide | Wide | 11 | 27 | 41,360 | 42,156 | 7 | 4 |

The [unrestricted cuts](NATIVE_FLAG.md) put a shift inside 629 residual
states whenever one of its three scores is strictly below 63,663,
7,301 or 42,113 respectively. For wide to middle comparisons the
[transfer bound](NATIVE_TRANSFER.md) also bounds the middle to middle
score of the same path. This gives coverage in 26 of those 45 rows.

For the remaining rows, the [middle-width search](NATIVE_MIDDLE.md)
covers scores below 64,000 at lead three. The [wide-start check](NATIVE_CUT_FOUR.md)
puts all shifts scoring below 7,490 or 42,430 at lead four inside
the [lead-three search](NATIVE_CUT.md). Its residuals and those of
the middle-width search are subsets of the 629 checked states.
Every reported winner actually uses lead three. A proof of a minimum
price by itself may leave ties at higher lead uncounted.

## Reducing a winner to one shift

Cut at each departure from agreement and first full return. By
[boundary separation](NATIVE_CARRY.md) competing costs add and
pricing aligned pieces separately can only raise X. The total score
is therefore at least the sum of the isolated scores. An outside
aligned run of length r, for width indices i and j (middle 1, wide 2),
adds at least

    (b − a) 13r + b(H + 2j) − a(H + 2i)

where H is 24 for Kanji and 28 for Hanzi. Further mode or forced
page changes start another such run. Two shifts exceed every ceiling
in their band. So do one shift plus two one-cell runs, or one shift
plus a five-cell run. For each target the [enumerator](native_ties.py)
therefore tries no outside run and each possible run of one to four
cells. It subtracts those isolated costs from the target and allows
zero loss from joining the aligned pieces. Even this relaxation finds
no match with an outside run.

On the 1,398-state graph with 3,310 edges, a checked remaining-score
bound prunes each forward path only when its final score must exceed
the band ceiling or its competing price is already too high. The
three bands yield 85,750, 311,642 and 17,816 complete walks before
filtering. Each accepted input is independently repriced at all
three count widths. The [reverse check](native_ties_audit.py) inverts
the cell rules and constructs its own 1,387-state graph. It prices an
aligned Hanzi interval by extending the first forced page across
ambiguous cells until a different forced page occurs. Only conflicting
forced pages require a split. Merging equal price states and counting
by length and number of middle dots reproduces all 102 histograms.

All 466 images returned the prescribed text in the two pinned readers
and four other builds. All four C++ builds also matched the bytes.
In the [reader checks](out/replay-native-ties-readers.txt) each Java
build replaced 34,932 middle dots with U+30FB. For examples that also
work with both Java builds see the [strict results](NATIVE_STRICT_LENGTH.md).
These are synthetic inputs. Historical priority is unverified.

## Replay

Use the [pinned dependencies](CORE_ORDER.md#replay) and the linked
coverage and price proofs. The earlier examples come from the
[160-row atlas](NATIVE_EXAMPLES.md).

    PYTHONPATH=.deps:. python3 -B native_ties.py
    PYTHONPATH=.deps:. python3 -B native_ties_audit.py
    PYTHONPATH=.deps:. python3 -B native_winners_readers.py --ties
    PYTHONPATH=.deps:. python3 -B -m unittest test_native_ties
