# Sharp declared bit prices at a three-character lead

Among all inputs whose best aligned encoding needs 40-L, the least
declared price at completed lead at most three is **10,475 bits**.
That fits 26-L and misses 25-L by 267 bits. Requiring exactly one bit
of overflow beyond 39-L raises the minimum to **10,497 bits**.

These prices [remain sharp through a lead of four](NATIVE_CUT_FOUR.md).
The [version explorer](out/native-prices.html) adds the [108 starts
from versions 1–27](NATIVE_MIDDLE.md) to these results.

The [complete table](out/native-cut/prices.csv) gives sharp prices for
all 52 starting versions and levels from 28 through 40, plus that exact
overflow. Removing the [earlier queue restriction](NATIVE_RESIDUE.md)
improves 12 prices. The largest change is 11 bits at 37-H.

| Cells and input | Aligned X | Best declared Y | Previous restricted minimum |
|---|---:|---:|---:|
| [173](out/native-cut/H-33.txt) | [33-H](out/native-cut/H-33-aligned.png) · 6,761 | [25-H](out/native-cut/H-33-best.png) · 4,167 | 4,176 |
| [209](out/native-cut/H-37.txt) | [37-H](out/native-cut/H-37-aligned.png) · 8,441 | [27-H](out/native-cut/H-37-best.png) · 4,997 | 5,008 |
| [221](out/native-cut/Q-33.txt) | [33-Q](out/native-cut/Q-33-aligned.png) · 8,921 | [24-Q](out/native-cut/Q-33-best.png) · 5,031 | 5,040 |
| [377](out/native-cut/M-38.txt) | [38-M](out/native-cut/M-38-aligned.png) · 15,941 | [25-M](out/native-cut/M-38-best.png) · 7,839 | 7,841 |
| [523](out/native-cut/L-40.txt) | [40-L](out/native-cut/L-40-aligned.png) · 22,507 | [26-L](out/native-cut/L-40-best.png) · 10,475 | 10,477 |

Use the [declared two-reader contract](NATIVE_EXACT.md) on all 13,977
cells with aligned spellings. These are synthetic inputs. Every pair
fixes the text, raw C++ bytes and level. The competitor can finish up
to three characters ahead of JS at a cell boundary. An unfinished UTF-8
prefix is tracked separately. There is no additional restriction on
the queues, lengths, cycles or number of shifts. Prices precede padding.
Automatic character set detection is outside this result.
Both [Java builds](out/replay-hanzi-readers.txt) change · to ・ in
all ten images. The [unrestricted proof](NATIVE_CARRY.md) also
settles the smallest destination from 40-L at any lead.

## Extract all queues on sufficiently cheap shifts

A shift runs from leaving agreement to the next complete return.
Follow the [exact window construction](NATIVE_WINDOWS.md) with wide X
and the following two competing widths. Write D for the chosen score.

| Y widths | D | L | R | Cutoff L + R | Prefix labels including exits | Suffix labels | Queues recovered |
|---|---|---:|---:|---:|---:|---:|---:|
| Middle | 5Y − 2X | 2,850 | 4,640 | 7,490 | 7,130,796 | 8,808,897 | 629 |
| Wide | 27Y − 11X | 16,200 | 26,230 | 42,430 | 7,010,398 | 7,926,217 | 459 |

For a prefix P let h be the verified potential at its projected state.
The excess D(P) − h cannot decrease as P grows. Keep the exact prefix
window, including each immediate successor of a label with excess below
L. Keep exact suffixes S grown backward while

    D(S) + min_i (h(i) − J(i,S)) < R.

Here i ranges over compatible projected prefix states and J is the
[join rebate](NATIVE_WINDOWS.md#price-of-a-join). At a cut the full
price is D(P) + D(S) − J(P,S). Each exact label stores the queue, UTF-8
prefix, adjacent shifted assignment and aligned boundary label. The
price stored for a label may be lower than the price along a given path.

Consider **any** shift with D below the cutoff. Cut at the first point
where prefix excess reaches L, or at the end if it never does. Through
the cut, every actual prefix has a matching label at no higher price.
A cheaper replacement still permits every step taken before crossing.
From the cut onward the actual prefix state is one choice of i, so the
displayed suffix test passes by the excess inequality. This includes
the empty suffix, which is in the table initially.

The [checker](native_cut.cpp) tries all pairs of window labels with
the same exact queue and pending prefix whose joined score is below
the cutoff. Every such cut seeds two searches.

* Extend its prefix forward while it still joins some stored suffix
  below the cutoff. At every later position the original suffix has
  a label at no greater price, so this search covers the rest of the
  original path.
* Extend its suffix backward under the symmetric test against stored
  prefixes. This covers the original path back to the opener.

At every step keeping the cheapest price for an identical label
preserves these assertions. The rebate and the cost of extending the
label depend only on its stored boundary data. All relaxations are
checked again after each search. This recovers **every queue** on
every qualifying shift, including walks that are longer or costlier
than a retained representative.

## Certifying the 53 minima

The union contains 629 queue and prefix pairs. Allow every exact local
edge between them, including arbitrary repetitions. This gives 1,379
edges after the opener. With prices attached there are 1,398 states and
3,310 edges. Apply the [remainder proof](NATIVE_RESIDUE.md) to this
graph. Its single-shift floors are 7,263 and 41,360 respectively. They
also hold for shifts outside the graph, since those shifts must reach
the corresponding cutoff.

For each proposed improvement, with x = capacity(v − 1) + 1 and price
below y, the [driver](native_cut.py) checks that the entire score budget
b(y − 1) − ax is strictly below the appropriate cutoff for D = bY − aX.
The independent shifts have positive score, aligned intervals contribute
nonnegative score and aligned joins can only increase it. Hence every
shift in such a plan is covered by the extracted graph. The same argument
applies when first excluding all middle-width fits for a wide destination.
All the remainder and outside-segment exclusions therefore apply. Every
lower bound is attained by a reconstructed route.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay) and C++17. The two searches
run one at a time. Their two main hash tables total 384 MiB per search.

    PYTHONPATH=.deps:. python3 -B native_cut.py

The [replay](out/replay-native-cut.txt) checks every attainer against
the unrestricted solver in all three width bands. It renders the five
highlighted pairs and verifies both pinned readers on all ten PNGs.
Larger leads on other inputs are outside the sharp price theorem.
