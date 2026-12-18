# Smallest attainable versions for base versions 2 through 9

**The largest possible area reduction in this range is 64.97%.** At L,
a payload requiring base version 8 can fit expanded version 3. Its
49×49 grid shrinks to 29×29, excluding the quiet zone.

Fix a correction level and consider all payloads whose **minimum** base
version equals the row number. For each payload the two grammars must
preserve exactly the same Unicode text and concatenated bytes under
the [lab's reader contract](README.md). Each cell gives the **smallest
attainable expanded version**, followed by one verified pair of unpadded
bit prices `X→Y`. The displayed Y is also the minimum expanded bit count
over that cell. X is the base cost of the particular witness.

| Base version | L | M | Q | H |
|---:|---:|---:|---:|---:|
| 2 | **1** (158→111) | **1** (131→95) | **1** (109→74) | **1** (80→57) |
| 3 | **2** (276→193) | **2** (226→157) | **2** (181→123) | **2** (131→95) |
| 4 | **2** (480→238) | **2** (360→214) | **3** (276→193) | **3** (216→147) |
| 5 | **3** (672→286) | **3** (544→254) | **3** (392→222) | **3** (296→198) |
| 6 | **3** (896→342) | **3** (704→294) | **3** (512→246) | **4** (392→222) |
| 7 | **3** (1112→393) | **3** (896→342) | **4** (616→278) | **4** (512→246) |
| 8 | **3** (1272→433) | **4** (1016→369) | **4** (736→302) | **4** (544→254) |
| 9 | **4** (1560→505) | **4** (1240→425) | **4** (896→342) | **5** (704→294) |

For example, `cases.cycle(40)` has 40 scalars ending with U+00A0 and
42 payload bytes. At L, version 7 holds 1,248 bits and version 8 holds
1,552. The base optimum is 1,272. The [staircase](STAIRCASE.md) limits
the base price to 1,240 whenever the expanded price is at most 432.
So **every** base-version-8 input at L needs at least 433 expanded bits.
The example reaches 433, inside version 3's 440-bit capacity and above
version 2's 272 bits.

## Proof

Write C(v) for data capacity at the fixed correction level. All versions
considered here use the same count widths. In this range a first count
overflow in any mode already exceeds the largest capacity. A base
minimum of b therefore means C(b−1) < X ≤ C(b).

Construct U(t) so that Y ≤ t implies X ≤ U(t). For the row b find the
first y with U(y) > C(b−1). All cheaper expanded plans would fit the
base in a smaller version. For each cell the replay supplies a witness
with X = U(y) ≤ C(b) and Y = y. This proves both the bit floor and the
minimum physical version, the first v with C(v) ≥ y.

For t from 225 through 505 the script takes U directly from the absolute
base-price bounds in [BOUND272](BOUND272.md), [BOUND352](BOUND352.md)
and [STAIRCASE](STAIRCASE.md). For t ≤ 224 it takes the larger of the
following applicable bounds.

* The [onset proof](ONSET.md) excludes all incompatible Hanzi below 182
  bits and all implicit incompatible plans through 224. For an explicit
  incompatible plan costing 182–224 bits, [BOUND224](BOUND224.md)
  gives X ≤ 232 + 32 floor((t−182)/8).
* For a plan whose Hanzi can all be copied, use [V1's copying
  argument](V1.md) with the refinement below. The refinement handles
  gaps between attainable segment lengths, for which adding a maximum
  saving to the entire budget can overestimate the base price.

### Refinement for short inputs

Only an implicit Shift-JIS plan with a Byte segment needs special
treatment. All other copyable plans give X ≤ Y. Enumerate segment
lengths using the narrow headers and actual mode costs. In each
state track the previous non-neutral assignment, whether a Byte
segment has appeared, and an immediately preceding unpaired segment
eligible for the following discount.

Declare 20 for Byte and Kanji, and 29 for Hanzi, paying 12 bits on
each change including the first declaration. Numeric and Alphanumeric
can retain either assignment. On entering 29 for one Hanzi cell, a
two-byte Byte segment costs 28 instead of 29, saving one bit.

Two adjacent segments each consisting of Byte data or one Kanji can be
copied together under 20 as a single Byte segment. This removes a 12-bit
header and adds three bits for each Kanji converted from 13 to 16 bits.
Apply this discount to disjoint pairs greedily. For example, an adjacent
Byte and single Kanji save nine bits in the copy. Ignoring other possible
discounts keeps the price an upper bound. This closes a gap at 94 expanded
bits, where the simpler group estimate would allow X above 128.

At equal price and state the largest accumulated extra cost dominates
every future continuation. `copy_bounds` takes this maximum while
allowing every mode and length, dropping character and guess constraints.
Each segment consumes at least three bits per unit, so the search is
finite. The largest prefix value through t bounds every eligible input.
The table only needs tightness at the selected thresholds.

## Replay

Run the underlying bound checks in the linked proofs to reconstruct U's
premises. Then run the table check in the configured lab.

```sh
PYTHONPATH=.deps python3 -B small_versions.py
```

The check verifies 32 pairs using 24 distinct payloads. For each it
checks the preceding bit budget, both version minima, independent
`cuts.proofs` prices, the [fixed-input projection](PROJECTION.md) for Y,
and both rendered PNGs in both readers. The C++ reader checks the raw
bytes. Both readers check exact text and level. For example,
`small_versions.row('L', 8)` returns X, Y, expanded version and both PNG
byte strings. `small_versions.example(433)` returns the text and raw bytes.

These extrema use deliberately chosen payloads. The table is specific
to the two grammars, clean-symbol reader settings and the stated
version range. It gives no estimate of typical compression.
