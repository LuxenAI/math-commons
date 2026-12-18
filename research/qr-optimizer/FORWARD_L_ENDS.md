# Extra ASCII and aligned UTF-8 for the direct 10-L family

Use the comparison and four declared segments of
[the direct bound](FORWARD_L.md). Allow arbitrary ASCII in U and C.
Allow any ASCII-only Byte, Numeric and Alphanumeric segments before
U and after C. U must end in ط, possibly followed by ASCII.
S remains the single shared · and G remains a nonempty ordinary
Hanzi run. For the extension with other high UTF-8 words before ط,
assume some middle-optimal base spelling agrees byte for byte at
every scalar of that prefix. This follows automatically for every
prefix not containing another ط, and also whenever there are at
most 15 non-ASCII bytes in U. It also follows whenever some
middle optimum has a lead below eight after the dot.

**In this family the minimum narrow price remains exactly 681 data
bits.** The unmodified [direct example](681_L.md) gives equality.
Other placements of the dot and any earlier departures outside
these hypotheses remain open here. Historical priority is unverified.

## Reproduction and controls

Run `PYTHONPATH=.deps:. python3 -B forward_l_ends.py` and the
[direct checker](FORWARD_L.md). The
[driver](forward_l_ends.py) uses the same [search](forward_l.cpp)
with the interval of extra prices described below. The
[replay log](out/replay-forward-l-ends.txt) records elapsed times.

As controls, modify the [681-bit fixture](681_L.md) at each end.
The solver and disjoint cuts give the narrow and middle base prices.
The expanded solver and two readers check each modified pair at L,
holding Unicode text and complete bytes fixed within that pair.

| Change | Narrow base | Middle base | Expanded | Versions |
|---|---:|---:|---:|---|
| Append ASCII a | 1,868 | 2,196 | 689 | 11-L to 5-L |
| Prepend é encoded C3 A9 | 1,900 | 2,236 | 697 | 11-L to 5-L |

These controls cross the upper capacity of 10-L. They check the
distinct prices of an extra byte and an extra UTF-8 opening. The
10-L equality example remains the original unmodified pair.

The search covers the 19 supported single-byte pages. Eleven are
excluded directly as in the direct proof. For the other eight, apply
the same pending-string and circular tests. ECI 22 also uses the
synchronized circular test and two-pass price certificates.
Independent ranges can revisit states. The counts below include
such repeated visits.

| Pages | G states | Candidate C starts | Pass circular test | Exact C states | Before rounding |
|---|---:|---:|---:|---:|---:|
| 4, 7, 9, 15, 21, 23, 24 | 27,497,556 | 805,950 | 1 | 0 | 0 |
| 22 | 48,653,641 | 2,216,734 | 60 | 549 | 4 |

## Why a single ط forces alignment

In U every base word is at most as long as its UTF-8 spelling.
Once there is positive lead it cannot disappear in U. The pending
string q is a suffix of the UTF-8 bytes already emitted. No ASCII
can occur at positive lead here. A first low ASCII byte could not
match the pending high byte.

Suppose the lead before the final ط were positive. There can be
no intervening ASCII before the dot. Base ط has only the spellings
D7, D8 and D8 B7. The possible high base spellings of · are B7
and C2 B7. The Big5 word A1 50 has a low byte and cannot match
the pending high letters followed by A1 A4.

A pending D7 or D8 is a UTF-8 lead byte with a continuation in
the queue. A one-byte base spelling of ط therefore forces that
continuation to be B7. A two-byte spelling requires D8 B7 outright.
Thus q begins with D8 B7 or D7 B7. Each is a complete UTF-8
word. D8 B7 is ط. D7 B7 is U+05F7, whose only base spelling is
D7 B7. The latter cannot enter the pending string for the first
time. At zero it leaves no unmatched bytes. At positive lead it
would require an earlier complete D7 B7 at the front. A one-byte
queue cannot work, since D7 B7 has no proper self-overlap.
This proves the claim.

Even if there is an earlier ط, the D8 B7 in q must have been
emitted after a strict departure on some previous word. At a first
departure at least one byte is consumed, so the whole D8 B7 would
not remain. The possible first departures have UTF-8 spellings

    C383 CE9E D0A0 D0B0 D8B7 D8B8 E0B980 E7BC82 E9ACAF.

These are all UTF-8 words in the catalogue with a shorter base
spelling matching a prefix. If every ط before the last has no
earlier word in this list, the alignment assumption again follows.

### A sharp 16-byte threshold for the prefix

More generally, any earlier departure with a pending D8 B7 at
the final ط requires at least 16 UTF-8 bytes from the first
departure through that last ط. Thus when U costs at most 15
non-ASCII bytes the alignment is automatic, even with repeated ط.

Consider the first complete D8 B7 emitted into a positive queue.
Its base spelling cannot be D8 B7, since that would already require
a previous complete D8 B7. It consumes one byte, D7 or D8. Thus
just before the emission the queue begins with one of these two
bytes. Let v be the number of active UTF-8 bytes emitted so far
and n the queue length.

The checker starts with all first departures and enumerates
positive queues through v = 9 using qy = xr. Unlisted identity
words cannot occur here. A shorter queue would require a proper
self-overlap of a UTF-8 word, impossible because only its first
byte is a lead. A queue at least as long would already contain
the word as an earlier complete emission. Inductively every
active emission is in the catalogue.

| v | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Queues | 6 | 3 | 17 | 30 | 140 | 220 | 553 | 1,478 |
| Begin D7 or D8 | 0 | 0 | 0 | 0 | 0 | 0 | 43 | 52 |

Before a complete D8 B7 can reach the front, at least n−1
earlier bytes must be consumed. For v = 8 or 9 the qualifying
queues all have n ≥ 4. The first remaining letter is a
continuation byte. No base word of length at least three starts
with one, so this requires at least two more U words. Including
the two occurrences of ط costs at least 8+2+4+2 = 16 bytes.
For v ≥ 10 there is at least one remaining letter, requiring at
least 10+2+2+2 = 16 bytes.

The following two lists of base and expanded words attain this
local bound. Append the dot as B7 against A1 A4.

    D0   A0   C2   A0   D8   A2   C2A0 D8
    D0A0 C2A0 D8A2 C2A0 D8B7 C2A2 C2A0 D8B7

They leave C2 A2 C2 A0 D8 B7 A1 A4 pending. This example only
certifies the local prefix threshold. It makes no claim about a
full QR encoding that closes the queue.

### A sharp eight-byte lead after the dot

A departure before this last ط also forces at least eight pending
bytes immediately after the dot. This holds without a bound on the
number of prior UTF-8 words.

From every strict U departure, close the queues under all U
transitions that leave at most five pending bytes. The lead never
decreases, so this retains every such arrival. At lengths one
through five there are 9, 34, 262, 2,004 and 17,259 queues.
None begins D8 B7. Hence the lead before the final ط is at least
six whenever it is positive.

The one-byte spelling D8 followed by B7 raises that lead by two.
If the base uses D8 B7, the next pending letter must be a UTF-8
lead, so the dot forces C2 B7. In this case D8 B7 C2 B7 was already
at the front. To see why the lead is again at least eight, consider
the first time these four bytes appeared together in the pending
string. They came from two consecutive words in U. The same
front-letter argument applies to this earlier occurrence of ط and
·, since the base spellings available are identical. The two
two-byte spellings would require that very pair to be pending
already. Thus the earlier pair must have used D8 and B7, costing
two bytes of new lead from at least six. The lead never decreases
in U and this final pair preserves it. The displayed 16-byte
example above also attains eight pending bytes.

## Positions and endpoint costs

Choose the indicated middle optimum. The known four bytes D8 B7 A1 A4
force base words D8 and B7 when ط touches the dot. If ASCII intervenes
between them, a D8 departure would leave high byte B7 pending at
the first low ASCII byte, an impossibility. A two-byte identity for
ط would leave zero at the dot, which admits no aligned start.
Consequently no ASCII can intervene. At the left boundary the base
must use Byte on page 24. An earlier aligned non-ASCII UTF-8 word
forces page 26 as checked in [the inventory](forward_swap.py).
Each unlisted Unicode scalar has only 26. The later 24 declaration
precludes an implicit UTF-8 prefix.

The expanded spelling stays strictly ahead through G. In C the lead
cannot increase. Until alignment the pending letters are high and
ASCII cannot occur. Indeed a first ASCII word would require a low
byte on the base side. Thus alignment occurs on a non-ASCII C word.
The catalogue verifies on every single-byte page that the aligning
base word is exactly two bytes, exclusively UTF-8. Every remaining
C word is a one-byte identity, including any ASCII. These identities
can all use page C. Any high identity forces a new assignment and
a new Byte opening because no high singleton can use UTF-8.
Neither endpoint can use native mode.

Charge non-ASCII C identities by the same joined prices as in the
direct proof. A nonempty aligned high prefix of U costs one extra
opening on 26, 24 narrow or 32 middle bits, plus eight bits per
byte. Let b count its non-ASCII bytes. Put I = 1 if b > 0, and
zero otherwise.

Define c as the least additional narrow cost to encode the exterior
ASCII. Each end already has an active Byte segment. Any aligned
high portion has its one mandatory Byte opening as above. Allow
ASCII to attach to either adjacent Byte portion. A Numeric or
Alphanumeric piece can use only a contiguous ASCII sequence. Charge
its ordinary narrow price. Charge an additional Byte header if a
piece splits a mandatory Byte portion. Remaining all-ASCII Byte
segments also pay their narrow price. Non-ASCII words retain their
order and their mandatory pages in this minimization. Require U+FEFF
to retain a preceding byte in the same UTF-8 segment. Both the
middle spelling and the copied expanded pieces obey this rule.

This cost is achievable in a narrow base copy. Page 26 suffices for
all aligned U identities and C for the C identities. The first
declaration of each such portion is already accounted for. Additional
ASCII-only Byte pieces may use the current assignment. Conversely,
the middle plan pays at least c beyond its mandatory openings and
high body bytes. It must have the indicated declarations and at least
one Byte opening on each high portion. Extra changes of assignment
cannot lower the cost. All remaining headers cost at least their
narrow prices. This argument also covers ASCII interspersed with
identities after alignment. The expanded spelling pays at least c
for its ASCII, since its end segments can be copied and all its
in-segment ASCII can be attached to Byte portions. Any nonempty
ASCII costs at least eight bits. No native block touches the ends.

## One virtual C word

Write s for the number of actual C words through alignment and
p for the number of later non-ASCII C identities. Represent both
kinds of extensions using

    m = s+p+I,       a = c+8b−8I.

For a nonempty extension a ≥ 8 since a nonempty high prefix has
b ≥ 2. Adding one virtual C word when I = 1 accounts for the
opening on 26 and eight of the prefix body bits at both widths.
This word is an accounting device and is never taken as an actual
transition. It can only enlarge the bounds using at most m steps
through alignment. The actual later identities save j = max(0,p−1)
openings. At a closure after s words try I = 0 and also I = 1 if
m > s, with p = m−s−I.

For fixed g,m use A and B from the direct proof, N = 4+2g+m,
and x = 1,857 and z = 2,192. Write d,f for the discounts through
alignment before credit for the last p identities. The necessary
price tests become

    d+24j ≤ A−x+a,       f+32j ≥ B−z+a.

The count cover follows from the forced first join, the repricing
bound and the expanded price, with ceiling Y.

    L = max(8, x+24−A, 4x−3z−8N−15(g+1))
    R = Y−133−13g−8m
    L ≤ a ≤ R.

At Y = 680 these inequalities give 64 pairs, with 15 ≤ g ≤ 29
and 20 ≤ m ≤ 43, and 929 integer triples. The total byte count
is at most N−I+floor(3(a+8I)/10), well below 256. The page-13
identity argument uses at least m−6 saved openings in C, allowing
the virtual word. Even with this adjustment A+R−24(1+m−6) ≤ 1,530.
Other elementary page exclusions are unchanged.

## Optimizing over the interval

For any fixed a the traversal need only replace (x,z,Y) with
(x−a,z−a,Y−a). In particular the credit bound on pending C
bytes involves x−z and x−Y and is unchanged. The two-mark tests
and synchronized parser allow unused time. The bounds on the
number of native cells only grow when an extra non-native word
is allowed.

At a partial state write d,f for the discounts so far. Suppose
there will be J more joins and k more Kanji savings of three
narrow bits each. The smallest admissible additional cost is

    a₀ = max(L, d+24J+3k−A+x).

Apply the direct upper bounds with R to find the largest k. Its
use is safe. As k increases by one, the Hanzi ceiling falls by at
most one and a₀ increases by at most three. Thus the upper credit
9k+5h−a₀ cannot fall. At a G state try each J.

For a C state with at most w native words remaining, the same
upper credit including joins is

    32J + 5w + 4k − a₀
    k = min(w, floor((A−x+R−d−24J)/3)).

Increasing J by one reduces k by some t between 0 and 8. Then a₀
increases by at most 24−3t. The upper credit thus grows by at least
8−t ≥ 0. Take the largest J allowed. The verifier compares this formula
with direct enumeration over all eligible a in 139,876 cases. At alignment use the exact
later identity joins j and k = 0 in the cost test.

## The final bit

Only four contacts remain before checking which integer costs are
attainable. All are on ECI 22 with g = 26, m = 25 and d = 72.

| C words through alignment s | Middle credit f | Contacts |
|---:|---:|---:|
| 23 | 161 | 1 |
| 24 | 161 | 2 |
| 25 | 166 | 1 |

They have A−d = 1,848 even before any additional joins, and R = 9.
Crossing 9-L requires a = 9. Following the
[rounding argument at M](FORWARD_M.md), **every attainable a
below 28 is a multiple of eight**.

To see this, each ASCII-only piece of at most three symbols costs
at least eight bits per scalar, including its header. A piece of
four or more costs at least 28 bits, attained by four digits.
ASCII attached to a mandatory Byte segment costs eight per scalar.
Thus if c < 28, at most three ASCII symbols are present. All can
attach to their adjacent Byte portions at eight bits each, with
no new split needed. So c is a multiple of eight. Adding 8b−8I
preserves this property. The checker compares the narrow bound
after rounding and obtains

    X ≤ 1,848 + 8 floor(9/8) = 1,856.

This misses the first version-10 threshold by one bit.

## Attaining the rounded limit

The four relaxed contacts have concrete representatives one bit
below the required threshold. Run the short check
`PYTHONPATH=.deps:. python3 -B forward_l_ends.py --boundary`.
The [four fixtures](forward_l_ends.py) contain the full words and
the exact positions of the first C alignment. I records the high
prefix and p counts later non-ASCII identities.

| s | I | p | Narrow base | Middle base | Expanded |
|---:|---:|---:|---:|---:|---:|
| 23 | 1 | 1 | 1,856 | 2,191 | 679 |
| 24 | 0 | 1 | 1,856 | 2,191 | 679 |
| 24 | 1 | 0 | 1,856 | 2,191 | 679 |
| 25 | 0 | 0 | 1,856 | 2,186 | 679 |

For I = 1 the prefix is é in UTF-8. Otherwise the suffix adds
ASCII a. For p = 1 the identity byte is 90 on ECI 22. Disjoint
cuts verify both base prices and the projection verifies the
expanded price. Both readers check the 9-L and 5-L symbols for
every pair, with the same text and complete raw bytes. These
inputs exactly fill version 9-L, so they lie outside the
version-10 family.
