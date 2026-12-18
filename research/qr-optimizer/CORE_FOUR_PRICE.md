# Minimum bits and bytes at peak four and 84 scalars

Take a [declared clean BMP core](CORE.md) with an isolated ECI 20
block `81 61` at completed lead one. The maximum completed lead must
equal four. At the [minimum length of 84 scalars](CORE_FOUR.md) the
minimum raw size is **159 bytes**. The exact bit minima are **2,578,
2,760 and 2,870** at the three Model 2 count widths.

| Witness | Bytes | Widths 1–9 | 10–26 | 27–40 |
|---|---:|---:|---:|---:|
| [Shortest raw string](out/core-four-price/short.txt) | 159 | 2,604 | 2,802 | 2,904 |
| [Optimal at the outer widths](out/core-four-price/outer.txt) | 164 | 2,578 | 2,764 | 2,870 |
| [Optimal at the actual widths](out/core-four-price/middle.txt) | 168 | 2,598 | 2,760 | 2,874 |

The three inputs differ. Forcing the isolated word to Byte adds
3, 9 and 7 bits respectively. Both neighbors use other declarations.
The first column of prices excludes versions 1 through 9 even at L.
All four minimum versions use the middle widths.

| Level | Last excluded capacity | First fit | Spare bits on the 168-byte witness |
|---|---:|---|---:|
| L | 2,592 | [12-L](out/core-four-price/middle-L.png) | 200 |
| M | 2,672 | [14-M](out/core-four-price/middle-M.png) | 160 |
| Q | 2,600 | [17-Q](out/core-four-price/middle-Q.png) | 176 |
| H | 2,728 | [20-H](out/core-four-price/middle-H.png) | 320 |

In particular the 84-scalar minimum misses 19-H by 32 bits. These
bounds use the length constraint. Longer inputs can cost fewer bits.

## Recovering every path at equality

The [length proof](CORE_FOUR.md) forces the peak on the bridge.
The [unique seven-step approach](CORE_ORDER.md), event and endpoints
leave exactly 72 bridge steps. Reuse the same unions of Cartesian
products of letter sets, retaining each layer. This time exhaust all
compatible products at the 37 + 35 split. Take the full intersection
in every coordinate, reverse the order on one side and expand every
combination of the common letters. Require equal unfinished prefixes
and a peak flag on at least one side. The only meeting has queue 雯‘惟,
no unfinished prefix and peak reached on the forward side only.

The [trace](core_four_price.cpp) restores all prior layers from
that point. For each concrete state run the opposite transition on
its singleton product. Try each former flag, requiring that its OR
with the current queue being full equals the current flag. Intersect
each predecessor product with the saved layer at the corresponding
prefix, length and flag. Keep all common points. Record each arc in
forward order. This covers every shortest path since its arc appears
in the inverse relation and its predecessor belongs to the earlier
layer. Products may overlap, so deduplicate the actual arcs.

The 72 layers have **147 distinct arcs**. After dropping flags every
complete path still reaches four, checked by explicit enumeration.
All 3,150 paths end at 豈 and give distinct texts. Restore all
spellings on each arc, including aligned copies and canonical UTF-8
as in the [peak-three price proof](CORE_TRIPLE_PRICE.md). No packed
word occurs. The first and last words are fixed. The checker compares
all 3,150 layouts with the [direct encoder table](core_template4.txt).

## Prices

For each band, retain the cheapest prefix at each layer, ordered
decoder state and last assignment and mode. On a change of label
charge the new header. On a change of assignment also charge 12 bits.
Add eight per Byte octet or thirteen per native cell. No count
overflows. In a separate pass minimize the ordered pair of raw bytes
and middle price. Keeping only the least prefix is valid because
the state and last label determine all future costs.

The [checker](core_four_price.py) restores and replays the three
witnesses, including the individual JS words, merged JS segments,
C++ runs and lead sequence. Both pinned readers passed twelve PNGs.
The [fixed-input calculation](CORE_FOUR_ALL.md) goes beyond this
declared model for each of the resulting pairs.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay) and a C++17 compiler.
The [recorded run](out/replay-core-four-price.txt) includes the
compressed layer sizes and exact outputs.

```sh
export PYTHONPATH=.deps:.
python3 -B core_four.py
python3 -B core_four_price.py
```
