# The first saving requires 38 more bytes than Unicode scalars

Write K for the length of the raw payload in bytes minus the number
of Unicode scalars. A supplementary character counts once. Under the
[declared paired model](PAIRED.md), a shorter bit stream than the
[expanded optimizer](optimize.py) requires **K ≥ 38**. The same
lower bound is sharp for a smaller QR grid at **every** possible
destination version and level. There are 117 such destinations.

In each comparison both readers must return the same fixed Unicode
text and correction level. The C++ reader must recover the prescribed
raw bytes. Use the [queue proof's assumptions](QUEUE_MEET.md), all
five modes, clean scalars excluding U+FEFF and U+FFFD, and arbitrary
reader leads. X is the minimum expanded price, Y the price of a
declared paired solution, both in bits before terminator and padding.
These are grammar prices with the [pinned readers](README.md).
Compatibility with other readers and historical priority are open.

## Largest possible X − Y at each count width

| K | Versions 1–9 | 10–26 | 27–40 |
|---:|---:|---:|---:|
| 38 | 32 | 32 | 20 |
| 39 | 70 | 74 | 64 |
| 40 | 94 | 100 | 92 |
| 41 | 123 | 132 | 126 |
| 42 | 147 | 158 | 154 |
| 43 | 176 | 190 | 188 |
| 44 | 200 | 216 | 216 |

All 21 maxima have matching examples. At K = 44 the
[expanded](out/gap-savings/gap44-v15-previous.png) and
[paired](out/gap-savings/gap44-v15-paired.png) middle-width plans
use 1,933 and 1,717 bits on 49 scalars and 93 bytes. Each example
was emitted at a common version for a direct price comparison.
The [replay](out/replay-gap-savings.txt) reports the interval
maxima and independent checks on both prices.

## Reduction to a single interval

The [aligned copy audit](JOINT_LENGTHS.md) includes all 14,090
declared native identities. A plan whose boundaries always agree
cannot improve X. Take one interval between successive joint
alignments where the readers end some scalar at different byte
offsets. For each JavaScript word of length l charge l − 1.
Charges are nonnegative and sum to K. By the [spread bound](SPREAD.md)
each such interval costs at least 30 units. Through 44 there is
exactly one in any improving plan.

A second completed C++ scalar ahead in the interval needs at
least 45 units. To prove this, run the [ordered queue
search](MULTI_LEAD.md) with the same 1,203,932 audited transitions.
Charge one for each native cell and for a Byte word with at least
two bytes. Charge zero for shorter words, packed modes, declarations
and headers. For a synthetic rotation charge zero if any packed or
single-byte spelling exists, one otherwise. These are lower charges.
A skipped singleton rotation leaves the queue and lead unchanged.

Start forward with ” at cost one. Start backward with either
mandatory final triple at cost three. Exhaust both searches including
all zero-cost continuations. Since only the queue, incomplete block
prefix and lead flag matter now, a cheaper visit with the same flag
or a stronger flag suffices. A path priced at most 44 either meets
within budgets 13 and 30, or crosses by a single edge of cost one.
Cut just after the first edge exceeding 13, or before the terminal
triple if the earlier part never exceeds 13. In the latter case
the triple itself fits the reverse budget.

The forward search visits 12,330,645 keys and the reverse visits
12,802,911. All 31 common keys occur without the required flag.
There are no flagged contacts across an extra edge either.

## One completed scalar ahead

Use the [one-lead graph](EARLIEST.md) with l − 1 as the distance.
All productive words have a declared aligned spelling on their own
bytes. No packed move can occur inside a successful interval.
Compute both distance directions and keep every edge that could
occur by charge 44, including edges of cost zero.

For each partial walk maintain a vector of cheapest aligned copies
by last assignment and mode. Subtract the minimum on every update.
An entry trailing by its own header plus 12 or more can be dropped
since reopening it from a minimum is no dearer. Call the cumulative
subtractions C. Thus X for a standalone interval is at most C.

At equal K, paired state and normalized vector retain only the
largest C − Y. Every continuation adds the same amount to either
history. Process a charge completely before incrementing it,
putting strict improvements by zero-charge steps back on the work
list. This also handles zero-charge cycles. The finite replay reaches
closure. The same recurrence works for aC − bY with different
header widths for the two prices and positive coefficients a and b.

## Restoring the exterior

Let D(h) be the maximum interval C − Y at charge h, pricing the
interval with its first declaration on 15. No aligned data segment
can share the opening or closing Hanzi header by the
[endpoint check](SPREAD.md). Copy all exterior words with their
actual labels. If h < K at most one extra declaration at each
join suffices, giving D(h) + 24.

When h = K every exterior JS word has just one byte. The aligned
copy ends in 亥 on BA A5, necessarily on assignment 29. Any initial
suffix still on 26 consists of ASCII, because each UTF-8 word is
one byte. Move this part to 29 without changing the letters, bytes
or mode headers. Any subsequent assignment change is still available.
The suffix needs no new declaration. A prefix may have already paid
the interval's opening declaration, giving at most D(K) + 12 overall.

For each K from 30 through 44 the checker finds D(K) + 12 at least
as large as every D(h) + 24 for smaller h. Through K = 37 the
largest bounds are −6, −10 and −24 respectively. From 38 onward
prefixing an attaining interval with Ą on C0 realizes the entire
12-bit credit. The [disjoint cuts](cuts.py) and [independent
block search](transfer_floor.py) check X and Y on these inputs,
then both readers check the images.

## Attaining all 117 grid reductions at K = 38

Prefix the first [onset example](earliest.py) with Ą on C0.
This gives 43 scalars, 81 bytes and the following prices.

| Width | X | Y |
|---|---:|---:|
| Narrow | 1,381 | 1,349 |
| Middle | 1,517 | 1,485 |
| Wide | 1,561 | 1,541 |

Append r copies of the digit zero, all on byte 30 hex. Their price
is the Numeric header H plus ceil(10r/3) in each plan. To see this
for X, C0 forces the initial declared assignment 15. Each appended
digit has just one byte spelling and the preceding 亥 cannot share
a packed run. An all-Byte extension costs at least 8r, which is
no cheaper for r ≥ 6. A packed extension pays at least the Numeric
header if it includes Numeric, and no splitting improves the
rounded Numeric body. An Alphanumeric-only packed part saves one
header bit but gives it back even on the first digit. Byte additions
can only increase this lower bound. The explicit paired extension
already achieves the maximum possible saving, proving Y exact too.

At destination capacity B choose the first r with X + H + ceil(10r/3)
above B, namely floor(3(B − X − H)/10) + 1. The checker verifies
r ≥ 6, the prices at every earlier version, and the new widths if
the next version crosses a boundary. It emits and reads both images
for every destination from 8-L, 9-M, 12-Q and 14-H through version
39. Earlier destinations are excluded by [first savings](EARLIEST.md).

For instance [9-L](out/gap-versions/8-L-previous.png) becomes
[8-L](out/gap-versions/8-L-paired.png) on 91 scalars and 129 bytes.
See the [117 pairs](out/gap-versions.csv). Both readers accepted
all 234 symbols.

## Replay

After [setup](README.md) run `python3 -B verify_lengths.py`,
`python3 -B one_productive.py`, `python3 -B gap_savings.py` and
`python3 -B gap_versions.py`. Run with assertions enabled.
The [grid log](out/replay-gap-versions.txt) gives the bit counts
and remaining capacity for each pair.

## Skipping uncompetitive searches

On a clean input the [optimizer](paired.py) now checks K, the
[shortest winning lengths](SHORTEST.md), the [first winning
prices](EARLIEST.md), and the table above. If the expanded price
less the maximum saving exceeds capacity, searching the paired
grammar cannot help. At K ≤ 44 a divergent plan has an aligned
copy, so absence of any expanded path also excludes improvement.
U+FEFF bypasses this test.

On [180 targeted decisions](out/replay-verify-gap.txt), the filter
reduced calls to the declared search from 98 to 67 and retained all
67 wins. The inputs use one maximizing interval for each K from
30 to 44 at each of three widths with a leading Ą and all four
levels. On the [earlier replay](out/replay-gap-lengths.txt) it
retained all 91 wins, with the same 130 searches in 1,560 decisions.
These are search counts on constructed tests. Run
`python3 -B verify_gap.py` to reproduce the additional comparisons.

The [two-version theorem](GAP_TWO.md) uses separate prices on
either side of a header-width change.
