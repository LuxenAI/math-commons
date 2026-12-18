# An exact fit using all five QR data modes

The same 578 Unicode scalars and 1,109 bytes at correction level L
require **40-L** with the expanded reversible optimizer and **26-L**
with independent reader positions. The second plan uses **10,960 of
10,960 bits**, including every declaration and header. The grid area
drops by 53.27%, from 177² to 121² before the quiet zone.

| Method | Versions 1–9 | 10–26 | 27–40 | Last rejected capacity |
|---|---:|---:|---:|---:|
| [Expanded](out/exact-fill/full-36-L-previous.png) | 20,875 | 22,134 | 23,134 | 39-L at 22,496 |
| [Paired](out/exact-fill/full-36-L-paired.png) | 10,686 | 10,960 | 11,218 | 25-L at 10,208 |

The [two readers](JOINT_FLOOR.md) must recover the exact text and
C++ must also return the raw payload. This is a constructed example
for those reader versions. Other scanners may behave differently.

## Reproduce the minimum

Run `PYTHONPATH=.deps:. python3 -B exact_fill.py`. The
[script](exact_fill.py) makes a [fixed text and byte sequence](out/exact-fill/full-36-L-paired.txt)
from a prefix, the [pulse](PULSE.md) head after its first scalar,
36 bodies and the [shorter exit](PULSE_EXIT.md). The prefix is

    €12345678901234567890/RIGA QR LAB/📷 exact bytes v2

Its euro sign uses byte 80 and the rest uses UTF-8. Both plans
start with Byte on 21, Numeric for the twenty digits, Alphanumeric
for the next thirteen characters, then Byte on 26. They use Hanzi
and Kanji later. A full data region leaves zero space for a
terminator. QR truncates it to zero bits here and requires no
alignment bits or pad codewords.

The initial euro forces a declaration. The [forced cuts](TRANSFER_FLOOR.md)
leave exactly the following offsets in C++ and JavaScript. Each triple
is in increasing width order.

| Offsets | Head | Each of 35 bodies | Last body and tail |
|---|---|---|---|
| (0,0) | 1580, 1672, 1734 | 486, 516, 540 | 2285, 2402, 2500 |
| (2,0) | 1270, 1326, 1366 | 212, 216, 220 | 1996, 2074, 2152 |

Each intermediate body preserves its incoming offsets. In the expanded
optimizer each original word matches one scalar in both readers.
At a forced boundary the readers must therefore be aligned. This
makes the first row a lower bound there. The second row gives the
smaller sum at every width. The checker also runs the joint search
over the **entire input with no interior cuts supplied**. It obtains
the same three minima. The longest admitted declaration block is 52
bytes, below even the narrowest segment count limit. The [replay](out/replay-exact-fill.txt)
checks all smaller versions and verifies both emitted symbols.

## A rate bound with Numeric, Alphanumeric and supplementary text

Extend the [mixed cyclic model](MIXED_RATIO.md) to clean Unicode
scalars, keeping its exclusions of U+FEFF and U+FFFD. Keep the
one-scalar-per-word condition on each side, a copyable aligned
spelling and the fixed rotation. Allow all five data modes.
The sharp **199/543** wide-width infimum over leads still holds.
All nine width pairs, the native-dot restriction and the sharper
[lead one](NATIVE_RATIO.md), [lead two](LAG_TWO.md) and
[even lead](LAG_EVEN.md) bounds also survive. The [odd-lead proof](LAG_ODD.md)
covers the remaining positive leads with these same extra modes.

* For clean ASCII the only copyable word is that one ASCII byte.
  The checker tries every character and assignment. If C++ returns
  a scalar successfully it returns the same character. The packed
  modes also carry the ASCII byte unchanged.
* A supplementary scalar has only its four-byte UTF-8 spelling.
  The reversible single-byte, Shift JIS, GB2312, Big5 and native
  tables have only BMP characters. Each non-UTF-8 legacy decoder
  would need more than one character or would fail. In particular a
  GB18030 four-byte code needs a digit second, and the first pair
  beginning F0 through F4 cannot be a UTF-16 high surrogate. Thus
  only Byte on 26 can work on both sides.
* The new vertices have only self-loops on any closed orbit. Incoming
  edges from the old alphabet cannot return. Give each new vertex
  height zero. The aligned copy may carry the paired assignment on
  paper at a packed cell, postponing any actual change until the next
  assignment-dependent cell. This can only remove openings and merge
  like packed segments. Assignment 27 maps to 3 as before.
* For any candidate ratio B/A the charge is A times paired cost
  minus B times aligned copy cost, with A > B. Charge just three
  body bits per digit or five per Alphanumeric character on both
  sides. The discarded bits have nonnegative net charge because
  the aligned copy can use the same packing and rounding. Merging
  segments never increases their total rounded payload.

Run `PYTHONPATH=.deps:. python3 -B all_modes.py`. The [verifier](all_modes.py)
adds 79 labels including some impossible packed assignments as a
relaxation. It repeats the graph inequalities with 111 general and
112 even-lead types. For leads one and two, a new character in the
non-dot orbit of the direct-copy case forces that orbit to be a
singleton. The strict header inequalities still hold, and the
no-dot potential is strict. The [integer checks](out/replay-all-modes.txt)
therefore give the same bounds. The old equality examples remain
admissible. These rates describe closed periods. The separate
finite proof above also pays for entering and clearing the lead.

Historical priority has not been established.
