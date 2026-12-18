# Retained labels through 96 bits

Use the retained non-ASCII labels and exact retained opening price
R from NARROW_L.md and ADDITIONAL.md. This is applied separately to
the full and each omitted-header branch. An upper limit t can be used
where only t = 0 is tested. The only loss of native cells used below
is the supplied lower limit on their retained count.

Call the exceptional shared mode S and ordinary Hanzi H. Let G be
Byte on 29, K and B Kanji and Byte on 20, F and T Byte on 26 and
28, C any declared single-byte assignment, and U the unmarked
Latin-1 ending permitted only in reverse. Group equal adjacent
labels and permit a new assignment whenever the catalogue permits.
The transition to U does not require a declaration.

The checker finds possible first and last labels directly, allowing
proper crossings as well as alignment. A start in S leaves AE or B1,
both high. Neither allows a further S step. The S group containing
the dot must consequently have both a predecessor and a successor.
Treat ASCII as free rotations. A reverse U terminal leaves 83, and
neither another U, S nor a word on 29 can have left it since the last
emitted byte in scan order would have to be 83. Omitted UTF-8
identities cannot be starts or terminals.

Undo a terminal assignment on 29, allowing H and G interchangeably.
For residual r, a predecessor q satisfies q+y=x+r in scan order.
The full nonempty closure is {E4,D1} forward and {82} in reverse.
None admits an ASCII rotation or contains the A4 that must remain
after S by PAIR_L.md. Thus no tail entirely on 29 follows the dot.

Enumerating through 96 leaves no case at 84 or 96, and none in
reverse at 80 or 92. With the forward d < 20 bound in shift_exit.py,
no tail entirely on page 20 can follow the dot either. Therefore
forward 88 is impossible. Forward 92 can use only G H S C or
H G S C, requiring t > 0 because every G word has two bytes.

At reverse 88 the remaining layouts begin F S. The mixed B K or
K B ending fails by the reverse closure of LAST_GROUP.md. An
assignment before U has the physical lead 83 and has already spent
one d on the terminal. Apply q+x=y+r in physical order on each
multibyte assignment, admitting any mode and free ASCII rotations.
With at most 14 more d the closure on 20 visits 16,706 queues.
Pages 26, 28 and 29 cannot move beyond 83. UTF-8 identities omitted
from the catalogue cannot start with 83. No queue contains A1 A4.
Thus through d = 15 the only reverse layout is F S C U. By
TERMINAL_PRICE.md reserve three d beyond S. Apply the known-prefix
check to the guaranteed number of retained native cells, all in S.
At d ≤ 4 at most one spare d remains before the dot.

## Full and retained cases

For a full 88-bit pattern with no ASCII, use the
[halfwidth count](TERMINAL_PRICE.md). Without a declared single-byte
page there can be at most 2t + 2 floor(d/2) + 2u + 2 Byte words.
The count remains valid for larger d because each changed halfwidth
word spends exactly two. If this is exceeded, flag 5 retains every
native cell in S. The layouts above force the reverse F S C U
case. The [terminal relaxation](TERMINAL_PRICE.md) permits only
7, 21, 22 and 23 for C at any cost and requires at least three d.
All branches for omitted headers are formed before this test. A
retained 88-bit case with other origins uses only its minimum
retained native count in the prefix check.

## Version 10 results

Use the [same fixed-payload objective](VERSIONS.md) and
[arithmetic](EXPANDED_PRICES.md) with the [additional exterior
and omission cases](H350.md). The replay checks each pattern in
both directions and also checks two Byte prefixes.

| Excluded price | Slack | Profiles | Header patterns | GB tests | Resulting interval |
|---|---:|---:|---:|---:|---:|
| 648 at L | 1,142 | 3,329 | 238 | 73 | 649–687 |
| 436 at Q | 1,262 | 5,568 | 724 | 26 | 437–463 |

At L the original unpruned 92-bit forward case with 28 possible
cells, 24 Byte words and no excess Byte bytes took 305,238,819
visits. The L exclusion also uses the [integer phase prices](PHASE_PRICES.md).
At Q the retained 88-bit pattern with two to four native cells,
26 Byte words, eleven excess Byte bytes, no joins and three d
was excluded in reverse in 10,840,948 visits. In forward order
the label check now excludes this case immediately.

Run `python3 short_labels.py`, `python3 expanded_prices.py` and
`python3 area.py` after the earlier checks in [README.md](README.md).

## Applying complete order bounds at 76 and 104 bits

Take a reverse interval and a version 10 base at L, M or Q.
At 76 retained header bits the possible ends in scan order are
F S B, F S K and F S C. The [last-group closure](LAST_GROUP.md)
excludes both endings on 20. In the remaining order read the
physical segments as C, shared Hanzi S and UTF-8. With **every
opening present**, the [three-segment lower bounds](UTF8_76.md)
are 687, 575 and 505 bits at L, M and Q. The proof allows exterior
ASCII segments and excludes neutral segments between the high
groups. The traversal uses this check only with flag 2, assigned
in `additional.cases` only from the full J = 76 cases. Some full
cases receive flag 0 and remain under the original search.

At 104 retained bits and d ≤ 1 the terminal must be on a declared
single-byte page or undeclared Latin-1. The [label check](short_labels.py)
leaves only F H S C or F S H C, with H denoting ordinary Hanzi
and F UTF-8. The former cannot finish because S C in reverse
needs at least five d by the [pair bound](LAST_GROUP.md).
Read the latter in physical order. These are exactly the four
segments of the [460-bit Q theorem](SWAP_PRICE.md), with lower
bounds of [555 at M](SWAP_M.md) and [671 at L](SWAP_L.md).
For this check require no ASCII and flag 1, which at 104 comes
only from the full J = 104 group. In particular flag 6 for a
lost 12-bit opening cannot use this argument.

The full header condition in each case means that any cropped
exterior high words must belong to the endpoint segments
themselves. The four-segment bound is applied to the **whole**
spelling, including these words. The flags QR_FULL76 and
QR_FULL104 are enabled only at tested prices strictly below
both bounds for the relevant level. The [short-label replay](out/replay-short104.txt)
checks the inventories. At 447-Q row 587 the forward count is
24,929,534. At 546-M row 2,293 it is 4,182,506. The reverse
check now needs zero visits on both. To reproduce, run the
order proofs and `python3 expanded_prices.py --case Q 447
--tight --rows 587 587` or the corresponding M case.

## Extending the full 104-bit test through three d

Keep the no-ASCII condition. The only remaining scan orders
through three d are still F H S C and F S H C, before applying
the last-group test. Use the same [catalogue](short_labels.py).
Read from the terminal in physical order.

* For a non-C ending on 20, the last segment in scan order
  is B or K. An aligned terminal on either uses E9 AC AF
  against E9 AC, leaving AF ahead at a cost of two d. A strict
  crossing is impossible. At the outer edge only page 20
  can remain, and returning to alignment would require a proper
  prefix x of y on 20, which the catalogue excludes. With
  at most one d left, the only continuation on 20 is AF against
  AF. Neither shared nor ordinary Hanzi can start with AF.
* With an ordinary Hanzi last segment, E7 BC 82 against E7 BC
  leaves 82, again costing two d. No further H step is possible.
  The next physical segment D is Byte on 26, 20, 28 or a
  single-byte page, or Kanji on 20. On the multibyte assignments
  no step can increase length with only one d. A missing UTF-8
  identity also preserves length. On singleton pages the only
  continuation is 82 against 82, on 21 through 24. Consequently
  the necessary pair A1 A4 cannot be present at entry to S.

For example the 590th pattern at 447-Q has three native cells,
at most 27 Byte scalars and two d. Its original forward check
made 71,030,627 visits. The full order test closes the reverse
direction without any visits.

## Recognizing a full 76-bit case inside flag 0

The [arithmetic cover](additional.py) sometimes combines full
and cropped profiles. Dominance preserves the header total and
cell field, and only increases limits such as Byte count and
ASCII count. For a 76-bit flag 0 row with zero ASCII, write c
for its cell field and b for its Byte count limit. If an opening
was omitted, the original opening total J must lie in
88, 92, …, 112. This uses the [36-bit loss limit](ENDPOINTS.md).
The original native count h is between c and c+2. Only the
branches losing 28 and 32 bits subtract any from that field.

At tested price Y the Byte data cost P = Y−13h−J must be nonnegative
and divisible by eight. With a narrow base needing at least x bits,
the simple per-scalar Byte copy gives

    16h + P + 24(h+b) ≥ x.

No admissible J,h means every covered profile has all its headers,
so the three-segment proof applies in reverse. For 546-M row
2,300 has c = 6 and b = 35. Divisibility forces h = 6, and even
J = 92 allows only 1,456 bits against x = 1,457. This excludes
the omitted-header alternative by one bit.

## Forward full 76-bit prefixes

A flag-2 profile has all 76 opening bits present, including its
non-ASCII endpoints. See `additional.cases` and the full-header
argument above. [The label check](short_labels.py) permits a
forward interval starting on page 26 to use only F S B or F S C.
At d < 20 the [Shift JIS exit bound](SHIFT_EXIT.md) excludes F S B.
For F S C, the [three-segment proof](FORWARD_76.md) covers all
initial UTF-8 Byte content, a nonempty shared segment containing
the dot, and the final declared singleton page. ASCII can occur
in the two Byte segments. A separate Byte opening would cost
another header, outside the full 76 bits. Neutral segments are
priced independently and can lie only outside the positive lead
because it contains entirely high bytes. These are precisely
the allowed ASCII extensions in that proof.

Accordingly the flag-2 forward traversal can skip all UTF-8 starts
below 659 at L, 555 at M and 499 at Q. The first Byte assignment
can still be 28 or 29. Those branches must be checked. At 547-M
this leaves 632,136 forward and zero reverse visits for the row
`76 3 3 38 16 0 7 2 0 2`. At the following row with one ASCII
character the corresponding counts are 273,743 and zero.

## A divisibility test for full 76-bit profiles

Within the [checked arithmetic range](ENDPOINTS.md), take a
76-bit flag-zero row with no ASCII, at least two required
retained native cells, and native cell field c. Suppose

    Y − 13c − 76 ≡ 0 (mod 8).

Then this row can only cover full openings. To verify this, write
l for the opening loss and h for the original native count.
Divisibility of the original Byte body requires
l + 13(h−c) ≡ 0 modulo eight. Consider the flags before dominance.

* Losses of 12 and 36 leave h = c and fail the congruence.
* A 16-bit loss uses flag 3, except when a neutral segment can
  disappear. That requires ASCII.
* A 24-bit loss gives a minimum retained count of one.
* A 28-bit loss subtracts one cell, giving 41 modulo eight before
  reduction. A 32-bit loss subtracts two, giving 58. Neither works.

These cases exhaust [the branch generation](additional.py).
The dominance test keeps the same flag, opening cost and cell
field. It cannot increase the required minimum or decrease the
allowed ASCII count when covering another row. This proves the
claim. Apply both full-order tests above. In the forward traversal
starts on 28 and 29 still need their own checks.

For example row 4,117 of the tight 447-Q list has c = 7, requires
all seven cells, permits 22 Byte words, and has no ASCII. The
simple all-Byte inequality alone permits a 24-bit loss. The
minimum-count condition rules it out. This leaves 571,765 forward
visits and zero reverse visits.
