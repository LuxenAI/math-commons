# Two smaller grids with Latvian prefixes

The preexisting optimizer and the paired search receive the same
Unicode text, complete payload and error-correction level for each
comparison. Both readers recover the full text and level. The C++
reader also returns all the original bytes. These are synthetic
stress tests using the [two-character lead](PULSE.md). The headings
use ISO 8859-13, QR assignment 15.

| Level | Heading | Characters | Bytes | Previous | Paired | Grid area saved |
|---|---|---:|---:|---|---|---:|
| M | Labrīt, Rīga! | 387 | 760 | [38](out/baltic/M-previous.png), 15,941 bits | [25](out/baltic/M-paired.png), 7,997 bits | 52.0710% |
| Q | Rīga | 294 | 583 | [39](out/baltic/Q-previous.png), 12,024 bits | [27](out/baltic/Q-paired.png), 6,456 bits | 47.7931% |

The headings include one trailing space. At M, the 169×169 grid
becomes 117×117. At Q, 173×173 becomes 125×125. These calculations
exclude the quiet zone. Only three bits remain at 25-M and eight
at 27-Q.

## Exact inputs

At M replace the leading euro sign of [pulse.py](pulse.py) with the
heading and use 24 copies of the body. At Q use 16 copies and the
[alternative exit](PULSE_EXIT.md). Insert 噫 after 琥 with a second
copy of E0 E6. That pair is Kanji for 琥 and Hanzi for 噫. Replace
the middle dot between ◆ and ↑ by a Byte spelling on 28, A1 50.
The two adjacent Hanzi are already on 28 in the paired plan, so this
saves declaration bits. The [M plan](out/baltic/M-paired.txt) and
[Q plan](out/baltic/Q-paired.txt) record all segments and the full
hexadecimal payloads.

## The first declaration

The proof uses the [paired reader contract](JOINT_FLOOR.md) and
[window calculation](TRANSFER_FLOOR.md). Here the raw input begins
with ASCII. A lower bound must allow the first declaration to occur
after some of those bytes.

The first non-ASCII scalar is ī. Its bytes start EE 74 at M and
EE 67 at Q. The preceding raw bytes spell `Labr` or `R` in ASCII.
A native pair cannot start there, and the C++ word catalogue confirms
that every matching reading of the initial ASCII uses one byte
per character. A declaration-free input would have to start a Byte
word at EE. Neither pair is legal as native Kanji or Hanzi. The only
matching C++ unit for ī is EE on assignment 15. Latin-1, Shift JIS
and UTF-8 all fail. The same unit check rules out an undeclared
Latin-1 prefix extending through ī. Thus a declaration is necessary
no later than that byte.

Enumerate each possible undeclared length j, from zero through four
at M or zero through one at Q. Both readers have consumed exactly j
text characters. The unmarked cost is zero at j=0. At j=1 the uppercase
initial can use Alphanumeric or Byte. For j>1 there is lowercase text,
and a single Byte segment beats splitting off the one capital. The
checker starts a complete declared search on each remaining suffix
and adds the corresponding prefix cost. Declaring at the beginning
wins for both levels and all three widths.

## Independent lower bounds

At each compulsory declaration immediately before a body, record
the offsets of C++ and JavaScript relative to the next expected text
position. Only (0,0) and (2,0) survive. The first is mandatory in
the previous aligned grammar. Each interior body preserves the
incoming state. Charge the last body and tail together so the proof
allows a segment or C++ word to cross their join.

| Level | Offsets | Start | Interior body | Last body and tail |
|---|---|---|---|---|
| M | (0,0) | 1342, 1422, 1480 | 486, 516, 540 | 1871, 1963, 2041 |
| M | (2,0) | 1020, 1064, 1100 | 212, 216, 220 | 1885, 1965, 2045 |
| Q | (0,0) | 1282, 1368, 1424 | 486, 516, 540 | 2285, 2402, 2500 |
| Q | (2,0) | 924, 972, 1004 | 212, 216, 220 | 1996, 2074, 2152 |

The columns list costs for versions 1–9, 10–26 and 27–40. Adding
the start, 23 or 15 interior copies, and the last window gives the
following bounds. A second pass on each entire input, imposing no
interior cuts and again testing every initial j, independently
obtains the paired row. The respective optimizers attain all prices.

| Level | Grammar | 1–9 | 10–26 | 27–40 |
|---|---|---:|---:|---:|
| M | Previous | 14,391 | 15,253 | 15,941 |
| M | Paired | 7,781 | 7,997 | 8,205 |
| Q | Previous | 10,857 | 11,510 | 12,024 |
| Q | Paired | 6,100 | 6,286 | 6,456 |

Each candidate version is tested at its own widths. At M, version 37
holds only 15,936 bits and version 24 holds 7,312. At Q, version 38
holds 12,016 and version 26 holds 6,032. The latter comparison uses
the 6,286-bit middle-width price. Version 27 uses 6,456 bits.

Run `PYTHONPATH=.deps:. python3 -B baltic.py` after setup. The
[replay](out/replay-baltic.txt) checks the two lower bounds, all four
emitted symbols and their readers. This establishes minimum versions
for these inputs under the specified models. Historical priority and
other readers remain unverified.
