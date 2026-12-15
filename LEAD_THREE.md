# A three-character lead inside a complete QR symbol

With fixed text, raw payload and correction level M, the 198-character
example goes from **22-M to 21-M**. It takes 5,709 of 5,712 available
data bits. The paired price is minimal for the [two pinned readers](JOINT_FLOOR.md).
Both must recover the text and level, and C++ must recover every byte.
These are constructed Model 2 tests using ECI and the five ordinary
data modes. Compatibility with other scanners and historical priority
are unverified.

| Level | Extra periods n | Characters | Bytes | Expanded → paired bits | Versions | Spare bits |
|---|---:|---:|---:|---:|---:|---:|
| M | 0 | 198 | 392 | 5949 → 5709 | 22 → 21 | 3 |
| L | 4 | 270 | 536 | 8325 → 6885 | 23 → 20 | 3 |
| L | 17 | 504 | 1004 | 16673 → 10707 | 34 → 26 | 253 |
| M | 19 | 540 | 1076 | 17909 → 11587 | 40 → 31 | 53 |
| Q | 10 | 378 | 752 | 12347 → 8905 | 39 → 32 | 15 |
| H | 5 | 288 | 572 | 9257 → 7415 | 39 → 34 | 273 |

The last four rows maximize proportional grid area saved within
this family for each level where both versions exist. They save
37.46%, 36.54%, 29.75% and 21.78% respectively, excluding margins.

## Construction

Use the [fixed head and tail](lead_three.py) with n copies of the
18-character body `·⊥⊥·￥￥·＄＄·←←·∩∩·℃℃` between them.
In the paired plan the first 72 JavaScript characters and 141 bytes
leave C++ ahead by `·∩∩`. The head's last six characters, all inserted
bodies and the tail's first twelve characters span n + 1 complete
periods rotated to start with that triple. Each rotated period uses
four Hanzi cells on 30, two on 28 and twelve on 30. Neighboring
runs on 30 can merge. Every cell returns the character three places
ahead in C++. This realizes the [sharp same-width recurring rates](LAG_ODD.md)
at lead three. To exit, the next dot A1A4 on 15 emits `”¤`,
leaving `∩∩”¤`. Four later UTF-8 blocks each reduce the lead by one.
In the 21-M plan these blocks contain 6, 6, 8 and 6 bytes.

The [monotone setup search](LEAD_SETUP.md) gives 71 words or
1,747, 1,844 and 1,900 bits for `·∩∩` in the copyable catalogue.
Its initial euro assignment can only reduce the price of subsequent
words compared with starting without an assignment. Every returned
witness begins on 15, different from all possible euro assignments.
Removing the euro and its own charge leaves the bounds attained.
This head attains the middle and wide setup prices. The setup model
is restricted and does not prove a shortest complete input.

## Lower bound for the fixed inputs

With any ECI, C++ treats all data before the first declaration as
Latin-1, which cannot return the first character ” from A1. With
no ECI, Hanzi could in fact return ” from A1B1. Allow each C++
scalar to choose independently among assignments 3, 20, 26 and 29,
covering every Byte guess, packed ASCII, Kanji and Hanzi. For the
first nine scalars `”±腽鋺琥噫剡每藩` the C++ converter forces two
bytes each on 29, 20, 29, 20, 20, 29, 29, 29 and 29. The next
scalar · at byte offset 18 requires A1A4 on 30. Hence every accepting
stream declares an assignment before the first data segment.

Apply the [forced-cut proof](TRANSFER_FLOOR.md) before each inserted
body, allowing independent C++ and JavaScript text positions. The
only reachable offsets are below. Each intermediate body preserves
its incoming offsets. Prices count unpadded bits, including headers,
at widths for versions 1–9, 10–26 and 27–40 respectively.

| Offsets | Head | Each intermediate body | Final body and tail |
|---|---|---|---|
| (0,0) | 2727, 2906, 3022 | 570, 594, 618 | 3495, 3637, 3763 |
| (3,0) | 1854, 1952, 2010 | 290, 294, 298 | 3879, 4051, 4213 |

For n ≥ 1 sum the head, n − 1 intermediate bodies and final column.
The expanded optimizer aligns every scalar and hence requires row
one. Row two wins the unrestricted comparison in all three columns.
For n = 0 use a separate [aligned check](cuts.py) and joint pass
without interior cuts. The resulting bounds for n ≥ 0 are

    Expanded   (5652 + 570n, 5949 + 594n, 6167 + 618n)
    Joint      (5443 + 290n, 5709 + 294n, 5925 + 298n).

Run `PYTHONPATH=.deps:. python3 -B lead_three.py` in the pinned
environment. The checker builds plans through n = 29, where even
40-L is too small for the expanded stream. A second joint pass at
n = 17 without prescribed interior cuts recovers the same prices.
For all six rows the checker also excludes implicit JavaScript
decoding independently, checks the lead at every period cell and
tests both optimizers, all smaller version capacities and all twelve
images in both readers. The text, hex payload and segment lists
are written beside each PNG in `out/lead-three`.
