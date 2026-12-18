# At least eight d plus saved openings in a reverse 76-bit interval

Use the declared incompatible branch with 76 retained non-ASCII header
bits. In reverse order the positive interval is UTF-8, shared Hanzi S,
and a final assignment. The non-C closure in last_group.py rules out
an exit other than a declared single-byte page C. A reverse shortening
step cannot use an unmarked Latin-1 endpoint within this price.
All non-ASCII y on these three pages have high bytes only. The first
residual is high even if the interval starts by crossing, so there is
no possible first ASCII rotation. This also excludes every step with
a low byte in x. External ASCII scalars are unrestricted.

The two-mark relaxation on reversed C rules uses the original d costs
and the intact A4 A1 seed of reverse_seed. As in last_group.py, for
a strict crossing add a rule with the trailing byte of the reversed
three-byte x dropped. The replay confirms that only pages 7 and 22
could close using at most seven d. Their minimum costs from this
relaxation are six and five respectively. Neither can cross.

Traverse C in physical order, from the first base lead q after its
terminal scalar. The sole possibilities are B0 and A0, each costing
one d and starting on assignment 26. A step consumes the first byte
of q as y, removes it and appends x. Intersect assignment masks as
usual and charge one for every saved opening. Denote those savings
within C by v. They cannot exceed the global u. At the end of C,
q must start with zero or more complete shared Hanzi pairs and then
A1 A4. Indeed the reversed dot leaves A4 A1, both untouched by any
later reverse S step. Each such step appends a complete reversed
shared pair. Reversing the resulting queue gives the claimed prefix.

## Faster closure on page 7

Read q as a circular list. Replacing its first byte by x at the back
preserves circular order. Consider the ancestry of the A4 in a target
pair A1 A4. On page 7 a singleton A4 can be supplied only by
replacing A4 itself. Any other introduction of A4 comes as the second
byte of a pair. The script checks both properties.

Let B(c) be a lower bound on the d needed to transform the cyclic
predecessor c of a tracked A4 into A1. Set B(A1) = 0. Whenever c is
replaced by x, the last byte of x becomes the predecessor. Therefore
require B(c) ≤ d + B(last(x)). While the marked A4 is carried by
its singleton identity, a different step cannot affect its predecessor.
A one-byte queue containing A4 cannot reach the pair by identities
alone. A future introduction is covered separately.

Let F(c) price the case where A4 has yet to be introduced. At a
production c to a two-byte x ending in A4, require F(c) ≤ d+B(x[0]).
At any production require F(c) ≤ d+F(b) for every byte b of x.
Iterating the finite inequalities only lowers integral values from
1,000, far above the score cap. On a current q take the minimum
over F of every byte and B of the cyclic predecessor of every A4.
Any actual completion must pay at least this amount, by tracing the
last introduction of the desired A4 or an A4 already present.
Dropping v here is safe. The computed B(A7), B(D0), F(B0) are
1,000, two and five.

## Replay

Take the closure of (q,common mask) at total d+v at most seven.
A cheaper cost at the same key dominates, since all continuations
have identical extra costs. On page 7 also reserve the price above.
There is no length or step cutoff. The worklists empty after reaching
5,412 and 339,395 different keys on pages 7 and 22, respectively.
None has the necessary prefix. Hence C alone requires d+v ≥ 8,
so the whole message satisfies d+u ≥ 8.

Run `python3 reverse_shrink.py`.

## One more unit at Q

With R below 100 the [header count](NARROW_MORE.md) permits only
three declared groups. After S there is just one assignment, plus
a possible unmarked ending in reverse. With d ≤ 2 a non-C exit
cannot align by [the last group tests](LAST_GROUP.md). On a
single assignment these tests also allow changes between native
and Byte modes. A terminal unmarked word would consume one d and
need the incoming queue 83. Every shortening step on a non-C page
needs two d, so the queue could never shrink from at least two
bytes to one. No earlier unmarked step can leave 83.

If the final assignment is C, the [reverse estimate with an
unmarked terminal](TERMINAL_PRICE.md) requires three d. Strict
crossings were ruled out in LAST_GROUP. In forward order at least
87 non-ASCII C words are necessary by [the pass bound](ROUND_PRICE.md).
Thus with fewer than 87 non-ASCII Byte words the entire case is
excluded. This statement allows omitted headers elsewhere.

Run the checks above and `python3 expanded_prices.py`. At 434-Q
the arithmetic leaves 3,914 profiles, 472 header patterns checked
in both orientations and 33 GB tests. Pattern 251 has R=88, at most
two native cells, 28 Byte words, twelve excess bytes, no saved
openings and two d. The new condition rejects it immediately.
No pattern reaches alignment within the required budgets. This
raises the version 10-Q floor to 435 bits. The best example uses 463.
