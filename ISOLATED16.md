# What it costs to remove only one Hanzi header

Take a minimum expanded plan at narrow widths in the [paired
grammar](README.md). Require declared ECI, no ASCII, a base spelling
with identical text and bytes, and an exceptional ECI 30 dot. Keep the
maximal [positive interval](ONSET.md) containing that dot, including
both boundary steps. Suppose this removes exactly 16 bits of segment
headers and declarations, the flag 3 case of [ADDITIONAL.md](ADDITIONAL.md).

**At least six Hanzi cells and one two-byte Byte word are omitted.
The full expanded plan needs at least two extra Byte bytes t. All
three bounds hold with equality on the same input.** The isolated
loss also adds at least 2,702 to the minimum pressure score.

## Structure at the cut

The removed header must be one Hanzi opening. Two headers cost at
least 24 bits and an isolated declaration costs 12. The declaration
for that Hanzi run must survive on a different mode of the same
assignment. Adjacent equal labels merge in a minimum. There is no
neutral segment, count overflow is impossible at these widths, and
a declared plan cannot put an implicit Hanzi segment before its
first ECI. Page 30 permits only Hanzi here. Thus the missing segment
is ordinary Hanzi on 29, abutting a retained Byte segment on 29.
Any additional complete segment at the same end would lose another
header. The missing segment lies at the outer end of the stream.

Write h₀ for its length. Encoding it in the adjacent Byte segment
preserves bytes, text, ECI and reader behavior and changes cost by
3h₀−16. Hence h₀ ≥ 6. Conversely the Byte word touching the missing
segment cannot itself be strict Hanzi. Moving it into that segment
would save at least three bits.

The retained endpoint in the Byte segment has a two-byte expanded
word y. Base words x for these characters have length one through
three. Crossing zero without alignment is impossible. At an aligned
cut the shorter word must be a proper prefix or suffix of the longer.
The full [catalogue check](isolated16.py) finds just five pairs.

| Base x | Expanded y |
|---|---|
| A1 | A1 A6, A1 AE or A1 B1 |
| E7 BC 82 | E7 BC |
| E4 BA A5 | BA A5 |

Every y here is strict Hanzi. Thus this word cannot be the one
touching the missing segment. At least one Byte word is omitted as
well. Both words use two bytes on 29, proving t ≥ 2.

## The pressure consequence

The cut on the missing side is aligned. Therefore the omitted
exterior there can be copied by the base as one declared Byte run
on 29, with at least seven non-ASCII words. For the upper bound G
on the narrow base minimum, use this run, a greedy Byte cover on
the retained words of a middle-width minimizer, and a separate
greedy cover of any opposite exterior. A boundary crossing at the
opposite end requires no splice there. Simply split the original
base words into runs at that scalar boundary. The chosen pieces
concatenate to exactly the original payload.

This alternative G still satisfies G ≥ 8 ceil(X/8). It saves at
least six run openings outside the retained path. Keep the original
middle-width minimizer for d and the width inequality. Only G has
changed in the [pressure derivation](PRESSURE.md). There is no need
to assume the original exterior base words were encoded on 29.
The retained interval costs at least 5,642. The additional terms are

    50 × 16 + 24 × 6 + 174 × 1 + 264 × 6 = 2,702.

Consequently 50Y − 11 × 8 ceil(X/8) − 24X + 18Z ≥ 8,344 for this
case. The current profile searches have less than 1,848 spare points
above 5,642. The QR_ISOLATED16 test discards all no-ASCII flag 3
profiles there. It leaves the cases with ASCII unchanged. This
argument concerns minimum plans. The bound on the whole score may
have slack even when the three local counts are sharp.

## Replay and equality

Run `python3 isolated16.py` in the [replay environment](README.md).
It counts 148 affected rows at M 546, 167 at Q 446 and 119 at L 657
in the tight lists. To replay an individual relaxed contact, run
`python3 expanded_prices.py --case M 546 --tight --rows 249 249`.
This row has zero t and loses only the 16-bit opening. The checker
now needs zero visits in both orientations.

Prepend six U+3000 spaces to `Ё‘Ўˇ·”¤§¤Гø`. The raw bytes are
six A1 A1 pairs followed by `A7 A7 A1 AE A1 B7 A1 A4 A1 B1 A4 A7 A4 C3 B8`.
The unique strict word factorization aligns after the six spaces
and Ё. The expanded minimum starts with six Hanzi cells, then Byte
A7 A7 A1 AE on the same page. A7 A7 cannot be strict Hanzi. The
retained interval begins at A1 AE and runs to the end. With only
five spaces the minimizing plan absorbs them into Byte.

| Spaces | Base bits | Expanded bits | M versions | Q versions | H versions |
|---:|---:|---:|---|---|---|
| 5 | 416 | 342 | 4 → 3 | 5 → 4 | 6 → 5 |
| 6 | 430 | 356 | 4 → 4 | 5 → 4 | 6 → 5 |

The [projection](PROJECTION.md) checks the expanded minima and both
readers check the symbols. These are fixed-input results. No priority
claim is made.
