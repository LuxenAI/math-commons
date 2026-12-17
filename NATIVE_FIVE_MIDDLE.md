# A lead-five example across the count-width boundary

This [508-character input](out/native-five-middle/input.txt) saves
**46.22%** of the QR grid area. Its [aligned symbol](out/native-five-middle/aligned.png)
uses 37-L at 165 × 165 modules. The [best declared symbol](out/native-five-middle/best.png)
uses 26-L at 121 × 121. Quiet zones are excluded. The two pinned
readers recover the same text and C++ also returns the same 1,016
bytes. The [same compatibility caveat](NATIVE_FIVE.md) applies
because this input contains middle dots.

| Reading | Narrow bits | Middle bits | Wide bits | Peak lead |
|---|---:|---:|---:|---:|
| Aligned | 17,682 | 18,674 | 19,488 | 0 |
| Best declared | 10,602 | 10,908 | 11,212 | 5 |

The competing wide price exceeds 26-L capacity by 252 bits.
Count fields shorten below version 27. At middle widths the
competing plan saves 304 bits and fits 26-L with 52 bits free.
The aligned wide price exceeds 36-L capacity by 16 bits.

The [cell list](native_five_middle.txt) follows the common 27-cell
entry and 26 complete turns of the [twelve-Hanzi period](NATIVE_DOT.md).
The first four cells of the exit advance the period from ·← to ·℃.
Three consecutive expansions produce the queue ¤Ёц”± at cell 346.
The completed lead stays at five through cell 412, then shrinks
to zero by cell 506. The last two cells close the UTF-8 prefix.
The [checker](native_five_middle.py) verifies that this is a single
shift and that the unrestricted optimum returns these exact segments.
This example establishes feasibility at peak five. It makes no
claim of optimality across different inputs.

Run from the lab root with the [pinned setup](CORE_ORDER.md#replay).

    PYTHONPATH=.deps:. python3 -B native_five_middle.py

See the [replay](out/replay-native-five-middle.txt) for the
completed leads, minimum prices and pinned PNG checks.
