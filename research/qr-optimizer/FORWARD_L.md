# A sharp 681-bit bound for the direct version 10-L family

Use the [paired Model 2 comparison](README.md) with identical Unicode
text, complete raw bytes and correction level L. The base first fits
version 10. Consider expanded spellings with these four segments.

| Segment | ECI | Body |
|---|---:|---|
| UTF-8 Byte | 26 | One ط, bytes D8 B7 |
| Shared Hanzi | 30 | One ·, bytes A1 A4 |
| Ordinary Hanzi | 29 | Any g ≥ 1 cells |
| Byte | C | Any m ≥ 1 non-ASCII words on one declared single-byte page |

**The exact minimum narrow price in this family is 681 data bits.**
The [681-bit example](681_L.md) attains it with ECI 22 and moves
from 10-L to 5-L. The [extension to ASCII and aligned UTF-8
prefixes](FORWARD_L_ENDS.md) preserves this price, as does
[any UTF-8 prefix before ط](FORWARD_L_REPEAT.md). Other endings
and segment orders remain open here. Historical priority is unverified.

## Replay

Run `PYTHONPATH=.deps:. python3 -B forward_l.py` after setup. The
[driver](forward_l.py) builds [the checker](forward_l.cpp) in a
temporary directory. It includes the catalogue reader, assignment
discount update, pair and potential checks and synchronized parser
from [the Q traversal](forward_swap.cpp). See the
[initial exclusion](out/replay-forward-l.txt),
[669–674 replay](out/replay-forward-l-extra.txt) and
[675–680 replay](out/replay-forward-l-top.txt) for counts and
elapsed times. To repeat either exact range including its control,
use the same command with `--slices 669 674` or `--slices 675 680`.

The 681 control has base prices 1,860 and 2,188 bits and moves from
10-L to 5-L. Both readers check the same text and the binary reader
checks the payload. Disjoint cuts check the two base optima and
[projection](PROJECTION.md) checks the expanded price. With g = 28
and m = 23 the search must recover the known contact at discounts
76 and 172. Only this control limits the lead to ten bytes and fixes
the entry to C. Negative searches use every possible lead length.

The replay counts include any states revisited across independent
ranges or parts. The first row covers the seven pages that need a
search after the eleven elementary exclusions below.

| C pages | Prices | G states | Candidate C starts | Pass circular test | Exact C states | Contacts |
|---|---:|---:|---:|---:|---:|---:|
| 4, 7, 9, 15, 21, 23, 24 | ≤ 680 | 51,275,753 | 460,840 | 14 | 13 | 0 |
| 22 | ≤ 668 | 7,186,475 | 96,339 | 35,215 | 1 | 0 |
| 22 | 669 | 9,760,686 | 164,539 | 2 | 43 | 0 |
| 22 | 670 | 3,100,981 | 11,996 | 0 | 0 | 0 |
| 22 | 671 | 5,676,340 | 122,159 | 1 | 1 | 0 |
| 22 | 672 | 15,111,004 | 259,626 | 3 | 26 | 0 |
| 22 | 673 | 3,154,180 | 10,485 | 0 | 0 | 0 |
| 22 | 674 | 16,563,044 | 548,495 | 10 | 29 | 0 |
| 22 | 675 | 17,045,613 | 297,309 | 6 | 11 | 0 |
| 22 | 676 | 9,423,230 | 48,956 | 0 | 0 | 0 |
| 22 | 677 | 29,670,316 | 1,008,328 | 31 | 187 | 0 |
| 22 | 678 | 29,067,988 | 912,052 | 6 | 392 | 0 |
| 22 | 679 | 26,627,523 | 349,849 | 1 | 3 | 0 |
| 22 | 680 | 38,475,931 | 1,142,875 | 33 | 143 | 0 |
| 22 control | 681 | 8,062,678 | 3 | 3 | 41 | 1 |

For 669–680 the checker takes all count profiles at each exact
price after the count cover below. There are 24 profiles.
For each, g and m are fixed. Early closure is still allowed with
the full remainder made of identities. These rows and the
681 control use the synchronized circular test described below.
The other rows use the original circular test.

For a partial ECI 22 calculation the optional arguments
`--extend 672 15 22 1` check a 672-bit ceiling for g from 15
through 22 in one part. A partial range cannot raise the family
bound by itself. Splitting a range into more parts partitions by
a deterministic function of the queue after 15 G cells. Every
state enters one part. Equivalent continuations in different
parts can be visited twice.

## Forcing the first two base words

Choose a base spelling of minimum middle price Z. Let X be the
minimum narrow base price. Then X ≥ 1,857 and Z ≤ 2,192. All
counts fit at narrow widths for the tested prices. The only way
to spell the two initial scalars against the known bytes is D8
followed by B7. The first forces 24 and the second can remain
on 24, saving an assignment opening. The prefix forces a base
declaration. It leaves the expanded stream two bytes ahead, with
pending string q = A1 A4.

For a base word x and expanded word y require q+y = x+r, with r
the next pending string. In G every y is in A1–FE bytewise, and
a step changes length by at most one. To reach a one-byte queue
for the first time a three-byte x must end in the first byte of y.
Collect all possible second bytes of y there, then close under
length-preserving G steps from one byte. This gives 18 bytes.

    A5 AB C3 D7 D8 D9 DA DB DD DF E1 E5 EA EE F2 F9 FC FE

None allows a three-byte x that consumes the last pending byte
and both bytes of the next y. Thus the stream stays ahead through
G. C can only reduce the lead or leave it unchanged. A deficit
cannot be repaired. After alignment every C word must be an
identity. All C bytes are high, so a low base byte can never match.

## Count cover

The expanded price is 133 + 13g + 8m. The initial all-Byte base
charges before discounts are

    A = 80 + 40g + 32m            B = 96 + 48g + 40m.

The forced join gives A−24 ≥ 1,857. The total base byte excess
over one per scalar is g+2. The C step reaching alignment must be
a two-byte UTF-8 spelling, verified on all pages. It consumes
one excess byte outside either native mode. By [repricing](BRIDGE.md),

    8(4+2g+m) + 15(g+1) ≥ 4X−3Z ≥ 852.

At 680 this leaves 52 profiles, with 15 ≤ g ≤ 31 and 18 ≤ m ≤ 44.

## Productive letters and eleven exclusions

Until the terminal step, each C word contracts a prefix x to one
byte y and rotates it to the back. A terminal uses x = c y from
a one-byte queue c. Compute the alphabet obtainable by those
substitutions from arbitrary A1–FE leaves. Then propagate backward
from terminal letters through every rule whose inputs are obtainable.
Call these letters productive. Every letter in a closing tree is
productive. Ignoring order can only enlarge this alphabet.

* On 3, 5, 6, 10, 11, 12, 16, 17 and 18 every productive
  nonterminal substitution is an identity. The one-byte leads
  miss every terminal letter.
* On 8 the terminal needs C2. Its only nontrivial production is
  D8 A2 → C2. A larger entry has the circular order of one D8–DB,
  zero or more B8–BA and then A2. The
  inventory permits no C move beginning with A2 or B8–BA. Thus
  the first move must consume D8 A2, leaving lone C2. But the
  only G output D8 A2 has just one compatible A1–FE base word,
  D8 A2 itself. Its preceding queue would have to be D8 A2 too.
  Induction contradicts the initial A1 A4.
* On 13 the only productive change before termination is
  E0 B8 A2 → C2. It can occur only once since C2 enters no such
  rule. At least m−2 C words are identities in at most three
  runs, saving at least m−5 openings. For every remaining
  profile A−24(1+m−5) < 1,857.

## Simultaneous length and native ceilings

Compute W(m,e), the maximum number of native-eligible C words
over closures starting from e letters in A1–FE and finishing
within m steps. Only an upper bound is needed. Use the
[ordered passes](ROUND_PRICE.md) of the circular contraction tree.
Cut the circle before its final ordered root's leftmost leaf.
At first the prefix before the cut is rewritten once. Every
subsequent pass rewrites the whole current string. In tree order
the untouched suffix comes first, followed by the rewritten prefix.

The matrix for each letter has states 0 and 1. Untouched single
leaves go 0→0 or 0→1 at no charge. A rule using only original
leaves goes 1→1 for one step. The 0→1 switch marks the final
untouched letter, so that part is nonempty. To increase the
height by one, concatenate the child matrices of each rule,
then charge the parent step. For each endpoint pair, exact step
count and original length retain the largest native count. These
quantities add at concatenation. A 0→1 result on a terminal letter
requires one last step with no native credit. Maximize over heights
and then over smaller step counts. Every pass costs at least one
step. The maximum possible original length is 2+31 = 33.

## Two prices at once

Use [forced blocks](NATIVE_PRICES.md) as in the
[Q proof](FORWARD_SWAP.md#two-prices-on-the-active-part).
The state keeps q, the current intersection of assignment sets,
the open block's pure length or mixed flag, and the narrow saving d.
Retain the greatest middle credit f at each such state. Each
successful intersection adds 24 to d and 32 to f. Pure Kanji of
length k save 3k in d. Pure Hanzi save max(0,3k−4). Mixed blocks
get no extra narrow saving. Credit a native cell nine for Kanji or
five for Hanzi unless continuing a pure block, when it gets three.
This upper-bounds middle saving even for mixed blocks. No page-20
word can be a singleton in these phases, so pending Kanji savings
can already be charged. Necessary conditions are

    d ≤ A−1,857            f ≥ B−2,192.

After i cells let r = g−i and try each remaining entry length e.
At least |e−length(q)| G cells change length and are non-native.
Set u = r−|e−length(q)| and w = W(m,e). For j future joins let
k be the greatest allowed future Kanji count, bounded by

    floor((A−1,857−d−24j)/3),    u + w [C admits Kanji].

Brackets indicate a condition worth one if true and zero otherwise.
If h future Hanzi are eligible, bound h by the smallest of

    u+w−k,    floor((r+m+j)/2),    floor((r+j+1)/2)+w,
    u−k [C has no Kanji] + floor((m+j)/2).

The adjacent Hanzi runs force joins in each corresponding interval.
The final active C word is non-native. If alignment is early,
the remaining identities are non-native too. This gives the two
bounds without a final +1. Increasing k reduces the bound on h
by at most one, so its maximum is safe when crediting
32j + 9k + 5h. The checker tabulates the least f required.

If the last t bytes of q are productive then e ≤ 2r+t, taking
t maximal. A second test parses up to the last unproductive byte
of q by possible G base words. An overhanging final word is
allowed freely. Find a lower bound p on the number of initial
G outputs that cannot all be restricted to productive pairs.
At each offset use zero if a productive pair can lead to a
zero-cost suffix. Otherwise pay one plus the least remaining
cost over all compatible words. After the last unproductive byte
stop freely. At least the final floor(e/2) future pairs must
be productive if there are that many future pairs. If fewer,
all future pairs must be productive. Hence a positive p requires
p ≤ r−floor(e/2).

## A two-pass price certificate for ECI 22

The following bounds apply to any high queue entering the final
page in this family. They bound the number of eligible native words
without knowing the strings on the rest of the path.

Each row of [integer certificates](forward_l.inc) gives a signed
weight for each byte 80–FF and a nonnegative allowance a. Write
P for the sum of the weights. Let u be one for a native-eligible
word and zero otherwise. The checker verifies on every rule

    δ(x,y) = P(x) − P(y) + a − 120u ≥ 0.

Linear programming on sample queues suggested the weights. Only
these local inequalities enter the proof. Over a closure from q
using at most m words, the sum telescopes. If D lower-bounds the
total δ, at most floor((P(q)+am−D)/120) native words can occur.
Use D = 0 at any step. At entry we can charge more.

**First pass.** Follow actual steps until all original letters
of q have been consumed. The concatenated base words must start
with q. On page 22 every three-byte base word has second letter
below A1. Thus a base word contained entirely in the original
letters has length one or two. Minimize δ over parses into such
words and a final word allowed to overhang the right boundary.
This is a suffix recurrence with two possible next indices and a
free choice of outputs. When q has more than one letter the
terminal comes strictly later. Indeed, it needs a one-byte queue.
While any original letter remains, the queue contains either
several original letters or one or more new outputs as well.
Thus also add the least terminal δ in this test.

**Second pass.** This separate bound uses the first ten rows.
Suppose q has more than one letter. At the end of the first pass
there is a nonempty sequence of its outputs, missing at most two
initial outputs consumed in the overhang. This follows because
the final base word covers at least one original letter and has
length at most three. Charge those zero, one or two initial
words separately. They are complete first-pass words.

Group the remaining first-pass words by which second-pass rule
consumes their outputs. For each second-pass rule, list the
possible first-pass producers of every letter in its base word,
in order. A group costs the sum of the producers' δ and that
rule's δ. Store the minimum for each concatenated original
input in a trie. For the final group alone, allow a nonempty
prefix of the second-pass base word, and a nonempty prefix
of the last producer's base word. This permits both overhangs.
The suffix recurrence minimizes total cost over complete groups
and one such final group. Then prepend up to two separately
charged words as above. Every actual two-pass history is included
and all omitted steps cost nonnegative δ. Use this bound and
the first-pass bound separately to avoid double counting.

For the exact prices, if the initial queue has at least six
letters, also add the least terminal δ to this second-pass test.
With no overhang the first pass produces at least three outputs.
With one or two letters of overhang the last word covers just
one original letter. This uses the three-byte restriction above.
There must then be at least four outputs, of which at most two
are consumed. Either way at least two letters remain, so the
terminal comes strictly after the second pass.

The control reverses the exact page-22 transitions from every
terminal through ten words. For each queue and length it keeps
the largest native count, hence the smallest total δ for each
price row. It checks the bounds at 67,121 high arrivals. The
681-bit control also tests a 23-word closure.

## Checking the actual queue

On C use the [two-mark bounds](PAIR_L.md) on steps and loss,
the [byte potentials and synchronized parser](FORWARD_SWAP.md)
and a preliminary circular parse. In the initial exclusion this closes
unary substitutions for free and splits each ternary rule using
its own intermediate symbol. On each cyclic substring compute
the maximum number of native contractions per output letter.
Every ordered tree is admitted. The synchronized parser then
bounds loss for the actual queue and remaining number of words.

For w possible future native cells and remaining discount
a = A−1,857−d, future credit is at most

    5w + 32 floor(a/24) + 4 min(w, floor((a mod 24)/3)).

Trading a join for up to eight additional Kanji never increases
this bound. Finally walk the exact C transitions. For alignment
after s words try every permitted m ≥ s. The omitted m−s
identities contribute exactly max(0,m−s−1) joins since they
cannot share the terminal's UTF-8 page. A successful exclusion
has zero contacts satisfying both price tests.

## A synchronized circular test for the additional prices

The extra ECI 22 calculations use the schedule of substitutions
at C entry. Start with n letters and allow m words. A terminal
costs one step. Before it, contractions remove n−1 letters.
Define the loss ℓ as the number of letters removed by non-native
contractions. A native contraction always removes one letter,
so n−1−ℓ is the number of native words.

Take any rotation giving a contraction tree in the ordered passes
above. For each output on a circular interval store triples

    (h, d, ℓ) = (height, steps minus height, loss).

An unwrapped leaf has (0,0,0). A leaf beyond the end of the
original queue has (−1,1,0), since it must be rewritten one
additional time. Unary substitutions change only h, increasing
it by one. Precompute the shortest unary distance from each
letter to each possible input of a branching rule. Using the
shortest distance only lowers the cost.

A rule with b children first raises each child by its unary
distance, then synchronizes the resulting heights to their
maximum H. These raises leave d unchanged, including when
synchronization is granted by extra unary steps. The parent has

    h = H+1
    d = sum of child d + (b−1)H
    ℓ = sum of child losses + loss of this rule.

These formulas follow by adding the b step counts H+d and the
one step used by the rule. They are monotone, so a triple dominated
in all three coordinates for the same output may be dropped.

To check ternary rules by binary splits, give each such rule its
own intermediate output for the first two children. Store their
raised maximum height and the sums of their d and ℓ. The pending
pair still owes its parent step. On seeing the third child, apply
the formula with b = 3. This charges the synchronization height
twice even when the third child sets it.

Only n starting positions per width are needed. A completed subtree
copied entirely beyond the end has h one lower and d one higher.
The formulas preserve these shifts for every arity, and the total
steps and loss do not change. A split uses this shift only on its
right child. A pending pair always occupies the left child.

An interval of width w still needs at least ceil((n−w)/2)
external contractions and the terminal. This holds for a pending
pair too, since its step estimate omits the ternary completion.
Drop labels whose step counts exceed the remaining allowance.
The credit bound above gives a minimum native count, hence also
a maximum admissible loss. Loss cannot decrease. At full width
charge the shortest remaining unary path to a terminal letter and
the terminal step. Test all rotations. The resulting upper bound
on native count agrees with the original synchronized parser on
all 67,121 reverse controls, both before and after imposing the
corresponding loss limit. The 681 control reaches the same
discounts with the new test.
