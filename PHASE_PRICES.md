# Additive prices for a tail with changing assignments

Consider a retained forward interval with all 104 non-ASCII header bits
present (flag 1), no ASCII and no unspent excess Byte bytes. Suppose
the remaining queue q contains high bytes only, the entire profile has
fewer than 87 Byte words and its d limit is below 12. Test either of
the following situations.

* Before the first dot, a Byte run D is active at header 52 or S is
  active at header 80. After any further words in D there must be S
  and a final group C. In the latter case D is empty. The dot must
  occur in this S. There is exactly room for S if needed and a final
  opening with a 12-bit data header. A final Kanji run is impossible.
  Page 20 singletons preserve A4, and other multibyte assignments
  require unspent excess. Therefore C is a single-byte page directly
  after this S. By PAIR_L and ROUND_PRICE, its page is among
  7, 21, 22, 23 with respective d minima 4, 7, 2, 9. It needs at
  least 9 words, and fewer than 87 words require at least 3 d in C.
* After a dot, a Byte run D on page 22 is active at header 80. The last
  24 bits open a different Byte assignment C. Allow every singleton
  page, including Shift JIS halfwidth. Here S is empty and no direct
  dot exit bound is assumed.

The closing word must align. In a final succession of singletons,
strict crossing would leave the base ahead and subsequent singleton
words cannot recover. Remaining y bytes are high by the catalogue,
so every x in the continuation must also be high.

For each row of the table let A, B and F be additive byte prices in
D, S and C. Row type 1 gives three explicit vectors with A ≤ B ≤ F
pointwise. For type 0, use A = B ≤ 0 and F = 0. Type 2 is for the
second situation only and sets A = F. The two bit masks specify the
applicable current and final assignments. The verifier checks

    P(x) − P(y) ≤ unit + excess·d + kprice·k − dotprice·hit

on every allowed edge in the respective phase, with prices P = A, B,
F. The units are m, h, m−rm and the excess prices dprice, dprice,
dprice−rd. All coefficients and rebates are nonnegative. Thus
q+y=x+r implies P(q) ≤ cost + P(r), and each change of phase can only
raise the price of the residual. Summation to the empty queue gives

    A(q) ≤ m·remainingWords + h·remainingCells
           + dprice·remainingD + kprice·remainingK
           − dotprice − 9rm − 3rd.

For type 2 all three subtractions vanish. Exceeding the bound discards
only final assignments covered by that row. Reject a state only after
all final choices fail. The tests are monotone in the remaining upper
bounds and do not add state to the cache. Linear programming found the
integer tables. Verification requires only exact integer arithmetic.

One further check applies at header 104 in Byte mode on page 20,
even without the high-queue hypothesis. Nonidentical halfwidth words
with y ≥ C0 emit a byte C0..DF that no nonidentity consumes. Their
count must be zero, by the full suffix byte balance after cancelling
identities. Every other nonidentity is x = EF BD y. The residual must
therefore have even length and consist entirely of EF and BD.

## A terminal length bound in reverse

At a reverse state on 22 with no header, join or ASCII allowance
left, read the remaining suffix in physical order starting from
its last step. The first residual is A0 from D0 A0 against D0.
There is no strict crossing in this catalogue. From a nonempty q
replace its first byte y with x appended to the back. Consecutive
base assignment masks within this suffix must be disjoint. The
first suffix step resets the common mask in scan order since a
join is unaffordable. The disjointness condition on subsequent
adjacent masks is symmetric under reversing their order.

Keep the least d for each queue and latest mask. This unrestricted
closure through four d has the following sizes and maxima. The
test ignores compatibility at the boundary with the known prefix.

| d allowance | States | Maximum pending bytes |
|---:|---:|---:|
| 0 | 0 | impossible |
| 1 | 2 | 1 |
| 2 | 7 | 3 |
| 3 | 40 | 5 |
| 4 | 312 | 7 |

## Applying the one-assignment result

In a forward interval before the dot with just enough headers
for S if needed and another 24 bits, fewer than 20 remaining d
force the last assignment to be a single-byte page. This follows
from [the Shift JIS crossing proof](SHIFT_EXIT.md). Use the
[direct length table](ROUND_PRICE.md) to reserve its necessary
words, ASCII steps and d. With only 76 headers in total there is
just one S. At the switch from this S we can also reserve the
individual page minima given above.

The [UTF-8 prefix test](PREFIX_PRICE.md) now allows up to three
spare d. The one- and two-byte dictionary has columns for zero
and one d. For each remaining allowance read only those two
columns. Separately allow every three- or four-byte UTF-8 form
consistent with the observed bytes, including incomplete final
words. These spend two or three d respectively. Also allow a
three-byte base word for an ordinary S cell even without checking
its precise character. All dot base words have at most two bytes.
This gives a lower cost to reach the dot and cannot discard a
permitted continuation.

## Version 10-Q

With the [same capacities and arithmetic](EXPANDED_PRICES.md),
435 bits leaves 1,212 spare points, so use the [two-omission
case](H350.md). There are 4,969 arithmetic profiles. The checks
exclude all 649 retained header patterns in both orientations,
both Byte prefix tests and all 28 GB tests. The forward pattern
with 76 headers, at most three native cells, 26 Byte words, 14
excess bytes, no joins, five d and two Kanji took 58,341,737
visits. The new minimum is at least **436 bits**, compared with
the [463-bit example](VER10.md).

Run `python3 phase_prices.py` to regenerate the transition table
and check all 30 price rows on 60,373 applicable edges. Run
`python3 expanded_prices.py` to repeat the full arithmetic and
interval tests with the prerequisite checks, then `python3 area.py`
to verify the capacity table. The checks use integer arithmetic.

## A single shared Hanzi cell

In a forward 76-bit interval with one native cell and no ASCII,
suppose the first group is UTF-8, the shared cell is still ahead,
and at most six d remain. There is just one final group. By the
[20-unit bound](SHIFT_EXIT.md) it must be C. The two-mark filter
allows page 22, or 7 when four d remain. No low byte can appear,
since all expanded words here contain only high bytes.

For each row of `dot_prices.inc`, let A be its first 128 byte
prices and F its final 128. The verifier checks A ≤ F and the
following inequalities for every applicable catalogue edge.

    A(x) − A(y) ≤ m + tprice·(|y|−1) + dprice·d + kprice·k     on UTF-8
    A(x) − A(y) ≤ h + dprice·d + kprice·k                     on the dot
    F(x) − F(y) ≤ m + dprice·d + kprice·k                     on C

UTF-8 identities absent from the catalogue have zero difference.
The coefficients are nonnegative except for the possible fixed
dot term h. Exactly one dot must follow. The C terminal must align.
Sum as above to bound A(q) using the remaining word, excess, d
and Kanji allowances and one h. Three rows pass 116,820 exact
inequalities. They reduce a forward M case with 41 Byte words,
15 excess bytes and four d from 297,989,273 visits to 778,835.

| Excluded price | Slack | Profiles | Header patterns | GB tests | New floor |
|---|---:|---:|---:|---:|---:|
| 649 at L | 1,192 | 4,157 | 368 | 74 | 650 |
| 537 at M | 1,240 | 5,300 | 502 | 79 | 538 |

Both use the [full and retained label classification](SHORT_LABELS.md).
At M only three profiles reach 1,200, all with 84 non-neutral
header bits. Losing 24 there leaves less than the required 76.
The same replay commands above include these tests.

## Up to three shared Hanzi cells

In the same forward 76-bit UTF-8 case, allow up to three cells in
S and require fewer than 87 Byte words and at most five remaining d.
The last assignment C must spend at least three d on page 22 or
at least four d on page 7, even with free S predecessors. Other
pages are impossible by the [round test](ROUND_PRICE.md). Thus
each remaining UTF-8 or S word costs at most two d for an ending
on 22 or one d for an ending on 7.

Use the preceding inequalities on extra_dot_prices.inc, with the
same A and F notation and with h replaced by the fixed dot coefficient
on a dot. For each other S word, check A(x) − A(y) ≤ h + dprice·d + kprice·k.
The coefficient h is nonnegative and at least the dot coefficient.
Exactly one required dot can therefore receive its own price and
all other S cells, including further dots, can be charged h each.
Allow one fixed dot plus h times the maximum number of extra cells.
Summing to alignment proves the bound. The checker verifies four
rows on 122,628 edges. For a forward pattern with two cells, 27
Byte words, 15 excess bytes, zero joins, five d, two Kanji and no
ASCII, 267,286 visits suffice.

The same two checks apply with ASCII outside the interval. From
a high queue every future UTF-8, S and C word appends only high
bytes. An ASCII rotation would need a low leading byte and cannot
be the first such rotation. The lead stays high by induction. This
argument does not require all the UTF-8 excess to be spent yet.

## Excluding 438 bits at Q

The unrestricted minimum for base version 10-Q is now in
**[439, 460] bits** under the two comparison grammars. At 438 the
slack is 1,362 and the largest s is 1,338. The [fifth exterior
join](REMAINDERS.md) covers these scores. None of the neutral
profiles can omit a header and all specialized GB cases still
permit at most five omitted C words. The arithmetic retains 9,711
profiles. All 1,324 patterns passed in both directions along with
two Byte prefix tests and 56 GB tests.

The first 668 patterns passed without extending the reverse 88-bit
rule. The next 511 used it, the next 137 also used the [reverse
76-bit check](PREFIX76.md), and the final eight used the four
new integer prices. For the last seven the ASCII extension was
enabled as well. The original and extended tests agree on the
exclusion. For the two-cell case with 27 Byte words, 14 excess bytes,
four d, three Kanji and one ASCII, the extension gives 112,256
forward visits, down from 36,177,173 on the same pattern. Run
`python3 expanded_prices.py --case Q 438`
to replay all patterns with all these reductions. The combined
log is `out/replay-Q438.txt`. This sharpens the [earlier lower
bound](EXTENDED_SLACK.md). The [460-bit upper bound](HANZI_SWAP.md)
still comes from a single witness.

## Additional price rows through eight d

The same argument does not impose an upper bound on the number of
shared cells. Apply it before seeing the dot, either during UTF-8
or already in S, with 76 retained header bits and a high queue.
In the latter case no UTF-8 words remain. Allow a single fixed dot
charge and at most the remaining cell count minus one ordinary
charges. The coefficient on the unspent Byte excess is nonnegative,
so including all that excess is safe in either phase.

Each row now has a d cap. Use a row only when at most that many
d remain. With fewer than 87 Byte words the final assignment
must spend at least three d on 22, four on 7 or seven on 21.
Page 23 needs nine and is unavailable. Subtract the relevant
minimum from the cap when checking a UTF-8 or S edge. The four
five-unit rows and six eight-unit rows together pass 323,724
integer inequalities.

The forward known-prefix parser also permits five spare d instead
of three. Use the same recurrence with two more columns of total
allowance. The individual words beyond the short dictionary are
still three- and four-byte UTF-8, charged two and three d. Only
a three-byte word can also correspond to a shared Hanzi cell.
In the forward test with seven shared cells, 22 Byte words,
12 excess bytes, zero joins, eight d, seven Kanji and no ASCII,
the six additional rows alone give 1,379,042 visits. Adding the
extended parser and testing in S gives 539,383.
