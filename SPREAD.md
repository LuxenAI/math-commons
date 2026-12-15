# Exact price by the difference between byte and character counts

Use [declared paired QR Model 2 encodings](PAIRED.md). Require the
two pinned readers to end at least one corresponding Unicode
scalar at different byte offsets. Both must return the same
Unicode text and correction level, and C++ must return the prescribed
bytes. Use the clean alphabet and declaration rules of the
[boundary proof](QUEUE_MEET.md). Count Unicode scalars, including
one for each supplementary character.

Let n be the raw byte count, m the scalar count, K = n − m, and
Y the number of data bits before terminator and padding. Then

    30 ≤ K ≤ 3m − 69.

Both inequalities are sharp. In particular, at 33 scalars the
only possible length is 63 bytes. At 34 scalars, the range is
64 to 67 bytes inclusive. Each length is possible given capacity.

## Exact minimum at fixed K

Put d = K − 30. Minimize over inputs with this K. The least Y is

    A + min(16d, B + 8(d + ceil(d/3))).

| Model 2 versions | A | Byte header B |
|---|---:|---:|
| 1–9 | 1,094 | 12 |
| 10–26 | 1,168 | 20 |
| 27–40 | 1,218 | 20 |

The fewest scalars possible at fixed K is 33 + ceil(d/3).
If we also insist on that minimum, the same price holds for
d = 0 and 1. For d ≥ 2 always use the second term. For instance,
at K = 32 and narrow widths, [35 scalars](out/spread/9-L-k32.png)
need 1,126 bits while the [34-scalar minimum](out/spread/9-L-k32-shortest.png)
needs 1,130 bits.

Compare the appropriate price with capacity. When it fits, so do
the count fields. These are minima for a specified mechanism over
different inputs. An aligned encoding of any one input may be
cheaper. Historical priority is unverified.

## Construction

Start at the [63-byte example](boundary_example.py). As in the
[length proof](LENGTH_PRICE.md), extend the first Shift JIS Byte
run with d copies of E1 A1, each adding one 癸 and 16 bits while
keeping the same reader offset. This gives the first term.

For the second term keep the final assignment 26 and add one UTF-8
Byte run with floor(d/3) copies of 𠀀, followed by nothing, π or 漢
for residual 0, 1 or 2 respectively. This uses the minimum possible
number of extra scalars. For any larger desired scalar count, one
can add digits. These constructions realize all integer length pairs
allowed by the inequalities if capacity is sufficient.

## Two additive charges

Choose the first divergent interval between joint alignments. The
[queue decomposition](QUEUE_MEET.md) forces the opening ” on 15
and one of two terminal triples on 26. Count the opening declaration
once, even if paid previously. The [payload theorem](PAYLOAD_FLOOR.md)
forces at least 30 native cells. Each gives K one unit and all
other words contribute nonnegative amounts. This proves K ≥ 30.

Use the following charges on a JS word of length l in bytes.
Include three times every declaration and header in W.

| Word | Contribution to D = 4m − n | Body contribution to W = 3Y − 32K |
|---|---:|---:|
| Native | 2 | 7 |
| Byte | 4 − l | 32 − 8l |
| Numeric or Alphanumeric | 3 | at least 9 |

All entries are nonnegative. A packed segment contributes at
least nine per character to W even after rounding. Write
W₀ = 3A − 960. The UTF-8 construction for d > 0 has W equal
to W₀ + 3B plus 0, 16 or 8 according to d modulo three. Thus
it suffices to exclude any cheaper price below W₀ + 3B + 16.

### A lead of two or more completed characters

Use the [audited ordered queues](MULTI_LEAD.md), their 1,203,932
transitions, and the same flag and dominance rules. Synthetic
rotations inside the interval involve BMP characters. There the
longest Byte spelling has three bytes and a packed spelling has
one. Charge 1 for D or 8 for W. The only retained Byte changes
are shifted words on 20 with one or two bytes. Their lengths
are exact. Native identities are retained. A skipped singleton
rotation has nonnegative charge and leaves the queue unchanged.

| Charge | Forward F | Reverse R | Restart H | Lower bound |
|---|---:|---:|---:|---:|
| D | 29 | 41 | 0 | 72 |
| W, narrow | 1,120 | 1,336 | 84 | 2,374 |
| W, middle | 1,235 | 1,479 | 96 | 2,620 |
| W, wide | 1,300 | 1,564 | 96 | 2,770 |

For W a restart costs at most three times a declaration and
the largest mode header. Use additive lower charges for packed
bodies throughout. Cut after the first word taking the forward
total over F. At total ≤ F + R + 1 − H, the restarted suffix
costs at most R. If the crossing is inside the terminal triple
or never occurs, cut before that triple. Its seed fits R.
The first word fits F. Search all contacts including one extra
forward transition, as in the [price proof](FIRST_VERSION.md).
The searches meet only without the required flag. This yields
F + R + 2 − H in each row. The three W bounds equal W₀ + 3B + 16.

### At most one completed character ahead

Use the [one-lead transitions](earliest_dp.py) including incomplete
C++ prefixes. Packed moves are impossible inside this interval.
Dijkstra's algorithm with charge D returns 69. Exterior words
cannot reduce it. Hence K ≤ 3m − 69. Appending only four-byte
UTF-8 scalars reaches equality for every m ≥ 33 given capacity.

For W, keep the assignment and data mode alongside both queue
components. Compute the least charge to each state and the minimum
remaining charge to alignment. Discard any state over the ceiling
after including the remaining charge. Now also keep K and m,
minimizing W at fixed state and lengths. The exact list through
the ceiling, in excess of W₀, is

| K | m | Narrow | Middle or wide |
|---:|---:|---:|---:|
| 30 | 33 | 0 | 0 |
| 31 | 34 | 16 | 16 |
| 32 | 34 | 44 | 68 |
| 32 | 35 | 32 | 32 |
| 33 | 36 | 48 | 48 |
| 34 | 35 | 52 | 76 |
| 34 | 37 | above ceiling | 64 |

These entries give the lower bounds directly if the exterior
adds no difference. For minimum m an exterior with no difference
cannot add any words, since the interior already satisfies D ≥ 69.

### Restoring the exterior

The interval starts with Hanzi on 15 and ends with Hanzi on 26.
Neither can share a header with aligned native words outside.
The two bytes on 15 give two characters. The checker excludes all
13,989 native labels as aligned copies on 26. Another divergent
interval must start on 15. Hence any exterior native word costs
at least one further declaration and header plus seven in W.
This exceeds 3B + 16 at every width.

An exterior increase e > 0 in K therefore requires a Byte segment.
At least ceil(e/3) Byte scalars and e + ceil(e/3) Byte bytes
are needed. They add at least

    3B + 8(3 ceil(e/3) − e)

to W. Packed words cannot reduce this. Adding the expression to
each table row gives at least the UTF-8 construction's W at the
combined K. The [checker](spread.py) verifies the three residues
of e for every row. This proves both prices.

## Capacity tests

At each of the 160 version and level pairs the checker finds
the largest K fitting the formula, or proves no divergent
encoding fits. The next integer exceeds capacity. All 127
attainable maxima pass both pinned readers on the rendered symbols.
In 126 cases the price at the smallest possible scalar count
fits too. The exception is [10-Q](out/spread/10-Q.png). Its
maximum K = 34 fits exactly at **37 scalars, 71 bytes, 1,232 bits**.
At 35 scalars it needs 1,236 bits. At 36 scalars the table
excludes a standalone interval and any positive exterior increase
requires at least 76 above W₀. Even an exterior adding no
difference cannot rescue the 35-scalar price. Thus the extra two
scalars are necessary at this capacity.

| QR | K | Scalars | Bytes | Bits | Spare |
|---|---:|---:|---:|---:|---:|
| [40-L](out/spread/40-L.png) | 2,130 | 733 | 2,863 | 23,638 | 10 |
| [40-M](out/spread/40-M.png) | 1,664 | 578 | 2,242 | 18,670 | 2 |
| [40-Q](out/spread/40-Q.png) | 1,163 | 411 | 1,574 | 13,326 | 2 |
| [40-H](out/spread/40-H.png) | 870 | 313 | 1,183 | 10,198 | 10 |

After [setup](README.md) and the queue and payload checks, run
`PYTHONPATH=.deps:. python3 -B spread.py`. See the
[replay](out/replay-spread.txt) and [full table](out/spread.csv).
