# Smaller QR symbols

[One-page update](QR_BRIEF.md) · [Explore 659 length and price choices](out/native-frontier.html) · [How the two searches agree](NATIVE_FRONTIER.md) · [All 1,318 PNGs and inputs](out/native-frontier.zip)

[Short research update](QR_PROGRESS.md) · [Compare 89 reductions](out/qr-reductions.html) · [Nine-bit cases](out/qr-comparison.html)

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

The [earlier area proof](CORE_CYCLE.md) gives **39-L to 20-L** on a
[984-byte synthetic input](out/core-cycle/L-411.txt), saving 68.56%
of the grid. This compares the best plan with explicit character-set
declarations to the best plan allowing automatic detection under the
[two pinned readers](CORE_IMPLICIT.md). Other readers disagree.
The [suffix bound](CORE_SUFFIX.md) also gives 37-M to 19-M,
38-Q to 20-Q and 39-H to 21-H.
See [ten sharp bit bounds](CORE_WORD_BOUNDS.md), [the 83-scalar proof](CORE_EURO_SHORT.md),
[native mode costs](CORE_NATIVE.md) and the [28-L obstruction](PARALLEL_SHAPE.md).

An [824-byte synthetic input](out/parallel-limit/fill-input.txt)
moves from [40-L](out/parallel-limit/fill-old.png) to
[29-L](out/parallel-limit/fill-new.png), saving **43.54%** of grid
area. It meets the [sharp 9,449-bit threshold](PARALLEL_LIMIT.md)
with both text and raw bytes fixed. A separate [828-byte example](PARALLEL_SEAM.md)
takes 12,597 bits, 349 above 28-L. The [count certificate](PARALLEL_WEIGHTS.md)
proves 52 exact prices using weights of magnitude at most nine. Both pinned
readers pass. Two Java versions reject both encodings.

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

The [ordered queue proof](CORE_ORDER.md) shows that the isolated
parallel-sign change has a unique shortest text and byte pair in
the declared word model. For that event, the [exact minimum prices](CORE_BITS.md)
are 1,517, 1,617 and 1,685 bits with no limit on lead elsewhere.
The minimum length rises from 49 to 64 scalars
if one reader gets two characters ahead. At this minimum, the
[smallest possible symbols](CORE_RATES.md) are 10-L, 11-M, 14-Q and
16-H. At peak lead exactly two, [raising the minimum length to 65](CORE_PEAK.md)
adds exactly 16 bits in every band. The [length table](CORE_LENGTHS.md) covers 122 through 132 bytes.
All [940,145 fixed pairs](CORE_FAMILY.md) force two isolated blocks,
even allowing arbitrary segment boundaries. On one 126-byte input,
choosing Kanji for both instead of Byte saves a version at M and H.
The [direct encoder](core_encode.py) checks family membership and
returns an optimal plan for any of these pairs.

Two Java ZXing versions return a different character on this family.
The [prefix proof](CORE_JAVA.md) rules out fixing that mismatch through
segmentation alone under the tested settings.

A [shared certificate](PARALLEL_SEED.md) verifies 50 exact prices.
Its minimum total absolute weight is 191. Use the [replay instructions](PARALLEL_LIMIT.md#replay).

**[Ten versions smaller with fixed text and bytes](PARALLEL_TEN.md)**

On a synthetic 810-byte input the opt-in encoder moves from
[40-L](out/parallel-ten/fill-old.png) to [30-L](out/parallel-ten/fill-new.png),
saving 40.09% of the grid. The earlier minimum of 22,497 bits and
the new minimum of 13,880 attain the smallest possible difference
for this jump. The two proof programs agree on [all 144 bounds](out/replay-parallel-reverse.txt).
Six of eight reader versions passed. Both Java releases rejected
the original and optimized images. Replay with
`python3 -B parallel_ten.py` after setup.

**[Eight versions smaller with fixed text and bytes](PARALLEL_WORD.md)**

The new opt-in encoder reduces a synthetic 780-byte test from
[40-L](out/parallel-word/old.png) to [32-L](out/parallel-word/new.png).
The proved minimum of 15,258 bits saves 32.89% of the grid area
over the previous fixed-payload optimizer. Six of eight tested
reader versions passed both images. Both Java versions rejected
both images. Use `python3 -B parallel_example.py` after setup,
then `python3 -B package_parallel.py qr-fixed.zip` to build the
[verified distribution](out/replay-package-fixed.txt).

**[Which texts shrink by 19 versions?](RECORD_COUNTS.md)**

The 381-character Thai notice in this example fills 20-H exactly.
It shrinks from [173 × 173](out/record-counts/thai-utf8.png) to
[97 × 97](out/record-counts/thai.png), saving 68.56% of the grid.
All eight readers recovered the same text and correction level.
The raw bytes changed from UTF-8 to ISO 8859-11. The sharp lower
bound is 380 characters. Two independent programs matched the
[counts](out/record-counts/counts.csv) for all nine length pairs.

**[Same text with flexible payload bytes](TEXT_QR.md)**

A [mixed-language URL](out/declared-text/url.png) fits a 25 × 25
grid instead of 29 × 29. A Thai greeting fits [21 × 21](out/declared-text/hello.png)
instead of 29 × 29 at Q. Both keep their exact Unicode characters.
The new declared mode passed 29 images across all eight readers.
One extra reader misread 13 of 17 examples with automatic detection.

**[How character counts set the smallest grid](TEXT_BOUNDS.md)**

The six-count formula matched 111,378 independent price checks.
It rules out a 1-Q fit for any string of ten lowercase ASCII letters
and one three-byte character. The cheapest spelling takes 108 bits,
four over capacity. One fewer ASCII letter brings it down to 92.

**[The missing UTF-8 length](UTF8_FLOOR.md)**

If the ordinary Byte limit is m, some text of every UTF-8 length
through 3m fits, with exactly one exception at 3m−1. Independent
dynamic programming matched all 26,580 prices. A repeated-character
example at H shrinks from [173 × 173](out/declared-text/H-max-utf8.png)
to [97 × 97](out/declared-text/H-max-short.png), saving 68.56% of
grid area. This is the largest reduction relative to the minimum
grid requiring canonical UTF-8 in the stated model. The bounds
have no established historical priority.

## Fixed bytes

**[14.524742% is the largest grid saving from the prefix option](PREFIX_AREA.md)**

The [previous 9-L](out/prefixed/8-L-previous.png) and
[new 8-L](out/prefixed/8-L-prefixed.png) use the same 100 bytes.
The 49 × 49 grid saves 408 modules. The separate Q optimum remains
between 11.26% and 12.02%.

**[Two versions smaller with the same 293 bytes](PREFIXED.md)**

On a synthetic H example, the new prefix option shrinks the grid
from [129 × 129](out/prefixed/26-H-previous.png) to
[121 × 121](out/prefixed/26-H-prefixed.png), saving 12.02% of the
modules. It saves 12 bits at a fixed count width, enough here to
drop two versions. Four more examples each save one version, with
14.52% less area at L. All ten images passed the two pinned readers
and six further decoder versions. The tests preserve text, raw
bytes and error correction within each pair.

**[Exactly 316 inputs hit the 1,449-bit minimum](TWO_PRICE.md)**

Through 1,448 bits a two-version drop is impossible. At 1,449 bits
the minimum is attainable only at [11-M](out/two-price/core1-previous.png)
→ [9-M](out/two-price/core1-paired.png), with 46 scalars and
87 bytes. The reverse check tested 768 images, including 68 pairs
that miss the two-version target. Both pinned readers passed.

**[Shortest two-version savings at each level](TWO_LENGTHS.md)**

The minimum scalar counts are 51, 45, 49 and 53 at L, M, Q and H.
The independent byte minima are 97, 87, 95 and 101. For example,
the 53-scalar H pair goes from [18-H](out/two-lengths/53-H-previous.png)
to [16-H](out/two-lengths/53-H-paired.png), saving 264 bits.
[Six further decoder versions](PRIOR.md#decoder-history-and-60-image-test)
read all 60 symbols in the extended test.

**[When can a two-character lead save bits?](GAP_MULTI.md)**

A lead of two requires at least 45 more bytes than Unicode scalars.
Saving any bits with that lead takes at least 46. A 110-byte
example goes from [16-Q](out/gap-multi/k46-b1-previous.png)
to [15-Q](out/gap-multi/k46-b1-paired.png), saving 32 bits.
The optimizer now checks exact limits through 50 excess bytes.
All 36 images passed both pinned readers.

**[The first two-version reduction](FIRST_TWO.md)**

Across all levels a two-version reduction needs at least 45
Unicode scalars and at least 87 bytes. One synthetic input attains
both. Its [11-M grid](out/first-two/45-M-previous.png) shrinks to
[9-M](out/first-two/45-M-paired.png), saving 24.51% of the modules.
At 45 scalars the 1,455-bit paired price is also the minimum.
Both pinned readers passed with the text and bytes held fixed.

**[Fewer calculations on long ASCII runs](SWITCHES.md)**

On the 499-character H example the paired optimizer evaluated
300,847 candidate prices, down from 4,347,848. Both optimizers
retained the same plans or failures in 888 reference comparisons.
The change uses only the best two earlier prices on different
assignments to rule out redundant character-set changes.

**[How short can the first two-version reductions be?](GAP_LENGTHS.md)**

At the minimum gap between bytes and characters the shortest
inputs have 58, 46, 53 and 489 Unicode scalars at L, M, Q and H
respectively. The [53-scalar Q input](out/gap-lengths/Q-paired.png)
also reaches the 1,931-bit minimum. At H, [spending three more
bits](GAP_H_LENGTH.md) lowers the required length from 499 to 489.
The 489-scalar pair goes from [28-H](out/gap-h-length/4768-previous.png)
to [26-H](out/gap-h-length/4768-paired.png), filling all 4,768
bits. Both readers passed on every image.

**[All four minimum prices at the first two-version drops](GAP_LMQ.md)**

At the smallest excess of bytes over scalars allowing each drop,
the verified paired minima are 1,852 bits at L, 1,449 at M,
1,931 at Q and 4,765 at H. At H, [499 scalars and 538
bytes](GAP_H_SHORT.md) are necessary and sufficient to attain this
price. All four pairs passed both readers.

**[Sharp 4,765-bit price at 26-H](GAP_H.md)**

At the smallest byte gap for a two-version drop at H, the
[28-H input](out/gap-h/previous.png) fits [26-H](out/gap-h/paired.png)
with exactly three bits to spare. An odd-price exclusion proves
a fourth spare bit impossible. Both readers accepted the same
503 characters, with all 542 raw bytes recovered by the C++ reader.

**[The first two-version reductions](GAP_TWO.md)**

A byte count exceeding the Unicode scalar count by 39 first allows
a two-version drop at L and H. The exact thresholds at M and Q
are 41 and 42. At H, [28-H](out/gap-two/H-previous.png) needs
5,025 bits, one over the 27-H limit. The same input fits
[26-H](out/gap-two/H-paired.png) with one bit left. Both readers
accepted all four pairs.

**[A sharp lower bound of 38 extra bytes](GAP_SAVINGS.md)**

Every strict saving over the expanded grammar requires at least
38 more raw bytes than Unicode scalars in this paired-reader
model. A one-version drop at exactly 38 is possible at [all 117
eligible destinations](out/gap-versions.csv). At 44 the exact
middle-width maximum is 216 bits. The new filter skips 31 of 98
searches on the targeted tests, retaining all 67 wins.

**[Two-version drops at Q and H with 92 pulse scalars](PULSE_EXTRA.md)**

At 92 scalars the maximum middle-width saving rises to 422 bits.
A [21-H](out/pulse-extra/saving-H-previous.png) input reaches
[19-H](out/pulse-extra/saving-H-paired.png), saving 15.21% of
the grid. The four best area reductions require at least three
distinct inputs in this class.

**[Exact price with both lengths fixed](JOINT_LENGTHS.md)**

The paired optimizer now uses a constant-time lower bound before
starting the second search. With 37 scalars, 69 and 71 bytes fit
10-Q but 70 bytes need four bits beyond its capacity. The
[complete length table](LENGTH_PAIRS.md) finds eight such gaps
at fixed scalar counts. Both readers passed 74 neighboring symbols.
The shortcut skipped 1,430 of 1,560 search decisions on the replay
set, retaining every cheaper fitting candidate.

**[One 91-character input reaches all four pulse maxima](PULSE_COMPACT.md)**

At the shortest possible pulse length, the largest saving at
middle widths is 380 bits. A 182-byte example attains it and
reaches the four area maxima for this class. At level M it
goes from [15-M](out/pulse-compact/saving-M-previous.png) to
[13-M](out/pulse-compact/saving-M-paired.png), using 2,667 bits
with five left. Both readers pass with all four levels.

**[Sharp bounds on the difference between byte and character counts](SPREAD.md)**

A declared plan with differing character boundaries and m Unicode
scalars requires at least m + 30 bytes and permits at most 4m − 69.
Both limits are attainable. The proof gives exact bit prices at a
fixed difference and the [largest difference at all 160 capacities](out/spread.csv).
All 127 reachable maxima passed both readers. At [10-Q](out/spread/10-Q.png),
37 characters and 71 bytes fill all 1,232 bits.

**[The shortest grid reduction using a full pulse](PULSE_REACH.md)**

A pulse in any phase needs at least 91 characters and 172 bytes.
At 172 bytes the largest middle-width saving is 26 bits and the
version cannot fall. At 173 bytes a single 91-character input
saves one version at L, M and Q. At 180 bytes the same text goes
from [15-M](out/pulse-reach/180-M-previous.png) to
[13-M](out/pulse-reach/180-M-paired.png), saving 19.70% of the
grid with all 180 bytes fixed.

**[Sharp bit counts at the four record grid pairs](PULSE_FINISH.md)**

The new L, M, Q and H symbols use 9,996, 8,439, 5,680 and 4,722
bits respectively. The M input exceeds the expanded capacity of
39-M by one bit. At the existing grid records, these are the least
paired prices within the stated pattern family with exits of up to
68 scalars and a completed lead of at most three. The examples
use different inputs from the previous records. Both readers pass
on each pair with the same text, payload and correction level.

**[54.26% less grid area](PULSE_EXIT.md)**

On the same 505 characters and 1,009 bytes, [39-L](out/pulse-exit/exit-34-L-previous.png)
becomes [25-L](out/pulse-exit/exit-34-L-paired.png). The independent
joint lower bound is 10,174 bits for versions 10–26. Both readers
pass, with 34 data bits left.

**[Improved M, Q and H examples](TUNED.md)**

A shorter exit yields 40-M → 26-M (53.27% less area), 37-Q →
25-Q (49.72%) and 37-H → 26-H (46.22%). All eight images,
including the L test, pass both readers. Each pair uses a fixed
input. The inputs differ from the earlier benchmark family.

**[Exact grid limits for the repeated pattern](PULSE_HEAD.md)**

For a copyable entry with complete C++ characters at JS boundaries,
one or more canonical repeats and either tested exit, all four
reductions above are optimal within that family. Two sharp linear
inequalities exclude 2,018 better level and version combinations.
A 957-byte example using the shortest entry goes from 38-L to 25-L
with both readers, saving 52.07% of the grid.

**[A lower bound using both neighbors](FLANK_FLOOR.md)**

For declared paired encodings whose JS words have aligned copies,
the maximum possible grid savings over expanded are at most 65.44%
at L, 64.91% at M and 63.70% at Q and H, rounded. On the 39-L
example above, even allowing any reader lead, the new bound
requires at least 7,562 bits. The exact input-specific minimum
is 10,174.

**[Exact prices by length with differing character boundaries](LENGTH_PRICE.md)**

At narrow widths, [64 bytes](out/length-price/plus-1.png) require
1,112 bits while [65 bytes](out/length-price/duplicate.png) can
fit in 1,110. Separate formulas give the minimum for any feasible
byte or scalar count. Of 160 capacities, 127 admit this mechanism.
Both readers verified the [maximum lengths](out/length-price.csv)
at all 127, reaching 6,786 bytes at [40-L](out/length-price/40-L.png).

**[Sharp first savings at all three widths](EARLIEST.md)**

In the declared paired model, the least price that can beat the
expanded optimizer is 1,329, 1,457 or 1,513 bits by count width.
One 42-character input saves 20, 20 and 8 bits respectively.
The [two-sided exclusion](MULTI_LEAD.md) permits arbitrary reader
leads. The smallest destinations for a version improvement are 8-L,
9-M, 12-Q and 14-H. The [9-L](out/earliest/49-L-previous.png) →
[8-L](out/earliest/49-L-paired.png) pair fills 8-L exactly.

**[Shortest inputs that save space](SHORTEST.md)**

The shortest bit saving needs 42 Unicode scalars and 80 bytes.
The shortest version reduction needs 43 scalars and 82 bytes,
attained by [15-H](out/short-input/43-H-previous.png) →
[14-H](out/short-input/43-H-paired.png). At M, a 43-scalar
winner takes at least 87 bytes. With one more scalar an 83-byte
input works. Both M examples reduce version 10 to version 9.

**[Shortest reductions when one reader gets at least two scalars ahead](SHORT_LEAD.md)**

A [15-Q](out/short-lead/3-Q-previous.png) → [14-Q](out/short-lead/3-Q-paired.png)
pair attains the minimum of 60 scalars. The shortest byte length
is [108](SHORT_PRICES.md), attained on a different 62-scalar input.
At that length the only possible version reduction is
[13-M](out/short-lead/2314-M-previous.png) → [12-M](out/short-lead/2314-M-paired.png)
at 2,314 or 2,319 bits. Both cases pass both readers.

**[First prices that save a whole version](FIRST_VERSION.md)**

At L, M, Q and H the sharp paired minima for an actual grid reduction
are 1,442, 1,388, 1,559 and 1,515 bits respectively. For example,
the 85-byte Q input drops from [13-Q](out/first-version/Q-previous.png)
to [12-Q](out/first-version/Q-paired.png). The previous price of
1,649 bits exceeds the smaller version's capacity by one.

**[Sharp area limit for one character ahead](ONE_AREA.md)**

With at most one completed C++ character ahead, the best grid
savings over expanded are 27.07% at L and M, 23.27% at Q and
26.36% at H. The proof excludes 2,644 better version pairs.
The [31-H](out/one-area/H-expanded.png) → [26-H](out/one-area/H-paired.png)
example uses every bit at 26-H.

**[Exactly six first winners](SIX_FIRST.md)**

A single 33-character input attains the cheapest change in reader
boundaries. Inserting nine repeated characters in six possible ways
gives the entire set of first savings. All six work in all three
width bands. The narrow savings range from 18 to 20 bits.

**[Sharp opening costs](OPENING_FLOOR.md)**

Any change of reader boundaries requires at least 28 data segments.
Including declarations, the minimum overhead alone is 680, 754
or 804 bits by count width. The same input attains all three.

**[Best linear payload bound through 63 bytes](PAYLOAD_FLOOR.md)**

If the readers differ on any scalar boundary, at least 30 native
cells and 63 nonpacked bytes are necessary. The least possible
payload starts at 414 bits. Each additional nonpacked byte adds
44/7 bits to this lower bound. The [77-byte construction](out/payload/77-L.png)
meets the line again at 502 bits. The [exact payload minima](PAYLOAD_EXACT.md)
are attained at all 37 lengths from 63 through 99 nonpacked bytes.
Every image passes both readers.

**[A sharp 1,094-bit threshold](QUEUE_MEET.md)**

Changing character boundaries between these readers needs at least
1,094, 1,168 and 1,218 bits at narrow, middle and wide widths.
A [33-character example](out/boundary/divergent-L.png)
attains each bound. The smallest grids admitting a change are 7-L, 8-M,
10-Q and 12-H. This measures the mechanism. The same input needs
only 764 bits with [matching boundaries](out/boundary/aligned-L.png).

**[All starting-version price extrema transfer](PAIRED_BITS.md)**

The minimum prices for the expanded and paired optimizers coincide
when minimized over all inputs in each starting-version class.
The [table](out/paired-bits.csv) gives 158 exact prices. Version
10 remains open at L and Q. Every divergent price bound is at
least 256 bits above a verified example in the same class.

**[Eight exact fills in smaller grids](LEAD_THREE_EXACT.md)**

One 196-character text fills 18-L, 21-M, 25-Q and 30-H exactly.
Each saves one version. The byte spellings vary across levels and
are fixed within each pair. A further 390-byte input fills both
[19-L](out/lead-three-exact/dual-previous.png) and
[18-L](out/lead-three-exact/dual-paired.png) exactly, dropping
from 6,360 to 5,768 bits. The other examples include
[30-M](out/lead-three-exact/exact-327-M-previous.png) →
[25-M](out/lead-three-exact/exact-327-M-paired.png) with all
8,000 data bits used. The [replay](out/replay-lead-three-exact.txt)
checks both readers on all sixteen images.

**[Three characters ahead in a complete QR](LEAD_THREE.md)**

The [34-L](out/lead-three/three-17-L-previous.png) and
[26-L](out/lead-three/three-17-L-paired.png) symbols preserve 504
characters and 1,004 bytes with **37.46% less area**. Two smaller
examples fill 21-M and 20-L with just three bits left. The
[replay](out/replay-lead-three.txt) verifies twelve symbols.

**[Every minimum destination version is exact](PAIRED_VERSIONS.md)**

Changing scalar boundaries between the readers needs at least five
[essential declarations](BLOCK_FLOOR.md). Charging these rules out
1,211 smaller destinations. All 160 version and correction-level
combinations match the [original examples](VERSIONS.md).

**[The optimal area saving is settled for the paired optimizer](OFFSET_COST.md)**

Relative to the original base, the largest possible saving at L
remains **79.057742%**, attained at 40-L → 16-L. The new proof
allows the two readers to move independently. At middle candidate
widths any route with different scalar boundaries and a Byte
segment satisfies 5Y − X ≥ 665. This excludes even the closest
competing version pair, 38-M → 15-M, by one bit.

**[A 550-bit near miss at M](FULL128.md)**

A family of 7,104 Hanzi prefixes has the same prices. The
[11-M example](out/full128/strict.png) uses 1,744 bits and the
[5-M example](out/full128/expanded.png) uses 550. The first
misses version 10 by 16 bits. Four profiles are excluded at 550.
The full 10-M search remains open.

**[A general area bound without synchronized reader positions](AGGREGATE.md)**

Against the original base optimizer, the grid must retain at
least 529/2601 of its area under the aggregate count assumptions.
A physical pair saves 79.057742% against a ceiling of 79.661669%.
For [40-L](out/aggregate/40-L.png) the [16-L example](out/aggregate/16-L.png)
attains the minimum version. The remaining gap is across input
versions and correction levels.

**[A bit bound for arbitrary changes of reader position](COUNT_FLOOR.md)**

When each JS word has a declared aligned copy and the expanded
price X uses wide widths, the paired plan needs at least
299X/1003 bits plus its declarations and segment margins.
For the 505-character case above, these counts require at least
8,880 bits. The [stronger count proof](ACTIVE_FLOOR.md) raises this
to 9,003 and improves the wide coefficient to 39/127. The separate
fixed-input proof gives the exact 10,174.

**[Four characters ahead in a complete QR](LEAD_FOUR.md)**

A [40-L](out/lead-four/four-14-L-previous.png) symbol becomes
[30-L](out/lead-four/four-14-L-paired.png) on the same 589 characters
and 1,174 bytes. The whole-input minimum is 13,869 bits at wide
widths. The [setup theorem](LEAD_SETUP.md) gives 2,502 bits after
the euro marker for the prescribed four-character lead with
nondecreasing lead. The example attains it. Even allowing 842
additional decoder labels does not lower that price.

**[An exact fit with all five QR modes](ALL_MODES.md)**

A separate example goes from 40-L to 26-L. The [smaller grid](out/exact-fill/full-36-L-paired.png)
uses exactly 10,960 bits. A whole-input search proves that no
shorter stream works at these widths under the two-reader contract.
Both readers returned all 578 characters and C++ returned all
1,109 bytes.

**[Sharp bounds for odd leads](LAG_ODD.md)**

At q = 2r + 1 ≥ 3 the sharp wide-width rate in the mixed cyclic
model is (199r + 99)/(543r + 75). At q = 3 two comparisons across
different widths have separate equality examples. The [proof for
lead one](NATIVE_RATIO.md) completes the odd cases. Priority remains
unverified.

**[Exact bounds for every positive even lead](LAG_EVEN.md)**

When C++ stays 2r characters ahead, the sharp wide-width ratio
in the mixed model is (199r + 21)/(543r − 3). The
[two-character equality proof](LAG_TWO.md) identifies the unique
best cycle up to rotation and repetition. A separate pair of
[full-input proofs](BALTIC.md) verifies 38-M to 25-M and 39-Q to 27-Q.
Fixed ends can change byte alignment, so the [rate argument](MIXED_RATIO.md#what-fixed-ends-can-change)
uses an upper bound on the aligned copy.

**[A sharp mixed-mode bit bound](MIXED_RATIO.md)**

For recurring Byte, Kanji and Hanzi words with any fixed scalar
lead in the stated model, the wide-width price is at least
199/543 of the expanded optimizer's rate. A construction using
two spellings of the dot approaches this constant. The checker
covers all nine width pairs. [Fixing the lead to one](NATIVE_RATIO.md)
gives the stronger 167/215 wide-width bound. These are rate
results. Priority remains unverified.

**[Fourteen versions smaller](PULSE.md)**

On a synthetic 530-character, 1,059-byte input the previous
[40-L](out/pulse/dot-37-L-previous.png) becomes
[26-L](out/pulse/dot-37-L-paired.png). Both readers agree on the
text and correction level. C++ recovers every prescribed byte.
The grid area drops **53.27%**. The joint lower bound proves
10,713 bits at middle widths, excluding every smaller version.
The [Hanzi period theorem](LAG_PERIOD.md) proves a sharp 11/27
wide-width price floor relative to the aligned optimizer for any
fixed scalar lead in that model. Other scanners and historical
priority remain open.

**[Five versions smaller with one bit left](TRANSFER_FLOOR.md)**

For a fixed 305-character, 605-byte test input, the paired search
reduces [30-L](out/edge/A-42-L-previous.png) to
[25-L](out/edge/A-42-L-paired.png). The grid shrinks from 137×137
to 117×117, saving **27.07%**. The pinned-reader lower bound gives
10,207 bits at versions 10–26. The [full-input check](out/transfer-floor.txt)
matches the formula without assuming any internal cuts.
A second input goes from 31-L to 26-L. Both results compare with the
previous expanded optimizer. [Java controls](PRIOR.md#public-java-encoders-on-the-six-character-repetition)
show the impact of requiring exact bytes on the original family.

**[How the two-reader optimizer works](PAIRED.md)**
Tracking the readers' text positions separately reduces 133×133
to 117×117 at both L and M on synthetic inputs. The
[previous 29-L](out/orbit/45-L-previous.png) and
[new 25-L](out/orbit/45-L-paired.png) preserve all 304 characters
and 604 bytes, saving **22.61%** of the grid. The [independent
lower bound](JOINT_FLOOR.md) excludes every smaller version in
the pinned reader model. A [670-character input](out/orbit/106-L-paired.png)
now fits a single 40-L symbol. This opt-in search uses a broader
set of mode and ECI combinations than the two original grammars.
Other readers and historical priority remain unverified.

**[Exactly 551 bits at 10-M](551_M.md)**

On the same 44 scalars and 63 bytes, the [strict version 10](out/551-M/strict.png)
uses 1,726 bits and the [expanded version 5](out/551-M/expanded.png)
uses 551. The full 550-bit exclusion passed in both directions.
[Fixing 11 characters and 22 bytes](PREFIX_M11.md) of the
554-bit input forces 554 for every extension first fitting 10-M.

[Explore the complete direct-exit price table](out/direct-map.html) offline.
Select a price to see its verified H symbols. The 16 examples
cover every attainable cell across the three count widths.

**[A sharp real coefficient at all lengths](SLOPE_LARGE.md)**
At narrow count widths, X is the strict minimum and Y any expanded
price. Sum the bytes beyond one per Byte-mode scalar to get t.
For X ≥ 267, **Y ≥ 2 ceil(X/8) + 115 + (85/23)(t−1)**.
The coefficient cannot be increased with these other terms fixed.
At t=24, eight copies of U+1F600 give 268 bits in both grammars,
16 above the earlier integer bound. Historical priority is unverified.

**[Exactly two prices for 8-L to 3-L](PERIOD_L.md)**
Every qualifying expanded plan costs **433 or 438 bits** and has
one extra Byte byte. The [438-bit example](out/period-l/438-1-expanded.png)
shrinks 49×49 to 29×29, saving 64.97% of the grid. A different
input with the same strict minimum of 1,256 bits needs
[441 bits](out/period-l/441-3-expanded.png), one beyond 3-L.
The [text-only comparisons](PRIOR.md#ten-inputs-at-the-m-q-and-l-boundaries)
check the two examples that fit 3-L and eight other inputs.

**[449 bits at four or more extra Byte bytes](PERIOD_FOUR.md)**
For strict version 8-L, t ≥ 4 requires at least 449 bits.
The [449-bit example](out/period-four/449-expanded.png) takes a
[1,264-bit strict input](out/period-four/449-strict.png) from
49×49 to 33×33 at L. More generally, every narrow ceiling C ≥ 401
gives sharp maxima 32n−80 for X and 24n−193 for X−Y,
where n = floor((C−113)/8).

**[Ten equality prices with no extra Byte bytes](PERIOD_ZERO.md)**
For t=0 and X ≥ 360 the sharp bound is **4Y−X ≥ 539**.
The only ties are 608 through 680 in steps of eight. At strict
8-L a separate calculation proves a sharp **456-bit** minimum
for t=0. Its [1,264-bit strict symbol](out/period-zero/456-L-strict.png)
and [456-bit expanded symbol](out/period-zero/456-L-expanded.png)
pass both readers.

**[457 bits for either five or six extras at 8-L](PERIOD_56.md)**
For t=5 or t=6, X above 1,248 forces Y ≥ 457. Both the
[five-extra](out/period-56/5-expanded.png) and
[six-extra](out/period-56/6-expanded.png) examples reach
X=1,272 and Y=457, going from 8-L to 4-L. Taking off one
final character and byte in each gives X=1,240 and Y=449.

**[Exactly sixteen prices reach the five-extra-byte bound](PERIOD_FIVE.md)**
With t=5 and X ≥ 357 the sharp bound is **4Y−X ≥ 535**.
Equality occurs at 577 through 697 in steps of eight. At every
tie the strict Byte cover can save three bits by switching the
initial 鬯 to Kanji. All 128 symbols passed both readers.
The [577-bit plan](out/period-five/577-L-expanded.png) takes
a [1,773-bit input](out/period-five/577-L-strict.png) from
version 9-L to 4-L.

**[A sharp extension bound at 10-M](PREFIX_23.md)**
Fix a particular 23-scalar and 42-byte prefix. No choice of
segmentation or continuation beats **575 bits** under the
requirement that the strict plan first fit 10-M. The
[551-bit attempt](out/prefix-23/over-expanded.png) misses
the strict 10-M ceiling by three bits. The [551-bit winner](551_M.md)
uses a different prefix.

**[A sharp lower bound for 7-M to 3-M](PERIOD_M.md)**
Only t=1, 2 or 3 can occur. At the first two counts, at least
342 bits are necessary. At the third the floor is 350.
A [928-bit strict symbol](out/period-m/350-1-strict.png) and
[350-bit expanded symbol](out/period-m/350-1-expanded.png)
encode the same text and bytes at M, saving 58.47% of the grid.
Across this version pair every plan satisfies
Y ≥ 342 + 8 ceil((X+24t−920)/32).

**[Exact savings by count through 43 bits of excess](PERIOD_43_COUNTS.md)**
For t ≥ 9 the greatest saving by a minimizing plan is 263
when t has remainder two modulo three and 260 otherwise. At t=16
a [385-bit candidate](out/period-43-counts/before.png) admits a
[382-bit replacement](out/period-43-counts/after.png) at t=15.
The level Q symbol falls from version 5 to 4.

**[Three bits save a version at 146 thresholds](QUOTE_THRESHOLD.md)**
The same quotation-mark move takes a [33×33 level M symbol](out/quote-threshold/3M-before.png)
to [29×29](out/quote-threshold/3M-after.png), removing 22.77%
of the modules. The family reaches every level from version 4
through 39, plus 3-L and 3-M. All 438 symbols passed both readers.

**[Three bits cross the version 5-H threshold](PERIOD_43.md)**
Moving one quotation mark into an adjacent Hanzi segment preserves
all 34 bytes. The [369-bit plan](out/period-43/6H.png) becomes a
[366-bit plan](out/period-43/5H.png) and saves **18.56%** of the
grid. Under the narrow P(t)+43 hypothesis, X−Y is at most **287**
for arbitrary plans and **263** for minimizing plans. Examples
attain both limits. Historical priority is unverified.

**[All 17 exact 7-Q to 4-Q minima](PERIOD_Q.md)**
The last gaps close at [345 bits for t=11](out/period-q12/11-expanded.png)
and [350 bits for t=12](out/period-q12/12-expanded.png). At most
16 extra Byte bytes can occur. For positive t, the required
allowance above P(t) is at least 35 bits. At 47 bits of allowance
the least price is 353. At 48 the new t=12 example lowers it to
350. See [the proof](PERIOD_Q12.md) and [combined replay](out/replay-period-q-all.txt).

For counts zero through ten the smallest expanded prices are
308, 278, 278, 286, 294, 302, 305, 305, 321, 326 and 329 bits.
The [326-bit example](out/period-q/9-expanded.png) saves 290
bits with the text and raw bytes held fixed. Both readers checked
all 22 symbols. The unconditioned minimum remains 278.

**[Two more exact 7-Q to 4-Q prices](PERIOD_Q14.md)**
At 13 and 14 extra Byte-mode bytes the minima are **353 and 369
bits**. Both examples save 260 bits with identical text, payload
and correction in each comparison. Each costs exactly 43 bits
above the periodic minimum. Through 42 bits of allowance the largest
possible saving across all positive counts is 239 bits. The
[353-bit symbol](out/period-q14/13-expanded.png) is eight bits
below the preceding candidate and still uses 33×33 modules.

**[An all-length lower bound using extra Byte bytes](EXCESS_SLOPE.md)**
At narrow count widths let X be the strict bit minimum and t the
total number of Byte-mode bytes beyond one per Byte-mode scalar
in the expanded plan. For X ≥ 267 every such plan costs at least
**2 ceil(X/8) + 112 + 3t bits**. The same result applies at every
X for an incompatible Hanzi spelling. The cycle family proves
equality for t=1. For instance [1,848 strict bits](out/excess-slope/58-strict.png)
give exactly [577 expanded bits](out/excess-slope/58-expanded.png).
Holding the bound fixed at t=1, [three is the best integer
coefficient](SLOPE_CEILING.md). The [best real coefficient](SLOPE_LARGE.md)
is **85/23** for the full comparison.
Historical priority is unverified.

**[681 bits is exact for a larger family at 10-L](FORWARD_L_USC.md)**
Start with declared UTF-8, use one or more Hanzi segments on 29 or
30 with a shared dot on 30, then end on a single-byte page. The
last open order, with just one shared Hanzi segment, needs at
least 681 bits, up from 659. The [10-L to 5-L example](681_L.md)
attains 681 using two Hanzi segments. At the start of the final
page the one-segment order needs at least five unmatched bytes.

**[The general 10-Q floor reaches 452 bits](ENDPOINTS.md#excluding-451-bits-at-q)**
All 7,144 header patterns and 178 GB2312 cases at 451 bits
are excluded. The least expanded price now lies between 452
and 460 bits. The minimum version remains 5.

**[Why one 448-bit candidate misses version 10-Q](ASCII104.md)**
The [expanded symbol](out/ascii104/expanded.png) fits version 5-Q.
The [strict symbol](out/ascii104/base.png) needs 1,247 bits at middle
count widths, 15 over version 10-Q capacity. The new lower bound
excludes the whole set of contacts with the same relevant counts.

**[Two improved version 10 lower bounds](ENDPOINTS.md#excluding-663-bits-at-l)**
For an optimized base first fitting version 10, the expanded price
lies between **664 and 681 at L** and equals [551 at M](551_M.md).
The [L replay](out/replay-L663.txt) and [M replay](out/replay-M550.txt)
exclude the previous lower endpoints across all segment orders.
The L gap remains open.

**[A forced one-byte crossing](TURN112.md)**

With 112 retained opening bits, an intervening label before shared
Hanzi in reverse, three units of strict excess after native discounts
and at most two joins, the complete price is at least 789 narrow
bits. A single input achieves all three width bounds and passes
the readers at 12-L → 5-L, 14-M → 6-M, 17-Q → 8-Q and 20-H → 9-H.

**[Freeing the first three segments](SUFFIX690.md)**

Fix only the final 22 scalars on page 22. Let ordinary Hanzi,
a Byte run on 4 or 6 and the shared Hanzi run all vary. The
minimum stays at 690 bits for this 10-L to 5-L family.
Both pages attain it.

**[Why a 675-bit candidate misses strict 10-L](SUFFIX701.md)**

Its strict plan needs four bits more than 10-L holds. Keeping just
the final 38 scalars and 42 bytes in their three declared runs and
changing the entire ordinary Hanzi prefix leaves a sharp 701-bit
minimum for this pattern. The 681-bit example uses a different ending.

**[Two 374-bit examples at Q](PERIOD_Q15.md)**
A 7-Q to 4-Q reduction with 15 extra Byte bytes needs at least
374 bits. Both [BB C2](out/period-q15/15-expanded.png) and
[A0 C2](out/period-q15/15b-expanded.png) endings attain it.
At 16 extra bytes the minimum is 377. Higher counts are impossible
in this family.

**[All nine sharp prices for 7-H to 4-H](PERIOD_H.md)**
The least expanded price ranges from 246 to 281 bits as the count
of extra Byte bytes runs from zero through eight. No higher count
fits this version pair. Among positive counts the 270-bit lower
bound holds through 47 extra bits above the periodic floor. At 48,
the [501-bit strict QR](out/period-h/4-strict.png) becomes a
[262-bit expanded QR](out/period-h/4-expanded.png).

**[The first 7-Q to 4-Q reduction within the periodic budget](PERIOD_35.md)**
For an incompatible expanded optimum with positive Byte excess t,
this reduction requires at least **35 bits above P(t)**. At that
allowance the least possible expanded price is **377 bits**.
The [strict QR](out/period-35/16-Q-strict.png) and
[expanded QR](out/period-35/16-Q-expanded.png) cost 613 and 377 bits,
saving 46.22% of the grid. In this same class the sharp prices for
4-M to 2-M and 7-H to 4-H fall to [214](out/period-35/1-M-expanded.png)
and [270 bits](out/period-35/6-H-expanded.png). Each comparison
preserves the same text and bytes. Inputs differ between examples.

**[A lower bound before a final ordinary Hanzi run](LATE_F.md)**
For the direct forward S C H ending the weighted price 128d + m
is at least 423. On row 582 of the 548-bit M search, this and the
other opening checks reduced forward visits from 74,340,579 to 5,525.
The [nine-row replay](out/replay-M548-582-590.txt) excludes both
orientations. The [full M replay](out/replay-M548.txt) also passed.

**[Twelve exact grid reductions within 27 bits of the minimum](PERIOD_BUDGET.md)**
For expanded optima with an incompatible Hanzi cell and t ≥ 1 extra
Byte bytes, restrict the price to at most P(t)+27. The largest grid
reduction in this class is **46.22%**. It takes at least 273 expanded
bits to attain. The [485-bit H symbol](out/period-budget/7-H-strict.png)
and [273-bit QR](out/period-budget/7-H-expanded.png) meet that bound.
The same calculation gives a sharp lower bound for each requested
saving. Saving over 212 narrow or 284 wider bits requires 27 extra
bits or more. At H the [1,271-bit version 13](out/period-budget/68-H-strict.png)
shrinks to [955 bits in version 10](out/period-budget/68-H-expanded.png).
See [all twelve pairs and 223 construction checks](out/replay-period-budget.txt).

**[A 681-bit minimum across both Hanzi orders at 10-L](FORWARD_L_UGSC.md)**
Start with UTF-8, use both declared Hanzi assignments with a shared
middle dot, then end on one single-byte page. The opposite order
from the 681-bit example also needs at least 681 bits. The
[complete replay](out/replay-forward-l-ugsc.txt) ruled out all 625,743
final tests through 680. With three or more Hanzi runs the lower bound
is 686. The [681-bit input](681_L.md) remains sharp over this family.

**[A mandatory continuation after 40 header bits](WORDS104.md)**
With all 104 opening bits retained, positive Byte excess and
strict excess below 20, only one forward label order can pass
through 40. The test cut row 208 of the 660-bit L search from
72,903,358 to 6,335,963 forward visits. A 396-bit split QR passes
the test and both readers.

**[Two 438-bit symbols with different intermediate assignments](WORDS100.md)**
At Q a [920-bit strict QR](out/words100/20-Q-strict.png) falls from
version 9 to [version 5](out/words100/20-Q-expanded.png). Both readers
check it along with a second, 896-bit example. Their byte boundaries
exercise a new test for 100 retained opening bits. In a version 10-M
search case the test cut forward visits from 63,116,834 to 17,145,530.
See [the replay](out/replay-words100.txt).

**[A 20-unit lower bound for a Shift JIS ending](REVERSE104.md)**
With the 104-bit reverse segment order F S B H, every spelling
needs at least 20 excess units on the Shift JIS and ordinary Hanzi
end. All 19,238 less expensive states miss the required A1 A4 pair.
This leaves just two possible orders in the indicated low-price
version 10 search. See the [replay](out/replay-reverse104.txt) and
[six L cases](out/replay-L660-192-197.txt).

**[The first larger jump is exactly 19 bits above P](PERIOD_NINETEEN.md)**
With eight extra Byte bytes, the [493-bit H symbol](out/period-nineteen/8-H-strict.png)
drops to [281 bits](out/period-nineteen/8-H-expanded.png). The grid
shrinks from 45×45 to 33×33, saving **46.2%**. Both pinned readers
recover the same text and raw bytes. This is a constructed example.
At that excess, 212 bits is the largest possible saving at the narrow
width. The ceiling is 284 bits at both wider widths. See the
[replay for all three widths](out/replay-period-nineteen.txt).

**[Sharp ceilings on bit savings near the minimum](PERIOD_SPECTRUM.md)**
For an expanded optimum with an incompatible Hanzi cell and
t ≥ 1 extra Byte bytes, a saving above 164 bits at versions 1–9
or 220 bits at the wider counts requires at least 19 bits above
the expanded minimum P(t). Both ceilings are attained. At Q,
[1,447 bits](out/period-spectrum/11-95-Q-strict.png) drop to
[1,227](out/period-spectrum/11-95-Q-expanded.png), saving 23.1%
of the grid. At H, [296 bits](out/period-spectrum/16-1-H-strict.png)
drop to [198](out/period-spectrum/16-1-H-expanded.png), saving
38.6%. See all [eight two-reader checks](out/replay-period-spectrum.txt).

**[Reverse exit with one possible join](ONE83.md)**
For an 88-bit reverse interval with up to four excess units and
one possible Byte join, the final single-byte page needs at least
56 words, forcing at least 573 bits. With five units and no joins,
the lower bound is 31 words and 373 bits. The
[check](out/replay-one83.txt) excludes all 435,324 contacts
in the first case and 10,649 in the second.

**[The complete tradeoff between the two prices](PERIOD_TRADE.md)**
At fixed count widths and extra-byte count t, only two price pairs
survive after discarding pairs that cost more with no compensating
saving. At t = 2 there are three. For versions 10–26 these are
(strict, expanded) = (328,224), (280,243) and (256,251) bits. The
[replay](out/replay-period-trade.txt) checks each example through
t = 19 at all three widths.

**[Exact minimum strict price for every positive t](PERIOD_STRICT.md)**
Choose a minimum expanded spelling using an incompatible Hanzi cell.
Here t counts extra Byte-mode bytes and P is the least expanded
price for that t. At narrow widths the least strict price is P + 18
for t = 1,2 and **P + 34** for all larger t. The two wider groups have
identical strict minima starting at 232, 256, 256, 264, 272, 280 bits.
The [160 joint limits](out/strict-limits/limits.csv) include 154
attained maxima verified with both readers. The strict spelling
fills capacity in 109 cases. Six capacities cannot fit a pair.

**[150 one-version drops with exact limits](PERIOD_STEP.md)**
For each adjacent pair of versions and level we found the maximum
extra-byte count t among marked optimal expanded spellings. The
[table](out/period-step/steps.csv) covers all 156 cases. Six cannot
fit even t = 1. Both readers passed all 150 other pairs, including
[344 bits at 3-L](out/period-step/3-L-strict.png) down to
[270 bits at 2-L](out/period-step/3-L-expanded.png), a 25.7% grid
saving. The only exception to the general formula is 7-H to 6-H,
where t = 27 works and 28 would make the strict grid too large.

**[All twelve joint limits are exact](PERIOD_NINE.md)**
The earlier P + 27 bound for narrow t ≥ 3 already rules out the
next t by exactly one bit at each correction level. The four new maxima together with the eight below are

| Version | L | M | Q | H |
|---|---:|---:|---:|---:|
| 9 | 154 | 117 | 79 | 55 |
| 26 | 1,007 | 776 | 545 | 426 |
| 40 | 2,196 | 1,730 | 1,229 | 936 |

Here t counts extra Byte-mode bytes in an optimal expanded
spelling with an incompatible Hanzi cell. Both grammars must
fit the given version and level on identical text and bytes.
P is the [periodic lower bound](PERIOD.md). The
[short-input replay](out/replay-period-nine.txt) includes
37 version drops from two-bit savings, including
[274 bits](out/period-joint/edge-2-L-1-B-base.png) down to
[272](out/period-joint/edge-2-L-1-B-expanded.png) at level L,
29×29 to 25×25.

**[How many native words fit](NATIVE_ROOM.md)**
For a direct forward exit after the exceptional dot, at most
four out of 14 final singleton words can use native mode
in the corresponding strict text. A queue of entirely high bytes
lowers this to two. Both caps are attained locally. Applying the
test at 10-Q reduced visits from 801,545,335 to 379,497,822 across
29 selected search rows, counting both directions.

**[Eight sharp capacity limits](PERIOD_JOINT.md)**
For an input-optimal incompatible Hanzi spelling with t ≥ 1,
the first sixteen prices starting at the periodic minimum P
allow only **P, P + 8 and P + 11**. The proof determines the
largest t compatible with both symbols fitting at every level
of versions 26 and 40. At 40-M the [base](out/period-joint/40-M-base.png)
uses all 18,672 bits and the [expanded symbol](out/period-joint/40-M-expanded.png)
saves three. A shorter H example drops from
[437 bits](out/period-joint/large_gap-8-H-base.png) to
[273](out/period-joint/large_gap-8-H-expanded.png), from 41×41
to 33×33. See the [replay](out/replay-period-joint.txt).

**[A sharp local bound for the middle dot](DOT_SOURCE.md)**
When the required B7 byte is missing from a high-byte queue, the
three remaining groups in the proof need at least 20 units of
the score m + 2d. Two further restrictions each raise that to 21.
The [complete controls](out/replay-dot-source.txt) shrink from
464 to 315 and 456 to 361 bits, both from 4-L to 3-L.

**[Exactly two or three strict prices](PERIOD_TIER.md)**
At one byte above the periodic minimum the strict price has only
two or three possible values. At Q the [392-bit base](out/period-tier/Q-15-base.png)
falls to [270](out/period-tier/Q-15-expanded.png). At H the
[304-bit base](out/period-tier/H-15-base.png) falls to
[206](out/period-tier/H-15-expanded.png). Both grids shrink
from 37×37 to 29×29, saving **38.6%**. The [checks](out/replay-period-tier.txt)
include two readers and an independent bound for each shorter price.

**[An eight-bit gap above the periodic minimum](PERIOD_GAP.md)**
For t ≥ 1 an input-optimal spelling that needs an incompatible
Hanzi cell has price P or at least P + 8. Both are sharp. This
excludes seven previous endpoints when both spellings must fit.
A [273-bit candidate](out/period-gap/2-L-candidate.png) shrinks
to [272 bits](out/period-gap/2-L-minimum.png), saving 25.7% of
the grid at L. Both optimizers reach 272. The [replay](out/replay-period-gap.txt)
checks eleven version changes on two readers.

**[A strict price forced by equality](PERIOD_FIT.md)**
For eight copies of 😀 then `ط··”¤§¤Гø`, [552 bits at 8-H](out/period-fit/double-H-base.png)
fall to [454 bits at 6-H](out/period-fit/double-H-expanded.png).
This saves 720 modules, 49×49 to 41×41. At equality in the
periodic bound below, each input with t ≥ 2 requires at least
74, 104 or 102 extra bits in the base grammar, according to width.
The [capacity replay](out/replay-period-fit.txt) attains all twelve
resulting limits for two fitting symbols.

**[A sharp repeating lower bound](PERIOD.md)**
For a spelling that needs an unavailable strict Hanzi cell, count t
extra bytes beyond one per Byte-mode scalar. At t = 1 the minimum
cost is 182, 208 or 210 bits depending on count width. Each further
step adds **16, 8, 8 bits** in a repeating cycle. For t = 6 at Q,
[312 bits](out/period/t6-Q-base.png) fall to
[238](out/period/t6-Q-expanded.png), from 33×33 to 29×29.
At 26-L the [1,009 example](out/period/26-L-max.png) fills the
symbol exactly and the [base](out/period/26-L-max-base.png)
requires version 27. See the [checks](out/replay-period.txt)
for all four levels and the version-40 limits.

**[The first Hanzi choice outside the base table](UNIT_FLOOR.md)**
With a strict spelling available and no restriction on segment
order, the minimum price for an incompatible Hanzi spelling is
182, 208 or 210 bits across the three count widths. If every
Byte-mode scalar uses one byte and the spelling must be optimal
for its input, the minima rise to **252, 267 and 271**.
The [252-bit example](out/unit-floor/1-L-minimum.png) drops from
3-L to 2-L. Its [base](out/unit-floor/1-L-base.png) costs 352 bits.

**[A saving of 184 bits with single-byte Byte words](KANJI_SINGLE.md).**
For `”±ĄĄˇ”·§ЎЄЇЁŠ¯īŊ｡漢漢漢漢`, the [base](out/kanji-single/4-Q-base.png)
costs 556 bits and the [expanded plan](out/kanji-single/4-Q-expanded.png)
takes 372. At Q this saves 592 modules, 41×41 to 33×33.
The minimum in the isolated Kanji family with one byte per
Byte-mode scalar is **372, 421 or 440** depending on count width.
At the wider counts a different input attains the minimum.

**[Exact Kanji prices at all three widths](KANJI_CUT.md).**
When the cut around the exceptional dot removes only a Kanji opening
in a minimum declared plan with no ASCII, the sharp price at versions
1–9 is **253 + 13k bits** for 4 through 123 omitted Kanji cells k.
A tempting 201-bit partial path leaves one byte unmatched. Enforcing
complete alignment adds 40 bits to the retained minimum.
The examples give [21 version drops](out/replay-kanji-cut.txt).
With seven copies of 漢 after `ط·ĄĪĄЯҐпЅ｡`, both readers
confirm [355 bits](out/kanji-cut/7-M-base.png) down to
[344](out/kanji-cut/7-M-expanded.png) at M, from 33×33 to 29×29.
The [wider bounds](KANJI_WIDTHS.md) are **297 + 13k** at versions
10–26 and **301 + 13k** at 27–40. The same input pattern gives
169 version drops overall and six additional fits at version 40.
At [40-L with 1,795 cells](out/kanji-widths/1795-L-expanded.png)
the strict price misses capacity by three bits and the expanded
plan leaves 12 free.

**[Two exact prices for an isolated Hanzi header](CUT_PRICE.md).**
In the no-ASCII declared case, if cropping around the dot removes
only a 16-bit Hanzi header, the minimum complete spelling costs
**324 bits**. At the minimum of two extra Byte-mode bytes the price
is **348 bits**. Both examples need version 3-M, down from 4-M
for the same text and raw bytes. The [six-cell bound](ISOLATED16.md)
accounts for 110 bits beyond the retained interval. The
[other count widths](CUT_WIDTHS.md) give exact prices of 360 and
384 bits at versions 10–26 and 377 and 401 at versions 27–40.

**[An exact 681-bit minimum for one order at version 10-L](FORWARD_L.md).**
Start with UTF-8 ط, then shared Hanzi ·, then ordinary Hanzi,
then a declared single-byte page with no ASCII. Exhausting this order
through 680 bits leaves no solution. [The 681-bit encoding](681_L.md)
ends on ECI 22 and takes the grid from 57×57 to 37×37. The same base
text and bytes cost 2,188 bits at version 10-L.
The [same minimum](FORWARD_L_REPEAT.md) holds with any UTF-8
prefix before ط and ASCII at both ends. Four [679-bit examples](FORWARD_L_ENDS.md)
fill version 9-L exactly in the base spelling, one bit short of
requiring version 10.
The [arbitrary UTF-8 proof](FORWARD_L_ANY.md) removes the
restriction on the last UTF-8 character when the shared segment
begins with a single dot. The [replay](out/replay-forward-l-any.txt)
rejects all 74,264 final parses from longer leads and verifies
another 679-bit input exactly one base bit short.
Allowing [further dots in that shared segment](FORWARD_L_MANY.md)
preserves the 681-bit minimum. With a second dot it takes at least
684 bits. The [checks](out/replay-forward-l-many.txt) give sharp
local thresholds of 17 UTF-8 bytes before two dots and 21 before
two adjacent initial dots.
The [remaining prefix case](FORWARD_L_PREFIX.md) also takes
at least 684 bits. This settles the 681-bit minimum with the dot
anywhere in the shared segment. At or below 683 bits the shared
segment must start with its only dot. The [replay](out/replay-forward-l-prefix.txt)
checks 55,983 final parses in the remaining case.
Allowing [three or more Hanzi segments](FORWARD_L_RUNS.md)
in any order between UTF-8 and the single-byte page still takes
at least 686 bits. The [check](out/replay-forward-l-runs.txt)
excludes all 12,656 final parses through 685 bits.
For [the opposite order](SWAP_L.md), with the two Hanzi roles
reversed and optional ASCII ends, at least 675 bits are necessary.

**[The complete price with three units and ASCII](ASCII_DIRECT.md).**
A direct exit at zero joins costs at least 433 bits, or 425
with one join. Five rotations of the character `}` suffice for
equality. Allowing a fifth join brings the price at wide widths
down from 432 to 414 bits. Its 38-byte example shrinks from
61×61 to 41×41 at H. At narrow widths both caps give 390 bits.

**[An all-length lower bound of 43 joins](DIRECT_JOIN.md).**
With two units of excess on the last page, an arbitrarily long
direct exit still needs 43 joins. The shortest exit has 87 words,
but reaching 43 joins takes 88. The sharp complete price at this
cap is 910 bits. Allowing 44 joins saves 21 bits, and a 45th
saves eight. A finite induction certifies all longer endings.

**[When the second join changes the grid](SHORTEST_JOIN.md).**
Allow any excess on the last page of a forward direct exit.
Through one join from the dot, the smallest complete price is
292 bits. Two joins bring it to 283. This changes the smallest
H version in the family from 5 to 4. At wide count widths, the
minima are 321 through one join, 319 at two, and 317 at three
or more. Each actual comparison fixes the text and bytes.

**[A five-bit gap at four units of excess](FOURTH_JOIN.md).**
With four units allowed on the final single-byte assignment and
up to two joins from the shared dot, complete expanded prices
are 292, 315 and 321 bits across the three count widths. With
three or more joins allowed they are 287, 315 and 317. Both
narrow-width examples fit version 4-Q. At H only the lower
price fits version 4, with a single data bit to spare.

**[The complete cost of limiting joins](DIRECT16.md).**
After a shared Hanzi middle dot, with no ASCII, at most three units
of base excess and a direct single-byte exit, the sharp prices
are 537, 529, 398, 390, 369 and 361 bits for join caps 0, 1, 2,
3–5, 6 and 7 or more. The second join alone saves 131 bits at
the minimum. The zero-join example drops from 69 to 41 modules
per side at Q. The unrestricted row reproduces the earlier
[361-bit bound](THIRD_PRICE.md), which allows ASCII and counts
excess only on the final page.

**[Seven exact prices by entry length](ENTRY_SPAN.md).** With
three units of base excess and no ASCII from the dot through a
direct ending, a lead of four to ten bytes requires 15, 19, 24,
34, 40, 44 or 46 single-byte words respectively. These are local
minima. The replay supplies every attaining sequence and checks
the 664,487 states in the inverse calculation.

**[The fifth ASCII rotation](ROTATED38.md).** With zero joins and
three units of base excess, a direct exit needs 38 non-ASCII C
words through four rotations. A fifth allows eleven. A different
example with four units and no ASCII drops from 560 to 292 bits at
M, preserving the text and all bytes. That takes a 37×37 symbol
to 29×29.

**[Exactly 554 bits for the forward Hanzi family at M](FORWARD_M.md).**
With UTF-8 first, any number of alternating ordinary and shared
Hanzi runs containing the middle dot, and one single-byte page
last, no 10-M input can beat the 554-bit example. At a ceiling of
553, even the closest remaining cases force the base to fit
version 9 by at least one bit. The [reverse order](SWAP_M.md)
needs at least 555.

**[A 168-bit difference in a direct ending](NOJOIN38.md).**
A join lets two consecutive base words share a Byte assignment.
From the middle dot onward, with no ASCII and at most three units
of base excess, a direct single-byte ending needs at least 38, 37,
16 or 15 words for zero, one, two or three available joins.
All four bounds are attained on inputs verified by both readers.
The drop from 37 to 16 saves 168 data bits in this segment.

**[At least 35 words to the middle dot](MARK_REACH.md).** For
a forward prefix confined to pages 29 and 30, with no base
excess beyond strict native pairs and singletons, the first
34 non-ASCII words cannot contain the required dot. Allowing
arbitrary switches leaves 3,008,275 queues to check. With
[120 header bits](OPENING120.md) and at most 15 words on
these pages, the full interval must spend at least four units
of base excess.

**[463 bits at Q for UTF-8 followed by Hanzi and one byte page](FORWARD_SWAP.md).**
The bound covers any number of alternating ordinary and shared Hanzi
runs between these two Byte segments, with the exceptional middle dot
and a version 10-Q base. Two 458-bit alignments survive the byte test.
Both fail the price change required at version 10. The attaining input
costs 1,058 bits at base version 9 and 1,231 at version 10. The
[opposite order](SWAP_PRICE.md) reaches 460 on a different input.

**[A sharp reverse ending for mixed bytes](DIRECT17.md).** In a
direct reverse exit from shared Hanzi to one single-byte page,
17 non-ASCII words are necessary, even with ASCII rotations.
A separate lower bound on excess bytes plus saved openings drops
from eight to seven when low bytes can enter. Two local examples
attain the bounds.

**[A 13-bit saving crosses the version 4-Q boundary](BSC_PRICE.md).**
On either of two 27-character inputs, keeping the first pair in Byte
with its neighbors saves 16 bits of header and costs three bits of
data. That takes the symbol from 387 bits at 5-Q to 374 at 4-Q. The
base costs 856 at 8-Q. All three retain the full 38-byte payload.
The 374 and 387 prices are both sharp under the respective mode
restrictions for this order of segments.

**[A forced terminal byte](REVERSE82.md).** In reverse scan order,
UTF-8 then shared Hanzi then a single-byte page then ordinary
Hanzi costs at least 463 bits within the marked interval. Its last
cell must consume the byte 82 in hex. Testing 6,595 reachable
queues adds 61 bits to the bound obtained by pricing each side
separately.

**[649 bits for three declared segments](GSC_PRICE.md).** With ordinary
Hanzi first, then shared Hanzi carrying a middle dot and finally
one single-byte page, the least narrow price is 649 bits. The example
keeps 58 characters and 79 bytes. A version 10 base raises the bound
to 665 bits for that order. Changing the first segment to Byte on the
same assignment allows a different 374-bit example.

**[A sharp bound for mixed Numeric and Alphanumeric blocks](NEUTRAL_BLOCKS.md).**
Each adjacent switch in the middle-width base optimum raises the lower
bound on that price by eight bits, with a one-bit rounding adjustment
applied at most once. Four version 10-H examples attain equality.
The bound also removes 1,819 of 17,910 candidate profiles at 656-L
even without knowing the switches. Historical priority is unverified.

**[Reopening Byte after a digit run](SPLIT_COPY.md).** The number
of extra openings is bounded by both the neutral segment count and
the number of joins plus remaining Byte ASCII. Five examples attain
the bound. Combined with the width test this removes 6,039 of 27,322
profiles at the candidate price of 444 bits at Q.

**[681 bits for a version 10-L input](681_L.md).** At level L,
the same 53 characters and 83 bytes fit in a 37×37 expanded symbol.
The optimized base needs 57×57. Its width-specific prices are
1,860 bits at version 9 and 2,188 at version 10. Replacing two
singletons with one more native pair in the segment lengths saves
three bits on a different input. The [24-character proof](PREFIX_24.md)
allows every completion of those characters and the first 48
bytes with a version 10-L base. The general minimum lies between
[664](ENDPOINTS.md#excluding-663-bits-at-l) and 681 bits.

**[554 bits for a version 10-M input](554_M.md).** Fixing just
[nine characters and 18 bytes](PREFIX_9.md) forces the full 554-bit price if
the optimized base needs version 10-M. The attaining input keeps
44 characters and 63 bytes. The base misses version 9 by three bits
and fits version 10 by one. Both readers confirmed the 37×37 result.
The [general minimum](551_M.md) is 551.

**[684 bits for a version 10-L input](684_L.md).** Both encoders
preserve all 54 characters and 83 bytes. The base would need 1,857
bits at version 9, exactly one too many. At version 10 it costs
2,189 bits. The expanded symbol uses version 5. This improves the
[earlier example](v10_further.py) by three bits on a different input.
Every [continuation](PREFIX_26.md) of the first 26 characters and 52 bytes
with a version 10-L base needs at least 684 bits.

**[A one-bit near miss](NEAR_MISS.md)** with the same four segment
lengths fits version 9-L exactly. The difference comes from how two
short runs of ordinary Hanzi are priced. For that earlier prefix
followed by any one of 19 single-byte pages, the cheapest plan of
this form forcing version 10 costs 692 bits.

**[1,011 bits for a Shift JIS crossing](PROJECTION.md#an-adjacency-example).**
Requiring the two JavaScript characters from neighboring native
pairs to appear together proves the new example optimal at all three
widths. It uses three fewer narrow bits than the 1,014-bit example
on a different input. Its Q grid shrinks from 69×69 to 53×53.

**[Version 16-H to 11-H](SHIFT_DEPTH.md).** The new 89-byte example
keeps all 55 characters and reduces the grid area by 43.3%. Its
expanded encoding costs 1,107 bits at H. The [1,005-bit lower bound](SHIFT_CHANNELS.md#middle-width-exclusion)
proves that 11-H is the smallest grid in this crossing family.
The same example costs 1,014 bits at L, M and Q.

**[460 bits for a version 10-Q input](HANZI_SWAP.md).** The two
encoders preserve the same 32 scalars and 49 bytes. The base needs
1,230 bits in version 10. The expanded plan places ordinary Hanzi
before the shared dot and fits version 5. The [four-segment proof](SWAP_PRICE.md)
makes 460 exact for this order even with ASCII at both ends. The [overall lower bound](ENDPOINTS.md#excluding-451-bits-at-q)
is 452 bits across all inputs with this base version and level.
Exchanging the two Hanzi segments gives a [lower bound of 483
bits](REVERSE_HANZI.md), a penalty of at least 23 bits across the
two families. At H this second order cannot fit version 5.

**[A bound from the position of the middle dot](DOT_REACH.md)**
cuts the UTF-8 ending from 26 possible bytes to at most 24 at M
through 554 bits. It applies to four segments in the order of
the 460-bit Q example, without ASCII. The test rules out 14 of 776
M profiles without enumerating any suffix text. The [full search](SWAP_M.md)
then shows that this order needs **at least 555 bits at M**, including
ASCII. That separates it from the order achieving 554 at M.

**[Three segments starting with UTF-8](FORWARD_76.md)** require at
least **659, 555, 499 and 397 bits** at L, M, Q and H respectively,
for a version 10 base, shared Hanzi containing the dot, one final
single-byte page and optional ASCII. Numeric and Alphanumeric
segments may also appear at the two ends. At Q the 499-bit floor exceeds
version 5 capacity by three bits. The proof tests 199,658 distinct
pending strings contained in the shared cells, then separately
rules out strings that reach back into UTF-8.

**[Three segments ending in UTF-8](UTF8_76.md)** cost at least
687, 575, 505 and 441 bits at L, M, Q and H when the base needs
version 10. This covers a declared single-byte page, shared Hanzi
with the middle dot and UTF-8 in that order. ASCII is allowed
in both Byte segments and in additional ASCII-only end segments.
At Q and H the result rules out version 5 for that order. The
bounds have no matching examples yet.

**[A sharp grid bound for the Shift JIS crossing](SHIFT_PREFIX.md).**
Any complete symbol in the minimum-excess crossing family costs at
least 881 bits at narrow widths. Version 8-Q holds only 880. A
1,043-bit example fits 9-Q and 6-L, proving both minimum versions.
It saves another eight bits on a different input. The exact family
minimum in bits is still open. A [stronger prefix proof](SHIFT_CHANNELS.md)
gives these ranges at the three count widths. The upper endpoints
come from the same [grouped input](PROJECTION.md#an-adjacency-example).

| Count widths | Lower bound | Achieved | Gap |
|---|---:|---:|---:|
| Versions 1–9 | 952 | 1,011 | 59 |
| Versions 10–26 | 1,005 | 1,102 | 97 |
| Versions 27–40 | [1,017](SHIFT_CHANNELS.md#wide-width-exclusion) | 1,106 | 89 |

**[Version 13-Q to 9-Q](AFTER_SHIFT.md).** The new example encodes
the same 56 characters and 90 bytes in 1,051 bits, down from 1,852
in the optimized base. The grid shrinks by 41.0%. The last 546 bits
meet a new lower bound for a Shift JIS crossing followed by a return
to alignment. Both readers passed. Its full price is optimal for
this fixed input.

**The [shortest forward exit](ONE_ASSIGNMENT.md) on one final
declared assignment takes 283 bits.** This covers multibyte pages
and optional mode changes. The example keeps all 15 characters and 21 bytes.
At H the optimized base costs 480 bits and needs a 41×41 grid. The
expanded version fits 33×33, saving 35.2% of the grid area. Removing
the cap on excess bytes saves four bits in this family at versions 1–9.
The exact minima at the two wider count widths stay at 315 and 317.
In reverse the minima are **309, 343 and 345 bits**. A single example
reaches all three. At Q its optimized base needs version 6 and the
expanded symbol fits version 4. Both readers passed. The bounds apply
to the specified shared Hanzi pattern. Historical priority is unverified.

**A [Shift JIS crossing](SHIFT_EXIT.md) needs at least 20 excess
units** outside eligible native base words. At equality the final
assignment requires at least 426 bits at narrow widths. The example
reaches both bounds. Its full L symbol drops from version 8 to 6,
with 1,075 expanded bits for the same 84 bytes.

**All 160 minimum grid sizes are determined** for the two encoder
grammars, across 40 starting versions and four correction levels.
The [table](VERSIONS.md) also gives exact unpadded bit minima in 158
cases. The two remaining bit counts start from version 10 at L and Q.

**Version 10 shrinks to version 5 at every level.** The examples reduce
the grid from 57×57 to 37×37 modules. Each row asks for the fewest
unpadded bits across inputs whose base encoding needs version 10.
The [new proof at H](H350.md) makes 350 bits exact. The [M example](551_M.md)
settles 551 bits. The gaps at L and Q are 17 and 8 bits respectively.

| Level | Version 4 capacity | Lower bound | Smallest verified example | Earlier example |
|---|---:|---:|---:|---:|
| L | 640 | 664 | 681 | 684 |
| M | 512 | 551 | **551** | 554 |
| Q | 384 | 452 | 460 | 463 |
| H | 288 | 350 | **350** | 354 |

The [350-bit H example](VER10.md) uses two shared Hanzi cells
and a three-character Big5 segment. Its base needs 805 bits at
version 9 widths and 973 at version 10 widths. The base misses version
9 by five bits. The expanded symbol fits version 5 with 18 bits free.

The final H calculation checked 11,111 arithmetic profiles at 347,
348 and 349 bits. The [native mode bound](NATIVE_PRICES.md)
limits how much each mode can save when the count widths change.
It predicts the measured increase on the four original examples.
Four other test inputs miss version 10 by exactly one bit each.

The [verified examples](VER10.md) use different inputs from the
earlier examples. Each is optimal for its own input and preserves the
exact text, raw bytes and correction level. Both pinned readers return
the text and level, and the C++ reader checks the bytes.

**Two new sharp bounds** apply when all non-ASCII Byte words
are singletons and at most one excess byte lies outside the two
native modes in the base spelling. For a shifted interval containing
the exceptional middle dot, at least 128 bits go to headers and
declarations. An optimal expanded plan with this property needs
at least **287 bits** in total. [Both limits are attained](CLOSURE.md).
The 287-bit example fits version 4-H by one bit.

**One bit left at 4-H.** With four units of excess on the final
single-byte assignment, the [exact minimum](FOURTH_PRICE.md)
is 287 bits. The example uses 480 bits in the base grammar. A
different input saves two more bits at versions 27–40.

**A 361-bit minimum** holds when the final single-byte assignment
after shared Hanzi allows three units of non-native excess.
The [proof](THIRD_PRICE.md) checks 91 possible endings. One matching
example shrinks from 8-Q to 4-Q and from 5-L to 3-L. The cheapest
complete example uses 22 words at the end even though a 15-word
ending is possible in isolation.

**One bit decides the Q grid in a new family.** The
[complete price proof](DIRECT_PRICE.md) gives an exact minimum
of 881 bits for a direct single-byte ending with at most two units
of non-native excess. Version 8-Q holds 880. The matching example
shrinks from 15-Q to 9-Q with the same 94 characters and 99 bytes.
At L the same input shrinks from version 11 to 6.

The [exact suffix bound](ROUND_PRICE.md) raises one required
ending from 36 to **87 non-ASCII bytes**. It applies after a shared
Hanzi middle dot with a single final character set and at most two
units of non-native excess. The matching example passed both readers.
Optimizing its full input at L takes 2,340 bits down to 937, or
61×61 down to 41×41 modules. The table above concerns different inputs.

The [short label sequences](SHORT_LABELS.md) and [additive
bounds](PHASE_PRICES.md) support the latest exclusions at L, M and Q.

The [one-assignment and terminal checks](PHASE_PRICES.md) raise the
version 10-Q floor to 436 bits.

The [reverse bound](REVERSE_SHRINK.md) raises Q to 435 bits.
The [last assignment check](LAST_GROUP.md) advances L, M and Q to
648, 536 and 434 bits. In particular a reverse exit on just one last
assignment costs at least five units of non-native excess.

The [reverse closure](REVERSE_GATE.md) raises the M and Q floors
to 535 and 433 bits. It rules out a Q case that previously needed
647,809,848 search visits.

The [terminal checks](TERMINAL_PRICE.md) exclude six more bit counts.
One L case took 537,473,525 search visits. Limiting the intermediate
character set to two possibilities cut that to 1,617,265.

The [prefix bound](PREFIX_PRICE.md) raises M and Q by one
bit apiece. It also cuts a forward search at M from 104,518,444
visits to 1,316,899. Both runs rule out the same case.

The [earlier version 10 checks](EXPANDED_PRICES.md) raise the earlier
[price floors](ADDITIONAL.md) by one at L, M and Q and four at H.
A 346-bit candidate puts nine digits at an endpoint. Reusing Numeric
mode there cuts the base price to 780 bits and places it in version
9-H. A second 347-bit example starts in version 11-H. Both passed
the reader checks and serve as controls.
The [last-segment proof](QUEUE_PRICES.md) combines a price for every pending byte with
one for its neighbors. For a five-byte sequence in the L example,
the shortest possible ending costs 96 data bits. Reducing its
non-native excess from five to four forces at least 496 data bits.
This is an exact local tradeoff with the tail text free to vary.

**Two earlier bounds narrow the gaps.** The [first](WIDTHS.md)
predicts how much the price must rise when QR headers widen. For a
24-character example it predicts at least 120 extra bits and the
optimizer measures exactly 120, from 828 to 948. The [second](REPRICE.md)
uses integer rounding to exclude one more price at each level. A
five-letter Alphanumeric segment shows why the formula needs a
three-bit correction. A separate [calculation for undeclared Hanzi](V10_LOWER.md)
raised its penalty from 704 to 720. The [new mode calculation](IMPLICIT_PRICES.md)
raises it to **800**. In this branch alone version 10-L needs at
least 666 bits. The proofs are specific to the
two encoder grammars and historical priority remains unverified.

**The sharp maximum area saving is 79.06%.** At L a synthetic example
reaches this limit, shrinking from 177×177 to 81×81 modules. It uses
**4,643 bits instead of 22,504**, preserving 563 characters and 565 raw
payload bytes. The [wide price bound](LONG_PRICES.md) rules out even
one fewer bit in that cell.

**A 1,848-bit input fits in 577 bits at correction level L.**
It moves from version 9 to version 4. That cuts the grid from 53×53 to
33×33, saving **61.23%** of the area. This is a synthetic stress test.

The [new lower bound](STAIRCASE.md) predicts the result exactly.
For an optimal base price X of at least 969 at narrow count widths,
the expanded price is at least **8 ceil((X + 8) / 32) + 113**.
Every step has a matching construction in the fixed-width model.
The formula continues to give a lower bound when wider headers
are required. It uses the specified base optimizer for the same
Unicode text and prescribed raw bytes.

The [shorter-input proof](BOUND352.md) also gives an exact example.
At level M a 928-bit input fits in 350 bits, moving from 45×45 to 29×29
modules. For base prices from 267 to 1,004 the expanded price is at
least **ceil((X + 472) / 4)** bits.

**Another synthetic payload drops from 584 bits to 270 at level L.**
That takes the grid from 33×33 to 25×25, **42.61% less area**. Both
readers reproduce every scalar and zxing-cpp returns all 22 original bytes.
At level H the same payload goes from 49×49 to 33×33, **54.64% less area**.

```python
text = 'ط·”Ī§Ю§о§ю§ўББССџяя'
raw = bytes.fromhex('d8b7a1a4a1b1cea7dea7eea7fea7a2c1c1d1d19fffff')
```

At [version 2-L](BOUND272.md), the
optimal expanded price is at least the optimal base price minus **314
bits**. A base price over 584 makes that fit impossible. Both limits
are tight on the example above. At [version 2-M](BOUND224.md) the
corresponding limits are **170 bits saved and 392 base bits**.

A [separate fixed-input proof](PROJECTION.md) excludes any cheaper
encoding of the example under the broader paired-reader model.
These figures compare under fixed text and bytes. They do not estimate
savings for arbitrary URLs or ordinary QR applications.

**Short labels also shrink.** These four use halfwidth punctuation
and deliberately mixed encodings. All move from 25×25 to 21×21, a
**29.44%** reduction. Their maximum savings are tight at each level.

| Level | Literal label | Base bits | Optimal bits | Bits saved |
|---|---|---:|---:|---:|
| H | ｢山｣ | 104 | 69 | 35 |
| Q | 駅前･北 | 149 | 103 | 46 |
| M | 東京･大阪 | 186 | 128 | 58 |
| L | 東京｢山｣篇 | 221 | 152 | 69 |

The base and expanded encodings differ in how they allow implicit Shift JIS and Hanzi. The saving comes from
avoiding repeated charset declarations. The exact [bound and proof](V1.md)
use these rules. A separate [two-reader calculation](PROJECTION.md)
certifies the final prices even when the two decoders split bytes at
different character boundaries.

Replays cover all 160 version/level pairs, 14,028 fixed-width prices and
7,014 wider reader lower bounds. The PNG checks use clean module centers
for JavaScript and pure-symbol decoding for C++. Camera behavior is
untested. See [reproduction instructions](README.md).

The [six-package review](PRIOR.md) found existing encoders that can
produce some identical symbols. The proof is independently derived.
Historical priority is unverified. This private checkpoint was rebuilt after the earlier
cloud workspace became unavailable.
