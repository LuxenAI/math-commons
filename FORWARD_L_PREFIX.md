# The 681-bit minimum for UTF-8, shared Hanzi, ordinary Hanzi and a single-byte page

Under the [paired Model 2 contract](README.md), keep the entire raw
payload, Unicode text and correction level L fixed within each comparison.
The optimal base first fits version 10. Consider expanded plans with
these four nonempty declared segments, in order.

| Segment | Mode | ECI | Contents |
|---|---|---|---|
| U | Byte | 26 | Any UTF-8 |
| S | Hanzi | 30 | Shared cells containing · anywhere |
| G | Hanzi | 29 | Any ordinary cells |
| C | Byte | One supported single-byte page | Any string on that page |

U and C can contain ASCII. ASCII-only Byte, Numeric and Alphanumeric
groups can precede U or follow C. No assumption on the relative
positions of the two byte streams at interior cuts is needed.

**The minimum expanded price in this order is 681 unpadded bits.**
Every such plan costing at most 683 bits has exactly one · within S,
as its first character. There is no restriction on dots elsewhere.

| Shape of S | Expanded price | Proof |
|---|---:|---|
| Starts with its only dot | ≥681, attained | [All UTF-8 endings](FORWARD_L_ANY.md) |
| Starts with a dot and contains another | ≥684 | [Additional dots](FORWARD_L_MANY.md) |
| Starts before its first dot | ≥684 | This note |

The [681-bit example](681_L.md) has narrow and middle base prices
1,860 and 2,188, taking 10-L to 5-L. The two 684-bit statements are
lower bounds without matching examples. Other segment orders remain
outside this theorem. Historical priority is unverified.

Run `PYTHONPATH=.deps:. python3 -B forward_l_prefix.py`. The
[driver](forward_l_prefix.py) regenerates the transition catalogue,
checks the finite closures, verifies the 681-bit control with both
readers and builds the [prefix verifier](forward_l_prefix.cpp).
It reuses three sections of the [single-dot verifier](forward_l_any.cpp)
for the tables, G completion and C parsing. The definitions of the
new prefix tests and traversal are in the prefix verifier. See the
[replay log](out/replay-forward-l-prefix.txt) for all partitions and
the two earlier proofs for the other rows.

## Two sharp local bounds

For the remaining case let S start on a non-dot. Choose a
middle-optimal base. At a scalar cut with expanded bytes ahead, write
q for the unmatched bytes. A step with base word x₁ and expanded word y₁
leaves r such that

    q y₁ = x₁ r.

Use the [alignment proof](FORWARD_SWAP.md#why-the-search-can-start-in-u-and-stop-in-c).
U cannot decrease the lead. A longer S base word neither starts
nor ends with its corresponding expanded word. At zero, the only
strict departures in S leave AE or B1. Neither permits a further
S word. The dot cannot be aligned or depart from zero. Thus U
must take a positive lead before S and keep it into S.

Move all shared cells after the **last** dot to the beginning of G.
Their 113 possible spellings all have the same bytes on page 29,
preserving both data headers and the combined cost. S and G still
have positive lengths. The dot cannot consume any of its own A1 A4.
Only D1 and E4 can reach alignment in G by the [inverse
closure](hanzi_exit.py), so the lead stays positive into C.
It must close on a high C word since no later word could correct
a deficit. ASCII occurs only at the aligned ends. All active U
words are in the [transition catalogue](FORWARD_L_REPEAT.md#if-the-base-departed-earlier).
In particular each emits two or three bytes.

From the first strict departure, U needs **at least ten UTF-8 bytes**.
At S entry **at least five bytes are pending**, even for arbitrarily
long U. Two separate finite closures prove these claims. For the
first, start at zero, take a strict U departure and close by byte
length. For the second, allow any active U length but retain only
queues of size one to four. Monotonicity in U makes that cutoff safe.

| Active U bytes | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Reachable queues | 6 | 3 | 17 | 30 | 140 | 220 | 553 | 1,478 |

| Lead at S entry | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|
| Reachable queues | 9 | 34 | 262 | 2,004 |

Starting with the union in each row, take one non-dot S step.
The resulting queue sets have sizes 131 and 162. Each is closed
under all further non-dot S steps and neither admits a dot.

Both local minima are attained simultaneously. The common initial
steps are shown in hex, with spaces marking scalar boundaries.

| Run | Base words | Expanded words | Pending at end |
|---|---|---|---|
| U | D8 B7 C2 B7 D8 | D8B7 C2B7 D8A2 C2B7 D8B8 | A2 C2 B7 D8 B8 |
| S | A2 C2B7 | A1AF A1A4 | D8 B8 A1 AF A1 A4 |

The checker replays this prefix through the price filters.
Its narrow discount is 72 and middle credit 96. It is a local
control only, leaving closure of the queue unspecified.

## Price profiles

Use x = 1,857 and z = 2,192 as the respective lower and upper
bounds on minimum narrow and middle base prices. Test expanded
prices through Y = 683. Count g+1 combined Hanzi cells in S and G.
At least three are required. With U byte and scalar counts b,s
and C count m, let

    N = b+2(g+1)+m                 T = s+g+1+m
    a = Y−104−8(b+m)−13(g+1).

First count all high bytes, including aligned ends, so b ≥ 10 and
2s ≤ b ≤ 4s. The opening cost is 104. Require nonnegative a and
8N+24T+a[a≥8] ≥ x. Brackets are indicator functions. Over the
remaining profiles the smaller of the [two implicit
covers](FORWARD_SWAP.md#count-reduction-and-declarations) is at
most 1,511. Hence the middle optimum declares. The driver checks
that N+⌊3a/10⌋ stays below 256 before the price cuts.

Now count only active U bytes and scalars. Add high bytes omitted
from the two aligned ends to m as [virtual C words](FORWARD_L_REPEAT.md#counts-and-two-base-prices).
Use 2s ≤ b ≤ 3s. Set

    W = (a+12[b>2s])[a≥8]
    budget = 8N+24T+W−x.

The [two-price bounds](FORWARD_L_ANY.md#longer-leads-and-the-two-prices)
require budget ≥ 0 and 8N+15(N−T−1)+W ≥ 4x−3z = 852.
Of the 1,849 remaining profiles the largest b,s,g,m are 32,16,25,45.
The maximum lead allowance b−s+1+g is 31 and the maximum discount
budget is 175.

## Before and after a dot

Track narrow discount d and middle credit f as in the
[forced-block proof](FORWARD_L_REPEAT.md#from-the-dot-through-c).
Merge states with the same queue, assignment intersection, open
block, depth and discount by keeping the largest credit.

At the end of U or immediately after a dot or G cell, let q denote
the current lead length, r the remaining Hanzi count and e the lead
at entry to C. Try 1 ≤ e ≤ 2m−1 with |q−e| ≤ r. At most
u = r−|q−e| remaining Hanzi words can use native-eligible base
spellings. At U exit cap u also by r−1, since a dot is still
mandatory. The terminal reserves one excess byte in C, giving
at most w = e−1 eligible C words.

After the last dot at most g−1 Hanzi cells remain, since the
first shared cell is a non-dot. Thus e ≥ 2g suffices for an
unwrapped A1 A4 to survive into C. There apply the
[two-mark loss](PAIR_L.md) and set w = e−3. For m ≤ 44 also
cap w by the [pass matrices](FORWARD_L_ANY.md#from-the-dot-to-c).
For e ≤ 2g+2 every leaf lies in A1–FE. Otherwise earlier U bytes
can survive, so use all high leaves and the pages allowing the
unwrapped pair. With m = 45 the matrix check is omitted.

Try J additional joins, including virtual joins. Write k for
future eligible Kanji in pure blocks and h for remaining eligible
cells of other kinds. Necessary tests are

    d+24J+3k ≤ budget
    f ≥ x−z+8T+d−8J−6k−5h
    k+h ≤ u+w.

Before S an open **mixed** Kanji block from U could continue into
S. Such cells belong to h, which allows five middle bits per cell
even though only three are needed. They receive no compulsory
narrow discount. Thus no further restriction on h is used there.
After a dot the open mask excludes 20, and no S, G or C base
singleton can use 20. From then on every eligible Kanji is pure.
The [adjacency argument](FORWARD_L_REPEAT.md#from-the-dot-through-c)
gives

    h ≤ min(⌊(r+m+J)/2⌋, ⌊(r+J+1)/2⌋+w).

At fixed J, increasing k decreases the allowed h by at most one,
so only the largest feasible k is needed. Use the same persistent
suffix and synchronized C tests as in the single-dot proof.

## Locating the start of S

Consider a partial U after v active bytes and t scalars. Let q be
the current pending length and Q the eventual length at S entry.
Try 2(s−t) ≤ b−v ≤ 3(s−t) and max(5,q) ≤ Q ≤ b−s.
In the current queue followed by future UTF-8 emissions, the
zero-based starting offset of the first S base word is

    P = b−v+q−Q.

Exactly P more base bytes are used in U. At most
w = min(s−t,P−(s−t)) future U words can be native. For J further
joins in U and k ≤ w future Kanji cells in pure blocks, look up
the U-exit credit threshold at d+24J+3k and subtract 32J+5w+4k.
Take the minimum over these choices at each P.

Use a trie of S base words. Starting at a candidate position,
read non-dot words and then a dot, requiring at least one
non-dot. Stop successfully at that dot. If known bytes run out,
allow any prefix of a legal word, even a partial match that may
never finish.

* For P < q, test this condition directly on the suffix of the
  pending bytes beginning at P. Apply the threshold for that P.
* For P ≥ q, the remaining U base words must first consume the
  whole queue. Compute a lower bound on the offset in the future
  emissions. Allow every P at least that large, using suffix
  minima of the credit thresholds.

For the second test, work backward over the known queue. At its
end the lower bound R(q) is zero. At position i try every U base
word matching the prefix there, permitting the final word to
overhang. Let y be the corresponding UTF-8 emission. Minimize over

* the earliest offset in y passing the S trie on the rest of y,
* |y| + R(j), where j is the next unread index, capped at q.

This can only underestimate the true offset. The first choice
allows S to start within that emission. The second continues to
the next emission without enforcing all matching constraints.
The lower bound on P is q+R(0).

## Enumeration

At U exit take one non-dot S step. Branch on every further S
word. At each dot try both continuing S and ending it to begin G.
All cells after the last dot were transferred to G, so this covers
every possible split. G is nonempty. The depth index i counts
Hanzi cells already consumed minus one at each dot or G cut.
For 21–32 active UTF-8 bytes partition the search by a deterministic
hash of the pending queue at the first crossing of 15 bytes. Every
such path belongs to exactly one partition. Earlier states and
convergent continuations may be revisited across partitions.

Across the short range and eight longer partitions, the verifier
visits 38,361,831 U states and retains 14,234,633 first S states.
The S traversal counts 285,459 further non-dot states and
3,591,721 dot states. There are 10,812,861 G states. Of 55,983
synchronized C parses, none meets both base price conditions. This
excludes every price through 683 when S begins before the first dot.
