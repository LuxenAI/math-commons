# The exact strict price for each extra-byte count

Fix a [QR Model 2 count width](README.md). Compare the strict and
expanded grammars on identical nonempty Unicode text and raw bytes
at fixed correction. Require a strict spelling. Choose an expanded
spelling of **minimum price for that input**, allowing all possible
values of t in the minimization. It must use an incompatible Hanzi
cell. Its t counts extra Byte bytes, the sum of word length minus
one over its Byte-mode scalars. Assume t ≥ 1. All prices exclude
termination and padding.

Let X and Y be the minimum strict and expanded bit prices. Let P be
the [least possible Y at t](PERIOD.md). **The minimum possible X at
the same t is as follows.** The selected spelling need not have Y = P.

| t | Versions 1–9 | Versions 10–26 | Versions 27–40 |
|---|---:|---:|---:|
| 1 | 200 | 232 | 232 |
| 2 | 216 | 256 | 256 |
| 3 | 240 | 256 | 256 |
| 4 | 248 | 264 | 264 |
| 5 | 264 | 272 | 272 |
| 6 | 272 | 280 | 280 |
| 7 | 280 | 296 | 296 |

* For versions 1–9 the price is **P + 18** for t = 1 or 2
  and **P + 34** thereafter.
* For both wider groups and t ≥ 4, write t−3 = 3q+r, 0 ≤ r ≤ 2.
  The price is **248 + 32q + [0, 16, 24][r]**.

Prices beyond capacity are exclusions at that width. Sharpness
only requires constructing encodable instances where both fit.
In particular, the larger native headers at version 27 make no
difference to this strict minimum. There is a plateau at t = 2, 3.
There is no claim here for unmarked QR data or different readers.

## A finite exclusion for an unbounded prefix

Use the positive-interval construction and the [two scores](PERIOD_NINE.md)
F = 3Y − 32t and G = 3X − 32t. Both have only nonnegative terms,
even though the two plans need not put byte boundaries in the
same places. Suppose X is at least one bit below the table. Since
Y ≤ X, the following inclusive bounds hold for both scores.

| Width | t range | Maximum over P in bits | Score ceiling |
|---|---|---:|---:|
| 1–9 | all | 33 | 629 |
| 10–26 | except 2 | 23 | 677 |
| 27–40 | except 2 | 21 | 677 |
| 10–26 | 2 | 31 | 701 |
| 27–40 | 2 | 29 | 701 |

For a retained interval write k for its extra Byte count, y for
its expanded price and δ = y − P(k). The [residue inequality](PERIOD_GAP.md)
says the retained excess cannot exceed the total excess. Indeed,
write T(i) = 3P(i) − 32i for positive i, extended periodically.
Omitted words pay at least R(j) = [0,16,8][j mod 3] for j extra
bytes and T(i)+R(j) ≥ T(i+j). This also holds for a further extension
after pricing a particular omitted word.

Run the [inverse enumeration](period.cpp) with the
[prefix filter and first rotation test](PERIOD_EARLY.md)
in both directions. At t = 2 one may store the exact remaining
count, discarding an inverse suffix once its count exceeds two
and a forward prefix once it spends more than k. All changes
in the count are nonnegative. This is the change in `QR_PERIOD_TWO`. The unbounded searches use residues as before.
No internal ASCII rotation can be afforded. The separate implicit
check through 701 finds no marked join, even with narrow headers.

### A bound from the length of the unmatched bytes

For the two searches at t = 2 let r be two minus the extra bytes
in an inverse suffix, and n the length of its incoming queue.
Every earlier Byte word grows the queue by at most its own extra
bytes. A native cell grows it by at most one. Entry from a deficit
can only reduce growth. At least max(0,n−r) native cells are
required, and at least one if the suffix has no mark.

Charge 39 per required native cell. If n > r add R(r). To see
why, a prefix actually using r extra bytes pays at least R(r).
Using fewer forces at least one additional native cell, more than
covering that allowance. Before the mark is seen, also reserve
two distinct opening costs as in the [original search](PERIOD.md).
Use the cheapest declared data opening and waive the marked
opening when the suffix already begins on 30. In every case
combine this bound with the others by maximum, avoiding any
double charge.

The `QR_PERIOD_GROW` test reduces the inverse states from 38,814,864
to 5,275,577 and from 37,651,118 to 3,225,867. The 548 and 545
ordered paths agree with the unfiltered two-byte runs. Use
`python3 period_strict.py --compare` to repeat both variants.

### Sorting the paths

Every reverse contact starts one byte in deficit on reversed
UTF-8, at δ ≥ 19. Even at the largest allowance fewer than 24
bits remain. The physical suffix would need strictly more bytes
in the strict grammar than in UTF-8 with possible ASCII. No scalar
has such a spelling. The following table partitions the forward
contacts. The counts are paths, so different labels can describe
the same text.

| Search | Core alone | Single-page crossing | 98 crossing | BD crossing | Aligned |
|---|---:|---:|---:|---:|---:|
| 1–9 | 3,426 | 482 | 32 | 1 | 158 |
| 10–26 general | 245 | 16 | 0 | 0 | 8 |
| 27–40 general | 245 | 16 | 0 | 0 | 8 |
| 10–26 at two | 468 | 42 | 0 | 1 | 36 |
| 27–40 at two | 466 | 42 | 0 | 1 | 36 |

Every forward contact enters aligned, with strict D8 on page 24
against D8B7 on page 26. Write x for the minimum strict price of
its displayed words, recomputed by [whole segments](kanji_cut.py).
The opening at D8 is charged even when shared with earlier words.
At the exit the strict stream leads by w = 0 or 1 byte. The fixed
length identity for G gives

    G ≥ 3x − 32(k+w).

The first column fails by this test alone. All remaining final
strict words require UTF-8. The replay checks the word labels,
the mark, the entire queue history, both prices and the absence
of a leading byte order mark in the replacement.

## Crossing cases

On page 13 the expanded stream can never catch a one-byte
deficit with singleton words. In the second column it cannot
afford another declaration and data opening. In the third it
can. Here δ = 3, k = 1 or 2 and the unmatched strict byte is 98.
A new opening costs at least 24 bits. A singleton as well would
raise the excess to 35 bits. A native body costs 39 score points
and already exceeds 629 with the opening. All 145 multibyte
possibilities starting with 98 are two-byte Shift JIS words.
Two of those cost 32 points beyond the opening and exceed
T(k+2)+99. This leaves exactly one word. Its second byte would
have to spell the same scalar as a strict singleton. None does.

On page 20 the unmatched BD can only begin a singleton. At least
one more multibyte word would be needed. A singleton and a
two-byte word together cost 40 points, which exceeds the
allowance at residue k+1. Native mode also costs too much.

## Aligned cases

Let H be 24 at narrow widths and 32 otherwise. Each remaining
contact ends on a singleton page, with one exception type.
For page 29 the narrow paths have k = 5 and δ = 27. Even a
single two-byte word adds 16 points and exceeds T(6)+99.
No other nonempty extension on 29 fits.

A fresh declared group costs at least H at the narrow widths
and at least 26 bits at the wider widths before body cost.
A native exterior also needs a new header plus its 13-bit body,
even if it shares the assignment. The only possible extra
declared group is on the narrow k = 3, δ = 3, x−y = −25 contact.
It leaves at most six spare bits. In particular there cannot also
be a high singleton extending the final page. Copy the exteriors,
keeping any new group and paying at most 24 extra bits to separate
the initial UTF-8 prefix from D8. Even this copy costs less than Y.
An unused declaration or redundant split can be deleted.

Otherwise let u indicate a prefix with positive extra Byte count,
and let b indicate a high singleton extending the final page.
All the surplus t−k is in the prefix. As in the [short proof](PERIOD_NINE.md),
copying the exteriors onto a strict core gives

    X − Y ≤ x − y + H(u+b).

ASCII Byte words can attach to the replacement end runs. Neutral
segments can be retained with their original boundaries. Keep
any initial unmarked Latin-1 block. A copied high prefix on 26 or
high suffix on the final assignment needs at most one more opening
each. Copying a segment preserves its valid start. If the right
side is negative, Y could not be optimal.

For all other cases apply both of the following.

    F ≥ 3y − 32k + 24b + R(t−k)
    G ≥ 3x − 32k + 3Hu + (3H+24)b + A

An aligned high singleton suffix forces another strict opening
because its high byte cannot be a singleton on 26. With only UTF-8
and ASCII before D8, maximal UTF-8 lengths force strict equality
of prefix words. Non-ASCII UTF-8 identities require 26. Thus the
strict prefix pays a new opening when u = 1 and A = R(t−k) is valid.

An unmarked Latin-1 start adds a data header and at least one
singleton. This cannot fit at wider widths on remaining contacts.
At narrow widths use A = min(14,R(t−k)). When u = 1 and the copy
test has passed, there is room for at most one unmarked high byte.
For δ = 3 the copy test also requires b = 1. For δ ≥ 11 even
without b only 22 spare bits remain. If a high Latin-1 byte
occurs, the following byte begins a UTF-8 word or is ASCII, so
the first high strict word cannot use UTF-8. There is at least
one more scalar and a multibyte strict word somewhere before D8.
A single declared non-UTF-8 run costs at least seven points per
high scalar, including native bodies. A singleton costs 24.
A separate run costs at least 36. All of these cases pay at
least 14 points beyond the required narrow opening. With u = 0
the residue charge is zero.

Test the two flags and every t from k through max(k,3)+3. Larger
t repeat a tested residue with the same score limit and the same
flags. In each case one of the two lower bounds exceeds three
times the proposed price less one bit, minus 32t. This proves
the exclusion.

## Attainment

For narrow t = 1,2 use the [short controls](PERIOD_NINE.md),
then the [narrow prefix family](PERIOD_JOINT.md). For the two
wider groups use the following cores.

| t | Text | Raw hex | Strict bits |
|---|---|---|---:|
| 1 | ط·”Ī‘Ρџ | d8b7a1a4a1cea1d19f | 232 |
| 2 | ط·ЁЄЇГСџГ | d8b7a1a4a7a7a4a7b3d19fc3 | 256 |
| 3 | ط·ЁぇГССџ | d8b7a1a4a7a7a4a7b3c1d19f | 256 |
| ≥ 4 | ط·ЁぇГСџ | d8b7a1a4a7a7a4a7b3d19f | 216 before prefix |

For the last row prefix q copies of 😀 and then nothing, U+07FF
or U+2603 according to r. Prefix the payload with their UTF-8.
These words are forced. The strict core starts on 24 so the
nonempty prefix costs 32 bits plus its data. The expanded core
starts on 26, hence the prefix costs just its data. Its marked
spelling costs 243 or 245 before prefixing. This makes it optimal
by five or three bits after prefixing. The short wider examples
have the same savings. Whole-segment enumeration verifies the
core factorizations and prices. Adding another forced four-byte
word changes neither set of core choices and adds 32 to both prices.

Run `python3 period_strict.py` and `python3 strict_limits.py`
after [setup](README.md). To check the saved path arithmetic
without rerunning the inverse enumeration, use
`python3 period_strict.py --saved` with the replay archive.
At the 160 version and correction-level combinations there are
six impossible cases and 154 attained maxima. The strict spelling
fills capacity 109 times. See the [search](out/replay-period-strict.txt),
[render checks](out/replay-strict-limits.txt) and
[160 limits](out/strict-limits/limits.csv). The derivation is
specific to these grammars. Historical priority remains unverified.
