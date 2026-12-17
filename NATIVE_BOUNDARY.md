# One bit over capacity at 39-L and 40-L

These two synthetic inputs both overflow the preceding aligned
version by exactly one bit. Each comparison fixes the Unicode
text, raw C++ bytes, correction level L and [two-reader
contract](NATIVE_EXACT.md). Both plans explicitly declare ECIs.
The baseline agrees at each character. The competing reading
agrees at the end and reaches a lead of three.

| Cells | Aligned | Best declared | Bits saved | Area saved |
|---|---|---|---:|---:|
| [505](out/native-boundary/L-39.txt) | [39-L](out/native-boundary/L-39-aligned.png) · 21,617 | [25-L](out/native-boundary/L-39-best.png) · 10,145 | 11,472 | 54.26% |
| [525](out/native-boundary/L-40.txt) | [40-L](out/native-boundary/L-40-aligned.png) · 22,497 | [26-L](out/native-boundary/L-40-best.png) · 10,651 | 11,846 | 53.27% |

The side lengths shrink from 173 to 117 modules and 177 to 121
respectively, excluding quiet zones. The [unrestricted lower
bound](NATIVE_CONTEXT.md) proves **25-L is optimal from 39-L**
across this alphabet. The 40-L example is optimal for its specific
input. A different 40-L input might reach 25-L if its reading
gets [more than four characters ahead](NATIVE_CAPS.md).

## Constructing each overflow

The [generator](native_boundary.py) uses the 27-cell entry and
[twelve-Hanzi turn](NATIVE_DOT.md). Use the [H ending](native_tail_H.txt)
after 35 repeats. The 504-cell price at wide widths is 21,572.
The final 亥 uses 29 when aligned. Appending · forces 30, adding
45 bits to reach 21,617. Version 38-L holds 21,616 bits.

For 40-L, use the [L ending](native_tail_L.txt) after 36 repeats.
The wide aligned price is 22,172 bits. Append 漢漢漢汉漢汉漢汉漢,
four Kanji runs and three Hanzi runs. Starting with Kanji makes
the first run distinct from the preceding Hanzi. The extra price is

    13 × 9 + 28 × 4 + 32 × 3 = 325 bits.

That gives 22,497. Version 39-L holds 22,496. Since the shifted
ending uses 26 before the extension, the new Kanji run needs a
declaration there too. Seven shorter headers at middle widths
bring the added price down to 311 bits.

The [replay](out/replay-native-boundary.txt) solves every width
band independently. The [three-solver check](out/replay-native-peak-verify.txt)
matches the unrestricted prices against whole-segment enumeration
and a separate paired search. Both pinned readers pass on every
PNG. Both [Java controls](out/replay-hanzi-readers.txt) change · to ・.

## Separate automatic controls

With automatic character-set detection permitted, the same text
and bytes fit [21-L](out/native-automatic/L-39.png) at 6,999 bits
and [21-L](out/native-automatic/L-40.png) at 7,401 bits. The
[566-cell example](NATIVE_FIVE.md) automatically fills
[23-L](out/native-automatic/five.png) exactly at 8,752 bits.
These symbols omit ECI declarations, placing them outside the
theorem's domain. The two pinned readers verified all three.

For each input the [comparison](native_context_prior.py) checks
Segno 1.6.6 with text, bytes and supplied native segments. Text
alone changes raw bytes, and bytes alone change text. Supplying
the native segments preserves both in the pinned readers. Turning
the ECI option on and off gives identical native-only matrices
in that release. Its length estimates omit 56, 72 and 176 bits
respectively from Hanzi subset indicators. All three corrected
prices still fit. This [implementation control](out/replay-native-context-prior.txt)
does not establish historical priority.

## Replay

With the [pinned setup](CORE_ORDER.md#replay) run

    PYTHONPATH=.deps:. python3 -B native_boundary.py
    PYTHONPATH=.deps:. python3 -B native_peak_verify.py

For the additional [Segno setup](NATIVE_TUNED.md#prior-implementation-check)
run

    PYTHONPATH=.deps:.tmp/prior/site:. python3 -B native_context_prior.py
