# Two required reader disagreements on 940,145 fixed inputs

[Explore 659 length and price choices](out/native-frontier.html) · [How the two searches agree](NATIVE_FRONTIER.md) · [All 1,318 PNGs and inputs](out/native-frontier.zip)

## Latest results in this kit

The [unrestricted proof](NATIVE_RECORDS.md) establishes the largest
grid savings across all four correction levels. They are **54.26%
at L, 52.07% at M, 48.74% at Q and 44.40% at H**. The corresponding
maximum version drops are 14, 13, 12 and 11. The [table](out/native-prices.html)
shows the bounds for all 160 starts and [320 verified images](NATIVE_EXAMPLES.md).
Without any limit on reader lead, **all 160 minimum versions
and all 160 minimum bit counts** are proved. The [final cut](NATIVE_FLAG.md)
also establishes the exact 10,497-bit price for one bit of aligned
overflow beyond 39-L. [Winning inputs](NATIVE_TIES.md) are counted
at unrestricted lead for 98 of 102 reductions.

[Compare the shortest inputs with the minimum-bit examples](out/native-open-lengths.html).
At lead three, [96 of the 102 reductions](NATIVE_OPEN_LENGTH.md)
can be made with shorter inputs. The 498-character 39-L → 25-L
example uses 10,196 bits. The 504-character example uses 10,124.
The [cheapest shift](NATIVE_ABSOLUTE.md)
requires 2,200 bits in an actual symbol, eight more than 10-L holds.

With up to four completed characters of reader lead, [versions
1–27](NATIVE_MIDDLE_FOUR.md) and [versions 28–40](NATIVE_CUT_FOUR.md)
have exact prices for all 160 starts. Of these, 102 allow a smaller
grid. The first reductions are 12-L, 14-M, 17-Q and 19-H.
These results concern 13,977 native cells with explicit declarations,
fixed text and fixed C++ bytes in the two pinned readers. Both Java
controls change · to ・ on the area examples. The [one-pass solver](NATIVE_SPEED.md)
matches all 1,014 original plans on 338 inputs.

A [shortcut](NATIVE_FAST.md) reduces full searches from 314 to 171
on 565 targeted inputs. All 1,695 declared plans match. The [six cycle rates](NATIVE_NARROW.md)
hold without limiting reader lead.

## Results without the middle dot

A [544-character example](NATIVE_STRICT_FIVE.md) goes from **39-L
to 34-L**, saving 4,200 bits and 21.78% of the grid. A second
example reaches 34-L in 535 characters, the [shortest possible
in the searched graph](NATIVE_STRICT_NEARBY.md). All 24 images
in the [new collection](out/native-strict-five.zip) passed eight
reader builds.

[Explore 160 strict comparisons](out/native-strict-prices.html) or
[download the 320 images, segments and inputs](out/native-strict-peak.zip).
All 320 images passed eight reader builds. With a two-character
lead, [97 starting cases permit a reduction](NATIVE_STRICT_PEAK.md).
[Compare the shortest and cheapest inputs](out/native-lengths.html)
for all 97. The [length proof](NATIVE_STRICT_LENGTH.md) gives 536
characters for a five-version drop at this lead. All 194 new images
passed eight reader builds. Even with unlimited lead, [a six-version
drop is impossible at Q and H](NATIVE_STRICT_GRID.md). Eight
six-version candidates remain at L and M.

The [repeat bound](NATIVE_STRICT_REPEATS.md) extends 64 of the
length minima to lead three. The [endpoint proof](NATIVE_STRICT_ENDPOINTS.md)
bounds the length of the unique shift required for each remaining
six-version candidate.

## Earlier constructions

With a [four-character reader lead](NATIVE_CAPS.md), maximum
grid savings are **54.26%, 52.07%, 48.74% and 44.40%** at L, M, Q
and H.

The [40-L to 32-L construction](NATIVE_CLOSE.md) saves 6,992 bits.
It realizes a [sharp periodic rate](NATIVE_PARITY.md) with a lead
of three during the loop. Both Java builds change the middle dot.
Separate proofs cover [varying leads](NATIVE_RUNS.md) on the strict
alphabet and the [75-cell threshold](NATIVE_FIVE_MIN.md) for reaching
a lead of five.

The [earlier 40-L to 35-L example](NATIVE_TUNED.md) saves **4,240
bits** and passes eight reader builds. With both plans declaring
character sets, standard aligned native pages permit at most a
[six-version drop](NATIVE_UNBOUNDED.md) even with unrestricted
reader lead. The [shortest shift](NATIVE_MINIMUM.md) takes 67
cells. The [period construction](NATIVE_EVEN.md) extends to
[arbitrary lead](NATIVE_LIFT.md) under formal pricing.

Including the middle dot, a lead of up to four characters still
gives at most [54.26% less grid area at L](NATIVE_FOUR.md).
The [shortest version savings](NATIVE_FOUR83.md) require 82,
84, 83 and 84 cells at L, M, Q and H. Both Java builds change
the middle dot in these inputs.

With explicit declarations, a [three-character lead](NATIVE_SHORT.md)
first reduces a version at **82 cells**. The [general proof](NATIVE_WINDOWS.md) gives
sharp area savings of **54.26% at L**, **52.07% at M**,
**48.74% at Q** and **44.40% at H**. Both Java builds change the
middle dots. See the [cycle bound](NATIVE_THREE.md) and the
[78-cell cycle](NATIVE_PERIOD.md) that avoids the middle dot and
passes all eight builds.

The [two-character lead proof](NATIVE_PEAK.md) gives **28-L to 24-L**
with explicit declarations. All eight tested builds agree. The
[shortest such version saving](NATIVE_LIMIT.md) uses 85 cells. With a
third character of lead, the [middle-dot loop](NATIVE_DOT.md) gives
**39-L to 25-L** in the two pinned readers. Both Java builds change
the middle dot.

The [declared cycle proof](NATIVE_CYCLE.md) gives **37-L to 33-L**
with explicit declarations required throughout. Both images passed eight
reader builds. See the [full native solver](NATIVE_EXACT.md) and the
[67-character boundary shift](CORE_NATIVE_SHIFT.md).

The [Hanzi price proof](HANZI.md) gives **28-L to 13-L** at fixed
text and raw bytes, saving **71.39%** of grid area in a synthetic
comparison with required ECI declarations. Two Java readers change the
middle dot. A [second sharp bound](NATIVE_PAIR.md) gives **5-Q to 3-Q**
with five repetitions of 漢汉. Both images passed eight reader builds.
See also the [bounds with shared byte boundaries](CORE_SHARED_RATE.md)
and the [alignment proof](CORE_AUTO_ALIGN.md).

The [area proof](CORE_CYCLE.md) gives the sharp 39-L to 20-L example
and a direct encoder command. A [different suffix](CORE_SUFFIX.md)
improves the M, Q and H savings. See the [shortest euro inputs](CORE_EURO_SHORT.md),
[automatic detection](CORE_IMPLICIT.md), [ten sharp bit bounds](CORE_WORD_BOUNDS.md)
and [native-mode costs](CORE_NATIVE.md) for the other proofs.

## Two isolated changes

For the [126-byte example](out/core-family/input.txt), switching both
isolated `81 61` words from Byte to Kanji saves **18 bits**. In two
separate comparisons the saving removes a full version. Each comparison
fixes the Unicode text, the raw bytes and the correction level.

| Modes at first and second word | Exact bits | Level M | Level H |
|---|---:|---:|---:|
| Byte, Byte | 2,034 | [12-M](out/core-family/BB-M.png) | [17-H](out/core-family/BB-H.png) |
| Byte, Kanji | 2,025 | [11-M](out/core-family/BK-M.png) | [17-H](out/core-family/BK-H.png) |
| Kanji, Byte | 2,025 | [11-M](out/core-family/KB-M.png) | [17-H](out/core-family/KB-H.png) |
| Kanji, Kanji | **2,016** | [11-M](out/core-family/KK-M.png) | [16-H](out/core-family/KK-H.png) |

At H, the one-Kanji price exceeds the 16-H capacity by one bit. At M,
the all-Byte price exceeds the 11-M capacity by two. The grid areas
fall by 9.19% at H and 11.93% at M, excluding quiet zones. All eight
images passed zxing-cpp 2.3.0 Plain, including the raw-byte check, and
@zxing/library 0.23.0 on Node 24.22.3. The comparisons constrain the two
modes. The [existing opt-in encoder](parallel_word.py) already allows both
Kanji choices. The [direct encoder](core_encode.py) uses a small table
to recognize this family and price each choice locally.

Two [length-independent byte bounds](CORE_SPINE_BYTES.md) force
153 or 154 bytes at a lead of at most two, depending on which
character and byte pairs qualify. The 154-byte case yields five
texts and 1,712,421 fixed inputs that shrink from 19-Q to 18-Q.

Three [Kanji-to-Byte joins](CORE_BYTE_JOIN.md) now save **33 bits**
on 18,558,309 fixed pairs. Of these, 8,125,386 drop a version at
one or more levels. The [expanded encoder](EXTRA_WORDS.md) covers
954 more spellings. The [79-scalar minimum](CORE_SPINE_TWO.md)
forces the same spelling of 魲 at the same position on all 1,860
shortest texts.

At a [peak of four](CORE_FOUR.md), 84 scalars are necessary and
sufficient. The [minimum price at that length](CORE_FOUR_PRICE.md)
is 2,760 bits at middle widths. The [first 19-H fit](CORE_FOUR_CURVE.md)
requires 86 scalars. The encoder covers all 18 pairs at that
threshold and [284,338,080,000 fixed pairs](CORE_FOUR_ALL.md) at 84
scalars. A separate [subsequence result](CORE_SPINE.md) proves
that 44 ordered scalar and byte pairs are mandatory at lead one
when any word lacks an aligned spelling.

With peak lead three and the same isolated sign as in the
[declared model](CORE.md), the [minimum raw length](CORE_TRIPLE_BYTES.md)
is **151 bytes**. All [162 pairs at equality](CORE_TRIPLE_151.md)
have 78 scalars. One drops from 12-L to 11-L and from 17-Q to 16-Q.
The [complete price table](CORE_TRIPLE_CAPS.md) covers every byte limit.
The [direct encoder](core_encode.py) also handles [all 2,592 pairs
at 78 scalars](CORE_TRIPLE_SHORT.md). There are exact fills at 11-L,
13-M and 16-Q in 151, 151 and 152 bytes respectively.

For a [declared core](CORE.md) with the isolated ∥ event and a peak
lead of exactly three, **18-H needs at least 84 scalars and 165
raw bytes**. The [same example](out/core-three-raw/least-kanji.png)
attains both. It costs 2,498 bits with Kanji and 2,507 with Byte,
enough to reduce [19-H](out/core-three-raw/least-byte.png) to 18-H
with the text and bytes fixed. The [weighted bound](CORE_TRIPLE_WEIGHT.md)
proves the exact tradeoff between byte limits and bits through the
absolute minimum of 2,419 bits.

The [shortest text](CORE_TRIPLE_LENGTH.md) has 78 scalars and needs
[2,554 bits](CORE_TRIPLE_PRICE.md) at middle widths. The [first 18-H
fit](CORE_TRIPLE_CURVE.md) comes six scalars later. The [minimum
versions](CORE_THREE.md) are 11-L, 13-M, 16-Q and 18-H.
[One 84-scalar text](CORE_TRIPLE_FILL.md) gives exact fills at all
four levels and saves one version in [36 comparisons](out/qr-comparison.html).
[The direct encoder](CORE_THREE_RAW.md) covers all 257,298,363 raw
strings for that text in the declared model. Of these, 108 strings
of length 165 fit 18-H, including 54 exact fills. A [whole-block
proof](CORE_TRIPLE_ALL.md) verifies all these fixed-input minima
under the two-reader contract. Exactly 32,498,414 of the pairs save
a version at one or more levels.

The [length formula](CORE_SCALE.md) gives exact peak-two prices and
maximum scalar counts across all 160 capacities. [Six fixed inputs](CORE_DOUBLE.md)
show one-version savings at all four correction levels by switching
two isolated signs to Kanji. At 10-L the grid shrinks from 61 × 61
to 57 × 57, a 12.68% reduction.

The [separate length proof](CORE_PEAK.md) shows why extending a
shortest witness by one character costs at least 16 bits at peak
lead two. The [Java prefix test](CORE_JAVA.md) explains why the
same fixed pairs cannot meet a third reader requirement.

## Scope of the lower bound

Start with the [64-scalar equality cases](CORE_RATES.md) in the clean
declared word model. The core has an isolated assignment 20 block
`81 61` with C++ one completed scalar ahead of JS, and the lead reaches
two somewhere. Collect each *distinct* pair of text and raw bytes from
those cases. This defines the inputs.

Now allow **any encoding in the broader [two-reader model](PROJECTION.md)**
of the same pair. Use a single well-formed QR Model 2 symbol with Numeric,
Alphanumeric, Byte, Kanji and subset-1 Hanzi. Allow implicit mode, and
arbitrary declarations and segment boundaries. Exclude FNC1, structured
append, normalization and reader hints. Do not require a core, a lead,
or either special block in the competing encoding.

Every successful encoding still needs **both isolated blocks** after
empty segments and declarations governing no bytes are removed. JS reads
∥ and C++ reads ‖ at each. Immediately before them the completed C++
leads must be one and two, respectively. The second position depends on
the text. The [checker](core_family.py) also proves that every segment
in a successful competing encoding factors into the allowed word choices
for that input. This gives exact prices for all 940,145 pairs.

## Counting without double counting

The [previous enumeration](core_lengths.py) gives 1,287 state sequences.
Restore the more expensive Byte spelling of the first event. All word
choices on a given route give the same text. Keep the first 20 and last
16 scalars fixed as in the example. In positions 20 through 47, the odd
positions spell §∫臧媛娟樽愚大湮按偌模雍贡. The even positions spell
÷≤●∵◆↑∥‖′ in order, with each letter present once plus any share of
five extra copies. Positions are zero-based.

The checker verifies this form and distinctness on all 1,287 routes.
There are exactly C(13,5) = 1,287 ways to distribute the copies, so the
description is exhaustive. The **last** ∥ marks the second event. If
k extra copies fall among the first seven letters, the event occurs at
32 + 2k. The count is C(6+k,6) times (6−k), with the latter factor
distributing the remaining copies between the final two letters.

| Second position | 32 | 34 | 36 | 38 | 40 | 42 |
|---|---:|---:|---:|---:|---:|---:|
| Texts | 6 | 35 | 112 | 252 | 420 | 462 |

Each extra copy has r distinct raw spellings. In letter order the values
of r are 6, 2, 4, 4, 4, 4, 3, 2, 4. The last occurrence of each letter
has a fixed spelling. At any position no distinct spelling is a prefix
of another, so different choices cannot produce the same bytes for a
fixed text. The coefficient of x⁵ in the product of 1/(1−rx) over
the nine positions is therefore **940,145**. Below we verify that all
combinations work.

## Excluding other paths

1. All inputs share the first 20 bytes. Without ECI, even granting C++
   a fresh choice among assignments 3, 20, 26, 29 and 32 on each scalar
   leaves no path across byte offset 16. These include its guesses and
   the native modes. With any ECI, the first character ” rules out a
   Latin-1 prefix starting with A1. A declaration must come first.
2. For each text, a graph of raw bytes branches at each allowed spelling.
   A vertex remembers the next word index and the remaining bytes of
   a spelling in progress. A competing C++ scalar can cross word
   boundaries. Test every path of one to four bytes and every effective
   assignment against the pinned converter. Prune dead ends, concatenate
   all possible runs on a common assignment, and check their full
   conversion. There are 231 distinct assignment and byte combinations,
   with at most ten bytes each. The [projection argument](PROJECTION.md)
   covers stateless conversion and assignment aliases.
3. Use the [actual JS bit parser](parallel_reverse.js) on all 1,019
   distinct candidate segments inside these runs. Include every split
   and every representable native pair, even allowing extra reserved
   values as a relaxation. Backward reachability tracks the JS text
   coordinate independently of the C++ coordinate and raw vertex.
   A second traversal from the start checks every surviving transition.
   In every case the JS coordinate agrees with the original word boundary
   at each declaration. Every segment factors at the indicated assignment
   and mode. Each marked word is a whole block with the stated lead.
4. In the other direction, `attain` checks every combination by retaining
   the open declaration, open segment and their two text offsets. It
   decodes every completed JS segment and C++ block after merging adjacent
   compatible words. Both outputs always equal the required text.

## From words to exact bit minima

Charge the data bits, 12 bits per new effective assignment including the
first, and a header on each assignment or mode change. No surviving word
uses a packed ASCII mode. Extra breaks or aliases cannot reduce the price.
The results above show that merging gives an attainable plan. Count
limits never bind on these short inputs.

Each variable position lies between two fixed words. Its independent
price includes its payload and both adjacent header costs. These terms
do not overlap between variable positions. The checker minimizes them
separately for each fixed raw choice in each width band and combines
their multiplicities. It verifies that the [lookup table](core_template.txt)
reproduces every route and that the direct encoder always takes a
minimum-cost choice. The [histogram](out/core-family/prices.csv) has
1,692 distinct combinations of byte length and three prices.

All narrow prices exceed 9-L capacity. All inputs fit in the middle
band. At either special block, using Byte adds 3, 9 and 7 bits at the
three widths. Thus using Kanji twice instead of Byte twice saves exactly
18 bits at the relevant versions.

| Level | Smaller with two Kanji than with one | Smaller with two Kanji than with none |
|---|---:|---:|
| L | 40,168 | 88,182 |
| M | 4,611 | 5,875 |
| Q | 49,625 | 88,557 |
| H | 2,054 | 4,755 |

The counts are per level and can overlap. These are exhaustive bitstream
calculations on synthetic inputs. Image checks cover the example above.
[Earlier implementation comparisons](PRIOR.md) do not establish historical
priority for this classification or these bounds.

## Replay

Use the [standard dependencies](CORE_ORDER.md#replay), then run
`core_order.py`, `core_gap.py` and `core_rates.py` to reproduce the
state-space bounds used by this result. For the classification, encoder
and [recorded results](out/replay-core-family.txt), run

```sh
python3 -B core_family.py
python3 -B -m unittest test_core_encode
python3 -B core_encode.py out/core-family/input.txt result.png --level H
```

The tests compare the direct encoder to the ordinary word search on one
payload for every text. The exhaustive proof uses the graph check above.
