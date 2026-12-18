# One three-bit move crosses 146 version boundaries

A single family gives examples for **every target version 4–39
at all four correction levels**, plus 3-L and 3-M. Moving the right
double quotation mark U+201D to the preceding shared Hanzi segment
saves three bits at the target widths. The two expanded encodings
differ by one version. A separate strict encoding provides a third
control for each input.

Each comparison fixes the text, payload bytes, Model 2 and
correction level under the [paired-reader contract](README.md).
Both readers checked all 438 symbols. C++ additionally checked
the bytes. The payload varies between rows. These are synthetic
boundary tests of a move that the optimizer already considers.
Historical priority is unverified.

| Target | Payload bytes | Before at target widths | After | Capacity | Grid change |
|---|---:|---:|---:|---:|---|
| [3-M](out/quote-threshold/3M-after.png) | 32 | 353 | 350 | 352 | [33](out/quote-threshold/3M-before.png) to 29 |
| [4-Q](out/quote-threshold/4Q-after.png) | 36 | 385 | 382 | 384 | [37](out/quote-threshold/4Q-before.png) to 33 |
| [9-L](out/quote-threshold/9L-after.png) | 220 | 1,857 | 1,854 | 1,856 | 57 to 53 |
| [10-Q](out/quote-threshold/10Q-after.png) | 139 | 1,235 | 1,232 | 1,232 | 61 to 57 |
| [26-M](out/quote-threshold/26M-after.png) | 1,047 | 8,499 | 8,496 | 8,496 | 125 to 121 |
| [27-H](out/quote-threshold/27H-after.png) | 614 | 5,027 | 5,024 | 5,024 | 129 to 125 |
| [39-L](out/quote-threshold/39L-after.png) | 2,798 | 22,499 | 22,496 | 22,496 | [177](out/quote-threshold/39L-before.png) to 173 |

Grid entries give side lengths before the quiet zone. At 3-M this
saves 248 of 1,089 modules, or 22.77%. The [full table](out/quote-threshold/cases.csv)
also prices the longer plan at the next version. For targets 9
and 26 that step crosses a count-width boundary.

## Construction and price certificate

Remove the first two emoji and the first middle dot of the
[34-byte example](PERIOD_43.md). The 24-byte core has this spelling.

    26 Byte    D8 B7
    30 Hanzi   A1 A4
    29 Byte    A1 B1 A1 E8 A1 B1 A1 B1 A7 DA A1 B1
    22 Byte    A7 E8 A7 F6 A7 B3 D1 9F

The first word of the third segment also belongs to the second
with the same bytes. The move preserves every header and sends
a 16-bit body to 13 bits. Across the three width groups the
original core costs 289, 315 and 317. The optimal core costs
**286, 312 and 314**.

To check these minima independently, enumerate all factorizations
of the core using [the word tables](cuts.py). The strict grammar
has one, the expanded grammar two. None is implicit. The strict
path starts with D8 on 24. The extra path starts with D8 B7 on 26.
The [whole-segment calculation](kanji_cut.py) minimizes over every
partition and allowed assignment. Its strict prices are 528, 630
and 634. The other path wins in the expanded grammar at every width.

In the wide group prefix six digits 123456 at a cost of 38 bits.
Every capacity is a multiple of eight. Append enough UTF-8 prefix
bytes ahead of D8 B7 to put the original price one bit above
capacity in the narrow group and three above in each other
group. Each full block of four prefix bytes is U+1F600. The
remaining zero to three bytes are lower-case a. The only targets
below version 40 that cannot afford this core and prefix are the
eight in versions 1 and 2 and the two higher levels at version 3.

The prefix has forced bytes and cannot change the factorization
of the core. Every emoji forces Byte on 26. Its opening is shared
with D8 B7, while the strict path needs an extra opening of 24,
32 or 32 bits if there is at least one emoji. Lower-case a joins
either Byte neighbor. For the six digits the cheapest option is
Numeric with header and 20 body bits. Using only Byte costs 48
body bits, and moving any digits out of Numeric without eliminating
its header cannot help. Alphanumeric has higher body cost and
saves only one header bit. Thus adding this prefix retains the
same expanded winner and gives exact prices for both grammars.
The checker compares the first fitting version of each formula
with independent shortest paths at the applicable widths.

Run `python3 quote_threshold.py` after [setup](README.md) to
regenerate the [reader results](out/replay-quote-threshold.txt),
the CSV and the selected images. For [price checks](out/replay-quote-floor.txt)
alone use `python3 -c 'import quote_threshold as q; q.verify(False)'`.
