# The one missing length at every QR capacity

Fix a Model 2 version and correction level. Let **m** be its ordinary
Byte capacity. Measure a string's length **U** in UTF-8 bytes, even
when the QR uses another spelling. Among nonempty texts, the
attainable lengths are exactly

    1, 2, …, 3m − 2, 3m.

**The only missing length below the maximum is 3m − 1.** This holds
at each of the 160 capacities in the lab's [encoding model](TEXT_QR.md).
Attainable means some text of that length fits. Other texts of the
same length can need much larger symbols.

For example, version 1-H has 72 data bits and m = 7. The table
shows three test strings with halfwidth Katakana KA and lowercase
ASCII a. Both readers recover each complete string.

| Text | UTF-8 bytes | Least bits for any text this long | Grid |
|---|---:|---:|---|
| ｶｶｶｶｶｶa | 19 | 68 | [21 × 21](out/utf8-floor/hole-19.png) |
| ｶｶｶｶｶｶaa | 20 | 76 | [25 × 25](out/utf8-floor/hole-20.png) |
| ｶｶｶｶｶｶｶ | 21 | 68 | [21 × 21](out/utf8-floor/hole-21.png) |

## Exact minimum bits as a function of U

Write B for the Byte header (12, 20, 20) and D for the Numeric
header (14, 16, 18), in version bands 1–9, 10–26 and 27–40.
Set U = 3q + r with 0 ≤ r ≤ 2. The minimum unpadded price across
all texts of length U is

    min( D + ceil(10U/3),  B + 8 ceil(U/2),  B + 8(q+r) ).

This is a fixed-width price before applying the capacity test.
A count overflow cannot fit any capacity using its count width.
For fixed bytes use the [other optimizer](PREFIXED.md). Here raw
bytes may change. Use the clean alphabet, implicit Byte guesses
and word tables in this repository, including declared plans with
arbitrary differences between the two readers' intermediate
positions. The argument charges the JavaScript reader's words.
It does not require the C++ reader to consume those same words.

1. **No Byte mode.** Numeric data attain the first price. A single
   Alphanumeric segment saves one header bit but pays at least two
   extra payload bits. A native cell represents at most three UTF-8
   bytes and costs 13 bits. Its extra three bits cover the at most
   two bits saved on the header. With multiple segments, their
   headers alone cost at least D. The combined payload costs at
   least ceil(10U/3).
2. **Byte plus any additional segment or declaration.** Each Byte
   byte carries at most three UTF-8 bytes of text. All other modes
   also cost at least 8/3 bits per UTF-8 byte. Total price is at
   least B + 12 + 8U/3. This exceeds B + 8(q+r) since 16r/3 ≤ 32/3.
3. **Only one unmarked Byte segment.** UTF-8 itself costs U bytes.
   Latin-1 needs at least ceil(U/2). In the reversible Shift JIS
   table each one-byte word contributes either one or three UTF-8
   bytes. A two-byte word contributes two or three. Thus q+r bytes
   are necessary. In the subtle case r = 2, using q+1 bytes would
   have a deficit of exactly one from their maximum of 3(q+1).
   Each word's deficit is 0, 2, 3 or 4, which rules this out.

All three prices have direct witnesses. Use U digits, floor(U/2)
copies of ÿ followed by one a when U is odd, or q copies of ｶ
followed by r copies of a. FF rules out UTF-8 and Shift JIS for
the Latin-1 guess. B6 rules out UTF-8 and qualifies for Shift JIS
even with the two trailing ASCII bytes. All-ASCII is neutral.
These are statements about the [pinned guesses](guess.py).

### Why exactly one gap?

The data capacity C equals B + 8m + 4. For U ≤ 3m, q+r ≤ m
except at 3m − 1, where q+r = m+1. At that length Latin-1 needs
more than m bytes. The Numeric price exceeds C as well, checked
for every capacity. Beyond 3m neither of those two increasing
prices can fit, and q+r is always at least m+1.

## Sharp grid reductions for unchanged Unicode text

Compare the minimum version requiring canonical UTF-8 bytes with
the minimum allowing other bytes, at the same correction level.
Assume a nonempty clean string without an initial byte order mark
and an existing UTF-8 source fit. One UTF-8 Byte segment is always
available if its length fits. Grid area excludes the quiet zone.

| Level | UTF-8 → shorter | UTF-8 bytes in example | Modules per side | Area saved |
|---|---|---:|---|---:|
| L | [26](out/utf8-floor/L-utf8.png) → [13](out/utf8-floor/L-short.png) | 1,275 | 121 → 69 | 67.481729% |
| M | [12](out/utf8-floor/M-utf8.png) → [5](out/utf8-floor/M-short.png) | 252 | 65 → 37 | 67.597633% |
| Q | [12](out/utf8-floor/Q-utf8.png) → [5](out/utf8-floor/Q-short.png) | 180 | 65 → 37 | 67.597633% |
| H | [39](out/utf8-floor/H-utf8.png) → [20](out/utf8-floor/H-short.png) | 1,146 | 173 → 97 | **68.562264%** |

These are sharp within the model. Each example repeats ｶ to
isolate the length effect. Typical messages can see smaller savings. The largest version differences are 18 for L,
M and Q and 19 for H.

For **every** source version a let p be the Byte capacity of
version a−1, taking p = 0 for a = 1. The first possible destination
is the first version b with **3m(b) > p**. Indeed U must exceed p
or the source fits earlier. To attain the bound take floor(p/3)+1
copies of ｶ. Their UTF-8 length is the first multiple of three
above p, which the checker confirms fits a for all 160 cases.
The only model spellings are UTF-8 EF BD B6 and Shift JIS B6.
Preserving the UTF-8 bytes forces all three bytes per character.
With bytes free the unmarked Shift JIS segment attains b.
Enumerating the resulting area fractions gives the table.

## Verification

After [setup](README.md) run

```sh
export PYTHONPATH=.deps:.
python3 -B utf8_floor.py --boundaries
python3 -B utf8_independent.py
python3 -B utf8_savings.py
```

* [Capacity table](out/utf8-floor/capacity.csv) and [reader replay](out/replay-utf8-floor.txt).
  The 476 boundary images cover both neighboring lengths and the
  next-version fit for each gap, except the four with no version 41.
* [Independent enumeration](utf8_independent.py) and [log](out/replay-utf8-independent.txt).
  Enumerate BMP spelling lengths, add supplementary UTF-8 and allow
  every declared route arbitrary spelling changes for a single fee.
  The dynamic program over all segment steps and packing phases agrees
  with the formula on 26,580 pairs of lengths and bands.
* [All source minima](out/utf8-floor/destinations.csv) and [320 image checks](out/replay-utf8-savings.txt).
  Both optimizers and both pinned readers run on each pair.

Implicit Shift JIS is reader-dependent. These tests use ideal
images. The result does not establish compatibility with arbitrary
scanners or that this observation is historically new.
