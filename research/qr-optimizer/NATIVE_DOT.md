# Saving ten declaration changes in twelve Hanzi cells

Under the [shared native reader model](NATIVE_EXACT.md) require at
least one ECI declaration on **both** sides. Compare the least price
with both decoders aligned at every native boundary to the least price
allowing intermediate C++ shifts. Preserve the exact clean text, C++
raw bytes and error correction level in each pair.

| Level | Repeats | Aligned version and bits | Best declared version and bits | Area saved |
|---|---:|---:|---:|---:|
| L | 35 | [39, 21,722](out/native-dot/L-aligned.png) | [25, 10,154](out/native-dot/L-best.png) | 54.26% |
| M | 25 | [38, 16,322](out/native-dot/M-aligned.png) | [25, 7,994](out/native-dot/M-best.png) | 52.07% |
| Q | 17 | [39, 12,028](out/native-dot/Q-aligned.png) | [27, 6,464](out/native-dot/Q-best.png) | 47.79% |
| H | 13 | [40, 9,842](out/native-dot/H-aligned.png) | [29, 5,558](out/native-dot/H-best.png) | 43.54% |

The L pair shrinks the data-bearing grid from 173×173 to 117×117
modules. Area excludes the quiet zone. All eight images pass the
pinned readers. [Both Java ZXing builds](out/replay-hanzi-readers.txt)
change · to ・ in both encodings. The C++ and JS builds agree on all
eight images. These optima are for a required declaration. An
application permitting automatic encoding may do better still.

## How the loop works

The [template](native_dot.txt) consists of a 27-character prefix,
a repeatable cycle and a 59-character suffix. Each line gives the
character, ECI assignment, QR mode and hexadecimal bytes of one
witness. Adjacent equal assignments and modes coalesce.

The prefix makes C++ two complete characters ahead of JS, with
`·←` waiting. JS then reads these twelve Hanzi cells per cycle.

    ·←·∩·℃·⊥·￥·＄

To stay aligned, the middle dot requires assignment 30. Every
intervening cell requires 29. The checker exhausts the effective
assignment table for each cell, including ℃. With a two-character
lead, C++ can advance one position around this ring instead.

    ← → ∩ → ℃ → ⊥ → ￥ → ＄ → ←

Each middle dot remains a dot. C++ reads ℃ on 28 and every other
word on 30. Thus at the end of the cycle the waiting characters
are again `·←`. Only two assignment changes and two Hanzi segment
openings occur per cycle. At wide widths this costs 12 × 13 + 2 × 32
= 220 bits against 12 × 45 = 540 aligned.

In the suffix, the dot after ℃ uses 15 to supply ”¤, bringing
the lead to three. UTF-8 runs on 26 return to alignment. For a
second template insert two Kanji cells immediately before the first
蠑 of the suffix. The queue there is 蠑偏. Reading E5 BC and 95 CE
on 20 cycles back to that same queue, costing 26 extra bits at all
widths. This option is used in the Q pair, whose 6,464 bits exactly
fill version 27 at that correction level.

## Prices and replay

For n repeats the [checker](native_dot.py) independently solves
both dynamic programs for each width band using the full
[declared solver](native_exact.py). The lead-three witness suffices
for the upper bound. The optimizer permits all leads. The following
formulas agree with the solver throughout the scan. Add 26 to all
entries for the second template.

| Versions | Aligned | Best declared |
|---|---:|---:|
| 1–9 | 2,582 + 486n | 2,490 + 212n |
| 10–26 | 2,712 + 516n | 2,594 + 216n |
| 27–40 | 2,822 + 540n | 2,698 + 220n |

Both templates are checked at every count from 0 through 53.
All but possibly the first cycle cell of the repeated region must
change assignment in an aligned plan. The 12n − 1 internal changes
each require at least 12 declaration bits, 12 header bits and 13
payload bits. At n ≥ 54 this alone exceeds version 40-L. The table
gives the largest area reduction per level among feasible pairs
in these two families. It makes no global extremality claim.

Run from the lab root with the [pinned dependencies](CORE_ORDER.md#replay).

    PYTHONPATH=.deps:. python3 -B native_dot.py

The [log](out/replay-native-dot.txt) and [full scan](out/native-dot/prices.csv)
include prices and versions. The output directory `out/native-dot` contains every fixed input,
segment list and verified image. A [whole-segment audit](out/replay-native-peak-verify.txt)
confirms all three declared minima on each input. The [two-character
limit](NATIVE_PEAK.md) shows why the third character of lead matters.
