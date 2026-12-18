# A sharp 649-bit price for three declared segments

Under the [paired Model 2 contract](README.md), consider an expanded
spelling with three nonempty segments in this order.

1. G uses ordinary Hanzi on ECI 29.
2. S uses shared Hanzi on ECI 30 and contains U+00B7.
3. C uses Byte on one of the 19 declared single-byte pages.

Allow ASCII inside C and extra ASCII-only Byte, Numeric or Alphanumeric
segments anywhere between or outside the three segments. Require some
base spelling with identical text and complete payload. Impose no
minimum base price, version or error-correction level.

**The least price of this expanded spelling is 649 data bits at narrow
widths, 661 at middle and 665 at wide.** These are prices before
terminator and padding. The theorem concerns this particular route.
Other routes can be cheaper. Historical priority remains unverified.

**If the base must first fit version 10, this order requires at
least 665 narrow bits at every correction level.** This additional
bound uses both base prices and is not claimed sharp.

## Replay and example

After the usual setup run `PYTHONPATH=.deps:. python3 -B gsc_price.py`
with assertions enabled. It compiles [the forward search](gsc_price.cpp),
checks [the inverse search](gsc_price.py) and writes verified PNGs under
`out/gsc/`.

The attaining input has 58 scalars and 79 bytes. It uses 20 G cells,
one S cell and 37 bytes on 22. Both readers check the same text and
level, and the C++ reader also checks every raw byte.

| Level | Optimized base | Optimized expanded | Grid side |
|---|---:|---:|---:|
| L | 1,614 bits at 9 | 649 at 5 | 53 → 37 |
| M | 1,916 bits at 11 | 649 at 5 | 61 → 37 |
| Q | 1,916 bits at 13 | 649 at 7 | 69 → 45 |
| H | 1,916 bits at 16 | 649 at 8 | 81 → 49 |

[Disjoint cuts](cuts.py) independently prove the base prices.
The checker finds two expanded byte factorizations. One costs at
least 1,614 narrow bits. In the other, the first 20 pairs require
29 somewhere and have no Kanji alternative. Using any ordinary
Hanzi pays its header, while using only Byte there spends 60 extra
body bits. The dot forces shared Hanzi and the 37 trailing bytes
require another change. This proves the example's narrow price
independently of the search. The same reasoning applies at the
other widths, with the corresponding headers.

A scope check replaces G with **Byte** on 29. The letter Б can then
use A7 A2. An input in the replay goes from 856 bits at 8-Q to
374 bits at 4-Q, or 387 bits at 5-Q if the initial ordinary Hanzi
cell is separated from the remaining eight pairs on 29. All three
PNGs pass both readers. Thus merely specifying the assignments
29, 30 and 22 would give a false 649-bit bound.

## Why the dot requires a positive lead

Each scalar has base word x and expanded word y. When the expanded
stream is ahead, call the pending bytes q. A step obeys q+y = x+r,
with next lead r. ASCII always agrees and carries zero change in
length. On G and S the length difference changes by at most one
per cell. On C it never increases. Thus a negative difference
would have to return to zero by a Hanzi cell with a base singleton
matching the last byte of y. The catalogue has no such cell.
The difference is therefore always nonnegative.

The dot has y = A1 A4. Its possible base words are B7, C2 B7 and
A1 50. None permits this dot at alignment. Take the latest aligned
cut before the first dot. The subsequent positive lead is a suffix
of high Hanzi bytes, so it cannot accept the first ASCII singleton
before returning to zero. The lead stays high on C too, as each
non-ASCII C byte is high. This excludes A1 50 and every other
low-byte base word inside this interval. ASCII before the cut,
including unmarked ASCII, and after the return to alignment may
be ignored. No preceding declaration can provide any of the three
needed assignments without paying for it.

Every non-dot S word also occurs in G. Before the first dot, treat
these as G for free. After it, A4 cannot be consumed on S by
[the two-mark check](PAIR_L.md). Hence alignment has to occur on C.
Count n Hanzi cells from the cut and t high C bytes through first
alignment. The narrow price is at least

    28 + 28 + 24 + 13n + 8t = 80 + 13n + 8t.

Middle and wide headers increase this by at least 12 and 16,
respectively. The example pays exactly these amounts.

## Forward search through 32 cells

Generate all high x for each y from the reversible catalogue. Relax
all base label choices independently. A starter leaves one of A6,
AE and B1. Retain the first visit to each positive lead and phase,
where the phase indicates whether the first dot has occurred. All
future continuations then cost the same. Stop before any return to
zero, which would allow a later cut.

Through 21 cells keep every first visit. Later, before the dot, use
a necessary test with L cells left including the first dot. Parse
the known lead from the front by possible ordinary base words x.
Allow arbitrary bytes for the final overhang. If B7 or C2 B7 could
start at a reachable boundary inside the lead, including a possible
overhang, keep it. Otherwise some h ordinary words must consume all
its bytes before the dot can start.

Let D be the fewest such words. Independently bound the earliest
zero-based position of B7 among appended bytes. A word entered
after d earlier words can emit B7 at position 2d or 2d+1. Propagate
the minimum along the parse and also allow position 2D for a later
word. At most two appended bytes were consumed in the overhang.
At most L−h−1 more ordinary words consume up to three bytes each.
The dot uses B7 at offset zero or one. Thus its position is at most

    2 + 3(L−h−1) + 1 ≤ 3(L−D).

Reject only if there is no parse in time or even the optimistic
earliest B7 lies beyond this bound.

This leaves **960,755 distinct post-dot leads** through 32 cells.
For each page, test [adjacent pairs](PAIR_L.md) with unit charges.
On survivors use the [synchronized height calculation](681_L.md#computing-the-five-minima).
All cyclic cuts occur as intervals of length m in two copies of
the m-byte lead. Leaves in the first copy have height zero and in
the second copy height −1, with zero initial steps in both. Keep
height and steps minus height per output byte. A contraction of
two or three children pads them to their maximum height with free
choice of identities, charged one step each, then costs one step.
Only a label no worse on both coordinates can dominate. A subtree
covering k leaves still needs at least ceil((m−k)/2) outside
contractions plus the alignment step. Each contraction loses at
most two bytes and every terminal base word has length two.

Through 664 bits the sole surviving lead is
`C8 A1 B1 A1 B1 E9 D1 A1 B1 A1 A4` at 21 cells. It needs at least
37 C bytes, on page 22. The complete witness attains that price.

## Reverse search from 33 cells onward

At 664 bits, n ≥ 33 leaves t ≤ 19. Enumerate all compatible
entries to C by reversing the [ordered pass calculation](ROUND_PRICE.md).
At entry, every byte is in A1–FE. Use both the intact and split
dot automata. The intact dot is followed only by S words. If A1
has been consumed, A4 is first and the last S word must end in
A1, AE, B1 or C1. No further S step can start there.

Trace all affordable paths, including ones above a matrix minimum.
For a child of an ordered substitution, reserve the other children's
minimum costs and give the child all remaining slack. Then convolve
actual costs, discarding over-budget combinations. At height zero,
the left part U reads untouched bytes and the right part W reads
one full substitution per letter. The single jump between copies
is at a letter boundary. Return W U and charge the terminal step.
Keeping the cheapest occurrence of each identical pair of strings
is safe because their output, height and automaton endpoints agree.

| C page | Intact entries | Split entries |
|---|---:|---:|
| 7 | 96 | 0 |
| 22 | 80,331 | 8 |
| All others | 0 | 0 |

Each lead must be a suffix of whole Hanzi words. Read complete
pairs from the right, permitting one unmatched high byte on the
left. This leaves 22,141 distinct initial queues. Walk the Hanzi
steps backward at 13 bits each. To undo q+y = x+r, match y at
the end of x+r, including a possible one-byte r. On a dot allow
both remaining on S and returning to the pre-dot phase. Group initial queues by their
least C cost. Within each group, retain only the first visit per
lead and phase.

Any path with at least 33 cells must pass the cut after 21 with
at most 664−80−21·13 = 311 bits remaining. The forward sets there
include 765,873 pre-dot and 820 post-dot leads, including all
earlier first visits. The reverse sets through that cost miss
both corresponding forward sets. This completes the exclusion.

## Cutting out a longer spelling's positive interval

The 649 bound also covers a maximal positive interval in this order
inside a more general plan, charging the retained labels in full.
The argument only used individual base words, so the isolated
substring need not satisfy any implicit reader guess by itself.
A first G step gains at most one byte. It must therefore start at
alignment. ASCII cannot enter the positive interval.

For the last C step a crossing of zero could require separate
attention. To leave a deficit of one from a positive lead, x must
have three bytes, with y matching the middle byte. Every three-byte
base word is UTF-8 with all bytes high. The entire catalogue gives
E0 B8 98 on 13 and E1 B9 97 or E1 BA 83 on 16. Immediately before
crossing, the lead would be E0 or E1 respectively. Give these
targets to the [adjacent-pair propagation](pair_l.py). No predecessor
pair for the pending A4 has finite distance. Thus C ends at
alignment too. In reversed byte order a G starter is impossible
because no base singleton matches the last byte of y.

This statement requires the indicated labels throughout the
interval and payment of the corresponding openings. For example,
24 retained Hanzi and 19 singleton words would cost 544 and are
impossible. The next version-10 argument additionally requires
the **whole** expanded spelling to obey the specified order.

## Excluding a version 10 base through 664

Choose a base plan of minimum middle price Z and compare its words
with the given expanded spelling. The only possible entry to C
is the eleven-byte lead above. The 15 bits beyond 649 can pay
for at most one extra Hanzi or one more Byte word. A separate
ASCII-only segment would require at least 18 bits. Thus there are
at most 22 Hanzi in total, at most 38 C words, at most one ASCII
scalar, and N = 79 to 81 bytes.

Charge each base word its excess length over one, less one if
eligible for either strict native mode. With [the pass proof](ROUND_PRICE.md)
restricted to this eleven-byte lead and 38 C words, a charge of
ten is impossible while eleven permits 37 words. The total excess
length equals the number of expanded Hanzi. Thus U, the count of
eligible old words, is at most 22−11 = 11. By [the two-width bound](BRIDGE.md),

    4X−3Z ≤ 8·81 + 15·11 + 5 = 818 < 4·1857 − 3·2192 = 852.

This excludes 10-L. All scalar counts fit at narrow widths, so
a price at or below version 9 capacity would actually fit.

For the other three levels, count [required runs](WIDTHS.md) of
base Byte assignments. Starting at the surviving lead, enumerate
all reverse Hanzi paths to the aligned starter in either 21 or
22 steps. Recursively append the available assignments of each
base word in forward order. Intersect with the current run's set,
starting a new run only when the intersection is empty. Keep the
least count per resulting set. On the C side follow all exact
steps to alignment in 37 or 38 words, counting runs back from
the end. The height calculation only rejects impossible suffixes.
Greedy counting minimizes runs in either direction.

| Part | Shorter length | Longer length |
|---|---:|---:|
| Hanzi portion | 17 runs in 21 cells | 18 in 22 |
| C portion | 24 runs in 37 words | 23 in 38 |

At most one run can be shared across the cut, so R ≥ 17+23−1 = 39.
An explicit declaration is necessary. The three possible starters
require page 9, 15 or 21 for their singleton base spelling. There
are at least R segment headers and R−1 declarations, allowing an
unmarked Latin-1 prefix. Relative to 8N bits plus 20 per header
and 12 per declaration, each native word saves at most nine bits,
including its share of a cheaper header. A single ASCII character
in a neutral mode with its own header costs at least eight bits.

    Z ≥ 8·79 + 32·39 − 9·11 − 12 = 1,769 > 1,728.

This exceeds the middle capacities of 10-M, 10-Q and 10-H.
