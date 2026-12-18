# A lower bound on the C G S U order at 10-L

**At least 675 bits are needed** in the [C G S U
family](SWAP_PRICE.md) if the optimized base first fits version
10-L. The four nonempty segments in physical order use a declared
single-byte page, ordinary Hanzi, shared Hanzi containing a middle
dot, and UTF-8. The same optional ASCII ends are allowed. The
[reader contract](README.md), text, complete raw bytes and level L
are fixed in each comparison. This is an order-specific lower bound.
Attainment and historical priority are open.

## Capacities and coverage

Take x = 1,857 and z = 2,192. A counterexample needs narrow base
price X ≥ x, middle base price Z ≤ z and expanded price Y ≤ 674.
Use m C words, n total Hanzi cells, and b bytes in s UTF-8 scalars,
counting only the non-ASCII words. Put N = m+2n+b and T = m+n+s.
The [alignment proof](SWAP_PRICE.md#2-alignment-can-occur-only-on-the-outside)
gives a strict internal lead in reverse order. The price is at least
104 + 8(m+b) + 13n.

For text without ASCII, check the Byte copy and rounded width tests

    g = 8N + 24T ≥ x
    8N + 15(N−T) − 4((g−x) mod 3) ≥ 4x − 3z.

The implicit copy costs at most 8N + 12T + N−T, below x throughout.
As in [the M calculation](SWAP_M.md), permit aligned words by
replacing them with additional C words. If reserving a leading
implicit Latin-1 word, decrease Y, x and z by 8, 20 and 28 before
testing the rest. This subtracts a singleton, leaves excess
unchanged and preserves the modulo-three calculation on the active
part. The two runs retain 1,061 and 788 count profiles respectively.

With ASCII allow q = 674−104−8(m+b)−13n bits for all remaining
data and headers. Require q ≥ 8 and g+q ≥ x. This leaves 4,400
count profiles with at least 19 C words and at most 30 UTF-8 bytes.
The smaller of the [two implicit copy bounds](SWAP_PRICE.md#with-ascii)
is at most 1,531 bits. The [ASCII width test](SWAP_PRICE.md#5-aligned-ends-with-arbitrary-ascii)
therefore applies. The driver checks the table sizes against all
counts. The allowance W for the two ASCII ends can be reduced to q.

## The UTF-8 edge is already Byte

Scan backwards from the active U end, reversing the order of
words. Express their bytes here in physical order. The base x of
the first active scalar must be a shorter proper suffix of its
UTF-8 spelling y. No scalar omitted from the table can do this
since its only spelling is the UTF-8 identity. A one-byte x is
not native. Over all longer x the only case is BA A5 against
E4 BA A5. Its base assignment is forced to 29. This leaves E4
pending. A continuation of that same base run would need a word
x′ on 29 such that y′ followed by E4 ends in x′. The next active
word belongs to U or S. The catalogue contains no such pair and
a missing UTF-8 identity cannot share page 29.

Thus any pure native block at the U edge is a singleton Hanzi.
The narrow copy uses Byte even in that case, since switching to
Hanzi would spend four more header bits to save three data bits.
An ASCII-only continuation can attach with no extra opening.
The same conclusion at the C edge was proved in
[section 5](SWAP_PRICE.md#5-aligned-ends-with-arbitrary-ascii).
When either aligned end also contains a non-ASCII word the
existing copy of that entire end still works. This proves W = q
suffices, including when b > 2s.

As a check at ceiling 668 the earlier relaxation on the same
ASCII inputs retained 60 nonempty layers and visited 10,712
final states. The improved calculation leaves 47 layers and
4,244 visits. The largest reported intermediate layer goes from
1,655,739 to 143,194 states.

## Two ways to finish an open native block

Follow the [active-run savings](SWAP_PRICE.md#3-keeping-the-two-base-prices-coupled)
of the reverse search. At a partial path let d be the narrow
discount already committed, f the allowed middle discount. Suppose
the open block consists entirely of k eligible words. The previous
relaxation deferred its whole narrow saving and retained its pure
middle bonus. Test two possibilities separately, including
while still extending the UTF-8 part.

* If the block stays pure, its narrow saving is at least 3k on 20
  or max(0,3k−4) on 29. Use the ordinary completion test with this
  added to d. Further extensions of this block need at most three
  middle bits per eligible word.
* If the block becomes mixed, at least one more join on its forced
  page is required. Reserve one join in advance, adding 24 to d
  and 32 to f. Remove the pure bonus already included in f, six
  on 20 or two on 29. The reserved join cannot start a future
  pure Kanji block.

The first k native words in this mixed block can earn at most
max(0,3k−H) of middle savings, where H = 14 on 20 and 18 on 29.
Indeed the mixed block must keep a Byte opening. The endpoint
cluster must pay the full native header before saving even one
bit, by [the native price formula](NATIVE_PRICES.md). Remove
min(3k,H) more points of credit in addition to the bonus. Even
if more native cells enter the same cluster before it becomes
mixed, each adds at most three to the permitted credit.

For ASCII ends only the width difference is needed. The
[difference proof](SWAP_PRICE.md#a-width-difference-that-does-not-require-trimming-guesses)
requires no native credit at all from mixed blocks. The narrow
copy keeps mixed blocks as Byte. Remove the whole 3k in this
case and keep no native credit for later cells in the mixed
block. Pure blocks keep the original bonuses. The search tests
these alternatives in advance and applies the correction to the
stored credit once, when the block becomes mixed.

These substitutions apply to both the ordinary and ASCII
inequalities. In the ASCII case, for example, replacing d by
d+24 reduces the remaining budget by 24 and replacing f by
f+32 gives exactly the eight-bit change from removing one future
join in the width test, before the bonus correction. A state with
an already mixed block uses its corrected credit directly.

## Final page 22

Use the [synchronized circular parser](FORWARD_SWAP.md) with the
reversed rule table. At a C state a step replaces a consumed word
x by a singleton y at the end of the queue. This is the same
queue operation in the working direction. Every rule is high.
The parser checks every two-byte closure is non-native and that
there is no three-byte closing overlap. Thus its bound on
non-native excess can be subtracted from the remaining lead length
to bound future eligible words. Apply it with the maximum allowed
remaining C count. The original [pair tests](PAIR_L.md) and the
other 18 final assignments stay in the search.

## Replay

Run `python3 swap_l.py` after [setup](README.md). The driver compiles
`swap_price.cpp` with QR_SWAP_L, taking the shared parser directly
from `forward_swap.cpp`. It checks 71 literal backwards histories
on 22 through depth five and recovers the positive 460-bit Q
control with discounts 98 and 186.

| Case | UTF-8 byte cap | Nonempty layers | C visits | Terminal contacts |
|---|---:|---:|---:|---:|
| Ordinary | 28 | 62 | 930,189 | 0 |
| Latin-1 reserved | 24 | 47 | 342,392 | 0 |
| With ASCII | 30 | 61 | 288,916 | 0 |

The [replay](out/replay-swap-l.txt) counts raw contacts before any
final filtering. Every case finishes with zero.
