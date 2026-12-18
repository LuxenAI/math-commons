# Which texts save 19 QR versions?

An original Thai notice about a community book exchange reaches the
largest grid reduction. Its 381 Unicode scalars need 1,141 UTF-8
bytes. Using assignment 13 (ISO 8859-11) brings the payload to
381 bytes. The **3,080-bit** result exactly fills 20-H.

| Same text and correction | Version | Grid | Bits before padding |
|---|---:|---:|---:|
| [Declared UTF-8](out/record-counts/thai-utf8.png) | 39-H | 173 × 173 | 9,160 |
| [Declared Thai](out/record-counts/thai.png) | 20-H | 97 × 97 | 3,080 |

All eight tested readers recovered the text from both images.
The [certificate](out/record-counts/thai.json) records the text,
bytes and size proof. The smaller image saves 20,520 grid modules,
or **68.562264%**, excluding the quiet zone. Omitting the UTF-8
declaration gives a 9,148-bit baseline, still in version 39.

## Exact classification

Compare the minimum version with canonical UTF-8 bytes against
the minimum when the bytes may change. Hold Unicode text and
correction level fixed. Use the reversible tables, clean text and
guess rules in [the length theorem](UTF8_FLOOR.md), excluding
U+FEFF and U+FFFD. The source may use implicit UTF-8. This
statement concerns the lab model. Priority remains unverified.

Only **39-H → 20-H** can save 19 versions. The shortest possible
input has **380 Unicode scalars**. The longest has **382**.
The following test is necessary and sufficient.

* The canonical UTF-8 length U is between 1,140 and 1,146 bytes.
* Either a single declared Byte encoding spells the text in at
  most 381 bytes, or a 382-byte unmarked Shift JIS spelling passes
  the common [guess](guess.py). For the declared destination
  setting only the first option is available.

The [classifier](record_counts.py) returns one such spelling.
Two independent calculations agree on all [exact counts](out/record-counts/counts.csv).
The counts refer to Unicode strings. Alternate encodings of the
same string count once. The combined count is a 743-digit integer,
approximately 2.04803 × 10^742 in either setting.

| Scalars | Possible UTF-8 byte lengths | Declared destination possible |
|---:|---|---|
| 380 | 1140 | Yes |
| 381 | 1140, 1141, 1142, 1143 | Yes |
| 382 | 1140, 1142, 1144, 1146 | No |

### Why 380 is necessary

By [the source minima](UTF8_FLOOR.md), only H at 39 → 20 survives.
Version 38-H holds 9,136 bits and can fit an unmarked UTF-8 Byte
run of 1,139 bytes. Hence U ≥ 1,140. At 20-H the 3,080-bit limit
allows at most U = 1,146.

Every scalar with UTF-8 width u costs at least 24u − 64 body
bits. The only positive cases are u = 3 (at least eight) and
u = 4 (at least 32). With 379 or fewer scalars, this alone
costs at least 24 × 1140 − 64 × 379 = 3,104 bits. The 380 copies
of ｶ in the [declared example](out/declared-text/H-max-short.png)
show the bound is sharp.

### Why one Byte segment suffices

Let Y be the short price. The quantity 3Y − 8U is at most 120.
Every body has nonnegative charge under this measure. Without
Byte, even the cheapest packed price of 10U/3 exceeds capacity.
A Byte header costs 60 of this allowance. One supplementary
character would add 3 × 32 − 8 × 4 = 64, so there are none.

A declaration costs 36, leaving only 24 after the Byte header.
A second data opening costs at least 42, and another declaration
costs 36. Thus a declared plan consists of exactly one declared
Byte run of at most 381 bytes.

With no declaration at most one other data opening fits. The
dominant Byte encoding must be Shift JIS. Even Latin-1 costs at
least four bits per UTF-8 byte, and an extra native segment
cannot rescue that bound. The following exhausts extra segments.

* A second Byte header exhausts the allowance. All 380 characters
  must use one byte for three UTF-8 bytes. A declaration on 20
  and a single merged run fit.
* A Hanzi opening and one cell cost at least 54 + 15, too much.
  A Kanji opening and one cell cost at least 42 + 15. Only one
  three-byte character can use this mode. The other 379 are
  halfwidth singletons, since any further body charge would exceed
  the allowance. The Kanji has a two-byte spelling under 20. All
  381 bytes fit a single declared run.
* With a packed opening, at most six Numeric characters or one
  Alphanumeric character could fit. Every remaining Byte word
  must be a halfwidth singleton. An ASCII Byte word would cost
  16 more, and every double-byte word at least 24 more. Checking
  the packed lengths leaves only the following rows.

| Digits | Halfwidth characters | U | Consequence |
|---:|---:|---:|---|
| 1 | 380 | 1141 | One declared run fits |
| 3 | 379 | 1140 | One implicit run fits |
| 6 | 378 | 1140 | The source already fits 38-H |

In the second row an odd number of halfwidth bytes cannot pass
the UTF-8 guess, since they can only form pairs. In the last
row there are two contiguous runs. Retaining the six digits in
Numeric and converting the other run to UTF-8 costs
20 + 24 × 378 + 18 + 20 = 9,130 bits with wide counts, enough
to fit 38-H. This removes the apparent 384-character exception.

### Why the source still needs 39-H

In the surviving one-run cases, at most three characters are
ASCII and every other character uses two or three UTF-8 bytes.
In the spelling tables no word is longer than its character's
UTF-8 spelling. Requiring the complete canonical payload therefore
forces equality at every JavaScript word boundary. The
[alphabet check](record_independent.py) rules out any native
word equal to that character's UTF-8 spelling. Even three digits
cannot repay a Numeric header at wide widths. Thus the best
wide source price is 20 + 8U. It exceeds 9,136 and fits 39-H.
All earlier bands have too little capacity even at their own
shorter headers. The lower bound by U also rules out 19-H.

## Counting and checking guesses

Thirteen eligible ordinary single-byte assignments can supply a
three-byte UTF-8 scalar in one byte. The first calculation counts
unions by inclusion-exclusion over the intersections of their
two- and three-byte scalar sets. The independent calculation carries
a mask of assignments that still spell the prefix. The Shift JIS
family always contains halfwidth characters, separating it from
those thirteen families.

For Shift JIS there are 95 ASCII and 63 halfwidth singleton
choices. Double-byte words contribute either two UTF-8 bytes
(122 choices) or three (6,750 choices). With a 382-byte spelling,
the allowed shortfall from 1,146 is at most six. ASCII consumes
two units of shortfall and a double-byte word consumes three or
four. There are enough halfwidth tokens for three consecutive
ones in every order. This forces a Shift JIS guess **unless
the UTF-8 test takes precedence**. One program advances by scalar,
the other by raw byte length. Both carry unfinished UTF-8 state
with the pinned reader's permissive continuation rule.

For example, [ﾂ｡ repeated 191 times](out/record-counts/blocked.png)
produces C2 A1 repeated. The readers infer UTF-8 and the intended
Shift JIS needs a declaration, making it 21-H. The reverse order
[｡ﾂ repeated 191 times](out/record-counts/allowed.png) needs 20-H.
Both have 382 characters and identical character frequencies.
At U = 1,146 the number excluded by this test is exactly
(32 × 63)^191. This includes unintended UTF-8 guesses that would
give invalid Unicode. Automatic detection is reader-dependent.

## Replay

After [setup](README.md) run

```sh
export PYTHONPATH=.deps:.
python3 -B record_counts.py
python3 -B record_independent.py out/record-counts/independent.csv
python3 -B record_examples.py
python3 -B record_alphabet.py
python3 -B record_readers.py
```

* [First count](out/replay-record-counts.txt) and
  [independent count](out/replay-record-independent.txt) agree on
  all nine rows for four measures, including excluded strings.
* [Example checks](out/replay-record-examples.txt) cover all
  nine length pairs, the Thai notice, two orders and the six-digit
  exclusion. [25 alphabet images](out/replay-record-alphabet.txt)
  exercise all eligible pages.
* [Decoder probes](out/replay-record-readers.txt) check 10,962
  modeled conversions and 10,941 guesses with both pinned
  implementations, plus 46 positive and four negative PNGs.
  The [extra reader checks](out/replay-reader-declared.txt)
  include both Thai images. Follow [the text replay](TEXT_QR.md)
  for their other input files.
