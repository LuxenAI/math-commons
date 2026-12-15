# The single shared dot after arbitrary UTF-8 at version 10-L

Under the [paired Model 2 contract](README.md), hold Unicode text,
all raw bytes and correction level L fixed within each comparison.
Require the optimized base to first fit version 10. Use these expanded
segments in order, declaring each assignment.

| Order | ECI | Mode | Body |
|---|---:|---|---|
| U | 26 | Byte | Any nonempty UTF-8 |
| S | 30 | Hanzi | One · |
| G | 29 | Hanzi | Any nonempty sequence of ordinary cells |
| C | Single-byte page | Byte | Any nonempty string on that page |

U and C may include ASCII. Allow ASCII-only Byte, Numeric or
Alphanumeric segments at either outer end. There is no condition on
the final U character, the number of dots in U or which spelling
leads at the cuts.

**The minimum narrow expanded price in this family is 681 bits.**
The [direct witness](681_L.md) attains this price with U = ط, 28 G
cells and 23 C bytes on ECI 22. It moves from 10-L to 5-L.
Historical priority is unverified.

**Corollary.** S may also begin with · and contain any number
of additional shared cells other than ·. The driver verifies
that all 113 such cells have exactly the same bytes on 29.
Move them to the front of G. The two Hanzi segments stay nonempty
with the same combined data price, raw stream and decoded text.
Their count fields fit since the total tested length is well below
256 cells. The same lower bound and the original equality example
therefore apply. Other orders and more than one dot in S are
outside this statement.

## Reproduction

Use the [direct checker](FORWARD_L.md) and its [aligned-end
extension](FORWARD_L_ENDS.md) for the two-byte case described below.
Run `PYTHONPATH=.deps:. python3 -B forward_l_any.py` from the replay
directory for the additions here. The [driver](forward_l_any.py)
accepts `--only controls`, `--only two` and `--only long` for partial
checks. See the [recorded replay](out/replay-forward-l-any.txt).

The driver regenerates the alphabet, transition catalogue, two-letter
distances and prices. It uses the same checked C++ primitives as the
[direct proof](forward_l.cpp). The [new traversal](forward_l_any.cpp)
checks the profile cover, possible positions of B7 in UTF-8, queue
transitions and simultaneous price tests. The physical controls include
two readers, the shortest paths, disjoint cuts and projection.

## Alignment and counts

Write X,Z for minimum narrow and middle base prices. Set x = 1,857
and z = 2,192, so X ≥ x and Z ≤ z. Test expanded prices through
Y = 680. Choose a middle-optimal base. At positive expanded lead,
let q be the pending bytes. For every base and expanded scalar
spelling x₁,y₁ the next queue r obeys

    q y₁ = x₁ r.

U cannot decrease the lead. The dot cannot depart from zero and has
only the high base words B7 or C2 B7. Its other base spelling A1 50
cannot match high pending bytes followed by A1 A4. Thus U must
depart, and both A1 and A4 remain at the back after the dot.
The [inverse closure](hanzi_exit.py) into zero under G consists
only of E4 and D1, hence G stays positive. C cannot increase the
lead and cannot recover a deficit. Its last active base word is
a two-byte UTF-8 word by the 313 terminal checks. It must align
there. All later C words are identities. A first ASCII byte cannot
match a pending high byte, so ASCII occurs only on the aligned ends.

Before removing the aligned ends, count all non-ASCII UTF-8 bytes b,
U scalars s, G cells g and C bytes m. Use

    N = b + 2(g+1) + m             T = s + g+1 + m
    E = N−T                       a = Y − 104 − 8(b+m) − 13(g+1).

Require a ≥ 0, m,g,s ≥ 1 and 2s ≤ b ≤ 4s. The four declarations
and data headers cost 104 bits. The [two implicit
covers](FORWARD_SWAP.md#count-reduction-and-declarations) apply.
A narrow copy first requires

    8N + 24T + a [a≥8] ≥ x.

Brackets indicate a condition worth one when true. Among these
profiles, the maximum of

    min(8N+12T+E+20 floor(3a/10), 8N+24 min(T,2E+1)+a)

is 1,580. Every fully implicit base fails. This still allows an
initial guessed Latin-1 span in a base with later declarations.
The driver verifies N+floor(3a/10) < 256 before the price cuts.

## Exactly two bytes after the dot

The lead here is always at least two. To leave two, the queue before
the dot must be B7 or C2 B7. A shorter overlap with A1 A4 cannot
complete either base word. Since U never decreases the lead, close
its graph at lengths at most two. There are 43 reachable positive
queues and just three incoming edges to the two relevant states.

| Previous | Base word | UTF-8 word | Next |
|---|---|---|---|
| empty | D8 | D8 B7 | B7 |
| B7 | B7 | C2 B7 | C2 B7 |
| C2 B7 | C2 B7 | C2 B7 | C2 B7 |

Thus active U is ط and k ≥ 0 dots. Together with S, the active
base has D8 B7 on 24 followed by k copies of C2 B7 on 26. In either
case G starts at q = A1 A4. Its first base word can only be A1
forcing 21, 9 or 15. None shares the preceding 24 or 26.
Consequently all G and C transitions and discounts are identical
to the direct case once the extra run on 26 is accounted for.

Use [the virtual C accounting](FORWARD_L_ENDS.md#one-virtual-c-word).
Let h be the number of high bytes in the aligned UTF-8 prefix,
c the additional narrow ASCII price there and at the other end,
t the active C length, and p the number of later high C identities.
Set I = [h>0] + [k>0]. The two possible extra runs on 26 are
separated by the mandatory 24 run. They have exactly the same
opening costs as I virtual C words. In the direct price tests use

    m = t + p + I               a₁ = c + 8h + 16k − 8I
    j = max(0,p−1).

Here j counts omitted joins on the last C identities. If I ≤ 1,
these are exactly the earlier tests. For I = 2 and p = 0 the
earlier choice of one virtual word and one omitted identity also
has j = 0 and the same costs. The extra C2 B7 words do not create
new places for ASCII since the lead is positive throughout.

For I = 2 and p ≥ 1 we have a₁ ≥ 16 and m ≥ t+3. Use the direct
checker with this minimum offset, at most m−3 active C steps and
j = m−t−3. This leaves 49 outer profiles, 15 ≤ g ≤ 27 and
22 ≤ m ≤ 42. The eleven direct page exclusions still apply.
For page 13 at least m−7 joins hold on active C alone. The
narrow upper bound with those joins and the first forced join
is at most 1,500.

The eight remaining pages visit 17,756,046 G states, test 357,335
C starts and walk 76 C states. One raw contact occurs on ECI 22
with g = 26, t = 21, m = 24, narrow discount 48 and middle credit
129. The remaining price is 17. By the [short-price
rounding argument](FORWARD_L_ENDS.md#the-final-bit), a₁ below
28 must be a multiple of eight. Hence

    X ≤ 80+40·26+32·24−48+8 floor(17/8) = 1,856.

This bound is attained one bit short of version 10. Use U = éط·,
S = · and the G and C data in `boundary()`. The last C byte
90 is an identity. The verified base prices are 1,856 and 2,191,
and the expanded price is 679, giving 9-L to 5-L.

## Longer leads and the two prices

From here let b,s count only active U bytes and scalars. Include all
omitted high bytes as virtual C words in m, reserving one opening
per nonempty high end. Keep g as before. An unlisted UTF-8 identity
cannot first occur at positive lead. It would require a proper
self-overlap or an earlier complete copy, as in the
[earlier-departure proof](FORWARD_L_REPEAT.md#if-the-base-departed-earlier).
Thus 2s ≤ b ≤ 3s. The sets of reachable positive U queues at 2,3,4,5
active bytes have sizes 6,3,17,30. None can leave more than two
bytes after S. We may take b ≥ 6.

Use N,T,E,a as above with the active counts, and put

    W = (a + 12 [b>2s]) [a≥8]
    A = 8N + 24T                  B = 8N + 32T.

Apply the [two base price inequalities](FORWARD_L_REPEAT.md#counts-and-two-base-prices)
with no compulsory initial join. For completed narrow discount D
and middle credit F, including virtual joins,

    X ≤ A−D+W                     Z−X ≥ B−A−F+D.

The terminal still consumes one excess byte outside native modes.
Thus require

    budget = A+W−x ≥ 0            8N+W+15(E−1) ≥ 4x−3z = 852.

The outer cover starting already at b = 4 has 2,173 profiles.
The maxima of b,s,g,m are 32,16,31,44 respectively. The largest
budget is 207 and the largest possible lead bound b−s+1+g is 34.
Crucially, g ≥ 2 throughout.

## Locating the byte consumed by S

At a U cut let v,t,q be the active UTF-8 byte count, scalar count
and pending length. Write Q for the lead immediately after S.
In the pending bytes followed by the remaining UTF-8 bytes, consider
the zero-based position P of the **last byte of the base dot**.
That byte is B7 for both allowed base words. The suffix after it
has length Q−2 since S then appends A1 A4. Therefore

    P = q + b−v + 1−Q.

All bytes after that B7 must start the concatenated G base words,
up to the number of available G words. In particular, if a known
suffix cannot start two consecutive G words, this position is
impossible. Accept a prefix of either word for free when the known
bytes end. The checker uses a trie of all possible G base words
and stops after the second word.

First try every B7 in the current queue. If none passes, lower-bound
the offset in future UTF-8 emissions. Let R(i) be a lower bound
relative to emissions from now on when the unread pending bytes
start at index i. Use R(q) = 1 since B7 is never a UTF-8 lead.
For each possible U base word x₁ matching at i, let y₁ be its
UTF-8 word. Take the least of

* the first position of B7 in y₁ passing the same two-word test
  on the remaining bytes of y₁, if any,
* length(y₁) + R(i+length(x₁)).

If x₁ would overhang the known bytes, require just its known
prefix and use R(q) for the continuation. This relaxation permits
every actual continuation. Every base word before the selected B7
belongs to U until the dot itself. If that B7 lies in a future
emission, all currently pending bytes are consumed before it.
The only other dot byte could be a preceding C2. It cannot be
the last current byte, since the current queue ends with a UTF-8
continuation byte. Thus the U recurrence covers the whole pending
string in this case. Use q+R(0) as the lower bound on P.

Tabulate the minimum required middle credit after S for each b,s,Q
and narrow discount. At the partial U state try 2(s−t) ≤ b−v ≤ 3(s−t),
q ≤ Q ≤ b−s+1 and Q ≥ 3. Through the dot at most

    w = min(s−t, b−v−(s−t)+1−(Q−q))

eligible cells remain, by counting scalars and excess bytes. For
J ≥ 0 additional joins and k ≤ w future pure Kanji cells, use the
threshold at discount d+24J+3k, then subtract 32J+5w+4k as in the
[earlier U proof](FORWARD_L_REPEAT.md#before-the-final-ط). Index
the result by P as above and take suffix minima to allow every
position at least the computed lower bound.

## From the dot to C

Follow the [G completion test](FORWARD_L_REPEAT.md#from-the-dot-through-c)
with the same discounts and the new budget. At a cut with r G
cells remaining and final C entry length e, at most
u = r−|q−e| remaining G cells are eligible. For C use the ordered
[pass matrices](FORWARD_L.md#simultaneous-length-and-native-ceilings)
with two initial alphabets.

* If e ≤ 2g+2, all entry bytes come from A1 A4 and G. Use A1–FE
  as leaves and take the maximum across all pages.
* If e > 2g+2, earlier UTF-8 bytes survive. Admit all 80–FF
  leaves, retaining every page that can close the unwrapped A1 A4
  pair. For e ≥ 2g+2 also impose the [two-mark](PAIR_L.md)
  non-native loss of at least three.

With the resulting C ceiling w, additional joins J, eligible Kanji
count k and eligible Hanzi count h, require

    d + 24J + 3k ≤ budget
    f ≥ x−z + 8T + d − 8J − 6k − 5h
    k+h ≤ u+w
    h ≤ min(floor((r+m+J)/2), floor((r+J+1)/2)+w).

The largest allowed k is sufficient at each J. Open Kanji discounts
can be charged immediately in G because the dot cannot use 20
and no G or C base word can be a singleton on 20. In U this
shortcut is disabled.

A suffix of max(0,e−2r) current bytes must survive unchanged at
C entry. Require at least one common page on which the final byte
and each adjacent unwrapped pair of this suffix have finite
two-mark loss. A backward scan intersecting page sets finds the
longest allowed suffix. The price threshold is minimized over all
shorter lengths too.

At C entry use the two-mark bounds, byte potentials and synchronized
parser as in the earlier proof. For ECI 22 entries entirely in
A1–FE, also apply the [two-pass prices](FORWARD_L.md#a-two-pass-price-certificate-for-eci-22)
and use the direct synchronized schedule. All other entries use
the original circular parser. A longer-lead local control starts
with U = ط·Т, using Cyrillic Т. It reaches D0 A2 A1 A4 with
discount 24 and credit 32 and passes all U tests. The complete
681 fixture passes the G and C checks at its own price.

For 21–32 active U bytes, partition by a deterministic function of
the queue when reaching 15 bytes for the first time. Every path
crosses once and belongs to one part. All 16 parts are needed.
States before the split and converging continuations may be
revisited across parts.

The combined longer-lead run visited 40,968,984 U states. Of
16,649,711 arrivals at the dot, 6,858,881 passed the credit and
lead tests. The checker visited 53,500,704 G states and ran 74,264
synchronized C parses. None was compatible with both base price
constraints. Together with the two-byte case this excludes every
price through 680 in the stated family.
