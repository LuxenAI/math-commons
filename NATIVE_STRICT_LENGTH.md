# A five-version drop needs 536 cells at completed lead two

[Compare both objectives](out/native-lengths.html) · [All 97 minimum lengths](out/native-strict-length.csv) · [97 inputs and 194 images](out/native-strict-length.zip) · [Replay](out/replay-native-strict-length.txt)

With a lead of at most two complete characters, the only strict
five-version reduction is **40-L → 35-L**. It takes at least **536
cells**. The attaining example costs 22,508 bits when aligned and
18,440 bits when shifted. The [535-cell example](NATIVE_STRICT_FIVE.md)
at lead four saves five versions in one fewer cell, from 39-L to 34-L.
The length bound proved here applies only through lead two.
A [separate repeat count](NATIVE_STRICT_REPEATS.md) extends 64 of
the 97 row minima to lead three. A [ten-repeat proof](NATIVE_STRICT_TEN.md)
raises that to 70 lengths and also settles 65 prices at those lengths.

For each of the [97 starts allowing a reduction](NATIVE_STRICT_PEAK.md)
at this lead, fix the smallest destination. Minimize cell count, then
competing price at that count. One cell fixes one Unicode character and two
raw bytes. The two plans use the same input, correction level and
[explicit declarations](NATIVE_STRICT.md). Different rows may use
different inputs. Both plans must fit a single Model 2 symbol.

| Versions | Earlier minimum-bit input, cells | Fewest cells | Aligned bits | Competing bits |
|---|---:|---:|---:|---:|
| 27-L → 24-L | 281 | 274 | 11,514 | 9,328 |
| 28-L → 24-L | 288 | 286 | 11,758 | 9,392 |
| 29-M → 25-M | 236 | 229 | 9,549 | 7,851 |
| 30-L → 26-L | 317 | 310 | 13,062 | 10,480 |
| 36-Q → 32-Q | 254 | 246 | 10,310 | 8,914 |
| 38-H → 34-H | 220 | 212 | 8,788 | 7,680 |
| 39-L → 35-L | 562 | 509 | 21,617 | 17,869 |
| 40-L → 35-L | 584 | 536 | 22,508 | 18,440 |

In 93 cases the shortest input costs more bits than the earlier
minimum. For example, 28-L → 24-L now uses the full 9,392-bit
capacity. Its earlier 288-cell input used 9,380. Four reductions
attain both minima with one input, starting at 15-M, 26-M, 18-Q and
39-H.

All 194 new images matched the text in the two pinned readers and
[six additional builds](out/replay-native-strict-length-readers.txt).
All four C++ builds also matched the bytes. The [offline comparison](out/native-lengths.html)
includes both inputs and all four images for each start.

## At least nine adjacent pairs share a mode

Let X be the aligned price at the count widths immediately **below**
the starting version v. Let Y be the competing price at the widths of
the destination u. Thus 27-L uses the middle widths to test alignment,
giving X = 10,984 for the 274-cell input above. Its price at the
actual 27-L widths is 11,514. For correction level e use

    x = capacity(v − 1, e) + 1
    y = capacity(u, e).

Any qualifying path must have X ≥ x and Y ≤ y. All 97 cases use
middle or wide widths on each side.

Reuse the [single-shift graph](native_strict_peak.py) on the 13,976
strict cells. A state includes the residual between the two readers,
the preceding assignment and the native mode. Assignment 20 aligns
Kanji and 29 aligns Hanzi. The aligned page sets are disjoint.
The [pricing proof](NATIVE_STRICT_PEAK.md) shows that X charges
13 per cell plus one header and declaration per mode run. Y charges
13 per cell, a header on each change of assignment or mode, and a
declaration on each assignment change. The first cell opens both.
Ordinary aligned stretches can precede or follow any shift. Every
shift begins on 15 and closes on 26, so the declarations cannot
merge with aligned neighbors or with each other. Aligned mode runs
can continue through these joins. The [length search](native_strict_length.cpp)
tracks the two ordinary modes before and after a shift and allows
further shifts after a return. It requires at least one shift.

The graph has 130,525 vertices and 378,364 edges. For a walk of n
cells containing a shift the checker proves

    middle X    41n − X ≥ 250
    wide X      43n − X ≥ 268.

Write r for the number of mode runs and d for the number of Hanzi
runs minus the number of Kanji runs. Since runs alternate, |d| ≤ 1.
In middle widths X = 13n + 28r + 2d. In wide widths replace 28 by
30. Either inequality implies **n − r ≥ 9**. The 242-cell 30-M
example attains 43n − X = 268 and has exactly nine such repeats.

## Supporting inequalities and finite check

For each width pair the [replay](native_strict_length.py) checks six
bounds of the form aY − bX + cn ≥ F. All coefficients are
nonnegative. Here are three of the bounds used besides those on n − r.

| X widths | Y widths | a | b | c | F |
|---|---|---:|---:|---:|---:|
| Middle | Middle | 14 | 17 | 249 | 11,796 |
| Wide | Middle | 15 | 17 | 251 | 12,641 |
| Wide | Wide | 5 | 6 | 88 | 4,243 |

For each bound the checker finds an integer function f on the graph.
It verifies f ≤ 0 at each accepting vertex and, for every edge from
i to j charging p aligned and q competing bits, checks

    f(i) ≤ aq − bp + c + f(j).

Summation proves the bound with F equal to f at the source. More
generally f(i) bounds the remaining cost from i. If x more aligned
bits are required and y competing bits and k cells remain, reject
whenever ay − bx + ck < f(i). This holds even if x is negative.

Begin with the smallest length passing all six bounds at the source.
For each candidate cap, process paths by increasing length. At a
given length and vertex, a prefix with at least as much X and at most
as much Y dominates another prefix because they have the same
available continuations. Apply the remaining-cost test at every
extension. Among accepting paths at the first feasible length take
the least Y. There are at most floor(y/13) lengths. Ignoring any
upper limit on X can only admit additional inputs. The independent
witness check confirms that every selected input actually requires
its stated aligned and competing versions.

The initial bound is exact in 65 cases. The remaining gaps are one
cell in 19 cases, two in 11 and three in two. At 40-L the source
bounds give 534. The search rules out both 534 and 535 and finds
the 536-cell example with eight bits to spare. These are finite
results for the specified reader model. Historical priority is
unverified.

## Replay

Use the [pinned dependencies](CORE_ORDER.md#replay) and C++17. The
first command supplies the version pairs and comparison prices.
The length search derives its own bounds, walks and lengths. The
checker solves the reconstructed inputs independently across all
three count widths with and without enforced alignment. It checks
the optimal lead and verifies every image in both pinned readers.

    PYTHONPATH=.deps:. python3 -B native_strict_peak.py
    PYTHONPATH=.deps:. python3 -B native_strict_length.py
    PYTHONPATH=.deps:. python3 -B native_strict_readers.py --length
    PYTHONPATH=.deps:. python3 -B native_length_atlas.py
    PYTHONPATH=.deps:. python3 -B -m unittest test_native_strict_length test_native_length_atlas
