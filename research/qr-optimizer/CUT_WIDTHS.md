# Isolated Hanzi prices across all three count widths

Apply the [isolated-cut conditions](CUT_PRICE.md) at each Model 2
count width. Require an optimum with one **ordinary Hanzi opening**
omitted, no other opening or declaration lost, and no ASCII. At the
widest counts a Byte opening would also cost 20 bits, so specifying
the mode matters. A tie counts if at least one optimum qualifies.

| Versions | Min omitted cells | Min exterior bits | Complete price | Complete price at t = 2 |
|---|---:|---:|---:|---:|
| 1–9 | 6 | 110 | **324** | **348** |
| 10–26 | 6 | 112 | **360** | **384** |
| 27–40 | 7 | 127 | **377** | **401** |

These are minima at fixed count widths. The examples need smaller
versions when the version itself can be chosen. The base comparison
at each width fixes the Unicode text, raw bytes, error correction
and readers.

## Proof

As in [the local argument](ISOLATED16.md), the declaration survives
on an adjacent Byte segment under 29. The word at the cut is strict
Hanzi and the Byte word touching the missing segment cannot be strict.
The same five possible endpoint pairs work at all widths. Omit at
least one two-byte Byte word. For Hanzi header cost H and k omitted
Hanzi cells, converting the whole omitted Hanzi run to Byte changes
the price by 3k−H. Optimality gives k ≥ ceil(H/3). Thus the exterior
costs at least H + 13 ceil(H/3) + 16. The candidate prices are well
below any count limit even with the merged Byte run.

Repeat the [interval search](CUT_PRICE.md) with Byte, Kanji and Hanzi
headers (20,14,18) and (20,16,20) respectively. To test the last
page, compute inverse costs through 120 and use them from the first
prefix with at most 120 bits left. Reserve 12+H to enter S if needed.
After the dot, a final page-29 Byte word costs 16 body bits in
addition to the Byte opening, the declaration and at least one
other word. For a general ending, allow two bodies of at least
eight and one Byte header, dropping the declaration in reverse.
If that last group instead opens with native mode, its two words
cost at least 26 plus a native header, which covers the same
estimate. A change of mode within the group also pays an opening.

| Versions | First on 29 | Last on 29 | Last on 29, t = 2 | Either reverse case |
|---|---:|---:|---:|---:|
| 10–26 | 272 | 248 | >272 | >272 |
| 27–40 | 274 | 250 | >274 | >274 |

Here “on 29” specifies the retained Byte endpoint, in the working
direction. As a cross-check, every interval contains at least one
shared Hanzi segment. Repricing from the middle to the wide band
adds at least two bits to it. Thus the middle row already implies
the wide lower bounds independent of the second traversal.

## An exact tie at six cells

The two [narrow witnesses](CUT_PRICE.md) also attain 360 and 384
bits at middle widths. The six Hanzi cells save exactly their
18-bit opening. The solver may return a single Byte segment instead.
The verifier builds both versions and decodes both. Requiring a
strict saving from keeping the Hanzi segment forces a seventh cell
and increases both minima by exactly 13 bits. At wide widths use
seven cells, each U+3000 encoded as A1 A1. The saving is one bit.

| Version at Q | Cells | Base | With separate Hanzi | Merged into Byte |
|---|---:|---:|---:|---:|
| 10 | 6 | 464 | 360 | 360 |
| 10 | 6 | 520 | 384 | 384 |
| 10 | 7 | 477 | 373 | 376 |
| 10 | 7 | 533 | 397 | 400 |
| 27 | 7 | 479 | 377 | 378 |
| 27 | 7 | 535 | 401 | 402 |

After [setup](README.md), run `python3 cut_price.py` for narrow
widths and `python3 cut_widths.py` for the [other two
widths](out/replay-cut-widths.txt). The verifier prices all strict
labelings, checks projection and the explicit expanded bitstreams,
then renders the three plans in each of the six rows. All 18
renderings pass both readers. Historical priority remains unverified.
