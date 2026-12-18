# One bit past version 8-Q

Use the [paired Model 2 grammars](README.md) and the
[forward Shift JIS crossing](SHIFT_EXIT.md) with minimum excess 20
on assignment 20. A marked middle dot occurs inside a positive
expanded lead in shared Hanzi. From the dot allow further shared
cells, then one final multibyte assignment to the crossing. Include
ASCII, unrestricted earlier labels and any continuation that eventually
agrees in text and raw bytes. Optimize at the same correction level.

**The entire expanded spelling costs at least 881 bits** at the
narrow count widths. This proves two minimum grid sizes. The example
costs 1,043 bits, so the price itself is still open.

| Level | Previous capacity | Minimum version | Grid | Capacity |
|---|---:|---:|---:|---:|
| L | 864 | 6 | 41×41 | 1,088 |
| Q | 880 | 9 | 53×53 | 1,056 |

The same numerical lower bound appeared in a [different family](DIRECT_PRICE.md)
with only two units of excess on a single-byte assignment. The two
arguments are independent. Neither bound applies to arbitrary QR codes.

## Fifteen possible queues

The [crossing proof](SHIFT_EXIT.md) gives five possible entry queues
at minimum excess. Every one ends in A1 A4 and has no other A4.
Choose the last marked dot before the crossing. Its A4 cannot be
consumed by shared Hanzi or ASCII. Everything appended behind that
byte would also survive. Consequently there are no such steps after
the dot and before assignment 20. Just before the dot the queue is
its base word (B7, C2 B7 or A1 50) followed by the first seven
bytes of one entry. All 15 targets are distinct.

Reserve 41 bits for the shared Hanzi opening and dot, then
[426 for Shift JIS and 120 for recovery](AFTER_SHIFT.md).
Allow the previous label to merge with that shared Hanzi opening.
A version 8-Q solution would have to reach one of the fifteen queues
for at most 880 − 41 − 426 − 120 = **293 bits** after this discount.

## Charging the words that supplied a queue

For a scalar let x be its base word, y its expanded word and c its
expanded data price. Assign each byte the integer weight in
[shift_prefix.py](shift_prefix.py) and let P denote the sum over a
string. Use sixths of a bit. The replay checks all 181,938 catalogue
edges for

    δ = 6c + P(x) − P(y) ≥ 0.

A linear program suggested the weights by maximizing the total price
of the 15 targets under these inequalities and lower bounds of 72.
Only the integer verifier is needed. For an unlisted UTF-8 identity
the two words are equal. Relax any ASCII rotation to cost zero,
retaining the previous label and taking δ = 0.

At a step from queue q to r, q+y=x+r, hence 6c=P(r)−P(q)+δ.
The aligned start uses q empty. A crossing start with a previous
base lead p has y=p+x+r, so 6c=P(r)+δ+P(p). The last term is
nonnegative. Summing proves a data bound of P(q) plus the sum of
all δ for a prefix ending at q.

Crucially q is a suffix of the concatenated expanded words. Keep
only the δ charges of the words supplying this suffix. The first
can contribute just a final part, followed by complete words.
For every visible word and label, minimize δ over all possible
base words. Allow an unlisted UTF-8 identity with n visible trailing
continuation bytes to have length n+1, the smallest possible length.
This relaxation ignores most of the base-side constraints.

Compute a table for each prefix of the visible suffix, indexed by
the following assignment and mode. For each possible last word
of label a, add its minimum δ to the table for the shorter suffix
prefix with following label a. If a differs from the following
label, add its own mode header. If the assignment differs, add
12 declaration bits too. Convert headers to sixths. This charges
a merged run once, at its right end. A low byte can instead be a
free ASCII rotation. Use the least of all alternatives.

For an empty suffix and following assignment 26, 28, 29 or 30
allow zero. Those four are the complete set of positive starting
assignments. For any other following assignment some earlier
different group is necessary, costing at least 24 bits in headers.
These initial values discard all earlier data surpluses. The code
stores a common price for a fresh assignment and only exceptions
that improve it. Only assignments 20 and 29 offer two modes.
Evicting a cached table only repeats the calculation.

## Exclusion and example

Use the [two-ended search](THIRD_PRICE.md) with a forward cap of
131 bits. Start the reverse table at the fifteen queues with the
following label shared Hanzi. Reject a remaining allowance if
six times that allowance is below P(q) plus the suffix table value.
This is a lower bound even when earlier labels merge. The forward
side reaches 159,275 queues and 239,386 states. The reverse side
visits 5,010,885 states and checks 8,553,283 steps. No join fits.
This proves the full 294 + 41 + 426 + 120 = **881**.

A search for less expensive prefixes found a 57-scalar, 89-byte
example. Its prefix through the dot costs 497 bits, eight less
than in the [previous example](AFTER_SHIFT.md). The inputs differ.
Each row below compares encoders on the exact same input. At the two
wider widths a Hanzi opening on the very first word saves five or
three bits over Byte.

| Level | Optimal base version | Base bits | Expanded version | Expanded bits |
|---|---:|---:|---:|---:|
| L | 9 | 1,594 | 6 | 1,043 |
| M | 11 | 1,858 | 8 | 1,043 |
| Q | 13 | 1,858 | 9 | 1,043 |
| H | 16 | 1,858 | 12 | 1,145 |

Run `python3 shift_prefix.py` after the crossing and recovery proofs,
then `python3 after_witness.py`. The latter checks both readers,
the entire paired spelling and the independent fixed-input price
projection at 1,043, 1,145 and 1,151 bits. Images are in
`out/shorter`. Historical priority for the lower bound is unverified.
