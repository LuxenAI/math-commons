# The first peak-four fit at 19-H takes exactly 86 scalars

In the [declared clean BMP core model](CORE.md), require a maximum
completed lead of four and an isolated ECI 20 block `81 61` at lead
one. The [minimum length](CORE_FOUR.md) is 84. **Fitting 19-H needs
at least 86 scalars. At this first length, at least 171 raw bytes
are necessary.** One more raw byte saves one bit. Both inputs below
give a version reduction at fixed text, bytes and level H.

| Input | Marked Byte | Marked Kanji | Bits left at 19-H |
|---|---|---|---:|
| [171 bytes](out/core-four-curve/171.txt) | [20-H, 2,737](out/core-four-curve/171-byte.png) | [19-H, 2,728](out/core-four-curve/171-kanji.png) | 0 |
| [172 bytes](out/core-four-curve/172.txt) | [20-H, 2,736](out/core-four-curve/172-byte.png) | [19-H, 2,727](out/core-four-curve/172-kanji.png) | 1 |

The 97 × 97 grid becomes 93 × 93, saving **8.08%** of the symbol
area before the quiet zone. The [direct encoder](core_encode.py)
handles all 18 fitting text and raw pairs at the shortest length.

## Exact prices by length

| Scalars | Versions 1–9 widths | 10–26 widths | 27–40 widths | Spare bits at 19-H |
|---|---:|---:|---:|---:|
| 84 | 2,578 | 2,760 | 2,870 | −32 |
| 85 | 2,570 | 2,756 | 2,862 | −28 |
| 86 | 2,548 | 2,727 | 2,832 | 1 |
| 87 | 2,566 | 2,740 | 2,846 | −12 |
| 88 | 2,574 | 2,753 | 2,858 | −25 |

Each column minimizes over the indicated length under the same core
assumptions. Different entries may have different input pairs. All
width bands are checked independently. At length 86 the minimum
middle-width price at 170 bytes is 2,729, one bit too large. Only
the 171- and 172-byte rows of the [full price table](out/core-four-curve/prices.csv)
fit 19-H. These results leave longer lengths above 88 open.

## Exhaustive reduction to a finite graph

For a core of length n with i approach steps and j bridge steps,
i + j + 5 = n. Since j ≥ 37, at n ≤ 88 we have i ≤ 46. The
[24 + 22 exclusion](CORE_FOUR.md) forces the peak onto the bridge.
Thus 72 ≤ j ≤ 76 and 7 ≤ i ≤ 11. An approach this short cannot
reach three either by the [peak-three exclusion](CORE_TRIPLE_LENGTH.md).
The earlier two-entry approach recurrence therefore suffices.

Use the [complete intersection trace](CORE_FOUR_PRICE.md) with a
41 + 35 split. There are 36 meeting states per side. Keep all
compatible state transitions, including loops. There are 2,807
layered arcs after projecting away the flags and removing duplicates.
A bridge of length j below 76 can be padded on the left by 76 − j
UTF-8 singleton copies. It therefore occurs in the final j layers.
Drop the padding and start from ‖ with the flag clear. Recompute the
peak flag along each path and require it at the end. This also handles
any mixing of flag histories in the projected graph.

Restore all word labels and carry the raw byte count, last label,
decoder state and peak flag at every layer. Use the [price recurrence](core_triple_weight.py)
with separate charges for the endpoints and isolated block. The
[packed-word relaxation](CORE_BITS.md) can only decrease costs.
The [checker](core_four_curve.py) serializes actual attaining plans
and verifies all 15 length and band minima. The 84-scalar row also
matches the independent [raw histogram](CORE_FOUR_ALL.md).

## All 18 fits

At length 86, a bridge of 72 or 73 steps already costs at least 2,523
bits including its ending. Even the least possible approach and event
cost 194 + 39, putting the sum above 2,728. Every fit therefore has
the [unique seven-step approach](CORE_ORDER.md), the Kanji-marked
event and a 74-step bridge. Forcing Byte would add nine bits.

The [enumerator](core_four_fits.py) computes the minimum remaining
cost by backward recursion for every visited layer, state, flag and
previous label. Starting with the forced prefix it follows **every**
choice whose cost plus the remaining lower bound fits the budget.
It finds 81 complete label paths, all using ordinary Byte or native
modes. Grouping by the complete text and byte string gives four texts,
18 raw strings and 18 pairs. The independent reverse parser matches
all 108 prices, three bands and two choices per pair. Seven pairs
cost 2,727 bits at 172 bytes. Eleven fill 19-H exactly at 171 bytes.

The [tab-separated list](out/core-four-fits/fits.tsv) gives the text,
raw hex and three Kanji minima. The [compact label table](core_template86.txt)
supplies one plan per pair that attains all three. Both example pairs
passed zxing-cpp 2.3.0 Plain including raw bytes and @zxing/library
0.23.0 under Node 24.22.3. Results are reader-specific. Historical
priority is unverified.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay) and a C++17 compiler.
Run after the peak-four length and price proofs. The [log](out/replay-core-four-curve.txt)
includes layer sizes, prices, image checks and the census digest.

```sh
export PYTHONPATH=.deps:.
python3 -B core_four_curve.py
python3 -B core_encode.py out/core-four-curve/171.txt result.png --level H
```
