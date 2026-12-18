# A shortest input at the optimal H price

At correction H with 39 more raw bytes than Unicode scalars,
a two-version reduction at the [minimum paired price](GAP_H.md)
of 4,765 bits needs at least **499 scalars and 538 bytes**.
The [expanded symbol](out/gap-h-short/previous.png) uses 5,025
bits in version 28. The [paired symbol](out/gap-h-short/paired.png)
uses version 26. Both pinned readers recovered the same text,
and C++ recovered the complete prescribed bytes. This length
bound fixes the paired price. There is no priority claim.

## Interior prices

Use the assumptions of [the two-version proof](GAP_TWO.md).
Write X for the expanded price at wide widths and Y for the
paired price at middle widths. Here X ≥ 5,025 and Y = 4,765.
By [the price proof](GAP_H.md) the one disagreement interval
uses all 39 units of excess. Its opening declaration on 15 must
already have been paid in the prefix, since without that credit
the weighted score 47X − 49Y could not exceed 2,090 + 112.
The suffix needs no new declaration. Let x be the cost of the
normalized aligned copy of the interval, y its paired price
including the opening declaration and d = x − y.

The maximum exterior contribution is 676, leaving

    47x − 49y ≥ 47·5,025 − 49·4,765 − 676 = 2,014.

The [checker](gap_h_short.py) builds the normalized graph from
[the savings proof](GAP_SAVINGS.md) with total excess 39. A
vertex stores accumulated excess, paired state and normalized
copy vector. Assign the edge score 47 dx − 49 dy. For each
terminal impose the minimum desired score. Propagate that
threshold backwards, taking the minimum over outgoing edges
of the successor threshold minus the edge score. The checker
verifies every resulting inequality. A prefix below its
threshold cannot finish at the required score.

Now search forwards in increasing scalar count, retaining both
prices separately at each vertex. At equal vertex and prices the
first visit is shortest and allows all the same continuations.
The replay uses a looser cutoff of 1,867. It finds 38 terminal
price pairs, all beginning with ” on A1 B1 followed by ± on B1.
The first symbol has aligned Hanzi options on 29 and 30. Its
neighbor has neither assignment, so we can choose 29 without
increasing the price. At the other end 亥 on BA A5 has only
assignment 29 and its neighbor 比 on 94 E4 lacks 29. Both
endpoints are isolated Hanzi words or Byte words. Each endpoint
can be copied as Byte on 29 for at most three additional wide
bits. This matters for packed runs adjacent to the interval.

## Counting exterior segments

Normalize each packed stretch as in the price proof. Move
declarations used only for packed ASCII to the next required
word, coalesce equal modes and absorb short Numeric runs into
Alphanumeric. A strict middle-price improvement is impossible
at the paired minimum. Let P count packed segments, T maximal
packed stretches and B Byte segments across the two exteriors.
All exterior words use just one byte. Put

    R = 4,765 − y − 47P + 56.

Each packed header grows by two bits. The prefix declaration
credit saves twelve paired bits, so

    260 ≤ X − Y ≤ d + 12 + 2P.

Before any special wide-only folds, an ordinary mixed stretch
alternates Numeric and Alphanumeric. Take its endpoint Numeric
runs to have nine digits, its internal Numeric runs seventeen,
and its Alphanumeric runs one character. If p is the number
of segments and a the number of Alphanumeric ends, these choices
cost 47p − 28 + a middle bits and use 9p − 8 scalars.
A pure Alphanumeric stretch counts as two such ends, so the
same formula holds. A pure Numeric stretch starts at no less
than the baseline 19 bits and one scalar.

The weighted score has at most 76 units to spare. As in the
price proof, folding an eight-digit endpoint or a sixteen-digit
internal run only on the wide side costs at least 41 units of
this allowance. Folding a fifteen-digit internal run saves
two wide bits and costs at least 80 units. Thus at most one
short run is possible, lowering the middle baseline by at most
three bits. Since T ≤ B + 2 and each Byte costs at least 28,
and at least one actual declaration covers the credit, R ≥ −3.
For every surviving interior price the checker finds d even.
At the smallest P allowed by the gain inequality it finds
R + 3 < 47, excluding even one additional packed header.
Therefore P is forced, with equality in the gain inequality.
No wide-side price improvement is possible. The short runs
are all excluded and R ≥ 0.

| d | y | Least interior scalars | P | R |
|---:|---:|---:|---:|---:|
| 108 | 1,493 | 43 | 70 | 38 |
| 108 | 1,501 | 44 | 70 | 30 |
| 108 | 1,509 | 45 | 70 | 22 |
| 108 | 1,517 | 46 | 70 | 14 |
| 108 | 1,525 | 47 | 70 | 6 |
| 110 | 1,563 | 44 | 69 | 15 |
| 110 | 1,571 | 45 | 69 | 7 |

## Endpoints and slack

Let J count pure Numeric stretches and A the total number of
Alphanumeric ends. A packed endpoint is guarded if it touches
either a Byte segment or the interval. At most two ends are
unguarded, at the beginning and end of the entire input.
Every pure Numeric stretch touches a guard on at least one
side. One to three digits would cost less as Byte even with
the three-bit conversion above. Thus it needs at least four
digits, giving at least 30 middle bits, or 11 above baseline.

A guarded Alphanumeric endpoint similarly needs at least six
characters. Against the one-letter baseline this adds at least
five scalars and 27 middle bits. Let H count distinct guarded
Alphanumeric segments at the ends of stretches. A pure stretch
with both ends guarded pays this increment only once. Thus
A ≤ 2 + 2H and at least F = max(0,A − 2H) ends at the extremes
of the input are Alphanumeric.

At most 4 − F pure Numeric stretches can meet the four endpoints
of the two exterior regions. Any other pure Numeric stretch is
between two Byte segments. With four to eight digits, joining
both Bytes and encoding the digits as Byte would save at least
one wide bit if their assignments agreed or the left was
unmarked ASCII. Hence they require distinct assignments with
at least one intervening declaration. These declarations are
distinct across stretches. None is the first prefix declaration
since its left Byte is already declared, or the stretch is in
the suffix. With nine or more digits the Numeric body itself
pays at least 16 more bits than at four digits. In both cases
we may charge twelve additional units of R.

Summing, and writing n for the least interior count, gives

    R ≥ A + 11J + 27H + 12 max(0,J + F − 4),
    scalars ≥ n + 9P − 7T − 2 + 3J + 5H.

The second inequality uses B ≥ T − 2. Also P − 3T + A + 2J
equals twice the number of internal Numeric runs. Enumerating
these integer constraints leaves just one profile below 499.
It has 498 scalars, the 44-scalar interior at y = 1,563,
P = 69, T = 24, J = A = 1 and H = 0. Equality in the length
inequality forces 22 single-byte segments, one four-digit
stretch and all other lengths exactly at baseline. They spend
12 units of R, but R is 15. Every additional declaration costs
twelve, so the remaining three bits cannot occur.

## Attainment

Let D be nine zeros and G be D followed by A and D. The
[499-scalar plan](out/gap-h-short/paired.txt) starts with A, D,
lowercase a, ten copies of G separated by lowercase a, Ą on
C0, and five zeros. Then comes the 44-scalar interval, followed
by twelve copies of G separated by lowercase a. Changing the
four-digit stretch above to five digits spends exactly three
additional bits.

For independent checks, remove the ASCII around Ą and the
interval. This marked part costs 1,713 wide expanded bits
and 1,591 middle paired bits by the [cut](cuts.py) and
[two-position](TRANSFER_FLOOR.md) checks. The three removed
ASCII stretches cost at least 3,312 and 3,174 respectively,
even allowing free Byte headers at their inside boundaries.
Every ASCII word has its literal byte and none of the boundaries
can share a packed run. The full optimizers and both rendered
images confirm the totals.

Run `PYTHONPATH=.deps:. python3 -B -u gap_h_short.py` with
the pinned readers. See the [replay](out/replay-gap-h-short.txt).
