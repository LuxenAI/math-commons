# Extending the version 10 arithmetic and checking both ends

Keep the [two Model 2 grammars](README.md) and fix the Unicode text,
every raw byte and the correction level within each comparison. The
objective here is a lower bound across inputs whose optimized base
version is 10. The method below strengthens the tests of individual
cases. A complete exclusion at a particular price additionally
requires every case at that price to pass the search.

## ASCII and two missing headers

The [pressure calculation](EXPANDED_PRICES.md) applies here through
1,440 points of slack. One Numeric segment costs at least 702 points,
one Alphanumeric segment at least 784 and a Byte ASCII character 234.
If two neutral segments occur, both are Numeric and no other ASCII
can occur. The driver enumerates each unordered length pair, paying
the headers and rounding both data costs separately. Their order
does not affect these arithmetic tests. It makes no endpoint deduction
for two segments. No double survives at the three prices below.

| Price to test | Slack | Largest s | Profiles | Retained patterns | GB tests |
|---|---:|---:|---:|---:|---:|
| 653 at L | 1,392 | 1,368 | 10,213 | 1,000 | 196 |
| 541 at M | 1,440 | 1,416 | 12,926 | 1,308 | 231 |
| 439 at Q | 1,412 | 1,388 | 11,223 | 1,493 | 89 |

Here s is the score left after deducting the ASCII charges from
the computed profile. When the implicit-copy argument no longer
forces a declaration in a middle optimum, omit the rounded test.
The [basic price](BRIDGE.md) and [width](WIDTHS.md) inequalities
still apply. A single neutral segment can now coexist with a lost
12-bit opening. Keep that branch even when a neutral segment
separates two equal labels which collapse after removing ASCII.
Each such neutral profile has s < 750 and none allowing a loss has
J = 112, so the precise 100-bit endpoint check on an omission is
unaffected. There is no room for a further omission.

Every retained profile has s < 1,424. Losing 28 header bits would
require at least one Hanzi opening among them. A loss that large
cannot coexist with a neutral segment. Between nonempty parts of
the retained interval, a non-ASCII Hanzi word cannot disappear by
dropping ASCII rotations. Thus a lost Hanzi header also omits at
least one native cell, bringing the cost to 1,400 + 24 = 1,424.
The existing 12, 16 and 24 bit losses suffice. At 264 points per
exterior join, five joins now permit up to six omitted singletons
at the end of the GB search.

## One 12-bit loss at retained price 104

The new flag 6 keeps this case separate from losing 24. A forward
interval starting in Byte on 26 or 28 and ending in a declared
single-byte page C contains every native cell. Both ends can
continue only in Byte. A wholly omitted native segment would have
to be Kanji on 20 since Hanzi requires 16 header bits. At either
end, placing a new segment on 20 also needs a declaration. A
single 12-bit loss cannot pay for both. Neutral rotations within
the interval cannot remove a native word. Separate starting pages
in the cache and retain exact h in profile dominance.

For example a 439-Q test of R=104, h=15, b=15, t=1, u=1 and d≤4
admits a relaxed interval with four native cells and 14 Byte words.
It starts in UTF-8 and ends on 22. The other eleven cells have
nowhere to go. The refined traversal found no contact in 201,367
forward visits and 49 reverse visits.

## Omitted words from aligned ends

Consider a full R=104 forward profile with no ASCII, no excess
Byte bytes, initial page 29 and final single-byte page C. Let
h and b be its exact counts of native and Byte words. Let n,m
be their retained counts and v the number of greedy joins inside
the interval. Then

    (h−n) + (b−m) ≤ u−v + [h>n] + [b>m].

The first segment is ordinary Hanzi since a Byte word on page
29 would require positive t. All omitted words are from the
initial Hanzi or final C. The initial omitted Hanzi must align
scalar by scalar. The only positive base departure would leave
82 ahead of another Hanzi word, an impossible first byte.
A negative departure leaves A6, AE or B1. None can return to zero
in Hanzi by [the inverse closure](hanzi_exit.py). The lead cannot
skip zero because its magnitude changes by at most one per step.
Thus before a first retained positive expanded lead there is no
such departure. Every omitted final C word must also align since
the expanded side can never gain on a singleton and the whole
payload ends aligned.

Each nonempty omitted piece can therefore be covered by one
base run. Square brackets are one for a true comparison and zero otherwise. Concatenating these two covers and a minimum cover of
the retained interval proves the bound. For example, the 541-M
case with h=17, b=27 and u=3 admitted n=12, m=27, v=3 before
this check. Five omitted words exceed the permitted one.
A search with the weaker constant two gave 105 further contacts.
All have m=27, d=6, no Kanji, and (n,v) among (13,1), (14,2),
(15,3). In each, the left side exceeds the right by one.

In the same case no omitted word can be eligible for Kanji. The
aligned initial words are forced to 29 and C contributes only
one-byte words. If h>n the first word is multibyte, so the implicit
Latin-1 prefix credit is zero. Use these facts in the middle-price
test from [H350.md](H350.md). An alternative base factorization
is covered by its own traversal. Applying both changes excludes
the 541-M pattern in 126,378,636 forward visits and no reverse
visits. This count includes the initial and refined passes.

### An extra Latin-1 prefix

A related inequality works with **one lost 12-bit opening**, no
ASCII, zero Byte excess, and the same 29 and C endpoints. Keep only

    h − n ≤ u − v + [h>n].

A missing Kanji segment would require a change to 20, impossible
with the available opening. A missing Byte run in the same assignment
on 29 would need a multibyte word, and an adjacent Byte run on C
could be merged. Thus the only new possibility is an initial
undeclared Latin-1 run. The [reverse endpoint check](short_labels.py)
shows that a base lead in that run can first appear only via
`C3 83` against `C3`. The remaining 83 cannot precede another
Latin-1 word or a word on 29. Since one-byte expanded words cannot
pull ahead, the prefix is aligned. The argument above still makes
all omitted initial Hanzi a single base run. This bound needs only
the exact native count h. Dominance in flag 6 preserves h and can
increase u.

At price 542 for M, the retained 104-bit pattern with h = 18,
b ≤ 24, u ≤ 1, d ≤ 6 and k ≤ 3 admitted 30 terminal contacts in
the relaxed traversal. All had n = 12 and v = 1, with either 18
or 19 retained Byte words. The missing six native words alone would
save at least five more openings. The refined pattern closes after
18,836,785 forward visits and no reverse visits. The check uses
the existing `-DQR_SIX` option.

## Additional label checks

The [short-label enumeration](short_labels.py) now extends through
120. Reverse order at 108 and 120 leaves no layout. A UTF-8 start
costs 24 and the number of Hanzi openings is a positive multiple
of three. Without any other mode, three Hanzi openings cost 84.
The only possible extra 12 at 120 can pay for unmarked Latin-1
at the end or a Byte mode on 29 next to ordinary Hanzi. Neither
can close after the shared mark, by [the terminal checks](SHORT_LABELS.md).
Forward at 108 the start must be Hanzi.

With zero Byte excess, the [Hanzi layout test](hs_price.py)
also excludes 100 and 124. Both need at least two Hanzi openings
and hence four by the residue modulo 12. Four already cost 112.
There is no way to use just 12 more because page 29 Byte requires
positive excess, page 30 has no Byte mode and no other assignment
has yet been declared.

## A single d at 112

With at most one d, a forward ending must be C by
[the terminal check](TERMINAL_PRICE.md). The label enumeration
leaves an initial Byte segment on 26, 28 or 29, then either BK or
KB before or after S, then C. A direct S to C transition costs at
least two d, ruling out the orders with B and K before S.
Consequently the successive header totals must be 24, 52, 76, 88
and 112, with the dot already seen by the switch to 20. At the L
test with 13 to 17 native cells, up to 38 Byte scalars, two excess
bytes, no ASCII and one d, varying the limits on (u,k) over (2,4),
(1,11), (0,18) yields 231, 138 and 44 forward visits. All fail.

## Four d at 116

Use the zero-Byte-excess hypotheses in [HS_PRICE.md](HS_PRICE.md)
with no ASCII, up to two joins, at most 24 native cells, fewer than
87 Byte words and at most four d. Keep the labels H,S,K,B,C from
that proof. The [Shift JIS theorem](SHIFT_EXIT.md) rules out a
suffix entirely on 20 after S, even with changes of mode. The same
layout enumeration then leaves the seven strings in HS_PRICE.

In HSBKC, HSKBC and HSCKB, reaching the marked dot through the
initial H and S needs at least three d by the verified prefix test.
The terminal always spends one or more d. In HSCKB an ending in B
can only shorten by using a changed halfwidth word, costing two d.
This rules out HSCKB. In the first two layouts exactly three d have
been spent at the dot and stay spent until C. The other four
layouts end directly in C after S. They must reserve three d for
C by [the synchronized pass bound](ROUND_PRICE.md). At most one
d can be spent on their entire prefix through S. Apply these checks
at each label change. For the L profile h≤21, h≥18, b≤33, u≤1,
d≤4 and k≤6 the forward search takes 417,461 visits. Removing the
join allowance and increasing k to 13 gives 44,523. Both exclude
their intervals. The reverse direction lacks a start.

Use `python3 short_labels.py` and `python3 hs_price.py` after the
[earlier checks](README.md). The additional interval options in
`expanded_prices.py` are `-DQR_SIX` and `-DQR_FOUR116`.

## Excluding 439 bits at Q

The 11,223 arithmetic profiles above reduce to 1,493 retained
patterns and 89 GB tests. Both orientations of every pattern
and all GB tests were excluded. The minimum over inputs with a
version 10-Q base is therefore **440 to 460 bits**. The upper end
is attained by the [four-segment example](HANZI_SWAP.md).
This result leaves the minimum grid at version 5.

When the retained headers cost 76 and the first label is UTF-8,
the next label must be S. A final Kanji segment is impossible
forward by the catalogue and in reverse by the [exit closure](LAST_GROUP.md).
Thus every retained native cell is in S, even if headers were lost
outside the interval. At every UTF-8 cut, the first h known bytes
of the queue, where h is the minimum retained cell count, must
parse into base words for UTF-8 followed by S, possibly ending
within a word. At least h base bytes will be consumed by the S
cells alone. The [prefix parser](EXPANDED_PRICES.md) can therefore
use this depth in both orientations, truncating it to 31 bytes.
For h=7, b=22, t=12, u=0, d≤8, k≤7 and no ASCII, the forward
traversal took 460,188 visits. The reverse one took 1,569,067.
The subsequent [pair charge](PREFIX76.md) excludes this reverse
pattern before traversal.

The same replay option also checks full 100-bit forward intervals
when h is between 4 and 31, t+u≤11, ASCII count ≤2, b>t, b<87 and
d≤2. The [shapes](short_labels.py) start in F, G or T. A direct
exit from S with 24 header bits is impossible by the
[last group](LAST_GROUP.md) and [round bounds](ROUND_PRICE.md).
In every other shape the second label is S. The Byte prefix test
permits all three starts, allows two ASCII rotations and charges
only t and joins on that prefix. It reached at most three S cells
through and after the mark. The catalogue rules out a final Kanji
word. Every native cell is therefore retained, since the ending
and starting labels are Byte and no label was lost. We need a K
between them. This leaves just the endings S K C, S K G and
S B K B. The second cannot supply a singleton, which b>t requires.
The last ends entirely on 20, impossible below the
[Shift JIS threshold](SHIFT_EXIT.md). Thus keep S K C and reserve
one d for the terminal word. When the start is UTF-8 the remaining
budget through the dot is at most one d. For the 541-M pattern
h=5, b=37, t=10, u=0, d≤2, k≤2 and no ASCII, this reduces
forward visits from 117,913,836 to 43,316,361.

Run the [prerequisites](README.md), then
`python3 expanded_prices.py --case Q 439` and `python3 area.py`.
The replay includes `-DQR_REVPAIR` for both the prefix restrictions
and [reverse suffix prices](LAST_GROUP.md). The recorded discovery
log joins complete ordered blocks of 91, 22, 1, 1,305 and 74
patterns. We checked the concatenated inputs against regenerated
cases and required a forward and reverse result in order for each.
A check without the extra restriction on omitted 12-bit openings
at R=104 also covers the same case with that restriction.
The single-command replay uses all the restrictions throughout.
Traversal counts can therefore differ.

## Excluding 653 bits at L

The 10,213 profiles at 653-L reduce to 1,000 retained patterns
and 196 GB tests. Both orientations, the two extra prefix checks
and all GB tests passed. The range is **654 to 687 bits** across
all inputs with base version 10-L. The smallest grid remains 37×37.

The recorded test joined blocks of 4, 2, 57 and 937 complete
patterns. We compared their concatenated inputs, GB test inputs
and ordered results with the regenerated cases as above. The
replay command is `python3 expanded_prices.py --case L 653`.
The two examples with 116 bits of headers above are patterns
three and four in this run. The reverse suffix tests are
described in [the last group proof](LAST_GROUP.md).

## Excluding 541 bits at M

The bound for the minimum over all version 10-M inputs is
**542 to 554 bits**. The [four-segment example](v10_further.py)
uses 554. The new exclusion covers all 12,926 profiles at 541,
with 1,308 retained patterns in each direction and 231 GB tests.
Five blocks of 110, 1, 245, 4 and 948 complete patterns were
checked against the regenerated inputs as above. The second
block is the 17-cell case with 105 apparent contacts described
in the [aligned-end argument](#omitted-words-from-aligned-ends).
The replay command is `python3 expanded_prices.py --case M 541`.

The first search on one retained 76-bit pattern used 40,573,081
visits forward. The [additional prices](PHASE_PRICES.md#additional-price-rows-through-eight-d)
give 4,611,714 on a separate check. Both exclude this case with
five shared cells, 36 Byte words, 14 excess bytes, zero joins,
at most seven d and two Kanji, and no ASCII. The reverse direction
is impossible without traversal.

## Higher test prices

These profile counts describe the next arithmetic tests. A lower
bound also needs successful traversals on every retained case.

| Price to test | Slack | Largest s | Profiles | Retained patterns | GB tests |
|---|---:|---:|---:|---:|---:|
| 654 at L | 1,442 | 1,418 | 12,049 | 1,110 | 265 |
| 542 at M | 1,490 | 1,466 | 15,071 | 1,505 | 257 |
| 440 at Q | 1,462 | 1,438 | 13,562 | 1,754 | 90 |

Through 1,512 spare points a second neutral segment may occur.
Three would require at least 2,106. Even the cheapest pair and
one additional ASCII character in Byte mode would need 1,638. Enumerate unordered
pairs of Numeric or Alphanumeric segments, rounding their costs
separately. Use only the total count, data cost and score. No
endpoint inference or digits-only test is applied to a pair.
At the three prices in the table there are respectively 8, 7 and
0 profiles with two neutral segments. One neutral segment plus
an omitted 12-bit opening can now occur at J=112. In that case
skip the specialized endpoint test at retained price 100.

An omitted 28 header bits requires 12+16. The Hanzi opening
requires a missing cell by [the same argument](#ascii-and-two-missing-headers).
Allow that branch with h−1 native cells at most and at least
max(1,h−⌊(s−1,400)/24⌋), requiring s≥1,424. The next possible
loss of 32 bits costs at least 1,600. The earlier five-join cap
also persists since six joins need 1,584. Failure of an endpoint
shortcut only enlarges the traversal.

## Excluding 440 bits at Q

All 1,754 retained patterns were excluded in both directions and
the 90 GB tests passed. With the 13,562 arithmetic profiles above,
the new floor for a base requiring version 10-Q is **441 bits**.
The best verified input remains at **460**. The eight profiles with
s≥1,424 all have J of 84 or 96. A loss of 28 would leave at most
68 header bits. The positive interval requires at least 76.

Run `python3 expanded_prices.py --case Q 440` after the checks in
[README.md](README.md). We checked 1,726 complete patterns with
the earlier rules, then used the new price and prefix restrictions
for the final 28. Ordered inputs, both results per pattern, both
prefix checks and the complete list of GB tests were checked as
above. The first of those 28 patterns has four S cells, 25 Byte
words, 14 excess bytes, zero joins, at most seven d and five Kanji
and no ASCII. The forward search required 2,763,117 visits. The
reverse branch was excluded before traversal.

## Five incoming queues for a final multibyte page

Consider the forward search with every non-ASCII opening retained
(flag 1, R = 100 or 104). A strict crossing on page 20 would finish
the positive interval with an extra BD on the base side. No other
assignment can follow without a new opening. The [recovery
check](after_shift.py) finds only BD and EF BD BD as subsequent
base leads with the same assignment. Neither can rotate ASCII or
recover. The full payload must align, so no such crossing is possible.

Allow every word on the final assignment, including changes between
Byte and the native mode. Starting at alignment, enumerate all
one-step endings with q+y=x. Undo earlier steps by matching y to
the end of x+r, leaving a nonempty q. Include low-byte rotations.
Dijkstra on these inverse arcs gives the complete list below. The
numbers are the least remaining d.

| Final assignment | Positive queues with their costs |
|---|---|
| 20 | EF BD (2), BD EF (2), EF BD BD EF (4) |
| 29 | E4 (2), D1 (3) |

Now suppose a single-byte page C is active, exactly 24 header bits
remain, t is positive and none of t has been spent. A first retained
Byte word growing the queue would already have spent t. Thus the
start is native and cannot conceal omitted excess Byte words there.
Another C would leave nowhere to spend t. The last group must use
Byte on 20 or 29 because F and T cannot end the interval and a
24-bit Kanji group has no Byte word. The transition costs all 24
bits. At least one Byte word is required on the final page.

Apply the [two-mark inequalities](PAIR_L.md) while still on C and
the queue is high. No ASCII step is possible and a C word cannot
align before the required final page. Charge 128d+1 for each C
word. In place of the usual C terminal, seed every single byte,
internal ordered pair and wrapping ordered pair of each queue in
the table with 128 times its cost plus one. This charges the final
page for only one Byte word. Every mark has a descendant in a seed
at the transition. Each computed distance must be at most 128 times
the remaining d allowance plus the remaining Byte count.

Run `python3 before_multi.py`. The independent Python replay derives
the five queues, checks local inequalities and compares all 2,626,560
C++ table entries including the unused page 14. In the 654-L case
with h=22, at least 18 cells retained, b=32, t=1, u=2, d≤7, k≤4
and no ASCII, the forward traversal fell from 48,645,834 visits to
18,064,186. Reverse visits stayed at 85. This tests one pattern.

## Excluding 441 bits at Q

For a version 10-Q base the general minimum lies between **442
and 460 bits**. The 441-bit test has 1,512 spare points, 16,589
profiles with s at most 1,488, 2,179 retained patterns and 102
GB cases. Four patterns needed exact Byte endpoint rechecks.
The arithmetic includes 14 profiles with two neutral segments.
We regenerated and compared the complete ordered case lists, both
directions for each retained pattern, both prefix checks and every
GB result. See `out/replay-Q441.txt`. Run
`python3 expanded_prices.py --case Q 441` after the prerequisites
in [README.md](README.md). Later pruning can reduce visit counts.

The same arithmetic can be tested through 1,562 spare points,
still below 1,584 for a sixth join, 1,600 for two omitted Hanzi
openings and 1,638 for two neutral segments plus a Byte ASCII
scalar. Keep the explicit assertion s < 800 for any profile with
a neutral segment, since the elementary 702-point estimate no
longer guarantees it. The actual maxima for such profiles at
442-Q, 543-M and 655-L are 774, 752 and 704. Passing those checks
alone does not exclude any of these three prices.

## Excluding 542 bits at M

The lower bound at version 10-M is **543 bits**, eleven below
the best example. The 15,071 arithmetic profiles include seven
with two neutral segments. All 1,505 retained patterns and 257
GB cases passed. In pattern 124, one missing opening allowed a
Latin-1 prefix. The [missing Hanzi argument](#an-extra-latin-1-prefix)
eliminated all 30 partial matches.

Run `python3 expanded_prices.py --case M 542` after the checks
in [README.md](README.md). The initial verification used the
first ten patterns, then 113 more, pattern 124 separately and
the remaining 1,381 in order. We checked the concatenated inputs
against a new run of the generator and required both directional
results for every pattern, both prefix checks and all GB results.
See `out/replay-M542.txt`.

## Excluding 654 bits at L

The general lower bound is **655 bits**. With 1,442 points of
slack we checked 12,049 profiles, 1,110 retained patterns and
265 GB tests. The four runs covered the first 9, the next 50,
the next 11 and the final 1,040 patterns. We matched the ordered
inputs against fresh arithmetic and checked both directions
per pattern, both prefix results and every GB result. Pattern
70, with 104 retained bits, h = 22, b = 33, t = 0, u ≤ 3 and
d ≤ 6, took 989,624,493 forward visits. See `out/replay-L654.txt`.
Replay with `python3 expanded_prices.py --case L 654`.

## Excluding 442 bits at Q

The new minimum is bounded below by **443 bits** and above by
[460](HANZI_SWAP.md). At 442 the arithmetic retains 19,243
profiles with s up to 1,538, including 46 with two neutral
segments. The search excludes all 2,487 retained patterns in
both directions, verifies both prefix tests and excludes the
138 GB cases. See `out/replay-Q442.txt`. Replay with
`python3 expanded_prices.py --case Q 442` after the shared
prerequisites in [README.md](README.md).

## Arithmetic through 1,612 spare points

The previous unordered-pair enumeration still covers the neutral
segments. A third requires at least 2,106 points and a pair plus a
Byte ASCII character needs 1,638. The maximum residual s in the
following checks is 1,588, below the 1,600 points needed for a
32-bit header loss.

| Test | Slack | Max s | Max s with neutral | Profiles | Two neutral | Patterns | GB tests |
|---|---:|---:|---:|---:|---:|---:|---:|
| 655 L | 1,492 | 1,468 | 704 | 14,695 | 56 | 1,399 | 255 |
| 543 M | 1,540 | 1,516 | 752 | 18,059 | 32 | 1,816 | 281 |
| 443 Q | 1,612 | 1,588 | 824 | 23,067 | 141 | 2,915 | 127 |
| 544 M | 1,590 | 1,566 | 802 | 21,795 | 132 | 2,237 | 354 |
| 656 L | 1,542 | 1,518 | 754 | 17,910 | 128 | 1,735 | 331 |

In every neutral profile with s ≥ 800 the full opening price J
is below 92. Losing a 16-bit opening would leave R below 76.
The [previous Hanzi argument](#ascii-and-two-missing-headers)
therefore still covers every relevant loss. Six exterior joins
would need 1,584 points. All ten profiles at or above that
threshold have J = 84 or 96. Neither price can occur in full
by [the label calculation](SHORT_LABELS.md). The branches for
lost openings are already retained separately. Neither the GB
ending test nor the estimate using five joins is used at those J.

Run `python3 endpoint_checks.py` to check the table. It verifies
the arithmetic only. The proofs for individual prices also need
the complete searches.

## Excluding 543 bits at M

The general 10-M minimum is at least **544 bits**. This leaves
ten bits to the [554-bit example](554_M.md). We checked regenerated
inputs and both directions for each of the 1,816 patterns, both
Byte prefix checks and all 281 GB cases. One 104-bit pattern
required a second search with exact counts. It allowed 19 native
cells, 24 Byte words and zero excess bytes. The forward search
reported 101,198,199 visits. See `out/replay-M543.txt` and run
`python3 expanded_prices.py --case M 543` after the prerequisites
in [README.md](README.md). Subsequent shortcuts can reduce visits.

## Reserving enough for the last assignment at 112

Use [the retained labels](SHORT_LABELS.md). The label replay
now also checks the following restrictions with positive Byte
excess. These apply to the retained interval, including the branches
with missing exterior labels.

Forward at R=112, every surviving label sequence starts on F, G
or T, includes exactly one S and has no ordinary Hanzi. Suppose
d < 20 and the second label is not S. An ending in S K B or
S B is impossible by the [Shift JIS bound](SHIFT_EXIT.md).
The only remaining shapes are

    (F, G or T) (B K or K B) S C.

Thus reaching 48 or 60 bits of headers before the dot requires
assignment 20. Reserve two d for C and raise that to three when
fewer than 87 Byte words are available, by the [ordered ending
test](ROUND_PRICE.md). Each B and K word before S must respect
that reserve.

In reverse at R=100, an intervening assignment between F and S
would leave only K, B or C after S. Each of these [direct
exits](LAST_GROUP.md) needs five d. At R=112 an intervening
assignment could additionally leave a mixture of K and B, or
one assignment then unmarked Latin-1. The mixtures cannot end
by the same last-group closure. For the unmarked cases the
[reverse terminal test](SHORT_LABELS.md#full-and-retained-cases)
requires at least three d. The only possible start is therefore
F followed immediately by S if R=100 and d≤4, or R=112 and
d≤2. Check the known UTF-8 queue through the dot with all d still
available at that point.

Run `python3 short_labels.py` and the [prerequisites](README.md).
The replay flag is `-DQR_LAYOUT112`. For the 655-L pattern
R=112, 15 to 19 native cells, at most 36 Byte words, one excess
byte, two joins, three d, seven Kanji and no ASCII, the refined
forward search reports **39,002 visits**. A sample of the earlier
search already exceeded three million. With just one join and
up to 14 Kanji the refined forward count is **7,787**.

## The penultimate assignment at 100

In a forward R=100 interval with fewer than 87 Byte words and
d≤2, an exit directly from S is impossible. Page 20 is excluded
by the [Shift JIS result](SHIFT_EXIT.md), any other multibyte page
fails by the [one-assignment test](ONE_ASSIGNMENT.md), and C needs
three d by the [ordered passes](ROUND_PRICE.md). Hence the second
label is S by the [label replay](short_labels.py). Reserve one d
for the terminal word. This applies at every cell count, including
when all native cells could be in S. At a UTF-8 start, apply the
known-byte parser with this reserve.

In either direction, if R=100 and d≤1, the terminal catalogue
requires C or a reverse unmarked ending. The latter can only
follow F S B K or F S K B. The [unmarked closure](SHORT_LABELS.md)
cannot reach the dot through assignment 20. A C exit directly
from S needs at least two d forward or five in reverse. Therefore
the four labels have successive header totals 24, 52, 76 and
100, with S second and C last. At full price, no native cell
can be omitted beside either Byte endpoint. If the third label
is Byte all native cells are in S, so require the full cell count
there. This last test is only applied to full patterns, for which
dominance preserves the exact count.

Run `python3 short_labels.py` and the other
[prerequisites](README.md). The interval option is
`-DQR_SINGLE100`. The 443-Q case with one to three retained
native cells, 28 Byte words, ten excess bytes, one join, one d,
six Kanji and no ASCII takes 65,941,560 forward and 845,787 reverse
visits. Reducing both the join limit and d to zero, and allowing
13 Kanji, takes zero visits in both directions.

## Excluding 655 bits at L

The general version 10-L minimum is at least **656 bits**.
The [681-bit example](681_L.md) leaves a 25-bit gap. At 655,
14,695 profiles reduce to 1,399 patterns. The first 18 were
checked before adding the [112-bit layout restriction](#reserving-enough-for-the-last-assignment-at-112).
The other 1,381 were checked with the forward restriction. Both
blocks together match the regenerated ordered inputs in full.
Every pattern passed in both directions, both Byte prefixes passed
and all 255 GB tests passed. The GB case with 27 cells, no
excess Byte length, four allowed joins, 13 d, seven Kanji and
28 singletons took 97,941,735 prefix and 56,027,919 suffix visits.

See `out/replay-L655.txt`. Use
`python3 expanded_prices.py --case L 655` after the
[prerequisites](README.md) for a single replay using the latest
restrictions throughout.

## Excluding 443 bits at Q

Every expanded encoding with a version 10-Q base needs **at least
444 unpadded bits**. The [460-bit example](HANZI_SWAP.md) leaves a
16-bit gap. The full comparison keeps the scalar string, payload
bytes, Q level and reader contract fixed within each pair. The
minimum ranges over every input in the two grammars.

At 443, the [1,612-point arithmetic](#arithmetic-through-1612-spare-points)
gives 23,067 profiles. The 2,915 patterns passed in both directions,
including two checks with exact Byte counts. The three consecutive
blocks of 666, 372 and 1,877 patterns used progressively stronger
restrictions. We verified all their inputs against a single ordered
regeneration. The header searches recorded 410,192,822 forward and
489,402,424 reverse visits. Both prefix checks passed, as did all
127 GB tests.

See `out/replay-Q443.txt`. After the [prerequisites](README.md),
run `python3 expanded_prices.py --case Q 443` for one replay with
the latest restrictions. Later pruning can reduce the visit counts.

## Arithmetic through 1,662 spare points

The next three candidate prices require three adjustments.

* Two neutral segments and a Byte ASCII scalar cost at least 1,638.
  Enumerate that case as well, including two Numeric triples at the
  threshold. Three neutral segments would cost at least 2,106.
* A neutral segment can separate two Hanzi runs of the same label.
  When dropping the separator merges those runs, a 16-bit opening
  can disappear without losing a native cell. At s ≥ 800 allow the
  entire cell count and a minimum of max(1,h−floor((s−800)/24)) on
  that branch. Every neutral profile has s below 1,200. Without a
  neutral segment, a 32-bit loss must omit two Hanzi openings and
  hence two cells. This costs at least 1,648, above every s below.
* Six exterior joins now fit in some profiles. Add the sixth join
  to the estimate for determining whether a C page is compulsory.
  The GB tail can omit seven singletons including a first word
  without a join. Use `-DQR_SEVEN` in this price range.

| Case | Slack | Max s | Max neutral s | Profiles | Two neutral | Patterns | GB tests |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q 444 | 1,662 | 1,638 | 874 | 27,322 | 369 | 3,509 | 166 |
| M 545 | 1,640 | 1,616 | 852 | 25,362 | 318 | 2,514 | 397 |
| L 657 | 1,592 | 1,568 | 804 | 21,132 | 336 | 1,930 | 415 |

Run `python3 endpoint_checks.py` to reproduce these counts, including
57, 22 and zero profiles with s ≥ 1,584 respectively. The possible
16-bit loss with a neutral separator affects 25, nine and two profiles.
These are inputs to the exhaustive search, so the table alone establishes
no new exclusion at these prices.

## Excluding 656 bits at L

The general 10-L minimum is **at least 657 bits**. There are
24 bits between this floor and the [681-bit construction](681_L.md).
The proof fixes text, full payload and L within each comparison.
It imposes no particular prefix or segment order.

At 656 the slack is 1,542. The [arithmetic](endpoint_checks.py)
leaves 17,910 profiles. Both directions of all 1,735 retained patterns
passed, followed by the two Byte checks and all 331 GB tests. The
106th pattern (104 header bits, 20 to 24 native cells, 30 Byte words,
no Byte excess, two joins and eight d) used 479,317,058 forward
visits. The last GB case required 67,541,767 prefix visits and
1,785,013 suffix visits.

See `out/replay-L656.txt`. The original run predates the optional
free-G and ASCII B/K reductions. The ordered pattern and GB lists
agree exactly with regeneration. Run
`python3 expanded_prices.py --case L 656` after the
[prerequisites](README.md) to repeat with the newer reductions.

## Excluding 544 bits at M

At **545 to 554 bits** the 10-M interval now has a nine-bit gap.
The [554-bit example](554_M.md) uses the same Unicode string, bytes
and level within the comparison. The exclusion below allows all
inputs with a 10-M base.

At 544 the slack is 1,590. The [profile replay](endpoint_checks.py)
generates 21,795 possibilities. The search excluded every one of
the 2,237 retained patterns in both directions, both Byte prefixes
and all 354 GB tests. The first 634 patterns were run before the
additional short-opening cuts, the next 144 before the [circular
reduction](CYCLIC_G.md), and the rest with that reduction. It
eliminates pattern 779 immediately. The merged pattern and GB
inputs matched separate regeneration in order.

See `out/replay-M544.txt`. Run
`python3 expanded_prices.py --case M 544` after the
[prerequisites](README.md) to use the current tests throughout.

## Excluding 444 bits at Q

The general version 10-Q minimum is **at least 445 bits**. This
leaves 15 bits up to the [460-bit example](HANZI_SWAP.md). The
comparison fixes text, payload, level and reader contract for
each input and tests all layouts.

The [1,662-point arithmetic](#arithmetic-through-1662-spare-points)
produces 27,322 profiles. Regeneration confirmed the 3,509 retained
patterns in order. Both directions passed on every pattern,
with 1,211,041,476 forward visits and 537,560,021 reverse visits.
The two Byte checks and all 166 GB cases passed as well.

The first 672 patterns used the original traversal. For number
673 the original forward run completed in 465,104,306 visits.
The reverse run uses [the seven-unit bound](DIRECT17.md) and
completes in 18,039,788 visits. Patterns 674–676 use the
[forward reach test](DIRECT17.md#a-forward-test-before-the-mark).
The remaining 2,833 patterns used the original traversal.
See `out/replay-Q444.txt`. Use
`python3 expanded_prices.py --case Q 444` after the
[earlier checks](README.md) for a replay applying all these
reductions throughout.

## Arithmetic below 1,800 spare points

Three lost openings cost at least 1,800. Without a neutral segment,
a loss of 32 is two lost 16-bit Hanzi openings. Both must lie
outside the retained interval and each has at least one cell. A
declaration change costs 12, so a 32-bit loss cannot include one.
Consequently this case needs s ≥ 1,648, J ≥ 108 and h ≥ 3. Search
J−32 with between max(1,h−floor((s−1,600)/24)) and h−2 retained
cells. The upper and lower endpoints allow further cells to fall
outside the interval even if they share a retained opening.

A neutral segment costs at least 702, leaving s < 1,200. Two
leave s < 600. These cases need no new loss, even if deleting a
neutral separator collapses equal labels. At most six omitted
joins fit, since seven cost 1,848. The single-byte ASCII count
outside the neutral segments is at most seven. Keep the separate
implicit-copy and version conditions in [the code](expanded_prices.py).

| Price | Slack | Max s | Max neutral s | Profiles | Eligible for 32 loss | Patterns | GB tests |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q 445 | 1,712 | 1,688 | 924 | 32,083 | 4 | 3,981 | 201 |
| M 546 | 1,690 | 1,666 | 902 | 30,162 | 8 | 3,027 | 441 |
| L 658 | 1,642 | 1,618 | 854 | 25,476 | 0 | 2,334 | 410 |
| Q 446 | 1,762 | 1,738 | 974 | 38,196 | 24 | 4,672 | 191 |
| M 547 | 1,740 | 1,716 | 952 | 36,146 | 15 | 3,729 | 502 |
| L 659 | 1,692 | 1,668 | 904 | 30,721 | 3 | 2,878 | 513 |

Run `python3 endpoint_checks.py` for the counts in
`out/replay-1800.txt`. These counts precede the optional
[split-copy](SPLIT_COPY.md) and [neutral-block](NEUTRAL_BLOCKS.md)
bounds and require a traversal to establish exclusions.

## A Byte run before omitted ordinary Hanzi

The flag 6 bound with a 29 start, single-byte C ending and no
ASCII continues to hold with **arbitrary excess Byte bytes**.

    h − n ≤ u − v + [h>n]

A lost 12-bit opening cannot hide an exterior Kanji group.
Both endpoints use other pages and a change of assignment and
a segment cost at least 24. A lost Hanzi group would itself cost
at least 16. The only omitted native cells therefore belong to
the initial group on 29. The one additional label can be implicit
Latin-1 or Byte on 29 before ordinary Hanzi. All non-ASCII labels
inside the retained interval must remain.

In either 29 mode the expanded word is the same high pair. A
base departure from alignment would leave 82 on 29 or 83 on
implicit Latin-1. Neither can start another word of either
page. The interval itself begins with a strict expanded gain, so
there cannot be a base departure immediately before that gain
either. An expanded departure on 29 leaves A6, AE or B1. The
[reverse closure](SHORT_LABELS.md) of a later alignment on 29
is E4 and D1, disjoint from all three. The lead cannot skip
alignment on these two-byte words. Thus all omitted initial
29 words align and can use the same base assignment. Their
native cells alone save at least h−n−1 openings. The argument
requires only the exact h and an upper bound on u. Both remain
valid under flag 6 dominance.

At 545-M, tight pattern 192 has 17 native cells, 25 Byte words,
one excess Byte byte and at most one join. A relaxed contact
uses 12 native cells and spends the join. Its five missing
native cells require at least four additional joins. The refined
run excludes the pattern in 15,339,496 forward visits and 34
reverse visits. Run `python3 short_labels.py` and
`python3 expanded_prices.py --case M 545 --tight --rows 192 192` to check.

## Excluding 545 bits at M

The 10-M price is **546 to 554 bits** across all inputs. The upper
endpoint comes from the [554-bit construction](554_M.md). Both
grammars preserve the same text, bytes and level for each comparison.

At a ceiling of 545 the slack is 1,640. The 25,362 arithmetic
profiles from the [earlier check](#arithmetic-through-1662-spare-points)
leave 1,885 header patterns and 283 GB tests after the additional
neutral and split-copy bounds. All patterns passed in both
directions. The run recorded 1,395,032,615 forward and 158,348,362
reverse visits, seven exact Byte-count rechecks, both Byte prefix
checks and all GB cases. The final GB case examined 12,507,242
prefixes, with 24,085 reaching the mark.

The first 28 patterns used the reverse 82 test. Patterns 29–191
included the additional label restrictions. From pattern 192
through the end the replay also used the aligned 29 argument
above. Independently regenerated inputs match all three parts in
order. See `out/replay-M545.txt`. After the [prerequisites](README.md),
run `python3 expanded_prices.py --case M 545 --tight` to use the
current cuts throughout. Intermediate visit totals can then differ.

## Excluding 445 bits at Q

The 10-Q price lies between **446 and 460 bits**. The upper end
uses the [460-bit input](HANZI_SWAP.md). The lower end covers all
inputs under the same text, byte and two-reader contract at Q.

At a ceiling of 445 bits the slack is 1,712. Of the 32,083
arithmetic profiles, only four can afford the 32-point loss
identified above. After the [neutral-block](NEUTRAL_BLOCKS.md)
and [split-copy](SPLIT_COPY.md) bounds, the ordered replay
checked 2,990 patterns in both directions. All passed, including
one exact Byte-count recheck. The totals were 1,373,283,675
forward and 187,939,114 reverse visits. A single 92-bit opening
pattern required 481,956,163 forward visits. Both Byte prefixes
and all 132 GB cases passed. The input lists matched independent
regeneration.

See `out/replay-Q445.txt`. After the [prerequisites](README.md),
run `python3 expanded_prices.py --case Q 445 --tight` to include
all current reductions. The recorded run predates the 37-word
entry tests and can have more intermediate visits.

## Arithmetic below 1,848 spare points

The [800-point implicit bound](IMPLICIT_PRICES.md) allows two
additional narrow L prices in the profile enumeration. The following
six ceilings extend the arithmetic checks. These counts alone do
not exclude any price.

| Test | Slack | Max s | Profiles | Eligible for 32 loss | Eligible for 36 loss | Patterns | GB tests |
|---|---:|---:|---:|---:|---:|---:|---:|
| L 660 | 1,742 | 1,718 | 36,122 | 8 | 0 | 3,305 | 603 |
| Q 447 | 1,812 | 1,788 | 45,138 | 28 | 0 | 5,582 | 240 |
| M 548 | 1,790 | 1,766 | 41,765 | 32 | 0 | 4,214 | 580 |
| M 549 | 1,840 | 1,816 | 49,762 | 62 | 0 | 5,025 | 642 |
| L 661 | 1,792 | 1,768 | 43,169 | 30 | 0 | 3,929 | 618 |
| L 662 | 1,842 | 1,818 | 51,807 | 29 | 4 | 4,723 | 757 |

Allow losing three 12-bit openings at s ≥ 1,800, with J ≥ 112
so at least 76 bits remain. A fourth opening costs another 600
points, and replacing even one by a Hanzi opening adds 200. Keep
between max(1,h−floor((s−1,800)/24)) and h native cells. Seven
exterior joins or eight Byte ASCII words would already exhaust
this range. One neutral segment leaves s < 1,146 and two leave
s < 444, so their previous loss cases still suffice. The
[isolated header bound](ISOLATED16.md) is applied in the traversal
after generating these lists.

Run `python3 endpoint_checks.py` to reproduce the counts in
`out/replay-1848.txt`. The numbers precede the optional tight
reductions. The most recent L ceiling has 3,418 tight patterns
and 488 GB cases.

## Excluding 657 bits at L

**The minimum for a version 10-L base lies between 658 and 681
bits.** The upper end is [attained](681_L.md). The lower bound
applies to all inputs with the same Unicode text, raw bytes and L
within a comparison.

At 657 bits the slack is 1,592. The 21,132 profiles yield 1,389
header patterns and 284 GB tests with the tight reductions. Both
orientations completed, with 3,533,400,128 forward and 78,074,851
reverse visits. Three exact Byte-count rechecks passed. Pattern
130 alone needed 1,753,570,203 forward visits. Both Byte prefix
tests and all GB cases passed.

The recorded traversal in `out/replay-L657.txt` combines the first
129 patterns with a run from 130 including the [37-word
test](ENTRY_SPAN.md) and a separate GB pass. The ordered inputs
match the regenerated lists. The [isolated Hanzi
test](ISOLATED16.md) now also applies. Repeat with
`python3 expanded_prices.py --case L 657 --tight` after
[setup](README.md). Intermediate visit counts can differ.

## Excluding 658 bits at L

**A version 10-L base requires at least 659 expanded bits.**
The [681-bit example](681_L.md) still supplies the upper bound.
The [direct order](FORWARD_L.md) attains its own minimum there.
The general problem permits all orders.

At 658 the score leaves 1,642 points of slack. The 25,476
profiles in the arithmetic table reduce to 1,729 header
patterns and 239 GB tests with the tight reductions. All
patterns passed in both directions. The [ordered
replay](out/replay-L658.txt) contains 649,808,865 forward
visits and 47,727,441 reverse visits, the two Byte prefix
checks and all 239 GB results.

Run `python3 expanded_prices.py --case L 658 --tight`
after [setup](README.md). The recorded run used the checks
through [PRE30](PRE30.md). Later necessary conditions can
reduce the visit totals. No count of visits alone is an
exclusion. The replay must finish with every case closed.

## Excluding 446 bits at Q

**A version 10-Q base requires at least 447 expanded bits.**
The [460-bit input](HANZI_SWAP.md) still gives the upper bound
under the same text, byte and correction-level contract.

At 446 the slack is 1,762 points. The 38,196 arithmetic profiles
reduce to 3,560 ordered patterns and 98 GB cases with the tight
checks. Both directions passed, with 461,005,795 forward visits,
551,364,794 reverse visits and six exact Byte-count rechecks.
The [replay](out/replay-Q446.txt) includes both Byte prefix checks
and all GB cases. Regeneration matched the ordered pattern lists
for rows 1–816, row 817 and the remainder. The middle row alone
used 9,969,799 forward and 11,279,267 reverse visits.

Run `python3 expanded_prices.py --case Q 446 --tight` after the
[prerequisites](README.md). The recorded parts use different
subsets of the current pruning rules. The visit counts can decrease
when applying them all.

## Excluding 546 bits at M

**A version 10-M base needs at least 547 expanded bits.**
The [554-bit input](554_M.md) gives the upper bound under
the same text, complete bytes and level M within each comparison.

At 546 there are 1,690 spare points and 30,162 arithmetic
profiles. The tight checks leave 2,369 header patterns and
285 GB tests. The [ordered replay](out/replay-M546.txt) records
2,027,524,854 forward visits, 695,444,825 reverse visits,
four exact Byte-count rechecks, both Byte prefixes and every
GB result. The regenerated input lists match all eight parts.

* Rows 1–248, [249](ISOLATED16.md), 250–642 and 643–1,229
  use successive sets of prefix and endpoint checks.
* [Row 1,230](TERMINAL83.md) uses the 693-bit exclusion.
  The following run covers rows 1,231–2,292.
* Rows 2,293–2,299 use the complete three-segment bound.
  The remainder includes the [one-bit test at 2,300](SHORT_LABELS.md).

Use `python3 expanded_prices.py --case M 546 --tight` after
the [prerequisites](README.md). Applying the current tests
throughout can decrease the intermediate visit totals.

## Excluding 659 bits at L

**An optimized 10-L base requires at least 660 expanded bits.**
The [681-bit construction](681_L.md) gives the upper bound.
The text, raw bytes and correction level are fixed for each input.

At 659 there are 1,692 spare points and 30,721 arithmetic profiles.
The tight generation leaves 2,142 header patterns and 344
GB2312 tests. The [ordered replay](out/replay-L659.txt) records
1,149,293,910 forward visits and 332,366,627 reverse visits.
The first 147 patterns use the earlier guards, 148–151 and
152–2,142 use the [position test](POSITION.md). All GB cases
were checked separately using the [marked prefix](GB_MARK.md).
The replay verifies each ordered input range and both directions.
Run `python3 expanded_prices.py --case L 659 --tight` after
[setup](README.md). Enabling all newer guards together can
reduce the intermediate visit totals.

## Excluding 547 bits at M

**The general minimum at 10-M lies between 548 and 554 bits.**
This holds at the same text, raw payload and level M within each
comparison. The [554-bit control](554_M.md) gives the upper end.

The 547-bit case has 1,740 spare points. The tight arithmetic
retains 27,262 profiles, 2,925 patterns and 340 GB2312 tests.
The [ordered replay](out/replay-M547.txt) checks both directions
with 685,393,055 forward and 257,923,685 reverse visits, 18 exact
Byte-count rechecks, both Byte prefixes and the full GB list.
Each original row was compared with the regenerated input list.
The parts cover 1–303, 304–320, 321–325, 326–2,907 and 2,908–2,925.
The last part uses the [full opening test](SHORT_LABELS.md#forward-full-76-bit-prefixes)
on UTF-8 starts, including rows with ASCII. Reproduce with
`python3 expanded_prices.py --case M 547 --tight` after [setup](README.md).
The latest rules can further reduce visits on the earlier parts.

## Excluding 447 bits at Q

**A version 10-Q base requires at least 448 expanded bits.**
The [460-bit example](SWAP_PRICE.md) gives the upper bound.
Each comparison fixes Unicode text, complete bytes and level Q.

At 447 bits the slack is 1,812. The tight arithmetic retains
33,554 profiles. The [ordered replay](out/replay-Q447.txt)
checks all 4,312 header patterns in both orientations, with
962,906,984 forward visits and 321,766,246 reverse visits,
seven exact Byte-count rechecks, both Byte prefix tests and
151 GB2312 cases. Regeneration matches every input range.

The first three parts cover rows 1–586, 587–589 and 590–2,175.
The [one-join bound](ONE83.md) resolves 2,176–2,181. The next
part covers 2,182–4,116. The last 196 use the
[full opening congruence](SHORT_LABELS.md#a-divisibility-test-for-full-76-bit-profiles).
Reproduce with `python3 expanded_prices.py --case Q 447 --tight`
after [setup](README.md). Using every current exclusion throughout
may further reduce intermediate visit totals.

## Checking Q at 448 bits

The full slack is 1,862. The earlier [1,848 test](#arithmetic-below-1848-spare-points)
bounds the spare score s of an individual surviving profile.
The two numbers can be separated. The initial enumeration uses the
full slack. Three neutral segments cost at least 2,106. Two neutral
segments leave at most 458 and one leaves at most 1,160, so the same
loss cases suffice. Eight ASCII words in Byte would cost 1,872.

Apply the width and rounding tests to every profile before checking
s. The largest s is **1,838**, enough for three missing 12-bit
openings, below the cost of seven lost exterior joins. The largest
s with neutral material is 1,074. This preserves the earlier
per-profile thresholds without assuming the initial slack is
smaller than 1,848.

The [arithmetic replay](out/replay-1862.txt) gives 52,282 profiles.
Of these, 413 have s ≥ 1,584, 527 allow a neutral collapse, 53
permit 32 bits lost and five permit 36. There are 6,323 header
patterns and 266 GB tests before tightening, 4,682 and 158 after.
Run `python3 endpoint_checks.py` and
`python3 expanded_prices.py --case Q 448 --tight` after
[setup](README.md). The arithmetic alone leaves 448 open.

## Excluding 660 bits at L

**Every input requiring version 10-L in the strict grammar needs
at least 661 bits in the expanded grammar.** The
[681-bit example](681_L.md) gives an upper bound. The exact price
within the remaining 20 bits is open. Text, raw payload and
correction level are fixed in each comparison.

At 660 bits, the total slack of 1,742 permits 36,122 arithmetic
profiles. The tight checks leave 24,613 profiles. The
[ordered replay](out/replay-L660.txt) covers 2,322 header
patterns both ways, with six exact Byte-count rechecks,
1,014,828,636 forward visits and 18,266,360 reverse visits.
It also checks both Byte prefixes and all 387 GB2312 cases.
The consecutive blocks cover rows 1–178, 179–181, 182–191,
192–197 and 198–2,322. All original rows matched regeneration.

Run `python3 expanded_prices.py --case L 660 --tight` after
[setup](README.md). The replay used earlier filters on some
blocks. The [40-bit continuation rule](WORDS104.md) now further
reduces some counts. These are traversal sizes, independent of
the bit prices.

## Excluding 548 bits at M

**The corresponding 10-M minimum lies between 549 and 554 bits.**
See the [554-bit example](554_M.md). Slack 1,790 permits 41,765
profiles. The tight checks leave 30,585. The
[ordered replay](out/replay-M548.txt) covers 3,142 header patterns
both ways with 12 exact Byte-count rechecks, 504,427,138 forward
visits and 144,064,222 reverse visits. Both Byte prefixes and
396 GB2312 cases passed. The original rows matched the regenerated
lists across blocks 1–319, 320–326, 327–581, 582–590 and 591–3,142.

Run `python3 expanded_prices.py --case M 548 --tight`. The last two
blocks use the [late UTF-8 bounds](LATE_F.md). Earlier rows
may take fewer visits with the current build. The new global
floors follow from both exclusions and the previous 659-L and
547-M proofs.

In the checkpoint archive, `python3 replay_endpoints.py` performs a
shorter [coverage audit](out/replay-endpoints-661.txt) on these two
ordered replays. It regenerates and hashes all four input lists,
checks both directions, matches retries to their counts, and verifies
the two stored log digests. The full search commands above rerun the
exclusions themselves from source. The [160-cell check](out/replay-area-661.txt)
confirms minimum versions at every level and exact bit prices in 157
cells. The open cells are 10-L, 10-M and 10-Q.

## The 448-bit Q contact with one ASCII byte

[The full 104-bit endpoint calculation](ASCII104.md) closes row
441 at 448-Q. Its candidate can be rendered as a real 448-bit
expanded symbol, but the corresponding strict optimum needs 1,247
middle-width bits. Version 10-Q holds only 1,232. The stronger test
uses the first high word to show that a leading implicit declaration
discount is unavailable. The [reader and arithmetic checks](out/replay-ascii104.txt)
cover this contact. Ruling out a whole price still requires all the
other rows and the GB2312 checks.

## Excluding 448 bits at Q

**A version 10-Q base needs at least 449 expanded bits.**
The [460-bit construction](HANZI_SWAP.md) gives the other end of
the remaining interval. The version minimum remains 5.

The [ordered traversal](out/replay-Q448.txt) covers 4,682 header
patterns in both directions. It records 333,987,448 forward
and 111,120,990 reverse visits with eight exact count retries.
The split at row 441 uses [the one-ASCII test](ASCII104.md)
from that row onward. All 158 GB2312 cases also close. This
uses the same [two-width argument](PRESSURE.md) and the same
fixed-payload assumptions as at 447.

Use `python3 expanded_prices.py --case Q 448 --tight` to repeat
the search. The present code enables the new test from the first
row, so visit counts may fall. With the archive available,
`python3 replay_endpoints.py` independently regenerates both
ordered lists, checks every line of the saved transcript,
and compares hashes and visit totals. The [coverage report](out/replay-endpoints-449.txt)
and [160-cell matrix](out/replay-area-449.txt) include this price.

## Excluding 661 bits at L

**The general 10-L interval is now 662 to 681 bits.** The
[ordered traversal](out/replay-L661.txt) excludes 661 without
requiring a particular segment order. Its 2,847 header patterns
produced 1,095,951,170 forward and 73,778,745 reverse visits.
No exact count retry was needed. The 350 GB2312 cases also
finished without a terminal. As at 660, the 681-bit upper end
is [attained](681_L.md).

Run `python3 expanded_prices.py --case L 661 --tight` to
recompute the exclusion. This search can use the full 104-bit
ASCII test throughout. The saved run predated that refinement
and used the weaker pruning rule. Run `python3 replay_endpoints.py`
on the archive to [audit the ordered lists](out/replay-endpoints-662.txt)
and `python3 area.py` to reproduce the [matrix](out/replay-area-662.txt).

## Arithmetic below 2,000 points

These are **candidate searches**. The arithmetic alone does
not rule out the listed prices. Here s is the score available
after accounting for ASCII, the last two columns are counts after
the tighter tests, and the profile counts precede them.

| Test | Profiles | Peak s | With neutral | With two neutral | s ≥ 1,848 | Tight patterns | GB cases |
|---|---:|---:|---:|---:|---:|---:|---:|
| L 662 | 51,807 | 1,818 | 1,054 | 414 | 0 | 3,418 | 488 |
| M 550 | 59,036 | 1,866 | 1,102 | 404 | 31 | 4,568 | 458 |
| L 663 | 60,707 | 1,868 | 1,104 | 464 | 40 | 3,698 | 512 |
| Q 449 | 61,997 | 1,888 | 1,124 | 426 | 46 | 5,448 | 143 |
| M 551 | 68,414 | 1,916 | 1,152 | 454 | 77 | 4,938 | 539 |
| Q 450 | 72,872 | 1,938 | 1,174 | 476 | 159 | 6,515 | 194 |

At s ≥ 1,848 permit a seventh omitted join in the compulsory
C test. Eight joins cost 2,112. The GB suffix may omit up to
eight singletons since its first need not cost a join. The
`QR_EIGHT` check allows that many for the entire new traversal.
For L at 662, s never reaches 1,848 and the earlier test suffices.

The enumeration includes eight ASCII Byte words whenever affordable.
Every surviving profile with only Byte ASCII has at most seven.
A neutral segment leaves s below 1,200 and two leave less than 600
after width tests. Three would cost at least 2,106 before those
tests. The earlier lost-opening alternatives therefore suffice.
In particular replacing one of three missing 12-bit openings by
a 16-bit opening would require 50·(12+12+16) = 2,000 points.

Run `python3 endpoint_2000.py` to check the [six arithmetic
profiles](out/replay-endpoint-2000.txt). The driver checks every
neutral threshold and the maximum ASCII count independently for
each price.

## Excluding 549 bits at M

**The general 10-M interval is now 550 to 554 bits.** The
[ordered traversal](out/replay-M549.txt) covers 3,833 header
patterns and 396 GB2312 tests. It took 742,296,230 forward and
1,943,421,267 reverse visits with seven exact Byte-count retries.
Neither direction produced a surviving plan. The [554-bit input](v10_further.py)
still attains the upper end. With its initial 11 characters
and 22 bytes fixed, the [prefix proof](PREFIX_M11.md) excludes
every lower price, regardless of the rest of the input.

Run `python3 expanded_prices.py --case M 549 --tight` for a new
traversal. The archived run used the earlier test through the
first 393 patterns. The remaining 3,440 patterns used the
[104-bit ASCII exclusion](ASCII104.md) and include the GB tests.
Run `python3 replay_endpoints.py` to [check the combined
lists](out/replay-endpoints-550.txt), and `python3 area.py` to
recompute the [160 version and price floors](out/replay-area-550.txt).

## Excluding 449 bits at Q

**A strict 10-Q minimum forces at least 450 expanded bits**
under the original reversible tables. The 460-bit construction
still fits version 5. This proof compares the original two grammars.
The paired decoder experiment has different premises.

The [ordered search](out/replay-Q449.txt) excludes the 5,448
header patterns and 143 GB2312 cases from the
[sub-2,000 arithmetic](#arithmetic-below-2000-points). It covers
515,787,199 forward visits and 2,607,024,847 reverse visits.
One row required an exact Byte-count retry at 13 native cells,
20 Byte words and two extra bytes. The longer GB suffix allowance
applies throughout. The bidirectional exclusions and terminal tests
are the same as in the [preceding Q proof](#excluding-448-bits-at-q).

Recompute with `python3 expanded_prices.py --case Q 449 --tight`.
The archive includes an [audit](out/replay-endpoints-450.txt)
using `python3 replay_endpoints.py` to regenerate the ordered
input lists and check coverage, visit totals and all three hashes.
Use `python3 area.py` for the [160-cell matrix](out/replay-area-450.txt).

## Excluding 662 bits at L

The general expanded optimum for a strict 10-L minimum lies
between **663 and 681 bits**. Use the original reversible
grammars. The [upper example](681_L.md) remains feasible.

At 662 the [arithmetic](#arithmetic-below-2000-points) allows at
most 1,842 spare points. The six-join and seven-singleton limits
therefore still apply. The [ordered replay](out/replay-L662.txt)
excludes 3,418 header patterns and 488 GB2312 cases. It records
2,019,982,564 forward visits and 2,522,381,006 reverse visits.
No exact-count retry was needed.

The [interval checker](narrow_l.cpp) now skips impossible
partial matches when building the search tables. In scan order
write x and y for the two spellings. A nonempty queue r strictly
shorter than x can lead to a match only if r is a prefix of x.
With i = len(r), compare x and r+y. Either can be a prefix of
the other exactly when x[i:] and y agree through the shorter
length. The same criterion applies in reverse scan order after
reversing both words. Use it for both page-specific and global
tables. No complete-word lookup changes.

Run `python3 overlap_guard.py` to rebuild the 182,170 rules and
check this equivalence on all 472,825 proper splits. The
[replay](out/replay-overlap.txt) keeps 1,410 of 236,348 forward
and 1,116 of 236,477 reverse entries. The 662-bit run uses
the original indexing through row 3,120 and the filtered indexing
thereafter. An overlapping run agreed on 376 direction counts.

Run `python3 expanded_prices.py --case L 662 --tight` to redo
the full exclusion. The archive includes a [shorter coverage
check](out/replay-endpoints-663.txt) from `python3 replay_endpoints.py`
and the [160-case summary](out/replay-area-663.txt) from
`python3 area.py`.

## Excluding 550 bits at M

**The general minimum for a strict 10-M input is 551 bits.**
The [matching witness](551_M.md) uses 44 characters
and 63 bytes. Keep the same raw bytes, Unicode text and level M
when changing grammars. This result transfers to the declared
paired comparison by the [divergence bound](PAIRED_BITS.md).

The 550-bit arithmetic above gives 4,568 retained header patterns
and 458 GB tests. The [full-opening tests](FULL128.md) resolve
rows 5, 8 and 12. The [single missing opening](ASCII6.md)
resolves row 419. All four were checked afresh in both directions.

For row 4,560 the retained opening cost is 76. There is no ASCII
and there are at most 39 non-ASCII Byte words. Its native count
is two before allowing for hidden Hanzi cells. There can be at
most two such extra cells by the [omission calculation](additional.py).
For the original opening sum J and native count h we have

    550 = J + 13h + 8(b + t).

Since J is a multiple of four, h is 2 modulo 4. In the range 2
through 4 this forces h = 2. If any opening were missing, J ≥ 88.
The strict narrow all-Byte cover would then cost at most

    16 × 2 + (550 − 26 − 88) + 24 × (2 + 39) = 1,452.

This is below the required 1,457. Thus all openings are present
despite the low retained minimum. Use the same three-segment tests
as for [complete 76-bit profiles](SHORT_LABELS.md). The checker
uses this refinement only for this exact profile and price. The
final nine rows and GB tests were run in a separate batch.

The [saved search](out/replay-M550.txt) accounts for 1,125,624,833
forward and 1,956,830,521 reverse visits, including nine retries
using exact Byte counts. All GB cases are excluded. Run
`python3 expanded_prices.py --case M 550 --tight` for a fresh
traversal. Run `python3 replay_endpoints.py` to regenerate the
two [ordered lists and audit the transcript](out/replay-endpoints-551.txt).
Run `python3 area.py` to check the [160 price floors](out/replay-area-551.txt).

### Three M551 profiles

The next price has 4,938 header profiles. The [three new
endpoint checks](M551.md) use the original opening price to
restrict the missing native cells. They rule out three apparent
contacts at retained prices 128, 128 and 116. Row 525 gives a
[realizable 551-bit solution](551_M.md) after adding one initial cell.

## Excluding 450 bits at Q

**A strict version 10-Q minimum requires at least 451 expanded
bits.** The [460-bit construction](HANZI_SWAP.md) leaves nine
bits unresolved. Version 5-Q remains attainable.

Apply the [arithmetic below 2,000 points](#arithmetic-below-2000-points)
with 72,872 profiles and peak score 1,938. There are 159 profiles
where seven omitted joins can be affordable. Allow seven in the
compulsory C test and eight singletons in the GB suffix throughout.
Use the same [bidirectional and terminal exclusions](#excluding-449-bits-at-q)
as at 449. The [traversal](out/replay-Q450.txt) excludes all 6,515
retained header patterns and 194 GB2312 cases. It records
2,204,574,267 forward and 2,165,939,429 reverse visits with six
exact Byte-count retries.

Recompute with `python3 expanded_prices.py --case Q 450 --tight`.
The [coverage audit](out/replay-endpoints-Q451.txt) from
`python3 replay_endpoints.py` regenerates both ordered inputs and
checks the saved coverage. Run `python3 area.py` for the
[160-cell table](out/replay-area-Q451.txt).

## Extending the score range

The [score table](out/replay-endpoint-2012.txt) extends the
[earlier calculation](#arithmetic-below-2000-points). These are
input lists for testing candidate prices.

| Test | Slack | Profiles | Peak s | With neutral | With two neutral | s ≥ 1,848 | Tight patterns | GB cases |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| L 664 | 1,942 | 72,118 | 1,918 | 1,154 | 514 | 82 | 4,487 | 506 |
| Q 451 | 2,012 | 84,906 | 1,988 | 1,224 | 526 | 216 | 7,144 | 178 |

The initial slack at Q passes 2,000, but every retained arithmetic
score s stays below it. Three neutral segments would cost at
least 2,106. The Byte-only ASCII maximum remains seven.
Exactly twenty Q profiles with a neutral segment have s ≥ 1,200.
Their opening costs J are 76, 84, 88 and 96 with multiplicities
8, 6, 4 and 2. Each has J − 24 < 76, so none can lose two openings.
The existing alternatives for a single loss still include the
case of equal Hanzi labels separated by a neutral segment. Two
neutral segments leave s below 600 in both tests.

Run `python3 endpoint_2000.py` for all eight inputs. See
[three Q451 rows](Q451.md) for an application and the
[sharp reverse ending](DIRECT31.md) for the new search rule.

## Excluding 663 bits at L

**The minimum expanded price for a strict 10-L input lies
between 664 and 681 unpadded bits.** The [681-bit example](681_L.md)
attains version 5-L. The lower bound holds across segment orders
with the same raw bytes, text, pinned readers and level L. It
also applies to the declared paired optimizer by [the divergence
bound](PAIRED_BITS.md).

The [score enumeration](#arithmetic-below-2000-points) leaves
3,698 header patterns and 512 GB2312 tests. At 663 bits there
are 40 profiles that can afford seven omitted joins. Use the
eight-singleton allowance and the [endpoint checks from
662 bits](#excluding-662-bits-at-l). The only unresolved pattern
in the first 301 was row 301. Its one missing 12-bit opening
forces an initial alignment that the [candidate with 13 retained
cells](ASCII6.md#one-missing-opening-at-663-bits-for-l) cannot
satisfy. Rechecking the whole row with this condition excluded
both directions.

The [saved traversal](out/replay-L663.txt) combines rows 1–300,
the separate test of row 301, then rows 302–3,698 followed by
the complete GB list. It accounts for 4,709,454,446 forward
and 447,806,976 reverse visits without exact Byte-count retries.
The coverage check regenerates both ordered input lists, checks
the saved digest, then inspects each row and total. The visit
counts measure the search work. Establishing the exclusion
itself requires the traversal.

Use `python3 expanded_prices.py --case L 663 --tight` to repeat
the search. Run `python3 replay_endpoints.py` for the
[coverage audit](out/replay-endpoints-L664.txt), `python3 area.py`
for the [160 inputs](out/replay-area-L664.txt), and
`python3 paired_bits.py` for the [transfer](out/replay-paired-bits-L664.txt).

## Excluding 451 bits at Q

**Strict 10-Q now requires at least 452 expanded bits.** The
[460-bit witness](HANZI_SWAP.md) leaves eight bits open. As at
450, preserve the text, raw bytes and correction level. This
bound transfers to the paired search by [the separation
theorem](PAIRED_BITS.md).

The [score analysis](#extending-the-score-range) gives 84,906
profiles, 7,144 retained patterns and 178 GB cases. Two apparent
contacts in the earlier traversal were false positives. The
[three-row analysis](Q451.md) rules them out and handles a
112-bit opening case. For the final 69 patterns the retained
opening price is 76. Write b for the number of non-ASCII Byte
scalars and d for the strict excess after native discounts.

* In [reverse order](RETAINED76.md), b + 2d ≥ 61 even if some
  exterior groups were omitted. The saved pass uses only 48.
* For a [forward UTF-8 start](RETAINED_FORWARD.md) with d < 20,
  the three retained groups force b + 2d ≥ 43. Other starting
  pages still get a full search.

The [saved traversal](out/replay-Q451.txt) takes rows 1 through
7,075 from the original pass, replacing 245, 302, 711, 731 and
3,537 with complete rechecks including the [112-bit
test](TURN112.md). The two weight checks cover the remaining
rows alongside the regular search. The two Byte prefix passes
and all GB tests ran together with that final group. Across
both directions the interval search made 1,069,418,352 forward
visits, 238,096,209 reverse visits and 11 exact-count retries.
Visits measure work and may decrease when using stronger pruning.

After setup run `python3 retained76.py` and
`python3 retained_forward.py` for the weight checks, then
`python3 expanded_prices.py --case Q 451 --tight` to repeat
the traversal. Run `python3 replay_endpoints.py` for the
[archive audit](out/replay-endpoints-Q452.txt), which regenerates
the input lists and checks the digests, line order and totals.
See the [price table](out/replay-area-Q452.txt) and
[paired transfer](out/replay-paired-bits-Q452.txt).
