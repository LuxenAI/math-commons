# Sharp bit prices for 52 version thresholds on a finite queue graph

A 521-cell input needs **22,505 bits** when the readers agree at each
character. Letting the C++ reader get three characters ahead cuts that
to **10,477 bits**. The 40-L grid becomes 26-L. Requiring the baseline
to exceed 39-L by exactly one bit gives a different input at 10,497 bits,
154 below the previous [one-bit example](NATIVE_BOUNDARY.md).

| Cells and input | Aligned price X | Best declared price Y | Less grid area |
|---|---:|---:|---:|
| [135](out/native-residue/H-28.txt) | [28-H](out/native-residue/H-28-aligned.png) · 5,051 | [22-H](out/native-residue/H-28-best.png) · 3,489 | 33.75% |
| [375](out/native-residue/M-38.txt) | [38-M](out/native-residue/M-38-aligned.png) · 15,939 | [25-M](out/native-residue/M-38-best.png) · 7,841 | 52.07% |
| [456](out/native-residue/L-37.txt) | [37-L](out/native-residue/L-37-aligned.png) · 19,500 | [24-L](out/native-residue/L-37-best.png) · 9,260 | 53.10% |
| [521](out/native-residue/L-40.txt) | [40-L](out/native-residue/L-40-aligned.png) · 22,505 | [26-L](out/native-residue/L-40-best.png) · 10,477 | 53.27% |
| [525](out/native-residue/L-40-one.txt) | [40-L](out/native-residue/L-40-one-aligned.png) · 22,497 | [26-L](out/native-residue/L-40-one-best.png) · 10,497 | 53.27% |

Each row fixes Unicode text, raw C++ bytes and correction level. Both
plans declare ECIs under the [two-reader contract](NATIVE_EXACT.md).
These are synthetic inputs featuring middle dots. Other readers can
change the text. Prices precede padding and areas exclude quiet zones.

## What is sharp

Use the 13,977 native cells with an aligned declaration. A shift starts
on leaving alignment and ends on the next return with no pending UTF-8
prefix. Allow any number of shifts and arbitrary aligned intervals.
Within a shift, require every pair of pending prefix and completed
character queue to belong to the following fixed set.

* Take the 3,445 states from [shifts through 85 cells](NATIVE_SHORT.md)
  with a completed lead of at most three.
* Add the queues of all 12 rotations of the [Hanzi cycle](NATIVE_DOT.md)
  with empty prefix. Five are new.

Allow every [local transition](native_limit.py) between these states,
including arbitrary walks of unbounded length. There are 9,099 such
edges after the opener. For each aligned version 28 through 40 at each
level, the [table](out/native-residue/prices.csv) gives the least Y
possible in this family. It also gives the 40-L minimum under the
additional requirement X = 22,497. The examples attain the prices even
when independently optimized at unrestricted lead for their own inputs.
Other inputs may have cheaper routes leaving this graph, including at
lead three. The [larger search](NATIVE_CUT.md) improves twelve
prices and covers every route at lead up to three. See also the
[unrestricted bound](NATIVE_CARRY.md).

## A cycle and a price remainder

X uses wide widths. Y uses middle or wide widths. At these widths Byte
segments can be converted to native mode without increasing price.
Charge 13 payload bits per cell plus a header when mode or page changes
and 12 bits at each declaration, including the first. Ignore count
overflow for a lower bound. Track the last competing page and mode and
the least aligned price ending in each possible label. Subtract the
minimum of that aligned row after each step and charge it to X. This
preserves all future price differences. The resulting graph has 9,287
states and 25,302 edges for each width pair.

The pivot has queue ·←, no prefix, shifted Hanzi on 30 and a single
aligned label, Hanzi on 29. The word ·←·∩·℃·⊥·￥·＄ returns to that
same priced state, adding 540 to X and either 216 or 220 to Y. Choose
a weight D = bY − aX unchanged by this turn.

| Y widths | D | Single shift | Via pivot | Avoiding pivot, 100Y − 43X | Search cutoff |
|---|---|---:|---:|---:|---:|
| Middle | 5Y − 2X | ≥ 7,263 | ≥ 7,287 | ≥ 136,983 | 7,530 |
| Wide | 27Y − 11X | ≥ 41,360 | ≥ 41,628 | ≥ 147,330 | 42,500 |

For the single-shift and avoiding bounds, the [checker](native_residue.py)
finds reverse potentials h, removing the pivot in the latter case. It
checks h(end) = 0 and h(u) ≤ weight(u,v) + h(v) on every edge that can
reach the end. Summation gives the bounds including the opener.

For paths through the pivot, add a visit flag and X modulo 540 to the
state. Start with the opener weight plus h at its destination. Charge
each edge its D increment plus h(v) − h(u), which is nonnegative.
Dijkstra's algorithm keeps only labels below the cutoff. The final
edge scan assigns the cutoff to missing labels and verifies the
triangle inequalities. The terminal values C[r] for paths visiting
the pivot lower-bound D for every remainder r, including omitted
labels. To attain a price the checker traces a retained path and adds
the required number of complete turns at a pivot.

## From one shift to the full input

Write x = capacity(v − 1) + 1. Any aligned version v here needs X ≥ x.
At most 45 aligned bits per cell imply at least ceil(x/45) cells.
Their payload alone excludes version 9 or below. Try middle widths
first. Seven thresholds require a second proof at wide widths after
excluding all fits at middle widths.

Each shift starts on 15 and ends on 26. These pages cannot merge with
one another or neighboring aligned pages 20, 29 and 30. Therefore Y
is additive across these cuts while separate aligned prices can only
overestimate X. An aligned interval with wide price T in k segments
has competing price at least T − δk, with δ = 2 at middle widths and
0 at wide widths. The optimal segment count is unchanged because each
Kanji run uses 20 and within Hanzi only the minimum number of page
runs matters. Each segment costs at least 41 wide bits. Thus its
contribution to the lower bound on D is at least
(b − a)41 − bδ per segment. The contribution to 100Y − 43X is positive.

For every proposed improvement Y ≤ y − 1, the checker compares the
budget b(y − 1) − ax with these bounds. It excludes pure alignment,
two or more shifts, and two or more outside segments. The avoiding
bound forces the remaining shift through the pivot. If one outside
segment is affordable, T ≥ 80 already exceeds the budget. The only
other prices are 41, 45, 54, 58, 67 and 71. Also try T = 0.

For each remainder r let z be the least integer ≥ x − T with that
remainder. A shift of aligned cost at least z requires

    bY ≥ az + C[r] + b(T − δ · 1[T > 0]).

For exact overflow require the shift price to equal x − T or, with a
merge, x − T + 32. A neighboring Kanji cannot join the Hanzi endpoint.
For Hanzi, the minimum number of aligned runs either stays unchanged
or falls by one upon concatenation, saving one 20-bit header and a
12-bit declaration. Cutting a joint plan back apart costs at most that
much. The checker rules out every price below the recorded minimum,
then constructs a matching route.

## Separate implementation comparison

The [Segno control](native_residue_prior.py) checks three L inputs
here and the [523-cell example](NATIVE_CUT.md). With automatic
detection allowed the last input fits [21-L](out/native-automatic/cut-L-40.png)
at 7,361 bits. That plan omits ECI and falls outside the declared
comparison. Segno 1.6.6 on text alone changes bytes, and on prescribed
bytes alone changes text. Supplying the automatic native segments
works with both readers at the independently selected versions.
Turning its ECI option on and off yields identical matrices for these
native-only plans. See the [full comparison](out/replay-native-residue-prior.txt).
These controls provide evidence about that release only.

## Replay

With the [pinned setup](CORE_ORDER.md#replay) and C++17 run

    PYTHONPATH=.deps:. python3 -B native_residue.py

The [replay](out/replay-native-residue.txt) regenerates the graph and
all 53 paths, checks their serialized prices, and independently solves
all three width bands with and without alignment for every input.
It renders both plans in the five highlighted comparisons and checks
the ten PNGs with both pinned readers. For the separate control, add
Segno 1.6.6 and run `PYTHONPATH=.deps:. python3 -B native_residue_prior.py` after
generating the [larger search](NATIVE_CUT.md) examples.
