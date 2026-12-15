# An unrestricted UTF-8 prefix before ط on the 681-bit branch

Use the [paired Model 2 rules](README.md). Keep Unicode text, full
raw bytes and correction level L fixed within each comparison. The
base first fits version 10. Consider these expanded segments, each
with its indicated declaration.

| Order | Mode and ECI | Contents |
|---|---|---|
| U | Byte 26 | Arbitrary UTF-8 ending in ط, possibly followed by ASCII |
| S | Hanzi 30 | A single · |
| G | Hanzi 29 | Any nonempty run of ordinary Hanzi |
| C | Byte | Any nonempty string on one supported single-byte page |

ASCII-only Byte, Numeric and Alphanumeric segments may also precede
U or follow C. **The minimum expanded price in this family is 681
unpadded bits.** No condition on prior alignment or occurrences of
ط remains. The [direct 681 example](681_L.md) attains the bound.
The statement leaves other endings of U and other orders open.
Historical priority is unverified.

## Replay

Run the [direct proof](FORWARD_L.md) and [aligned extension](FORWARD_L_ENDS.md)
for the cases in which a middle-optimal base matches U up to the
last ط. Run `PYTHONPATH=.deps:. python3 -B forward_l_repeat.py` for
the complementary case proved below. The [driver](forward_l_repeat.py)
builds the [checker](forward_l_repeat.cpp) against the same generated
catalogue, price tests and circular parser. It also runs the two readers,
disjoint cuts and projection on the direct 681 witness. See the
[replay log](out/replay-forward-l-repeat.txt).

## If the base departed earlier

Choose a middle-optimal base. Let q be the pending expanded bytes.
At positive lead a base word x and expanded word y must obey
q y = x r for next queue r. In U the lead cannot decrease and
ASCII cannot occur at positive lead. A first unlisted UTF-8 word
could only use x=y. If the lead were shorter than the word, that
would require a proper self-overlap, impossible since only its first
byte is a lead byte. Otherwise the same complete word would already
have been emitted. Thus every active U word is in the catalogue and
has two or three UTF-8 bytes.

Suppose the lead is positive before the last ط. By the
[earlier-arrival test](FORWARD_L_ENDS.md#why-a-single-ط-forces-alignment)
the queue starts with D8 B7. From the first strict departure to that
last ط inclusive, U contains at least 16 bytes. Write b for these
active bytes and s for their scalar count. The final ط and the dot
use one of these two base pairs.

| Base words | Shared assignment |
|---|---:|
| D8 and B7 | 24 |
| D8 B7 and C2 B7 | 26 |

In the second row the base uses two bytes for ط, so the next pending
byte is a UTF-8 lead byte. The dot then requires C2 B7. Both rows force
one greedy join since the first word is exclusive to the shared page.
The lead immediately after the dot is at least eight by the
[lead test](FORWARD_L_ENDS.md#a-sharp-eight-byte-lead-after-the-dot).
Both local bounds are replayed.

There must also be an **earlier** emission of a complete D8 B7
into the positive queue. The first such emission uses D7 or D8
in the base, since the two-byte form would already need a complete
D8 B7 at the front. These single bytes force ECI 8 or 24 for ط.
Neither implicit base guess can encode that word. Thus this base
declares, even if the last ط and the dot both use UTF-8 in the base.
A Latin-1 prefix before a later declaration is still permitted.

G can change the lead by at most one. By [inverse closure](hanzi_exit.py)
the only positive queues able to close in G are E4 and D1. Neither
is the queue after the dot. G therefore keeps a positive lead. C can
only maintain or reduce it. A deficit in C cannot recover. The first
alignment must occur at a high C word, since a first low ASCII byte
could not match a pending high byte. Across all pages the 313 possible
high terminal rules have a two-byte base word exclusive to UTF-8.
All subsequent C words are identities.

## Counts and two base prices

Let x = 1,857 and z = 2,192. The minimum narrow and middle base
prices X and Z satisfy X ≥ x and Z ≤ z. Test expanded prices through
Y = 680. Let g count G cells, and let m count active C words through
alignment **plus** the number l of omitted high bytes before departure
in U or after alignment in C. Let p count the ends containing at least
one omitted high byte. Each such end fits in one declared Byte run
and cannot share its assignment with the adjacent active word.
The m count therefore includes l virtual single-byte words with
l−p virtual joins. These pay exactly the high end costs, 8l+24p
narrow and 8l+32p middle. They only relax tests that allow at most
m C steps.

Set

    N = b + 2(g+1) + m             T = s + g+1 + m
    A = 8N + 24T                   B = 8N + 32T
    a = Y − 104 − 8(b+m) − 13(g+1)
    W = (a + 12 [b>2s]) [a≥8].

Brackets denote an indicator. Require a ≥ 0. The allowance W
uses the [narrow copy and width difference](FORWARD_SWAP.md#two-prices-on-the-active-part).
ASCII can use the aligned Byte ends, the final UTF-8 terminal or
its original ASCII-only pieces. At the left, a first active word
shortening to a native pair might require one extra Byte header on
its page. Such a word needs three UTF-8 bytes. This explains the
extra 12. Any ASCII needs at least eight bits.

Use greedy joins and pure native blocks as in the
[direct proof](FORWARD_L.md#two-prices-at-once). Let D be 24 per join
plus 3k for a pure Kanji block of length k or max(0,3k−4) for pure
Hanzi. Let F be 32 per join plus three per eligible cell and a bonus
of six per pure Kanji block or two per pure Hanzi block. Include
virtual joins. The narrow copy and repricing the complete declared
middle plan give

    X ≤ A − D + W                  Z−X ≥ B−A − F+D.

This difference leaves all guessed Byte boundaries intact. In
particular it does not charge a declaration for an initial implicit
Latin-1 span. Every non-ASCII assignment run contributes at least
eight bits of width increase unless entirely native. Pure Kanji
and longer pure Hanzi can reduce this by at most six, singleton
Hanzi by five. The virtual ends contribute their actual p runs.

Each native cell needs one byte of base excess over one per scalar.
The C terminal spends another excess byte without native eligibility.
Thus at most N−T−1 cells can contribute native discounts. Also
3F−4D is at most 15 per eligible cell and zero per join.
By 4X−3Z = X−3(Z−X), the necessary count tests are

    A+W−x ≥ 24              8N+W+15(N−T−1) ≥ 4x−3z = 852.

Together with 16 ≤ b and 2s ≤ b ≤ 3s−1 this leaves 390 profiles.
The maxima of b,s,g,m are 29,14,16,43 respectively. The largest
narrow discount budget A+W−x is 123. The checker verifies before
the price cuts that N+floor(3a/10) < 256, sufficient for these widths.

## From the dot through C

At a partial state retain the pending bytes, assignment intersection,
open block and accumulated narrow discount d. Charge narrow native
discounts only when a block closes. Retain the largest middle credit
f at duplicate states. Charge middle joins immediately. Credit an
eligible Kanji or Hanzi nine or five unless continuing a pure
block, when it gets three. If a block becomes mixed this can
overestimate its credit.

Suppose r G cells remain, the current lead is q in length, and the
lead at C entry will be e. Try every positive e within r of q and
at most 2m−1. At most u = r−|q−e| remaining G cells are eligible
since a change of length uses a non-native word. At most w = e−1
C cells are eligible, saving one excess byte for the terminal.

If e ≥ 2g+2, the original adjacent A1 A4 from the dot survives
unchanged at C entry, since only 2g bytes have been appended
since the dot. The [two-mark bound](PAIR_L.md) on that unwrapped
pair requires at least three non-native excess bytes including
the terminal. The checker verifies this on every page. In this
case take w = e−3.

Write J for future joins including virtual ones. G and C have no
page-20 singletons, so all future eligible Kanji are in pure blocks.
For k future eligible Kanji and h future eligible Hanzi,

    d + 24J + 3k ≤ A+W−x
    f ≥ x−z + 8T + d − 8J − 6k − 5h
    h ≤ min(u+w−k, floor((r+m+J)/2), floor((r+J+1)/2)+w).

The final bound counts adjacent Hanzi pairs forcing joins,
first on the whole remainder ending in a non-native terminal
and then on G alone. Increasing k reduces the h bound by at most
one, so use the largest k allowed by the discount budget and u+w.
Minimize the required f over profiles, e and J.

At C entry apply the same two-mark step and loss bounds, byte
potentials and [synchronized parser](FORWARD_SWAP.md#a-price-on-each-pending-c-byte)
as in the Q proof. For any new ceiling w on possible native cells,
bound 6k+5h by 5w+k. Increasing J by one reduces the maximum k by
at most eight. Thus taking the largest J optimizes 8J+k. The tests
retain zero C starts, so no subsequent exact C search is needed.

## Before the final ط

Tabulate the least required f after the dot for each b,s,lead and d.
At a partial U state let v,t,q count active UTF-8 bytes, scalars
and pending bytes. Try each final b,s and post-dot lead Q satisfying

    2(s−t) ≤ b−v ≤ 3(s−t)−1
    q ≤ Q ≤ b−s+1.

At most

    w = min(s−t−1, b−v−(s−t)+1−(Q−q))

future cells through the dot can be native. The first bound excludes
the final ط and the dot. The second counts remaining base bytes
b−v+2−(Q−q) minus one per remaining scalar. Try every J ≥ 1 joins
through the dot and k ≤ w cells in future pure Kanji blocks.
Use the post-dot threshold at discount d+24J+3k and subtract
32J+5w+4k to lower-bound the needed f now. This allows mixed
blocks in U. Future eligible cells in a block that stays mixed
need at most three each in F. If the actual discount is larger
the threshold cannot decrease.

Finally, if D8 B7 already occurs at offset i in the queue, reaching
the first such occurrence takes at least i more UTF-8 bytes before
the final two bytes. Otherwise all q pending bytes must be consumed
and a complete D8 B7 emitted using a one-byte base word. This
requires at least q+1 bytes before the last two. These tests
preserve every compatible continuation.

## Controls

The two 16-byte U examples below append the same dot with base
word B7 and expanded word A1 A4. Both reach lead eight.

| Expanded U in hex | Base U in hex | Narrow discount | Dot test |
|---|---|---:|---|
| D0A0 C2A0 D8A2 C2A0 D8B7 C2A2 C2A0 D8B7 | D0 A0 C2 A0 D8 A2 C2A0 D8 | 120 | rejected |
| D8B8 C5BE D8A5 D195 D8B7 C48B D195 D8B7 | D8 B8 C5 BE D8 A5 D195 D8 | 24 | retained |

The first saves one bit too many. For b = 16 and s = 8 the maximum
budget is 119. The second also survives every earlier U test.
These are local controls only. The complete 681 fixture with
g = 28 and m = 23 passes every G and C filter at its own price.

The negative replay retains 441,570 dot arrivals and 1,315,000
G states. None of 131,908 synchronized C checks passes.
