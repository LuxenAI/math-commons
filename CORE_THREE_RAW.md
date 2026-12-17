# The 84-scalar text fits 18-H in exactly 165 raw bytes at minimum

Fix the first column of [these 84 words](core_three_84.txt). Use the
[declared clean BMP model](CORE.md), one core, maximum completed lead
exactly three, with the single ∥ at lead one in its own ECI 20 block
`81 61`. Vary the raw bytes and all word choices. Version 18-H holds
2,504 data bits. The shortest fitting raw string has **165 bytes**
with Kanji at ∥ and **166 bytes** with Byte there.
The [weighted lower bound](CORE_TRIPLE_WEIGHT.md) proves these
minimum byte counts even when the text and its length can vary.

Three single-byte replacements for ” at zero-based positions 19, 23 and
30 reduce the [168-byte example](core_three_84.txt) to
[165 bytes](out/core-three-raw/least.txt). Each uses Byte on assignment
15 with `A1`. Shortening the raw string costs bits because the required
segment and declaration changes outweigh the smaller payload.
The lowest middle-width price increases from 2,429 to 2,498 bits.

| Raw bytes | Minimum bits with Kanji | Minimum bits with Byte | Strings fitting 18-H with Kanji | With Byte |
|---:|---:|---:|---:|---:|
| 162 | 2,669 | 2,678 | 0 | 0 |
| 163 | 2,612 | 2,621 | 0 | 0 |
| 164 | 2,555 | 2,564 | 0 | 0 |
| 165 | 2,498 | 2,507 | 108 | 0 |
| 166 | 2,471 | 2,480 | 2,499 | 1,182 |
| 167 | 2,444 | 2,453 | 7,134 | 3,749 |
| 168 | 2,429 | 2,438 | 9,757 | 5,297 |

The [whole-block proof](CORE_TRIPLE_ALL.md) extends fixed-input
optimality to all 257,298,363 pairs even with arbitrary segment and
declaration boundaries under the two-reader contract.

## Three fixed byte strings

Each row keeps the same text and raw bytes when changing ∥. The
[reverse parser](CORE_DOUBLE.md) separately verifies the fixed-input
minima for both mask values across all three width bands. That test
allows arbitrary valid declaration and mode boundaries and imposes
no lead constraint. A clear mask bit allows every non-Kanji reading.
The listed Byte plan attains the corresponding minimum.

| Words | Raw bytes | ∥ as Byte | ∥ as Kanji |
|---|---:|---|---|
| [Lowest price at 165 bytes](out/core-three-raw/least.txt) | 165 | [2,507 bits, 19-H](out/core-three-raw/least-byte.png) | [2,498 bits, 18-H](out/core-three-raw/least-kanji.png) |
| [Exact fill](out/core-three-raw/fill.txt) | 165 | [2,513 bits, 19-H](out/core-three-raw/fill-byte.png) | [2,504 bits, 18-H](out/core-three-raw/fill-kanji.png) |
| [First fit with Byte](out/core-three-raw/byte-fit.txt) | 166 | [2,480 bits, 18-H](out/core-three-raw/byte-fit-byte.png) | [2,471 bits, 18-H](out/core-three-raw/byte-fit-kanji.png) |

The exact fill changes two further words from the cheapest 165-byte
input. At positions 62 and 66, 蠑 uses Kanji on 20 as `E5 BC` instead
of Byte on 28 as `F4 C6`. Each change costs three bits while keeping
the byte count. All six images pass the two pinned readers, with raw
bytes checked in C++. Other readers may disagree on ∥.

## All possible spellings

The [checker](core_three_raw.py) reads only the text column of the
example. The text contains no packed ASCII character. Test all native
cells and all eligible one- and two-byte JS units as in [CORE.md](CORE.md),
plus canonical UTF-8. A JS two-byte unit must start with a non-ASCII
byte. The reader rejects Byte mode on 0, 2, 25 and 30. The native modes
remain available. Assignments 0, 1 and 170 can use their equivalent
shortest labels 2, 3 and 27. Replacing an alias preserves every word and
can only reduce the price. The checker evaluates 120,256 JS units
and retains 2,899 assignment, mode and byte choices across the 51
target characters.

Assignment 29 deserves a separate check. The JS library names it
GB18030. Every four-byte GB18030 sequence includes ASCII digits
in positions two and four. The pinned C++ library maps 29 to GB2312
and reserves 32 for GB18030. See `ECI.h`, `ECI.cpp`, `TextDecoder.cpp`
and `zueci_gb2312_u` from [the pinned distribution](source_eci.py).
Under 29 a digit is either a digit in the C++ text or an invalid
continuation, since both bytes of a GB2312 double-byte character
are at least `A1`. Neither a digit nor a replacement character occurs
in this target. Thus a four-byte JS unit cannot succeed even if one
were allowed. The checker confirms all C++ units for the target on
29 are high-byte pairs, and none of the retained JS words on 29
contains a digit. An ECI 32 declaration is unavailable in JS.

For C++ enumerate all single-byte mappings. Include every one- and
two-byte candidate on 20, 25, 28, 29 and 30. On 26 each clean BMP scalar
has its canonical UTF-8 spelling. These exhaust the supported C++ pages
for this alphabet. Use the pinned converter in [source_eci.py](source_eci.py)
to retain the 344 units matching any target character and their 169
nonempty proper prefixes. The two sets are disjoint at each assignment.

For each JS position keep the C++ target offset, the unfinished bytes
and their assignment if present, and a flag for reaching three. Read
each JS candidate one raw byte at a time through the C++ prefix table.
Match each completed C++ character immediately. A pending prefix
prevents a declaration change. At a complete boundary any assignment
can follow. Enforce the event, the cap of three and the absence of
earlier simultaneous alignment. Finish at the end of both texts with
no pending bytes and the flag set.

Discard edges that cannot reach this terminal state. The result has
**one decoder state at every boundary**. Pricing can therefore be
deferred. At a fixed boundary with no unfinished bytes the last
assignment may vary, but this only affects cost. The checker also
decodes every possible merged JS segment and every possible C++ block
ending at a complete boundary. All runs fit even the narrow count fields
since a word has at most three bytes and 3 × 84 is below 256.

There are only 13 variable positions. Each has two fixed neighbors.

| Character | Zero-based positions | Distinct raw spellings per position |
|---|---|---:|
| ” | 19, 21, 23, 27, 30, 33 | 7 |
| ￥ | 58 | 3 |
| 蠑 | 62, 64, 66, 68, 70, 72 | 3 |

Some spellings are prefixes of longer ones. Appending the fixed next
word gives a prefix-free set at every variable position. These groups
are disjoint. Consequently the first differing choice always changes
the full raw string. All choices combine freely, yielding exactly
**7⁶ × 3⁷ = 257,298,363** raw strings from 162 through 181 bytes.

## Counting at each capacity

For each word charge its payload, the header when the assignment or
mode differs from the preceding word, and 12 bits for an assignment
change. The first word pays both charges. No extra cut helps because
the checked merged segments are valid. The event has two forced
declaration boundaries since both neighboring assignments differ
from 20. Changing its mode from Kanji to Byte adds 3, 9 or 7 bits by
width band for every raw string.

A variable word can affect only its own charge and the charge of its
fixed successor. For each raw spelling minimize this sum over its
possible labels. No two variables affect the same charge. Starting
from one reference path, add the changes in length and price for each
position, summing multiplicities at equal length and price. This counts
distinct raw strings once regardless of how many optimal segmentations
exist. The [full histogram](out/core-three-raw/histogram.csv) gives
middle-width prices. The [summary](out/core-three-raw/summary.csv)
lists per-length minima for all bands with Kanji at the event.

In total 33,650 strings fit 18-H with Kanji and 17,228 with Byte.
Of the 108 shortest-fitting strings with Kanji, 9 cost 2,498 bits,
36 cost 2,501, 9 cost 2,502 and 54 fill all 2,504 bits. Across all
lengths, 2,217 strings fill the capacity exactly with Kanji.
These counts apply only to the specified text and declared core model.

## Direct encoding

The [encoder](core_encode.py) accepts a text line and a second line
of hexadecimal bytes. It returns a plan of minimum price within this
marked peak-three model. It never changes the supplied payload.
At each variable word the encoder matches the raw alternative
together with its forced successor. This resolves the prefix shared
by A1, A1 A8 and A1 B1. Then it picks the cheapest label at the
applicable count width, including both adjacent header charges.

The replay independently builds the possible choices, compares each
one to the [encoder table](core_template84.txt) and checks the
minimum local cost for every raw alternative at all three widths.
The isolated positions have fixed neighbors, so these checks certify
the entire product family. The separate full-segment check covers
the three listed examples. The [regression suite](test_core_triple.py)
also checks the direct encoder against the general word optimizer on
39 distinct inputs at all three count widths.

## Replay

Use the [pinned environment](CORE_ORDER.md#replay) and run from the
project root. The example input for the encoder ships in the proof
kit and is also produced by the weighted replay.

```sh
PYTHONPATH=.deps:. python3 -B core_three_raw.py
PYTHONPATH=.deps:. python3 -B core_encode.py out/core-triple-weight/165.txt result.png --level H
```

The [recorded run](out/replay-core-three-raw.txt) includes the table
checks, counts, fixed-input parser prices and image verifications.
