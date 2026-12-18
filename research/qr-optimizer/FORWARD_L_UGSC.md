# Ordinary Hanzi before shared Hanzi at version 10-L

Use the [paired Model 2 contract](README.md). Keep the same Unicode
text, complete raw payload and level L in each comparison. The base
first fits version 10. Consider an expanded plan with four nonempty
declared segments in this order.

| Segment | Mode and ECI | Text |
|---|---|---|
| U | Byte 26 | UTF-8 |
| G | Hanzi 29 | Ordinary cells |
| S | Hanzi 30 | Shared cells, including at least one · |
| C | Byte on one supported single-byte page | Any text on that page |

U and C may include ASCII. ASCII-only Byte, Numeric and Alphanumeric
segments may precede U or follow C. There is no prescribed direction
of the byte lead at any cut. **The expanded price is at least 681
unpadded bits.** This does not establish attainment in U G S C.
Historical priority is unverified.

Together with the other forward orders, this gives a sharp bound
over **declared Hanzi segments using both 29 and 30** between U
and C, with a dot on 30.

| Hanzi segments | Lower bound | Attainment |
|---|---:|---|
| [S G](FORWARD_L_PREFIX.md) | 681 | [681](681_L.md) |
| G S | 681 | Open |
| [At least three, any order](FORWARD_L_RUNS.md) | 686 | Open |

With only page 30 in the Hanzi portion the single-run case remains
outside this result. Two adjacent S segments can merge under the
narrow count limit at these prices.

Run `PYTHONPATH=.deps:. python3 -B forward_l_ugsc.py`. The
[driver](forward_l_ugsc.py) regenerates the transition catalogue,
prices, pair tests and [C++ verifier](forward_l_ugsc.cpp).
It reuses the [shared traversal and C test](forward_l_any.cpp).
The [log](out/replay-forward-l-ugsc.txt) includes the two-reader
681-bit control for the opposite order, disjoint base cuts and the
independent projection check.

## Which parts can stay aligned?

Choose a middle-optimal base. Write q for the pending expanded bytes,
or for their length in arithmetic. A base word x₁ and expanded word y₁
obey q y₁ = x₁ r at a nonnegative cut, with r the next pending suffix.
Move all non-dot S cells before its first dot to the end of G.
All 113 have identical G spellings. Both segments remain nonempty
and the combined price is unchanged.

The [alignment argument](FORWARD_L_RUNS.md#why-the-lead-stays-positive)
applies even with arbitrary switching between G and S. U may stay
aligned, as may an initial part of G. Once positive, the lead stays
positive into C. At the first dot x₁ is B7 or C2 B7, both
non-native. The pending bytes after this step end in A1 A4. The
first alignment thereafter uses a two-byte base word exclusive
to UTF-8 in C. ASCII can occur only at the aligned ends.

A local test exercises the transition into G and then S. The rows
show hex bytes with spaces separating scalar words.

| Run | Base words | Expanded words | Pending at end |
|---|---|---|---|
| U | D8 B7 EFBD B7 | D8B7 EFBDB7 E9949D C2B7 | E9 94 9D C2 B7 |
| G | E9949D | EFBD | C2 B7 EF BD |
| S | C2B7 | A1A4 | EF BD A1 A4 |

This tests the prefix only. Separate C controls use A7 A7 A1 A4
with ten C words and A7 A1 A4 A1 B1 with nine, with respective
non-native excesses four and five.

## A table with both the length and the marked suffix fixed

Write e for the lead at C entry, and m for an upper bound on C
words up to alignment. Call a strict word eligible if its bytes
can use native Kanji or Hanzi. Since a C step emits one byte,
the total excess of its base lengths over one is exactly e.
Thus if there are c eligible C words, the non-native excess
is e−c. The [direct exit theorem](ROUND_PRICE.md) gives m ≥ 9
and, for m ≤ 44 and no intervening ASCII,

    e−c ≥ 5 for m = 9, 4 for m = 10..14, 3 for m = 15..44.

Use the same bound of three up to m = 86 for the preliminary
count test. Indeed, non-native excess at most two requires at
least 87 C words. The 680-bit price allows fewer than 87.

The [two-mark argument](PAIR_L.md) and pair tables leave only
pages 7, 21, 22 and 23. In particular no S base word contains
A1 A4 and none begins with A4. Two possible entry languages remain.

* A high prefix, A1 A4 and any number of S pairs.
* A4 followed by at least one S pair, with last trail A1, AE, B1
  or C1. When A1 is consumed without A4, the newly emitted S
  pair has one of these trails and no more S word can follow.

If n is the combined G and S length, e ≤ 2n implies every leaf
comes from G or S. Restrict all leaves to A1–FE. Otherwise use
80–FF. Take the union of the two languages in both cases.

Compute the largest c at each e, m and alphabet by the
[synchronized two-copy construction](ROUND_PRICE.md#a-complete-pass-through-the-queue).
In a reverse step a C output letter is replaced by its one-, two-
or three-byte base word. The terminal is reserved separately,
costing one word and no eligibility. At pass depth zero the left
copy reads an untouched letter, optionally jumping to the second
copy after a final accepting letter. The right copy reads one
replacement. At higher depths concatenate the matrices for all
letters of a replacement in order, adding the parent's word and
eligibility. Matching automaton states across copies enforce the
rotation at a cut between replacements. At fixed endpoints, depth,
output letter and e, discard any record with at least the same m
and no larger c. Both counts are additive. A full pass costs at
least one word, so 44 depths suffice.

The verifier checks both alphabets through m = 44, e = 35. Every
profile below has e ≤ 34 and m ≤ 42. Some maxima over e follow.

| C words allowed | 9 | 10 | 11 | 14 | 15 | 18 | 21 | 22 | 25 | 32 | 44 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Leaves A1–FE | 0 | 1 | 1 | 2 | 2 | 3 | 4 | 4 | 6 | 8 | 12 |
| Leaves 80–FF | 0 | 1 | 2 | 2 | 3 | 3 | 5 | 5 | 6 | 9 | 14 |

The 80–FF alphabet reproduces the [high-entry table](NATIVE_ROOM.md)
for m = 9..25. Neither alphabet test presumes that a successful C
entry can be reached from U.

### A sharp local bound of 22 words

For a direct forward S to C exit with the same marked dot, suppose
**every C entry byte lies in A1–FE** and e−c ≤ 3. Then C needs
**at least 22 words** through first alignment. This statement has no
assumption on the entry length or the version. A high entry forbids
ASCII before alignment. With at most three units of non-native excess
there can be at most one three-byte base word, because each costs two.
Therefore e ≤ m+1, so every candidate with m ≤ 21 falls within
the checked table. It gives e−c ≥ 4 there.

The [361-bit example](THIRD_PRICE.md#equality) attains 22 on ECI 22
from A4 A1 AE A1 B1. Its final segment has 176 data bits and the
two eligible words give e−c = 5−2 = 3. The old example provides the
upper bound for this new local comparison. Here are the matching C
words in hex, with a space at each scalar boundary.

    Expanded  A4 A1 A1 A7 A4 A1 A1 C3 A1 A1 D3 A1 A1 E3 A1 B0 A1 C0 B1 C1 D1 9F
    Base      A4 A1 AE A1B1 A4 A1 A1 A7A4 A1 A1 C3 A1 A1 D3 A1 A1E3 A1 B0 A1C0 B1 C1 D19F

Prepending the queue to the expanded row gives the base row.
The full input on level Q has optima of 776 bits at 8-Q and
361 bits at 4-Q, each matching the independent cuts. Run
`PYTHONPATH=.deps:. python3 -B third_witness.py` for both readers.
Its prefix lies outside U G S C and the base need not use version 10.
Allowing all 80–FF leaves changes the local minimum to
[15 words](ROUND_PRICE.md#independent-attainment-check) without ASCII.

## Counting and discounts

Use the [all-Byte and aligned-end bounds](FORWARD_L_RUNS.md#counts-ascii-and-a-separate-all-byte-bound)
with four openings costing 104 bits. Require a narrow base optimum
X ≥ x = 1857 and a middle base optimum Z ≤ z = 2192. Test Y = 680.

    N = b+2n+m       T = s+n+m       A = 8N+24T
    a = Y−104−8(b+m)−13n.

Counting all high words first, b,s are U bytes and scalar count
with 2s ≤ b ≤ 4s. If b = 0 then a ≥ 8. Under the all-Byte bound
A+a[a≥8] ≥ x, the [implicit-base ceiling](FORWARD_SWAP.md#count-reduction-and-declarations)
is 1600. Thus the base declares an assignment. A Latin-1 prefix
before a declaration remains possible. The driver verifies
N+⌊3a/10⌋ < 256 before applying the price tests.

Next keep all Hanzi cells but omit aligned high U and C ends.
Now b,s count the active UTF-8 bytes and words, with b = s = 0
allowed and 2s ≤ b ≤ 3s by the [active inventory](FORWARD_L_REPEAT.md#if-the-base-departed-earlier).
Include each omitted high byte in m as one virtual singleton.
Each nonempty omitted end has one opening, with the other
virtual words there counting as joins. Define

    P = 8⌊a/8⌋ if a < 18, a otherwise
    W = (P+12[b=0 or b>2s])[P>0]
    B = A+W−x.

With δ the preliminary non-native excess bound from m above, require

    A+P−24[b=0 and P=0] ≥ x
    B ≥ 0
    W+8N+15(N−T−δ) ≥ 4x−3z = 852.

The last inequality follows by [comparing the width change](FORWARD_L_REPEAT.md#counts-and-two-base-prices).
Each eligible cell contributes at most 15 and the C loss consumes
at least δ of the N−T excess bytes. There are 1,605 profiles,
95 with b = 0. The individual maxima of b,s,n,m,b−s+n,B are
30,15,33,42,34,215.

At a cut charge the narrow discount d and middle credit f as in the
[two-price search](FORWARD_L_REPEAT.md#from-the-dot-through-c).
Each join adds 24 to d and 32 to f. Credit the first pure Kanji
or Hanzi cell nine or five, a continuing one three. Charge the
native narrow discount when the block closes. At and after U exit
we can already charge an open pure Kanji run, since no G, S or C
singleton uses page 20.

With r Hanzi cells left, lead q and final C entry length e, write
w for the C table ceiling. Allow no completion when that cell is
empty. At most u = r−|q−e| remaining Hanzi words can be eligible.
Before the first dot also impose u ≤ r−1. For J future joins,
k pure Kanji and h other eligible words still to come, require

    d+24J+3k ≤ B
    f ≥ x−z+8T+d−8J−6k−5h
    k+h ≤ u+w
    h ≤ ⌊(r+J+1)/2⌋+w.

The final inequality applies even if a mixed page-20 block in U
continues. Every such future Kanji belongs to h and is a join.
If there are j of them among the next r words, all are at the
start. In the other r−j positions every adjacent pair of eligible
Hanzi forces a join. At most ⌊(r−j+J−j+1)/2⌋ such Hanzi can fit.
Adding j and then w proves the inequality. After the first dot
the [whole-suffix adjacency bound](FORWARD_L_ANY.md#from-the-dot-to-c)
also gives h ≤ ⌊(r+m+J)/2⌋. At fixed J use the largest allowed k,
since increasing k by one reduces the permitted h by at most one.

## How the prefix is checked

At a partial U cut after v bytes and t scalars, try the final b,s
and lead Q ≥ q at G entry. The upcoming U words consume

    p = b−v+q−Q

base bytes before G starts. If a₁ = s−t words remain, at most
min(a₁,p−a₁,3a₁−p) can consume two bytes and be eligible.
Back up the G-entry threshold over any number of joins
(24 discount and 32 credit each) and this many eligible words.
Allow either 3 discount and 9 credit for a pure Kanji, or
0 discount and 5 credit otherwise. This includes actual mixed
blocks, whose true native credit needs at most three per cell.
Using extra eligibility only relaxes this test.

For p < q, G must start at offset p of the old pending bytes.
Use a trie of G base words. Require a first G, then any number
of G and one dot. Always allow a final word to overhang the known
input. If e ≤ 2n, these n Hanzi words consume all earlier bytes,
so require the remaining suffix to be covered too, allowing G
and further dots. If e > 2n, stop at the first dot. A dot beyond
the known end costs one non-native choice. In both cases minimize
the number l of non-native Hanzi words. The trie charges one for
a G word lacking an eligible match, zero for an eligible option,
and one for B7 or C2 B7 used as a dot. For p ≥ q simply take l = 1.
Use u ≤ n−min(l,9) at G entry. Saturation at nine weakens a lower
bound and never removes a path.

After each G cell lower-bound the remaining distance to a dot
using the trie. If a B7 already occurs or the queue ends in C2,
read G base words to an available B7, C2 B7 or final C2, allowing
the dot immediately beyond the queue.

Otherwise all q known bytes must be consumed by G before the dot.
Let R be a lower bound on the offset of the first B7 in future
G emissions, zero-based. Back up over the queue, with R(q) = 0.
For a matching word ending at j minimize over the first B7 offset
in its own two-byte emission and 2+R(j). At a final overhang
permit all completions and cap j at q. If no known byte remains,
no constraints on further emissions are needed. The dot consumes
a B7, never from its own A1 A4, so necessarily

    2r−e ≥ R+1.

Indeed q+2r−e is the total base consumption before C. Also let
t₀ be the least number of G words covering the pending bytes,
allowing a final overhang. They consume at most q+2 bytes up to
the first coverage of the old queue. Further G words each read
at most three, and the dot at most two. Thus r must be at least

    t₀+1+max(0,⌈(R−3)/3⌉).

The program checks the emission test on all 294 high G rules
emitting B7 when their base word contains none.

After the first dot continue only S. At each cut require a
compatible surviving suffix of at least max(0,e−2r) bytes.
At every possible C entry run the [pair, potential and synchronized
tests](FORWARD_L_ANY.md#from-the-dot-to-c). The traversal uses
full queue equality. For b ≥ 15 partition by the first U transition
reaching at least 14 bytes. Each path crosses once. Earlier states
and converged continuations may be counted more than once.

The run through 680 bits visited 52,797,978 U states, 132,090,427
states before the first dot in the Hanzi search and 4,264,653
after it. Of 625,743 synchronized C tests, none passed both base
price constraints. The earlier 681-bit example with S before G
therefore remains minimal over the stated union of orders.
