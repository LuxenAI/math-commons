# A three-character lead forces a larger QR symbol

In the [declared word model](CORE.md), require an isolated ECI 20
block consisting of `81 61` while C++ has completed one more scalar
than JS. Impose one further condition. Across the entire core, the
maximum completed lead must equal **three**. There is no length limit.
The [minimum length](CORE_TRIPLE_LENGTH.md) is 78 scalars.
At this length the [minimum price](CORE_TRIPLE_PRICE.md) rises to
2,554 bits at middle widths. This raises the H minimum to 19-H.
The [first 18-H fit](CORE_TRIPLE_CURVE.md) is at 84 scalars.
At 83 scalars the lower bound exceeds capacity by six bits.
The table minimizes over every admissible text and byte pair of any length.

| Count widths | Exact minimum at peak two | Exact minimum at peak three | Extra bits |
|---|---:|---:|---:|
| 1–9 | 1,883 | 2,283 | 400 |
| 10–26 | 1,994 | **2,419** | 425 |
| 27–40 | 2,072 | 2,499 | 427 |

Requiring a peak of three adds at least **400 bits** to the
[peak-two minimum](CORE_PEAK.md) in every band. The outer bands
price the same segments using different header widths. Only the
middle band is needed to realize the four version minima.

## Exact minimum versions

At middle widths the exact minimum is **2,419 bits**. This exceeds
15-Q capacity by 59 bits. The same [87-scalar witness](out/core-three/low.txt) attains
all four version bounds. Among all peak-three cores of any length the
exact minimum versions are therefore as follows.

| Level | Last excluded capacity | Smallest verified symbol | Capacity | Spare bits |
|---|---:|---|---:|---:|
| L | 2,192 | [11-L](out/core-three/low-kanji-L.png) | 2,592 | 173 |
| M | 2,320 | [13-M](out/core-three/low-kanji-M.png) | 2,672 | 253 |
| Q | 2,360 | [16-Q](out/core-three/low-kanji-Q.png) | 2,600 | 181 |
| H | 2,264 | [18-H](out/core-three/low-kanji-H.png) | 2,504 | 85 |

The corresponding peak-two minima are 10-L, 11-M, 14-Q and 16-H.
The [verified version table](out/replay-core-three-middle.txt) excludes
each smaller version using the applicable widths.

## An exact fill at 11-L

This [87-scalar input](out/core-three/fill.txt) has 174 raw bytes.
The 11-L limit is exactly 2,592 bits. The 16-Q limit is 2,600.
With a single switch from Byte to Kanji at ∥, both thresholds are
crossed while preserving the text, raw bytes and correction setting.

| Level | Byte, 2,601 bits | Kanji, 2,592 bits | Grid area saved |
|---|---|---|---:|
| L | [12-L](out/core-three/fill-byte-L.png) | [11-L](out/core-three/fill-kanji-L.png) | 11.93% |
| Q | [17-Q](out/core-three/fill-byte-Q.png) | [16-Q](out/core-three/fill-kanji-Q.png) | 9.19% |

A [different input](out/core-three/low.txt) of the same length and
byte count attains 2,419 bits. The encoded text and raw bytes change
between the two examples. Each is priced independently. The
[fixed-input checker](core_three_example.py) reads each JS word, each
complete JS segment and each complete C++ declaration block. It checks
the lead at every word and requires the first return to joint alignment
to be the end. Then it uses the [reverse price proof](CORE_DOUBLE.md)
with a single flag for Kanji coverage of ∥. This second search allows
arbitrary valid segment and declaration boundaries, and does not
impose the lead profile. At each width the minima with and without
Kanji match the exhibited streams. Both required readers verify all
[16 PNGs](out/replay-core-three-example.txt).

To construct the examples, follow the marked shortest approach
through the start of the suffix. The Hanzi △ on page 15 leaves the
two pending scalars ”÷. Reading ” on the same page then leaves ÷”±.
With three pending scalars, any single-output substitution serves
the oldest position and puts its result at the back. Three successive
substitutions therefore act on the three positions independently.
Connect the resulting ordered triple to a valid contraction found
by reversing from the terminal words. The two supplied routes reach
陟大￥ before leaving lead three. A local search replaces intervals
while matching the decoder states at both ends and charging both
boundary headers. Replacing 20 words starting at zero-based position
21 gives the lower-priced example. This construction supplies upper
bounds only.

## Excluding cheaper paths

Use the approach, event and suffix split of [CORE_BITS.md](CORE_BITS.md).
The event starts and ends at declaration boundaries, reads as ∥ in
JS and ‖ in C++, and leaves the singleton ‖. Let A be the minimum
approach charge, E the isolated event charge and U the unrestricted
suffix minimum. Let T be the desired peak-three suffix lower bound.

| Widths | A | E | U | T | Forward limit | Reverse limit | Largest isolated word W |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1–9 | 188 | 37 | 1,292 | 1,858 | 930 | 974 | 48 |
| 10–26 | 194 | 39 | 1,384 | 1,961 | 982 | 1,033 | 56 |
| 27–40 | 200 | 41 | 1,444 | 2,031 | 1,019 | 1,066 | 56 |

First allow arbitrary lead in the approach. Run the [earlier two-sided
test](core_peak.py) with a flag for reaching at least two. There is
no flagged approach costing less than 800 bits, including the opening.
For each row, 800 + U ≥ A + T. Thus any core below the claimed floor
A + E + T would have to reach three in the suffix.

Search the suffix in both directions. Use the exact word transition
and inverse tables from [core_bits.py](core_bits.py), including the
relaxed packed-mode prices. The [compiled search](core_three.cpp)
stores the full ordered queue, pending assignment and unfinished bytes,
a flag recording whether the half has reached three, and the adjacent
assignment and mode. A hash determines a starting slot only. Equality
compares the full key. The checker round-trips all packed pending bytes.
The reverse step tries every output length from zero through two,
including an empty predecessor queue if only unfinished bytes remain.
An aligned copy rotates the queue. A positive self-loop cannot set
the flag or improve a minimum.

With header h and adjacent labels x and y, write F(x,y) for zero when
the labels are equal and otherwise the header of y plus 12 if the
assignments differ. This is a directed distance satisfying the triangle
inequality. At equal decoder state and flag, a visit at label x and
cost d dominates label y at cost at least d + F(x,y). It can cover
any lost header or declaration merge. Reverse search uses the same
rule, charging each run's header at its right end.

Each forward and reverse limit sums with its partner to T + W − 2.
Consider any suffix of price at most T − 1. Cut just before the first
word crossing the forward limit, or before the mandatory final triple
if no earlier crossing occurs. The incremental charge for that word
plus the cut rebate equals its isolated charge, at most W. Integrality
then puts the reverse half within its limit. For the triple alone this
holds directly. At a meeting the queue and unfinished prefix must match,
and at least one flag must be set. Subtract 12 for equal assignments
and a further header for equal labels. The [recorded run](out/replay-core-three.txt)
finds zero flagged contacts in all three rows. As a positive control
it reproduces all three known peak-two suffix optima with the new code.

## Tightening the bounds through equality

For a witness price P, set the approach threshold to P − E − U.
The [middle search](core_three_middle.py) and the [two outer
searches](core_three_outer.py) find no approach reaching even lead
two strictly below this threshold. This excludes a cheaper core that
reaches three before the event. For the suffix use T = P − A − E + 1,
including equality in the search. The two cuts in each row use the
same isolated-word limit W as in the first search.

| Widths | Approach threshold | Approach limits | T | Suffix limits | Flagged contacts | Best suffix |
|---|---:|---|---:|---|---:|---:|
| 1–9 | 954 | 438 + 562 | 2,059 | 1,034 + 1,071 | 4 | 2,058 |
| 10–26 | 996 | 455 + 595 | 2,187 | 1,099 + 1,142 | 9 | 2,186 |
| 27–40 | 1,014 | 463 + 605 | 2,259 | 1,136 + 1,177 | 7 | 2,258 |

Each flagged contact has at least one flag set. Different cuts can
represent the same path. In each row the best join after header
rebates costs T − 1. Adding A and E gives exactly the witnessed
price. See the [outer logs](out/replay-core-three-outer.txt) and
[middle log](out/replay-core-three-middle.txt). The middle calculation
visits 7,552,381 forward keys and 6,756,875 reverse keys.

## Reader compatibility

The [offline controls](out/replay-reader-peaks.txt) cover 62 PNGs
from the length, two-sign and three-character experiments. In addition
to both pinned readers, all passed @nuintun/qrcode 5.1.0 and zxing-cpp
2.2.0, 3.0.0 and 3.2.2. The three C++ controls also matched the bytes.
Java ZXing 2.3.0 and 3.5.3 consistently read ‖ (U+2016) at every
intended ∥ (U+2225) in both modes. These are clean image tests. They
give no assurance of camera performance or compatibility with arbitrary
scanners. For the optional controls run `python3 -B reader_prior.py fetch`
to obtain the pinned packages, then `python3 -B reader_prior.py peaks`.

## Replay

Use the [pinned environment](CORE_ORDER.md#replay) with a C++17
compiler. The bit checker uses the independently replayable unrestricted
floors from `core_bits.py`. It compiles the helper in a temporary folder.

```sh
PYTHONPATH=.deps:. python3 -B core_bits.py
PYTHONPATH=.deps:. python3 -B core_three.py
PYTHONPATH=.deps:. python3 -B core_three_middle.py
PYTHONPATH=.deps:. python3 -B core_three_outer.py
PYTHONPATH=.deps:. python3 -B core_three_example.py
```

The result is for clean BMP words with the stated two readers and
peak exactly three. Larger peaks are open. The [source comparison](PRIOR.md)
does not establish historical priority.
