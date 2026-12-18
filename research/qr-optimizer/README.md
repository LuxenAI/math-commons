# QR optimization lab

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

The [guess-sensitive proof](GUESS_REPAIR.md) certifies up to nine
versions of savings from inferring Shift JIS at the right boundary.

An original [Thai book-exchange notice](out/record-counts/thai.png)
fills 20-H exactly, down from 39-H. The [classification](RECORD_COUNTS.md)
shows which 380–382 character strings can achieve this drop.

Start with the [quick guide](QUICK.md) and [size certificate](TEXT_PROOF.md).
After generating the [proof examples](check_text_proof.py) and
[declared comparisons](declared_text.py), follow the [record replay](RECORD_COUNTS.md) and run
`python3 -B shift_repair.py` before
`python3 -B package_text.py qr-text.zip` to build and verify the
compact distribution. See the [extraction test](out/replay-package-text.txt).

Use [text_qr.py](TEXT_QR.md) for Unicode text. The `--declared`
option passed all eight tested readers, including a [39-H to 20-H
reduction](out/declared-text/H-max-short.png) with 68.56% less area.

The [six character counts](TEXT_BOUNDS.md) give a sharper price
floor before search, including the effect of a failed reader guess.

The [UTF-8 length theorem](UTF8_FLOOR.md) gives an exact lower
bound and identifies one impossible length below the maximum at
every capacity. See [all 160 source minima](out/utf8-floor/destinations.csv).

## Prescribed payloads

The [prefix area proof](PREFIX_AREA.md) gives the largest possible
area reduction from this option, 14.524742% at 9-L → 8-L.

For prescribed bytes use [prefixed.first](PREFIXED.md). A
verified high-correction example goes from 28-H to 26-H. The
extension keeps both older routes and can save up to two versions.

The [1,449-bit threshold](TWO_PRICE.md) is sharp across all input
lengths. A reverse search classifies all 316 inputs attaining it.

The [shortest inputs by correction level](TWO_LENGTHS.md) save
two versions using 51, 45, 49 or 53 scalars at L, M, Q or H.
See [six additional reader checks](PRIOR.md#decoder-history-and-60-image-test).

The [bound through 50 excess bytes](GAP_MULTI.md) determines
when a reader lead of two can save bits. The optimizer uses the
proved limits to skip searches that cannot fit.

The [shortest two-version drop](FIRST_TWO.md) takes **45 scalars
and 87 bytes** at 11-M → 9-M. Its proof checks three inequalities
on every edge of a finite graph.

The [assignment change shortcut](SWITCHES.md) speeds up both
solvers and preserves their tie order.
The [shortest inputs at all four levels](GAP_LENGTHS.md) include
[the price and length tradeoff at H](GAP_H_LENGTH.md).
The [four minimum prices](GAP_LMQ.md) at these two-version
thresholds range from 1,449 to 4,765 bits. The [shortest
optimal H example](GAP_H_SHORT.md) uses 499 scalars.
The [26-H price bound](GAP_H.md) settles the last bit with a
parity check at the minimum two-version byte gap.

For the fewest bytes above the scalar count needed to save
[one version](GAP_SAVINGS.md) or [two versions](GAP_TWO.md),
see the new bounds and [verification log](out/replay-gap-two.txt).
For the exact minimum over inputs with specified character and
byte counts, see [joint lengths](JOINT_LENGTHS.md). It applies to
the declared plans with differing reader boundaries. The
[capacity table](LENGTH_PAIRS.md) covers every Model 2 version and
level. For a fixed-input comparison, one [91-character example](PULSE_COMPACT.md)
saves 380 bits at all four correction levels.

For the opt-in optimizer with independent reader positions, start
with [the 54.26% reduction](PULSE_EXIT.md), the [M, Q and H examples](TUNED.md), the
[all-mode exact fit](ALL_MODES.md), the [three-character construction](LEAD_THREE.md),
its [eight exact fills](LEAD_THREE_EXACT.md),
the [four-character construction](LEAD_FOUR.md),
its [setup minima](LEAD_SETUP.md), sharp bounds for
[even](LAG_EVEN.md) and [odd](LAG_ODD.md) leads and the
[original mechanism](PAIRED.md). The command `paired.py`
preserves the same full text, bytes and error correction in the
two pinned readers. It goes beyond the reversible tables used
in the original comparisons below. The [paired area theorem](OFFSET_COST.md)
settles the maximum against the base at every level. The
[five-block proof](PAIRED_VERSIONS.md) settles all 160 minimum
destination versions. The [aggregate area proof](AGGREGATE.md)
allows intermediate positions to differ anywhere in the symbol.
The [whole-symbol count bound](COUNT_FLOOR.md) compares against the
expanded optimizer for words admitting declared copies. The
[queue analysis](QUEUE_FLOOR.md) proves at least 14 essential declarations.
The [two-sided cost proof](QUEUE_MEET.md) gives the sharp 1,094-bit
threshold for differing boundaries and transfers the [price extrema](PAIRED_BITS.md)
to all starting versions. The [first savings theorem](EARLIEST.md)
separates the first strict improvement from the first change of
boundaries for [all reader leads](MULTI_LEAD.md). The
[first version prices](FIRST_VERSION.md) settle the minimum costs of
actual grid reductions. The [shortest inputs](SHORTEST.md) give
exact length thresholds in Unicode scalars and raw bytes. When the
lead reaches two, the [sharp thresholds](SHORT_LEAD.md) and
[108-byte prices](SHORT_PRICES.md) change. The [one-character area theorem](ONE_AREA.md)
settles the sharp ceiling when C++ leads by at most one completed scalar.
The [opening theorem](OPENING_FLOOR.md) isolates the least possible
header cost from the payload cost. The [sharp payload line](PAYLOAD_FLOOR.md)
connects the 63-byte and 77-byte constructions. The
[exact payload table](PAYLOAD_EXACT.md) covers all lengths through 99. The
[complete price by length](LENGTH_PRICE.md) also includes packed
characters and headers and gives the maximum at each of the
160 capacities. Its replay checks the [zero-block fix](ZERO_BLOCKS.md). The [complete attaining set](SIX_FIRST.md)
has six first winners. The [active character bound](ACTIVE_FLOOR.md) improves
the whole-symbol comparison with the expanded optimizer. The
[two-neighbor bound](FLANK_FLOOR.md) improves it further using the
text around each character.

Private reconstruction on a fresh workspace. The earlier private history
was unavailable here. This checkout is standalone. Start with
[the short results](results.md), [the area theorem](VERSIONS.md), [the price bound](STAIRCASE.md),
[the sharp 460-bit order](SWAP_PRICE.md), [the three-segment UTF-8 bound](UTF8_76.md), [the exact M result](551_M.md), [the exact H result](H350.md), [the terminal checks](TERMINAL_PRICE.md), [the extended arithmetic](ENDPOINTS.md), [the 87-word proof](ROUND_PRICE.md), [the 881-bit theorem](DIRECT_PRICE.md), [the 361-bit theorem](THIRD_PRICE.md),
[the 952-bit crossing bound](SHIFT_CHANNELS.md), [the 283-bit theorem](SHORTEST_EXIT.md), [both scan directions](ONE_ASSIGNMENT.md) [the 35-word bound](MARK_REACH.md) and [the broader fixed-input proof](PROJECTION.md).

## Reproduce

Tested on Linux, CPython 3.12.14, Node 24.22.3, npm, cc and g++ (C++20). Use normal Python
with assertions enabled. The first projection run downloads a SHA-256
pinned zxing-cpp 2.3.0 source archive from PyPI for its converter. The
compiled copy is cached under .tmp. No payload is sent to external services.

```sh
python3 -m pip install --target .deps -r requirements.txt
npm ci --ignore-scripts --no-audit --no-fund
export PYTHONPATH="$PWD/.deps"
python3 optimize.py ﾎﾃﾙ駅前馆 cec3d98977c7b0b9dd hotel.png --level Q
python3 -m unittest test_emit test_paired -v
python3 overlap_guard.py
python3 offset_cost.py
python3 block_floor.py
python3 paired_versions.py
python3 count_floor.py
python3 queue_floor.py
python3 queue_audit.py
python3 queue_meet.py
python3 boundary_example.py
python3 paired_bits.py
python3 multi_lead.py
python3 zero_blocks.py
python3 one_productive.py
python3 earliest_dp.py
python3 earliest.py
python3 first_version.py
python3 short_input.py
python3 verify_lengths.py
python3 gap_savings.py
python3 gap_versions.py
python3 gap_two.py
python3 gap_h.py
python3 gap_h_short.py
python3 gap_lmq.py
python3 gap_lengths.py
python3 gap_h_length.py
python3 verify_switches.py
python3 verify_gap.py
python3 short_lead.py
python3 short_prices.py
python3 six_first.py
python3 opening_floor.py
python3 payload_floor.py
python3 payload_exact.py
python3 length_price.py
python3 one_area.py
python3 active_floor.py
python3 flank_floor.py
python3 lead_three.py
python3 lead_three_exact.py
python3 aggregate_bound.py
python3 lead_setup.py
python3 lead_four.py
python3 exact_fill.py
python3 all_modes.py
python3 lag_odd.py
python3 lag_even.py
python3 lag_two.py
python3 baltic.py
python3 rate_ends.py
python3 mixed_ratio.py
python3 native_ratio.py
python3 tuned.py
python3 pulse_exit.py
python3 pulse.py
python3 lag_period.py
python3 transfer_floor.py
python3 five_versions.py
python3 joint_floor.py
python3 orbit.py
python3 audit.py
python3 replay.py -a
python3 explore.py --scan
python3 dot.py
python3 search_labels.py
python3 frontier.py
python3 implicit_v2.py --wide
python3 onset.py
python3 unit_floor.py
python3 period.py
python3 period_fit.py
python3 period_gap.py
python3 period_tier.py
python3 period_joint.py
python3 period_early.py
python3 period_nine.py
python3 period_step.py
python3 period_strict.py
python3 strict_limits.py
python3 period_trade.py
python3 period_spectrum.py
python3 period_nineteen.py
python3 period_budget.py --rebuild
python3 period_phase.py --rebuild
python3 period_35.py
python3 period_h.py
python3 period_q15.py
python3 period_q14.py
python3 period_43.py
python3 period_43_counts.py
python3 quote_threshold.py
python3 period_q.py
python3 period_q12.py
python3 period_q_all.py
python3 period_m.py
python3 period_l.py
python3 period_four.py
python3 period_five.py
python3 period_56.py
python3 period_56_points.py
python3 period_zero.py
python3 prefix_23.py
python3 prefix_m11.py
python3 dot_starter.py
python3 bound224.py
python3 frontier_l.py
python3 larger.py
python3 frontier_m.py
python3 bound352.py
python3 implicit_global.py
python3 midpoints.py
python3 staircase.py
python3 implicit_global.py --mixed
python3 implicit_global.py --wide
python3 long_prices.py
python3 long_versions.py
python3 v10_lower.py
python3 implicit_prices.py
python3 excess_slope.py --slope 8
python3 excess_slope.py
python3 slope_ceiling.py
python3 slope_large.py
python3 bridge.py
python3 narrow_l.py  # includes neutral_l.py and pair_l.py
python3 narrow_more.py
python3 widths.py
python3 reprice.py
python3 neutral_blocks.py
python3 split_copy.py
python3 queue_prices.py
python3 additional.py
python3 hanzi_closure.py
python3 singleton_price.py
python3 edge_prices.py
python3 native_prices.py
python3 hanzi_exit.py
python3 prefix_price.py
python3 terminal_price.py
python3 reverse_gate.py
python3 last_group.py
python3 reverse_shrink.py
python3 round_price.py
python3 nojoin38.py
python3 terminal83.py
python3 one83.py
python3 rotated38.py
python3 entry_span.py
python3 isolated16.py
python3 cut_price.py
python3 cut_widths.py
python3 kanji_cut.py
python3 kanji_widths.py
python3 kanji_single.py
python3 span35.py
python3 pre30.py
python3 two_end.py
python3 zero35.py
python3 find35.py
python3 late4.py
python3 k_touch.py
python3 gb_mark.py
python3 position.py
python3 hks32.py
python3 dot_source.py
python3 native_room.py
python3 queue_words.py
python3 words100.py
python3 words104.py
python3 ascii104.py
python3 end_h.py
python3 direct16.py
python3 fourth_join.py
python3 shortest_join.py
python3 direct_join.py
python3 ascii_direct.py
python3 direct_map.py
node direct_map_test.js
python3 round_witness.py
python3 direct_price.py
python3 direct_witness.py
python3 third_price.py
python3 third_witness.py
python3 fourth_price.py
python3 fourth_witness.py
python3 shortest_exit.py
python3 shortest_witness.py
python3 one_assignment.py
python3 reverse_witness.py
python3 shift_exit.py
python3 shift_witness.py
python3 after_shift.py
python3 after_witness.py
python3 shift_prefix.py
python3 shift_depth.py
python3 shift_channels.py
python3 shift_channels.py --band 1
python3 shift_channels.py --band 2
python3 near_miss.py
python3 reverse_hanzi.py
python3 utf8_76.py
python3 forward_76.py
python3 forward_m.py
python3 forward_guard.py
python3 forward_l.py
python3 forward_l_ends.py
python3 forward_l_repeat.py
python3 forward_l_any.py
python3 forward_l_many.py
python3 forward_l_prefix.py
python3 forward_l_runs.py
python3 forward_l_ugsc.py
python3 forward_l_entry.py
python3 forward_l_usc.py
python3 hanzi_swap.py
python3 swap_price.py
python3 dot_reach.py
python3 swap_m.py
python3 swap_l.py
python3 phase_prices.py
python3 hs_price.py
python3 short_labels.py
python3 reverse104.py
python3 late_f.py
python3 mark_reach.py
python3 opening120.py
python3 endpoint_checks.py
python3 endpoint_2000.py
python3 prefix76.py
python3 reverse_pairs.py
python3 before_multi.py
python3 expanded_prices.py --tight  # or add --case Q 449 for one price
python3 replay_endpoints.py  # audit archived coverage
python3 interval_controls.py
python3 v10.py
python3 v10_shorter.py
python3 v10_further.py
python3 v10_684.py
python3 v10_681.py
python3 v10_554.py
python3 v10_551.py
python3 prefix_11.py
python3 prefix_9.py
python3 prefix_28.py
python3 prefix_26.py
python3 prefix_24.py
python3 v10_qh.py
python3 v10_big5.py
python3 area.py
python3 projection.py
python3 projection.py --all
```

Use `--base` with the optimizer to get the comparison spelling. Remove
`-a` from replay.py for the quick run. Two further experiments,
`python3 envelope.py` and `python3 five.py`, check parts of a proposed
long-input envelope. See LONG_PRICES.md for the proof that supersedes this approach.
They are independent of the completed results.

## Contract and domains

A pair of symbols has identical Unicode text with no normalization,
identical complete concatenated bytes in zxing-cpp Plain and identical
correction level in both readers. ZXing JS 0.23.0 in Node decodes actual
modules sampled at the centers of the emitted PNG. zxing-cpp 2.3.0 uses
pure-symbol mode. No claim about camera detection or third-party apps.
Areas are squares of the symbol side 17+4v, excluding the quiet zone.
Version changes preserve the correction level, which fixes the nominal
correction category. They need not preserve a particular number of
correctable codewords. Prices precede the optional terminator and padding.

Both optimizer grammars use a single standard Model 2 symbol, Numeric,
Alphanumeric, Byte, Kanji and subset-1 Hanzi modes. No empty segments,
FNC1, structured append or characters in Unicode categories Cc, Co or Cs.
Each unit consumes one scalar of the text and a reversible byte word
from mappings.py. An assignment change costs 12 bits, persists until
another change and cannot reset to implicit. The order of scalar byte
lengths may change between two encodings. Both must reproduce the
entire raw payload. Numeric and Alphanumeric characters use ASCII.

* **Base.** Byte uses the reversible tables for ECI 3, 4–13, 15–18,
  20–24, 26, 28 and 29. Explicit Kanji uses 20 and strict Hanzi uses
  29. A prefix of Latin-1 Byte and neutral segments may precede the
  first declaration. With no declarations the Byte stream uses Latin-1
  or UTF-8, Kanji uses Shift JIS and Hanzi uses the strict 7,104-cell table.
* **Expanded.** Also allow an implicit Shift JIS Byte stream, 7,117
  implicit Hanzi cells and an explicit 114-cell shared Hanzi table
  under ECI 30. The latter uses the reader intersection, including
  A1 A4 for U+00B7. Byte segments cannot use 30 under this Node alias.
* The implicit Byte charset must agree with both the local and the
  aggregate reader guess. An all-ASCII segment is neutral. UTF-8 Byte
  intervals cannot start with U+FEFF since Node strips an initial BOM.
  The first pass relaxes the guesses. On a failed guess the second pass
  retains the open segment offset and aggregate Byte data and allows
  same-mode splits. The CLI refuses to certify a failed reader replay.

These are defined comparison grammars. The base is already an optimizer.
Savings are measured against that specific base for prescribed bytes.
The projection bound covers a wider domain independently of both.

## How to check the prices

The optimizer advances one Unicode scalar at a time. Its state records
raw offset, assignment, mode and packing phase. Each choice must match
the next bytes. An optimal path never needs consecutive identical
declared modes without an assignment change. Merging such segments
cannot increase cost and a count overflow cannot fit in the same width
band. A legal guess may require splitting implicit Byte segments, which
is why those paths get an additional check. The minimum at the complete
text and raw endpoint is compared with each capacity in band order.

The independent `cuts.py` check covers text with no Alphanumeric symbols.
It enumerates exact word factorizations, without choosing a segmentation.
If successive sets of possible ECI assignments have empty intersection,
some declaration inside the corresponding cut window is compulsory.
Select disjoint windows to sum these charges. A similar test on the
pair of assignment and mode forces headers. For guessed segments only
discard a Byte span when **no containing interval** can pass the local
guess. Ignoring aggregate checks weakens the lower bound safely.

For a fixed factorization take a per-position payload charge. Normally
it is the smallest data cost. One can raise it toward the Byte price by
subtracting the excess from every eligible header that could cover the
position. Compute this debt right to left over the longest continuation
of each label. A shorter segment cannot owe more. Cap the charge so all
adjusted starts stay nonnegative. The sum of the position charges and
the minimum adjusted starts in disjoint compulsory windows is therefore
a lower bound. An alternative charges an interior window the smaller of
a fresh header and the excess of encoding it all under one common mode.
Take the strongest verified bound per factorization, then the minimum
over all factorizations. Every matched optimizer price is attainable
only when the corresponding plan is feasible.

## Finite families

Let B be the Byte header (12,20,20) and H the Hanzi header (16,18,20)
by band. For `cycle(n,k)`, 32 ≤ n ≤ 592 and 0 ≤ k ≤ 3, the prices are

    Base       (n−1)(B+12) + 8(n+2+k)
    Expanded   3(B+12) + 8(n+k) + H + 25.

For `section(j)`, 0 ≤ j ≤ 93 and n=35+6j, they are

    Base       (n−3)(B+12) + 8(n+3) + min(0,H−B−3)
    Expanded   48 + 3B + H + 8(n+3) − 6.

These are finite fixed-width checks. A price exceeding a band's capacity
is a rejection, not a claim that the symbol exists in that band. There
are 2,338 input pairs, three widths and two grammars. All 14,028 checks
compare formulas, independent cut bounds and shortest paths. The wider
projection run compares all 7,014 expanded prices. The separate PNG
runs focus on concrete boundary examples. The input examples in cases.py
are constructed tests and do not estimate typical savings.

For the [text-only Java controls](PRIOR.md) run `python3 compare_steps.py`.
