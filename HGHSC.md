# A forced change of mode twice on ECI 29

Consider the [paired QR Model 2 comparison](README.md) in the
single-price [version 10 search](EXPANDED_PRICES.md). Keep the
text, complete payload bytes and correction level fixed. Use a
forward positive interval through the shared Hanzi dot.

With **108 opening bits, all openings present, positive Byte excess
and a forced single-byte page**, the only possible order is

    ordinary Hanzi, Byte on 29, ordinary Hanzi, shared Hanzi, single-byte Byte.

Write this as H G H S C. Each H segment in a minimum narrow plan
has at least six cells, and neither edge of G can be written as
ordinary Hanzi. This restricts a family of plans. It makes no
claim about priority or the unrestricted minimum.

## Identifying the full counts

Use the [single-price driver](expanded_prices.py) at narrow price
Y. Let h, b, t, a be the row ceilings on native cells, non-ASCII
Byte words, their excess over one byte each, and ASCII scalars.
Require flag zero, more than one retained native cell required,
a ≤ 1 and

    Y = 108 + 13h + 8(b+t+a).

By [the grouping rules](additional.py), losing at least 24 bits
sets the required native count to one. A missing Hanzi header
alone sets flag three, except for a possible neutral separator
between equal labels. A single ASCII scalar in a neutral segment
costs 18 or 19 bits. Neither is divisible by eight, so even that
separator is impossible. Losing 12 bits would require an ASCII
price congruent to four modulo eight. None of 0, 8, 18 and 19
works. Thus every opening is present and the only possible ASCII
is Byte ASCII. Flag-zero dominance preserves h. Since it can
only increase b, t and a and their sum is fixed by Y, all three
counts are exact for the whole spelling.

## Reading the shape

Let D < 20 bound strict non-native excess and U bound greedy joins,
as in [the pressure proof](PRESSURE.md). Require

    0 < t,     2t + 2 floor(D/2) + U + 1 < b < 87.

The [label enumeration](short_labels.py) leaves eleven forward
patterns. Each permits at most one Shift JIS Byte segment and no
unmarked prefix. Without C, the only singletons are halfwidth kana.
By the [halfwidth calculation](TERMINAL_PRICE.md), at most t
multibyte words and floor(D/2) changed kana split the unchanged
kana into at most t + floor(D/2) + 1 runs. Counting at most U
additional unchanged kana in those runs contradicts the strict
lower inequality for b. ASCII is ignored by the greedy join count.

The four shapes containing C are H G H S C, H S C H, H S H C and
S H S C. Only H G H S C permits positive t. All the G words
are inside the interval and each consumes one unit of t. A first
ASCII rotation within the interval is impossible because the
initial lead and every emitted non-ASCII word have high bytes.
Every H word is a G alternative with identical bytes. Replacing
an H segment of n cells by extending G saves 16−3n bits, positive
through five cells. Conversely moving a native-compatible G edge
into its H neighbor saves at least three bits. The narrow count
limits suffice since Y ≤ 664 in the application and even a merged
Byte segment cannot exceed 83 bytes.

## Applying the test

The cumulative opening counts are 28, 40, 56, 84 and 108. During
the first two groups at least seven cells remain for the second H
and S. Entering G also requires that the first H can reach six
cells, counting all permitted omitted cells. The first and last G
words are recognized by used t equal to one or the full t. Compare
cached states only at equal used t, in addition to the existing
conditions including equal used native cells.

Reserve three d on C by [the pass argument](ROUND_PRICE.md).
The singleton ending must align since any remaining singletons
cannot recover from a negative lead. Before the dot, apply the
same known-byte B7 check as for [ordinary and Byte pairs](GB_MARK.md),
allowing the remaining native cells plus all unused G words.

The [checker](hghsc.py) verifies the shape inventory, the ECI 29
alternatives and the 41 guarded rows at 664-L. Its [replay](out/replay-hghsc.txt)
uses the same catalogue as the interval search. Enable QR_HGHSC
alongside QR_GBMARK and QR_REVERSE82 set to the tested price. Run
`PYTHONPATH=.deps:. python3 -B hghsc.py` after setup. Run
`python3 expanded_prices.py --case L 664 --tight --rows 198 198`
for the second no-ASCII case below.

| L664 row | Earlier forward visits | With the shape test |
|---:|---:|---:|
| 192 | 82,904,745 | 200,686 |
| 193 | 18,287,440 | 56,235 |
| 198 | 391,562,987 | 380,338 |
| 199 | 20,858,954 | 55,775 |
| 200 | 58,096,516 | 120,656 |
| 201 | 3,633,303 | 20,123 |

These are search visit counts for fixed profiles. All six intervals
were excluded before and after enabling the test.
