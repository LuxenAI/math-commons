# A sharp bound on QR grid area under the two encoder grammars

**At fixed correction level, the expanded grid must retain at least
729/3481 of the base grid's area.** Equality occurs at L for a 177×177
grid reduced to 81×81. This saves 24,768 modules, or **79.057742%**.
Here and below, area excludes the quiet zone.

Both encoders minimize the version of one Model 2 symbol carrying
the same nonempty Unicode text and the same concatenated bytes.
The [reader and mode restrictions](README.md) matter. This statement
compares the two specified grammars, with no claim of a universal
limit for other encoders, payload transformations or readers.

| Correction | Best base → expanded | Area retained | Maximum saving |
|:---:|---:|---:|---:|
| L | 40 → 16 | 729/3481 | 79.057742% |
| M | 33 → 13 | 4761/22201 | 78.555020% |
| Q | 33 → 13 | 4761/22201 | 78.555020% |
| H | 39 → 16 | 6561/29929 | 78.078118% |

For example the base price for `cases.cycle(563)` is 22,504 bits.
That exceeds version 39-L's 22,496 bits. It fits version 40-L. Every
base input requiring 40-L needs at least 4,643 expanded bits by the
[wide bound](LONG_PRICES.md). The construction reaches that price,
which exceeds 15-L's 4,184 bits and fits 16-L's 4,712 bits. The two
readers recover the 563 scalars and the C++ reader also returns all
565 prescribed bytes. This synthetic input deliberately shifts the
division of bytes between adjacent scalars.

## Proof by input version

Let b be the smallest base version and w the smallest expanded version.
For each level and b, take a lower bound d on w. Then the area ratio
is at least (17+4d)²/(17+4b)². The finite comparison in `area.py`
uses exact rational arithmetic. Every minimum in the summary is attained.

* Version 1 requires at least 18 unpadded bits for a nonempty symbol.
  One Numeric digit achieves it.
* [Versions 2–9](SHORT_VERSIONS.md) follow from the narrow price tables.
* For version 10 the base must fail at width 9. At L, M and Q use
  [the narrow staircase](STAIRCASE.md) at one bit above the version 9
  capacity. At H the [shorter table](BOUND352.md) gives at least 326
  bits since 325 would allow the base to fit in 800. The [two-width
  proof](BRIDGE.md) raises the L, M and Q price floors by using the
  version 10 capacity simultaneously. The [stronger inequality](PRESSURE.md)
  excludes version 4-M by one bit. The [header analysis](NARROW_L.md)
  rules out 626 through 640 bits at L. This excludes version 4-L
  by one bit and settles every minimum version in the table.
  A [further search](NARROW_MORE.md) tightens the M and Q prices.
  [Endpoint accounting](NARROW_HIGH.md) improves H to 336 bits.
  A [sharp width bound](WIDTHS.md) then gives 528, 426 and 340 at M, Q and H.
  [Rounding the price comparison](REPRICE.md) adds one bit at each level.
  [Segment and endpoint bounds](ADDITIONAL.md) and [additional ASCII
  cases](EXPANDED_PRICES.md) narrow the prices. The [H proof](H350.md) closes the gap at 350.
  The [prefix price](PREFIX_PRICE.md) improves M and Q. The [terminal checks](TERMINAL_PRICE.md) raise all three open floors. A [reverse closure](REVERSE_GATE.md) strengthens M and Q again. The [last assignment](LAST_GROUP.md) raises L, M and Q. A [reverse bound](REVERSE_SHRINK.md) improves Q again.
* [Versions 11–40](LONG_PRICES.md) use both the version 9 failure and
  the preceding version failure. Count overflow cannot conceal a fit.
  The cheapest overflow at widths 1–9, 10–26 and 27–40 costs 2,060,
  11,279 and 45,073 bits. These exceed the respective largest capacities.

## Minimum expanded version / unpadded bits

Only values marked ≥ are lower bounds without a matching construction.
The price is the minimum over the cell, at the actual expanded width.
The [separate decoder bound](PROJECTION.md) also checks each witness
individually.

| Base | L | M | Q | H |
|---:|---:|---:|---:|---:|
| 1 | 1 / 18 | 1 / 18 | 1 / 18 | 1 / 18 |
| 2 | 1 / 111 | 1 / 95 | 1 / 74 | 1 / 57 |
| 3 | 2 / 193 | 2 / 157 | 2 / 123 | 2 / 95 |
| 4 | 2 / 238 | 2 / 214 | 3 / 193 | 3 / 147 |
| 5 | 3 / 286 | 3 / 254 | 3 / 222 | 3 / 198 |
| 6 | 3 / 342 | 3 / 294 | 3 / 246 | 4 / 222 |
| 7 | 3 / 393 | 3 / 342 | 4 / 278 | 4 / 246 |
| 8 | 3 / 433 | 4 / 369 | 4 / 302 | 4 / 254 |
| 9 | 4 / 505 | 4 / 425 | 4 / 342 | 5 / 294 |
| 10 | 5 / ≥663 | 5 / 551 | 5 / ≥451 | 5 / 350 |
| 11 | 4 / 585 | 4 / 481 | 5 / 385 | 5 / 326 |
| 12 | 5 / 641 | 5 / 529 | 5 / 409 | 5 / 350 |
| 13 | 5 / 713 | 5 / 585 | 5 / 449 | 6 / 377 |
| 14 | 5 / 809 | 5 / 657 | 6 / 513 | 6 / 409 |
| 15 | 5 / 857 | 6 / 705 | 6 / 537 | 6 / 433 |
| 16 | 6 / 961 | 6 / 785 | 6 / 593 | 7 / 481 |
| 17 | 6 / 1065 | 6 / 849 | 7 / 641 | 8 / 529 |
| 18 | 7 / 1153 | 7 / 929 | 8 / 705 | 8 / 577 |
| 19 | 8 / 1273 | 8 / 1025 | 8 / 753 | 8 / 625 |
| 20 | 8 / 1393 | 8 / 1121 | 8 / 833 | 8 / 665 |
| 21 | 8 / 1497 | 8 / 1193 | 9 / 897 | 9 / 737 |
| 22 | 9 / 1609 | 9 / 1265 | 9 / 937 | 9 / 769 |
| 23 | 9 / 1729 | 9 / 1369 | 9 / 1033 | 10 / 851 |
| 24 | 10 / 1899 | 10 / 1523 | 10 / 1131 | 10 / 891 |
| 25 | 10 / 2027 | 10 / 1611 | 10 / 1211 | 10 / 971 |
| 26 | 10 / 2187 | 11 / 1747 | 11 / 1299 | 11 / 1011 |
| 27 | 11 / 2339 | 11 / 1843 | 11 / 1355 | 11 / 1099 |
| 28 | 11 / 2499 | 11 / 1955 | 12 / 1443 | 12 / 1155 |
| 29 | 12 / 2595 | 12 / 2059 | 12 / 1539 | 12 / 1203 |
| 30 | 12 / 2755 | 12 / 2171 | 12 / 1603 | 13 / 1267 |
| 31 | 12 / 2923 | 13 / 2347 | 13 / 1723 | 13 / 1339 |
| 32 | 13 / 3099 | 13 / 2475 | 13 / 1803 | 13 / 1419 |
| 33 | 13 / 3275 | 13 / 2611 | 13 / 1931 | 14 / 1499 |
| 34 | 14 / 3459 | 14 / 2755 | 14 / 2019 | 15 / 1587 |
| 35 | 14 / 3651 | 14 / 2907 | 15 / 2115 | 15 / 1683 |
| 36 | 15 / 3835 | 15 / 3043 | 15 / 2203 | 15 / 1723 |
| 37 | 15 / 4043 | 15 / 3211 | 15 / 2315 | 16 / 1835 |
| 38 | 16 / 4251 | 16 / 3331 | 16 / 2427 | 16 / 1899 |
| 39 | 16 / 4467 | 16 / 3507 | 16 / 2547 | 16 / 1971 |
| 40 | 16 / 4643 | 17 / 3691 | 17 / 2675 | 17 / 2099 |

## The version 10 threshold

There are two simultaneous conditions on the base optimizer. Its price
at narrow widths must exceed version 9's capacity, and its price at
middle widths must fit version 10. All four of the following examples
pass both tests. The lower bounds exceed the version 4 capacities
at L (640), M (512), Q (384) and H (288). Thus version 5 is the exact
minimum for all four. The price is exact at [M](551_M.md) and [H](H350.md). The gaps at L and Q remain open.

| Level | Base at narrow widths | Base at middle widths | Expanded | Best possible version |
|---|---:|---:|---:|---:|
| L | 1,860 > 1,856 | 2,188 ≤ 2,192 | 681 | 5 |
| M | 1,462 > 1,456 | 1,726 ≤ 1,728 | 551 | 5 |
| Q | 1,062 > 1,056 | 1,230 ≤ 1,232 | 460 | 5 |
| H | 805 > 800 | 973 ≤ 976 | 350 | 5 |

At L, 681 is [sharp for declared UTF-8 followed by one or more
Hanzi segments and a final single-byte page](FORWARD_L_USC.md)
when a shared dot is present on 30. The general L floor is 663.

The [new Q example](HANZI_SWAP.md) starts with assignment 15 and
places eleven ordinary Hanzi cells before the shared middle dot.
The [L example](681_L.md) uses 28 ordinary Hanzi after the dot.
The [M example](551_M.md) uses 16 ordinary Hanzi before its first Byte run.
The H example uses two shared cells followed by three Big5 scalars.
See [the width proof](VER10.md). Run `python3 v10_681.py` for L, `python3 v10_551.py` for M,
`python3 hanzi_swap.py` for Q and
`python3 v10_big5.py` for the 350-bit H result.

## Replay

Follow README.md through the price proofs. Run `python3 long_versions.py`
for the 240 large-symbol decodes and `python3 area.py` for the short
decodes, the full table and the exact area comparison. The latter writes
`out/versions.csv` with the example text and hexadecimal bytes. The two
PNGs for each example are in `out/short-versions` or `out/long-versions`.
