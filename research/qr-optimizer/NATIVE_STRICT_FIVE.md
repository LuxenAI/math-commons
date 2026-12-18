# Five versions smaller without a middle dot

[All 12 input pairs and 24 images](out/native-strict-five.zip) · [Local lower bound](NATIVE_STRICT_NEARBY.md) · [Bit counts](out/replay-native-strict-five.txt)

A [544-character input](out/native-strict-five/L-39.txt) takes
[39-L](out/native-strict-five/L-39-aligned.png) with the readers
aligned at every character and
[34-L](out/native-strict-five/L-39-best.png) with final agreement.
That saves **4,200 data bits and 21.78% of the grid area**. The side
drops from 173 to 153 modules before the quiet zone. A
[535-character input](out/native-strict-five/L-39-short.txt) makes
the [same move](out/native-strict-five/L-39-short-best.png) with
29 bits to spare.

Each comparison fixes the text, raw bytes read by C++ and correction
level. It uses the 13,976 eligible two-byte cells and explicit
character-set declarations of the [strict model](NATIVE_STRICT.md).
A reader may temporarily finish more characters than the other.
The new examples reach a lead of four, then return to agreement.
These are constructed inputs. Their savings depend on the stated
reader behavior and do not predict results on ordinary URLs.

## What improved

For each row, X and Y give the exact unpadded costs of the two plans
on the **same input**. The last column gives the [minimum with lead
at most two](NATIVE_STRICT_PEAK.md) across all eligible inputs with
that starting version and level. Different rows can use different
text. At 39-L, no such two-character competitor can fit in 34-L,
which holds 17,528 bits. The new 544-character example has 104 bits
to spare.

| Start | Result | Cells | Aligned X | Optimized Y | Lead-two minimum |
|---|---|---:|---:|---:|---:|
| 33-L | 29-L | 398 | 15,646 | 12,994 | 13,001 |
| 34-L | 30-L | 423 | 16,571 | 13,679 | 13,728 |
| 35-L | 31-L | 446 | 17,530 | 14,386 | 14,488 |
| 36-L | 32-L | 466 | 18,450 | 15,066 | 15,196 |
| 37-L | 33-L | 494 | 19,474 | 15,826 | 15,980 |
| 38-L | 34-L | 520 | 20,532 | 16,620 | 16,798 |
| 39-L | 34-L | 544 | 21,624 | 17,424 | 17,630 |
| 39-L | 34-L | 535 | 21,627 | 17,499 | 17,630 |
| 40-L | 35-L | 565 | 22,497 | 18,069 | 18,312 |
| 38-M | 34-M | 407 | 15,943 | 13,207 | 13,232 |
| 39-M | 35-M | 429 | 16,829 | 13,865 | 13,925 |
| 40-M | 36-M | 448 | 17,736 | 14,544 | 14,638 |

At 40-L the [aligned plan](out/native-strict-five/L-40-aligned.png)
misses 39-L by exactly one bit. The [shorter plan](out/native-strict-five/L-40-best.png)
saves 4,428 bits.

The first search used a smaller graph. Adding 70 residuals and all
transitions between the admitted states improved nine starting
cases, by 24 bits at 37-L and 12 bits at each of the other eight.
The 535-character example also saves 12 bits over its predecessor.
The new inputs have different text from the earlier examples.

## Repeated segment and proofs

Each input contains a 36-cell loop. Both ends of the loop leave
the same four completed characters waiting to be matched. They are
怫圊圉猊 in ten examples and 隱隹猊褶 in two. There is no pending
UTF-8 prefix. There are 34 cyclic mode changes,
17 in each direction, and two assignment changes, both at mode
changes. A wide Kanji header costs 16 bits and Hanzi costs 20.
Each declaration costs 12. Thus inserting a second copy costs

    X = 36 × 13 + 17 × (16 + 20) + 34 × 12 = 1,488
    Y = 36 × 13 + 17 × (16 + 20) +  2 × 12 = 1,104.

The gain per additional turn is 384 bits. The [tests](test_native_strict_five.py)
reprice 112 variants from one turn through the last aligned wide
price fitting 40-L for each template.

For each fixed input the [exact solver](NATIVE_EXACT.md) minimizes
both plans separately in all three width bands, with no lead limit
on the competing plan. The [replay](native_strict_five.py) also
packs each segment list into the stated number of bits and checks
the actual PNGs. Both primary readers and [six additional builds](out/replay-native-strict-five-readers.txt)
agree on all 24 texts and levels. All four C++ builds return the
prescribed bytes.

Across different inputs, the [neighborhood proof](NATIVE_STRICT_NEARBY.md)
gives exact prices for all 11 starts and a sharp 535-cell threshold
for the move from 39-L to 34-L **within its specified graph**.
Other paths at lead four and above remain open. Historical priority
has not been verified.

## Replay

Use the [pinned dependencies](CORE_ORDER.md#replay) and the
[reader controls](native_strict_readers.py) for the extra builds.

    PYTHONPATH=.deps:. python3 -Bu native_strict_five.py
    PYTHONPATH=.deps:. python3 -Bu native_strict_nearby.py
    PYTHONPATH=.deps:. python3 -Bu -m unittest test_native_strict_five
    PYTHONPATH=.deps:. python3 -Bu native_strict_readers.py --five
