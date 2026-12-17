# Smaller QR symbols while keeping explicit declarations

[966-byte input](out/native-cycle/L-52.txt) · [Aligned PNG](out/native-cycle/L-52-aligned.png) · [Optimized PNG](out/native-cycle/L-52-best.png)

The same synthetic input at L correction goes from 19,511 bits in
37-L to **16,543 bits in 33-L**. Its grid area falls **18.45%**,
from 165 × 165 to 149 × 149, before the quiet zone.

Both plans require an explicit character-set declaration. Both preserve
the exact text in the pinned readers, the exact raw bytes in C++ and
the correction level. In the baseline C++ must finish each character
at the same byte as JS. In the second plan only the final outputs
have to agree. Both prices are minima under these respective rules.
The [automatic comparison](HANZI.md) addresses a separate question.

## How the saving accumulates

Take the [67-cell frame](core_native_shift.txt) and insert n copies of
the following eight cells just before the first 琥. Kanji and Hanzi
mean QR modes 8 and 13. The numbers in the last two columns are ECI
assignments.

| Character | Bytes | Mode | Aligned | C++ ahead by one |
|---|---|---|---:|---:|
| 琥 | E7 FA | Hanzi | 29 | 29 |
| 琥 | E0 E6 | Kanji | 20 | 29 |
| 噫 | E0 E6 | Hanzi | 29 | 29 |
| 噫 | 9A 80 | Kanji | 20 | 20 |
| 噫 | E0 E6 | Hanzi | 29 | 20 |
| 琥 | E0 E6 | Kanji | 20 | 20 |
| 琥 | E7 FA | Hanzi | 29 | 20 |
| 鋺 | E7 FA | Kanji | 20 | 29 |

The initial ” enters the shift, leaving ± in the C++ output queue.
After four frame cells C++ has already emitted 琥. During each
repetition the last column spells 琥噫噫噫琥琥鋺琥 in C++. This is the
JS text advanced by one, followed by another 琥. Thus each period
leaves the same pending character for the next one. The original
ending [brings the readers back together](CORE_NATIVE_SHIFT.md).

In the middle and wide bands each repeat needs eight segment headers
in both routes. The aligned route needs eight assignment changes
per period including the join. The shifted route needs two. Each
saved change is 12 bits. The fixed preparation and ending have a cost,
so changing the interpretation starts to pay at eleven repeats in
both bands.

## A finite lower bound for every fitting repetition count

At each band the exact declared price is the minimum of the two
expressions in its row. The middle column is also the exact optimum
under enforced alignment.

| Version | Aligned | Second expression |
|---|---:|---:|
| 1–9 | 1,518 + 308n | 2,187 + 238n |
| 10–26 | 1,573 + 328n | 2,295 + 256n |
| 27–40 | 1,623 + 344n | 2,399 + 272n |

At narrow widths a singleton Hanzi cell on 29 can use Byte to save
one bit. The two-bit difference in the per-period saving reflects
two fewer opportunities on the shifted route.

The proof uses finite enumeration with a length cutoff derived from
the [complete mode table](NATIVE_EXACT.md). All neighboring cycle
cells have different native modes, even across periods. No single
Byte segment can cover a cell of each kind because the only matching
Byte pages are disjoint. Every cycle cell therefore needs at least
13 payload bits and a distinct segment header of at least 12 bits,
even if the first or last header is shared with the frame. The frame
requires at least 67 × 13 payload bits. A necessary condition is

    67 × 13 + 25 × period × n ≤ capacity(40,L).

For periods four, six and eight this leaves 227, 151 and 113 positive
counts. The [checker](native_cycle.py) builds each input independently,
runs the [exact recurrence](NATIVE_EXACT.md) both ways at all three
widths and compares both results with the formulas. This proves the
prices on the entire feasible domain, including possibilities with
arbitrary intermediate leads. Counts outside the scan cannot fit.
No linear extrapolation is needed. The [491-row table](out/native-cycle/prices.csv)
uses 41 to denote no fit. A separate whole-segment check confirms the
unrestricted declared prices on both L examples.

## Verified examples

| Level | Repeats | Bytes | Bits | Versions | Area saved |
|---|---:|---:|---|---|---:|
| L | 52 | 966 | 19,511 → 16,543 | 37 → 33 | 18.45% |
| L | 61 | 1,110 | 22,607 → 18,991 | 40 → 36 | 17.26% |
| M | 22 | 486 | 9,191 → 7,927 | 28 → 25 | 17.74% |
| M | 47 | 886 | 17,791 → 15,183 | 40 → 36 | 17.26% |
| Q | 27 | 566 | 10,911 → 9,743 | 37 → 34 | 14.02% |
| H | 22 | 486 | 9,191 → 8,383 | 39 → 36 | 13.39% |

All twelve images passed [eight reader builds](out/replay-hanzi-readers.txt).
These decoder checks use ideal images. The [area scan](out/replay-native-cycle.txt)
is sharp for these particular repeated patterns. The existing paired
search matches the wide prices on these six controls. The derivation
does not establish historical priority or universal QR performance.

With the [pinned setup](CORE_ORDER.md#replay), run

    export PYTHONPATH=.deps:.
    python3 -B native_cycle.py
    python3 -B native_pair.py out/native-cycle/L-52.txt result.png --declared --level L
    python3 -B -m unittest test_native_pair
