# A sharp lower bound on the price increase at version 10

Keep the text and full raw byte sequence fixed. Let X and Z be the
minimum base prices at narrow and middle widths with count limits
relaxed, as in [BRIDGE.md](BRIDGE.md). Choose any base spelling
attaining Z. Its assignment of bytes to scalars matters.

Delete ASCII for counting runs. For each remaining scalar, form the
set of allowed Byte assignments giving exactly its chosen bytes. Let
R be the fewest consecutive runs with a common assignment in each run.
Let U count the two-byte words eligible for either strict native mode.
Then

    Z − X ≥ 8R − 6U.

Greedily take the longest valid prefix at each step. This minimizes
the number of runs because deleting an initial part of a valid run
preserves validity. The sets are nonempty even on native words, by the
strict base tables. This is just a partition for counting. No decoder
guess has to work on a newly merged segment.

To prove the inequality, count B Byte and D native segments in the
chosen plan. Each covers at most one run in a possible partition after
ASCII is dropped. Even an implicitly decoded segment has a common Byte
assignment for its words. Thus B+D ≥ R. Each native segment has at
least one eligible scalar, so D ≤ U. Copy the plan verbatim at narrow
widths, retaining every mode, declaration and implicit segment. The
saving is eight bits per Byte header and two per native or neutral
header. The optimum at narrow widths does at least as well. Hence

    Z − X ≥ 8B + 2D = 8(B+D) − 6D ≥ 8R − 6U.

The argument also gives a bound when only some factorization is
known. Minimize the right side over all allowed base factorizations.
Using just an arbitrary factorization in place of the Z optimizer
would be unjustified.

## Equality

Take n copies of U+99C5 followed by U+0637 per pair, with raw bytes
`89 77 D8` per pair. The only matching words have assignments 20 and
24 respectively. Their boundaries are forced, and every position
requires a page change. The Kanji costs 37 and 39 bits, and the Byte
word costs 32 and 40. Thus X = 69n, Z = 79n, R = 2n and U = n.
The bound gives exactly 10n. For n = 12 at H, X = 828 exceeds the
version 9 capacity of 800, and Z = 948 fits version 10. Both pinned
readers check the rendered example. Replacing each Kanji by U+05D0
with byte E0 makes every scalar Byte-only, alternating pages 10 and
24. This gives equality with U = 0 and 16n bits of overhead. The two
families show sharpness of both coefficients.

## Application at the version boundary

For the profiles in [NARROW_L.md](NARROW_L.md), R = b+h−u and
U = h+t−d. With x one above version 9 capacity and z equal to version
10 capacity, discard a profile whenever 8R−6U > z−x. For instance,
a 337-bit H profile has J = 104, h = 5, b = 20, t = u = 1, d = 4
and no ASCII. Its 24 runs and two eligible cells would force at least
180 extra bits, but only 175 are available. This rules it out without
requiring an exhaustive search of the actual bytes.

## Extending the finite proof

Start with the price floors from [NARROW_MORE.md](NARROW_MORE.md) and
[NARROW_HIGH.md](NARROW_HIGH.md). The new tests in `widths.py` check
the following additional bands. Each comparison preserves both text
and bytes, and fixes one error-correction level.

| Level | Y tested | Maximum spare score | Byte/native profiles | Excluded by width | Allow one omitted header |
|---|---:|---:|---:|---:|---:|
| M | 525–527 | 740 | 2,732 | 238 | 61 |
| Q | 423–425 | 712 | 2,410 | 194 | 49 |
| H | 336–339 | 764 | 3,625 | 1,241 | 65 |

The copyable and implicit branches fail even at the top of each band.
For the declared incompatible branch the [neutral calculation](NEUTRAL_L.md)
still applies. Only one such segment can occur, it must contain all
ASCII, and the enumeration finds only Numeric candidates. Digit
repricing excludes all 73 at M and 16 at Q. At H it rules out 16 of 32.
The other 16 require R = 23 and U at most one. Even 8×23−6 = 178
exceeds 175, so none fit.

For the remaining profiles use the accounting of [NARROW_L.md](NARROW_L.md).
The maximum slack is below 792, the cost of three exterior joins. An
omitted header must cost 12 bits, because even 16×50 is too expensive.
Whenever the spare score s covers 600 and J−12 ≥ 76, run a separate
full search with J−12 retained bits and at least

    max(1, h − floor((s−600)/24))

retained native cells. This branch allows every terminal page and
uses no exact endpoint filter. An initial native segment at retained
price 100 is impossible by the same retained header count as before.
The full J case is always tested separately.

Apply the [header classification](NARROW_MORE.md) at full J. Every
profile still has b > t. For M and Q at J = 76 we can force a declared
singleton exit C when b > 2t+d+u. If C is absent, the first Byte group
uses at least one excess unit, leaving at most t−1 multibyte Shift JIS
words. If there are m changed kana, 2m ≤ d. Identical kana number at
most t−1+m+1+u by runs on the same assignment. Adding at most t
multibyte words in all and the m changed kana gives the claim.

* Use the [pair lemma](PAIR_L.md) on forced singleton exits and
  `GBStart` on the corresponding 80- and 92-bit cases as before.
* At J = 76, or J = 88 with C forced, the four-cell prefix check is
  available when 4 ≤ h ≤ 31 and a ≤ 2. The forward budget on t+u is
  11. The reverse check covers 10 at M and Q and 9 at H. Above the
  reverse budget we use this test only if the reverse pair bound
  excludes the profile outright. The prefix checks found at most
  three cells in a marked shared segment.
* Search all other intervals in both directions. The [endpoint
  refinement](NARROW_HIGH.md) also works at J = 104 on the full-price
  branch. If the first segment is native, there are zero omitted Byte
  words at that end, so the bound by t−e is still valid. Require all
  h native cells in the interval only when both ends are known Byte,
  including starts on 26 or 28 and singleton endings. The cache keeps
  starts on distinct pages separate in the refinement. Exact b and t
  are required for profile dominance here as at J = 100.

For example, a 339-bit candidate has seven native cells, 17 Byte
scalars and one excess Byte unit. A retained interval beginning on 26
and ending on 22 reached alignment with four native cells and 14 Byte
scalars, with all its excess and joins used. Neither the other three
native cells nor three more Byte scalars could fit at the endpoints.

## Reproduction

Run `python3 widths.py` following the earlier proofs in README.md.
It checks both equality families at 12 lengths, ten version-10 examples
and the arithmetic and byte searches. The compiled replay uses 49 GB
cases and 121 other patterns at M, 15 and 228 at Q, and 32 and 351 at
H. The H test rechecked ten potential solutions with exact endpoints.
These results concern the encoder classes defined here. Priority
relative to the literature has not been verified.
