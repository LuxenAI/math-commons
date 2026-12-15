# Shortest H inputs for every attainable price at K = 39

A two-version reduction at H with exactly 39 more raw bytes than
Unicode scalars requires **at least 489 scalars and 528 bytes**.
Requiring even one spare bit raises the minimum to 490 scalars.

| Paired bits | Spare | Least scalars | Least bytes | Expanded 28-H | Paired 26-H |
|---:|---:|---:|---:|---|---|
| 4,765 | 3 | 499 | 538 | [PNG](out/gap-h-short/previous.png) | [PNG](out/gap-h-short/paired.png) |
| 4,766 | 2 | 498 | 537 | [PNG](out/gap-h-length/4766-previous.png) | [PNG](out/gap-h-length/4766-paired.png) |
| 4,767 | 1 | 490 | 529 | [PNG](out/gap-h-length/4767-previous.png) | [PNG](out/gap-h-length/4767-paired.png) |
| 4,768 | 0 | 489 | 528 | [PNG](out/gap-h-length/4768-previous.png) | [PNG](out/gap-h-length/4768-paired.png) |

Each row has a different input. Within each row the text, raw
bytes and correction level are fixed. Y denotes the minimum paired price for the input, so a
strict middle-price improvement during normalization is impossible.
All four expanded prices
are 5,025 bits. Both pinned readers recovered the intended text
and the C++ reader also recovered the prescribed bytes. The
results use the grammars and assumptions of the [two-version
bound](GAP_TWO.md). Historical priority is unverified.

## Two allowances

By the [price bound](GAP_H.md) we need X ≥ 5,025 and
4,765 ≤ Y ≤ 4,768. Use the [interior and exterior
counts](GAP_H_SHORT.md). For each Y the checker keeps all
interior pairs (x,y) with

    47x − 49y ≥ 47·5,025 − 49Y − 676.

There are 38 across all four prices. Each requires all 39 units
of excess in the interior and the declaration credit in the
prefix. Let n be the shortest interior length at these prices.
The exterior consists of Byte segments and T maximal stretches
of P packed segments in total. Define

    L = x − y + 12 + 2P − (5,025 − Y),
    R = Y − y − 47P + 56.

L bounds how many wide bits we may save by improving the
aligned copy. R is the middle price left after the reference
packed lengths, T − 2 single-byte segments, and a declaration
that cancels the opening credit. The reference lengths are
one per Alphanumeric segment, nine per mixed Numeric endpoint,
seventeen per internal Numeric run and a nominal one per pure
Numeric stretch. The pure Numeric reference price is only
19 bits.

After normalization only the following mixed runs may fall
short of their reference lengths. The [wide
absorptions](GAP_H.md) add even if two runs share an
Alphanumeric neighbor.

| Digits | Position | Scalars below reference | Middle bits saved | Wide improvement at least |
|---:|---|---:|---:|---:|
| 8 | end | 1 | 3 | 1 |
| 16 | inside | 1 | 3 | 1 |
| 15 | inside | 2 | 7 | 2 |

Thus L ≥ 0 and R + 4L ≥ 0. Raising P by one decreases R + 4L
by 39. The [checker](gap_h_length.py) starts at the least P
giving L ≥ 0 and runs through the last possible P. It verifies
that L ≤ 5 in every remaining case.

## Short runs and guards

A guard is a Byte segment or the end of the disagreement
interval. At either end we can switch the aligned Hanzi to
Byte for three wide bits. Every pure Numeric stretch has a
guard and must contain at least three digits. With one or two,
moving into the guard would save more than five wide bits.
With three it saves at least one. Charge four digits as the
baseline, adding three scalars and eleven middle bits to the
nominal reference. Three digits save one scalar and four
middle bits against this baseline. Their absorption combines
with all the mixed folds above. Two pure stretches touching
the same Byte can extend it at both ends.

Let J count pure Numeric stretches. Let A count Alphanumeric
ends and H the distinct guarded Alphanumeric segments there.
A ≤ 2 + 2H since only the two text ends are free. Every such
guarded segment needs at least four characters, since three
would save at least seven wide bits on absorption. When L ≤ 1
it needs six, since even five save at least two bits. Over
one letter, the required increases (bits b, scalars c) are
(16,3) or, for L ≤ 1, (27,5).

When L ≤ 1 at least U = max(0, J + max(0,A − 2H) − 4)
pure Numeric stretches are between two Bytes. At seven or
fewer digits, joining both Bytes through the digits saves
at least six wide bits if the assignments agree or the left
is undeclared ASCII. Hence each such stretch requires an
intervening declaration distinct from the first prefix
declaration. At eight or more digits the body itself costs
at least thirteen more middle bits than at four. Either way
charge twelve extra bits. For L > 1 use U = 0.

The necessary inequalities are therefore

    R + 4L ≥ A + 11J + bH + 12U,
    length ≥ n + 9P − 7T − 2 + 3J + cH − L.

As before, P − 3T + A + 2J is twice the number of internal
Numeric runs. The checker enumerates these integer constraints
for lengths below the claimed minima. It finds nine profiles,
all with H = 0, no internal Numeric runs and L ≤ 1.

## Closing the last two scalars

The nine profiles have at most two spare scalars below their
respective targets. Allow no short run or, if L = 1, one
eight-digit mixed end or one pure three-digit run. Relative
to the four-digit pure baseline, the combined rebate is then
zero, three or four bits. The latter two choices free one
scalar. Every pure stretch still has at most six digits, so
all U charges must be declarations.

Subtract A + 11J + 12U from R and add the chosen rebate.
The balance must be spent on additional declarations, each
costing twelve bits, and at most two added scalars. One added
scalar can cost zero in a longer interior at the same prices,
three or four as a digit, five to extend a single Alphanumeric
letter, eight in a Byte segment, or 28 in a new Byte segment.
A second letter extension may cost six. The check allows all
these choices regardless of compatibility.

For instance the 486-scalar profile at 4,768 bits has
R = 65, A = 0, J = 5 and U = 1. With no short run the
balance is −2. With one it is one or two, impossible with
these increments. The [log](out/replay-gap-h-length.txt)
lists all nine rejected profiles.

## Constructions and checks

The three new examples use the same 44-scalar interval as
the [499-scalar construction](GAP_H_SHORT.md) or its
45-scalar neighbor. The [shortest plan](out/gap-h-length/4768-paired.txt)
uses 68 packed segments and three four-digit stretches.
One group starts with eight digits and two groups contain
AA. The eight-digit run saves a scalar while consuming
the single allowed bit of wide improvement.

For each example the checker prices Ą and the interval
independently by [cuts](cuts.py) and the [reader block
search](TRANSFER_FLOOR.md). Extra forced alternations
between Ą on C0 and € on 80 each cost twelve declaration
bits and 28 Byte bits. The ASCII stretches are priced by
every partition, allowing free Byte headers at the inside
boundaries. The suffix uses literal ASCII and the checker
excludes C++ words crossing into it.

The 4,766-bit row ends with just three zeros. The block
search includes them to verify 26 extra paired bits. In
the expanded copy a new packed segment needs at least
28 bits for three digits. Continuing a Byte segment needs
24 body bits but also forces the last 亥 to be Byte on 29.
The unique aligned factorization ends in 比 on 20 then
亥 on 29, so the latter could otherwise use isolated Hanzi
and save three bits. This gives 27 extra expanded bits.
Full optimization and image replay confirm every total.

Run `PYTHONPATH=.deps:. python3 -B -u gap_h_length.py` after
[setup](README.md). For the first row also run
`PYTHONPATH=.deps:. python3 -B -u gap_h_short.py`.
