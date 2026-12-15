# Extra declared Hanzi runs at version 10-L

Use the [paired Model 2 contract](README.md) with the same Unicode
text, full raw payload and level L on both sides. Require the optimal
base to first fit version 10. Suppose the expanded plan has these
segments in order.

1. U is a nonempty declared UTF-8 Byte segment on 26.
2. At least three nonempty declared Hanzi segments follow. Each uses
   either ordinary cells on 29 (G) or shared cells on 30 (S). At least
   one S contains ·.
3. C is a nonempty declared Byte segment on a supported single-byte page.

Allow ASCII in U and C, and ASCII-only Byte, Numeric and Alphanumeric
segments at either outer end. **The expanded price is at least 686
unpadded bits.** This bound does not require an optimal expanded
plan or any assumption on the lead. Attainment and historical
priority are open.

In particular these additional runs cannot improve on the
[681-bit minimum for U S G C](FORWARD_L_PREFIX.md). The two-run
order U G S C and the single-run order U S C are outside this proof.

Run `PYTHONPATH=.deps:. python3 -B forward_l_runs.py`. The
[driver](forward_l_runs.py) regenerates the transition, price and
pass tables and compiles the [traversal](forward_l_runs.cpp).
It checks the 681-bit two-run control with both readers, disjoint
cuts and projection. The traversal also replays the control at
its own price through the C test. See the [log](out/replay-forward-l-runs.txt).

## Why the lead stays positive

Choose a middle-optimal base. Write q for the pending expanded
bytes at a nonnegative lead. A step with base and expanded words
x₁ and y₁ leaves r satisfying q y₁ = x₁ r.

U cannot decrease the lead. Whenever it ends with a positive queue,
the queue ends in a UTF-8 continuation byte. In Hanzi the lead
changes by at most one. At zero the only negative departure uses
x₁ = E7 BC 82 and y₁ = E7 BC. No Hanzi output starts with 82,
and C cannot correct a deficit. The only positive Hanzi departures
use x₁ = A1 and y₁ = A1 A6, A1 AE or A1 B1.

Under any switching of G and S, the [inverse closure](hanzi_exit.py)
of alignment contains just two positive queues, D1 and E4. Neither
can end a positive U stretch and neither is a positive Hanzi
departure. Therefore an initial aligned stretch may extend into
the Hanzi cells, but once positive the lead cannot return to zero
there. The marked dot cannot align. Only the high base words B7
and C2 B7 can match it at a positive lead.

The first return to zero occurs in C, whose terminal has a
two-byte base word exclusive to UTF-8 on each of the 313 possible
terminal rules. All remaining C words are identities. The pending
bytes before alignment are high. Each ASCII character would need
the same low byte in both streams and hence cannot intervene.
The verifier conservatively allows returns to zero before the dot.

## Counts, ASCII and a separate all-Byte bound

Set x = 1,857 and z = 2,192 as the respective lower and upper
bounds on the narrow and middle base optima X and Z. Test prices
through Y = 685. The five declarations and data headers cost at
least 132 bits. Count n ≥ 3 combined Hanzi cells. Write b,s for
U byte and scalar counts and m for the C count. Put

    N = b+2n+m             T = s+n+m              A = 8N+24T
    a = Y−132−8(b+m)−13n.

Initially count all non-ASCII bytes. If b = 0, U is entirely ASCII
and a ≥ 8. Apply the [implicit bounds](FORWARD_SWAP.md#count-reduction-and-declarations)
with 2s ≤ b ≤ 4s. Among the profiles satisfying a ≥ 0 and
A+a[a≥8] ≥ x, the smaller implicit bound is at most 1,451.
Thus the base declares. A proper initial Latin-1 guess is still
allowed. The driver checks N+⌊3a/10⌋ < 256 before the price cuts.

Now remove only aligned U and C ends, leaving **all** Hanzi cells.
Count active high U bytes and words as b,s. A wholly aligned U gives
b = s = 0. Otherwise 2s ≤ b ≤ 3s by the [active UTF-8 argument](FORWARD_L_REPEAT.md#if-the-base-departed-earlier).
Include in m every omitted high byte at either end as one virtual
single-byte word. One actual terminal C word is necessary.

The maximum charge for reattaching ASCII is bounded by

    P = 8⌊a/8⌋ if a < 18, and P = a otherwise.

Any nonempty ASCII-only segment outside U and C costs at least 18
bits. Below that price only whole Byte characters are possible.
At higher prices copy any additional exterior segments at their
narrow prices. Extra Hanzi openings only reduce this allowance.

In an all-Byte copy declare the actual matching page of each
non-ASCII base word. Each such opening needs at most 24 bits.
The data cost is 8N. Attach ASCII from U or C to an adjacent Byte
run, using the agreement of every supported page on these characters.
Copy any separate ASCII-only end segments in their own modes.
An ASCII-only Byte prefix can use undeclared Latin-1 and a suffix
can use the last declaration. Keep UTF-8 U+FEFF with the preceding
UTF-8 word or ASCII in U. No extra native or Byte opening is
needed in this copy.

Let h of the m virtual or actual bytes come from omitted U words,
and let j be the number of those words. The true non-ASCII scalar
count is T−h+j. We have h ≤ m−1 and 2j ≤ h ≤ 4j. If b = 0 and
P = 0 then U must contain at least one omitted high word, so h−j ≥ 1.
Consequently, with brackets denoting indicators,

    X ≤ A+P−24(h−j) ≤ A+P−24[b=0 and P=0].

The driver checks the opening loss over all possible h,j. This
test is independent of native-mode discounts. With b = 0 the
resulting ceilings over m are particularly close to x.

| Hanzi cells | Wholly ASCII U | Aligned U with high bytes |
|---|---:|---:|
| 26 | 1,848 | 1,848 |
| 27 | 1,856 | 1,856 |

For example at n = 27, m = 25 leaves two bits and forces an
omitted U opening saving. The ceiling is 1,880−24. With m = 24
the ten remaining bits can pay for only eight ASCII bits. The
ceiling is 1,848+8. At smaller m even the unrounded allowance
gives a lower ceiling.

## Width and traversal tests

Use the [two-price accounting](FORWARD_L_PREFIX.md#price-profiles),
including one forced opening per nonempty omitted high end.
An aligned high U run uses 26. If all U words are aligned, the
first Hanzi base word cannot share 26, verified at every aligned
step and departure. On C, an aligned high singleton cannot share
the terminal's 26. The same virtual-join accounting thus holds
when b = 0.

In the copy using native discounts, ASCII at the left may require
a separate Byte header if the first retained base word is native.
Allow this when b = 0 or the active U contains a three-byte output.
Use

    W = (P+12[b=0 or b>2s])[P>0]
    budget = A+W−x.

In addition to the all-Byte bound require budget ≥ 0 and
8N+15(N−T−1)+W ≥ 4x−3z = 852, reserving one non-native excess
byte at the terminal. There are 286 active profiles, of which 38
have b = 0. The largest b,s,n,m are 16,8,25,40. The largest
lead allowance b−s+n is 26 and the largest budget is 123.

Enumerate all positive U departures and continuations through
16 bytes. Also try the empty active U. Each of the 113 non-dot
S cells has an identical G output for the same character.
Relax all Hanzi cells to G or the shared dot, permitting free
switching, and require at least one dot. Charging only 132
opening bits and dropping all boundaries admits every pattern
in the statement. The implementation uses the equivalent
four-segment arithmetic at Y−28 = 657.

Use the [pre-dot and post-dot tests](FORWARD_L_PREFIX.md#before-and-after-a-dot)
after U and at every Hanzi cut. Before the first dot, permit
zero lead and reserve at least one non-native Hanzi choice for
that dot. After it impose the adjacency and surviving-suffix tests.
A dot can now come first, so reserve the two-mark loss of three
when the C entry length e is at least 2n. If e ≤ 2n all entry
bytes lie in A1–FE. Above 2n use all high leaves and the pages
allowing the unwrapped pair.

At an unmarked cut, lower-bound the remaining cells needed to
reach a dot by reading the known queue from the front. Stop at
B7, C2 B7 or a final C2 for one step. Otherwise try any G base word
and continue for one additional step. Allow the last word to
overhang and count one more step for the dot at the empty remainder.
Reject when this minimum exceeds the remaining depth of every
affordable profile at the current narrow discount.

At zero lead one representative suffices for each possible
pending string, assignment mask and native flag. There are four
outcomes. At positive lead follow all matches. Retain the largest
middle credit at equal queue, depth, block, discount and mark
status. After each possible final cell apply the [synchronized
C tests](FORWARD_L_ANY.md#from-the-dot-to-c) at every available
page, requiring a prior dot.

The replay visits 1,703,757 U states. It processes 3,231,995
Hanzi states before the first dot and 6,132,868 after a dot.
None of 12,656 synchronized C parses meets both price constraints.
A separate run without the distance test visits 15,740,430
pre-dot states and also gives 12,656 parses with no survivors.
To repeat that cross-check, replace the single comparison involving
`distanceTo.mark` with `true` in a copy of the traversal.
