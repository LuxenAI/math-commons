# A version saving in 82 cells

The [unrestricted search](NATIVE_GAIN.md) extends the four first
savings below to arbitrary reader lead on the full alphabet.

With two readers allowed to finish up to **three characters apart**,
the shortest version saving needs **82 cells**. The first savings for
Q, M and H need 83, 84 and 84 respectively. Without the middle dot
the minimum stays at [85 cells](NATIVE_LIMIT.md), even with this
additional freedom.

Both sides must declare a character set. Use the
[shared native contract](NATIVE_EXACT.md) on the 13,977 two-byte
cells with an aligned declaration. Each comparison fixes the text,
raw C++ bytes and correction level. X is the minimum aligned price.
Y prices a competitor that can complete up to three more C++ scalars
than JS at a cell boundary. A pending UTF-8 prefix does not count.
The finite examples also attain the optimum without the lead cap.

## The first version cuts

| Level | Cells | Aligned version and bits | Shifted version and bits | Capacity at smaller version |
|---|---:|---:|---:|---:|
| L | [82](out/native-short/L-first.txt) | [12, 2,596](out/native-short/L-first-aligned.png) | [11, 2,574](out/native-short/L-first-best.png) | 2,592 |
| M | [84](out/native-short/M-first.txt) | [14, 2,708](out/native-short/M-first-aligned.png) | [13, 2,596](out/native-short/M-first-best.png) | 2,672 |
| Q | [83](out/native-short/Q-first.txt) | [17, 2,639](out/native-short/Q-first-aligned.png) | [16, 2,565](out/native-short/Q-first-best.png) | 2,600 |
| H | [84](out/native-short/H-first.txt) | [19, 2,506](out/native-short/H-first-aligned.png) | [18, 2,504](out/native-short/H-first-best.png) | 2,504 |

A shift begins when the readers leave alignment and ends when they
next agree with no pending prefix. The [local rules](native_limit.py)
force ” on 15 to start it, leaving ± in the queue. The final word
is 亥 on 26. Between them the queue holds at most three pending
complete scalars. Each transition consumes one JS character, appends
the C++ output and updates the pending UTF-8 bytes.

The [two-way search](native_short.cpp) builds two sets of states.
From the opener it reaches 16,120,955 states within 39 steps.
From the end it reaches 15,379,400 states within 45 backward steps.
A shift of at most 85 cells has at most 84 edges after the opener.
It must pass through one of the 547 states in both sets. This also
holds if it ends before step 39, by splitting at its end.

From each meeting, walk back toward the opener and forward toward
the end. Keep a state if the known distances to both ends sum to at
most 84. At any point of a qualifying route the shortest distance
within the current search and the distance along that route to the
other end suffice. This pruning therefore preserves all such routes.
The union has **3,445 states** and **9,087 labelled edges**.

The [price calculation](native_short.py) tracks length, queue, prefix,
presence of ·, the last shifted run and a normalized row of aligned
costs. See [price rules](NATIVE_LIMIT.md) for the singleton discount.
The best gain X − Y at a fixed length and state suffices for future
gain. At middle widths the checker additionally keeps the least Y for
each X, so it can test exact capacity cuts.

| Cells in one shift | Best gain at 1–9 | At 10–26 | At 27–40 |
|---|---:|---:|---:|
| 81 or fewer | −22 | −8 | −12 |
| 82 | 6 | 22 | 20 |
| 83 | 53 | 74 | 76 |
| 84 | 89 | 112 | 116 |
| 85 | 116 | 142 | 148 |

No shift is shorter than 67 cells, so these inputs have at most one.
The pages 15 and 26 cannot merge with any neighboring aligned page.
Concatenating separate aligned plans can only overestimate X.
Thus a version saving requires positive gain on the shift itself at
the smaller widths. The least narrow shifted cost is 2,103 bits,
above 9-L. Even 85 middle-band singleton runs at 43 bits each fit
26-H. For each improving middle-band pair test whether a capacity can
lie between Y and X plus 43 bits for each possible additional aligned
cell, with strict inequality at the upper end. This relaxation excludes
every input shorter than the examples at its level. No shift without
· gains bits in any band through 84 cells.

## Sharp grid bounds with repeatable loops

Start from **any** shift of at most 85 cells at this lead. Wherever
the queue holds the first two characters of a rotation of the
[twelve-cell cycle](NATIVE_DOT.md) with no pending prefix, insert any
number of copies of that rotation, using the cycle's specified pages.
Allow multiple insertion sites, multiple such shifts and arbitrary
aligned intervals. The table gives the maximum relative area saving
and the maximum version drop in this family.

| Level | Copies in example | Aligned version and bits | Shifted version and bits | Less area |
|---|---:|---:|---:|---:|
| L | [35](out/native-short/L-loop.txt) | [39, 21,632](out/native-short/L-loop-aligned.png) | [25, 10,124](out/native-short/L-loop-best.png) | 54.26% |
| M | [25](out/native-short/M-loop.txt) | [38, 15,992](out/native-short/M-loop-aligned.png) | [25, 7,890](out/native-short/M-loop-best.png) | 52.07% |
| Q | [16](out/native-short/Q-loop.txt) | [38, 11,409](out/native-short/Q-loop-aligned.png) | [26, 6,029](out/native-short/Q-loop-best.png) | 48.74% |
| H | [12](out/native-short/H-loop.txt) | [39, 9,152](out/native-short/H-loop-aligned.png) | [28, 5,284](out/native-short/H-loop-best.png) | 44.40% |

For Q the aligned price exceeds 37-Q by one bit. The shifted price
leaves three spare bits in 26-Q. H has four spare bits in 28-H.
The samples use distinct inputs. All area calculations omit quiet zones.

Price a proposed version change v to u at the widths of v − 1 for
X and u for Y. For each row below the checker minimizes the left
side over the finite graph, by number of cells outside inserted loops.

| X widths | Y widths | Lower bound for one shift |
|---|---|---:|
| 27–40 | 27–40 | 27Y − 11X ≥ 41,360 |
| 27–40 | 10–26 | 5Y − 2X ≥ 7,263 |
| 10–26 | 10–26 | 43Y − 18X ≥ 62,129 |

At each compatible queue try zero and one loop. The first pass may
change the aligned price row or the last shifted page. The checker
verifies that the second restores the same state and adds zero to the
weighted cost. Induction covers arbitrarily many repetitions. Each
queue has only one compatible rotation. Inserting a loop cannot
reduce the narrow price, since its payload exceeds the cost of
reopening any run at the cut.

Summing the inequalities is safe across shifts. Ordinary aligned
intervals add nonnegative weighted cost, since widening a middle
header adds only two bits. For an improved grid require both
X ≥ capacity(v − 1) + 1 and Y ≤ capacity(u). The checker tries all
version pairs and all four levels, ruling out any larger area saving
or version drop. The [general proof](NATIVE_WINDOWS.md) then removes the condition on
where loops occur and how many other cells are present.

## Replay and compatibility

Use the [pinned setup](CORE_ORDER.md#replay) and C++17. Allow roughly
one GiB for the two search tables and their frontiers.

    PYTHONPATH=.deps:. python3 -B native_short.py
    PYTHONPATH=.deps:. python3 -B native_peak_verify.py
    PYTHONPATH=.deps:. python3 -B -m unittest test_native_short

The [proof log](out/replay-native-short.txt) includes the length
tables. The [independent segment search](out/replay-native-peak-verify.txt)
and the earlier paired solver agree on the bit counts. The earlier
solver could encode these inputs. The new work concerns lower bounds
and which inputs attain them. Historical priority remains unverified.

The pinned C++ and JS readers recover every input. Both Java ZXing
builds replace · by ・ in all sixteen images, including the aligned
ones. See the [reader checks](out/replay-hanzi-readers.txt) and
[examples without the middle dot](NATIVE_PERIOD.md).
