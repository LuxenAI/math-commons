# UTF-8, one shared Hanzi run and a single-byte page at version 10-L

Use the [paired QR Model 2 contract](README.md) with the same Unicode
text, complete raw bytes and level L in each comparison. The base
first fits version 10. Consider expanded plans in this order.

1. A declared UTF-8 Byte segment U on 26.
2. One declared shared Hanzi segment S on 30, containing ·.
3. A declared Byte segment C on a supported single-byte page.

All three segments are nonempty. Allow ASCII in U and C and
ASCII-only Byte, Numeric or Alphanumeric segments at either outside
end. No lead is prescribed at any interior cut.

The expanded price is **at least 681 unpadded bits**. This raises
the [earlier floor of 659](FORWARD_76.md), without a claim of
attainment in this order. Historical priority is unverified.

The result completes a sharp comparison over **one or more declared
Hanzi segments on 29 or 30 between U and C**, with at least one
shared dot on 30. All other assumptions are the same. Adjacent
segments on the same page may merge since the narrow count limit
is larger than the entire Hanzi count through 681 bits.

| Hanzi segments | Lower bound | Attainment |
|---|---:|---|
| S | 681 | Open |
| [S G](FORWARD_L_PREFIX.md) | 681 | [681](681_L.md) |
| [G S](FORWARD_L_UGSC.md) | 681 | Open |
| [Three or more, any order](FORWARD_L_RUNS.md) | 686 | Open |

Here G denotes ordinary Hanzi on 29. The 681-bit control takes
10-L to 5-L. Its strict narrow and middle prices are 1,860 and
2,188 bits. It establishes the minimum over the union.

Run `PYTHONPATH=.deps:. python3 -B forward_l_usc.py`. The
[driver](forward_l_usc.py) builds the [compiled checker](forward_l_usc.cpp),
regenerates the transition and graph tables and checks the control
with both readers, disjoint cuts and projection. See the
[log](out/replay-forward-l-usc.txt).

## Four bytes must be pending when C begins

This local result allows ASCII rotations in C, an arbitrary incoming
positive lead at the dot and any number of C words. Consider a
direct forward exit from the [shared dot](ROUND_PRICE.md) through
a single final C page, to first alignment. Write q for unmatched
expanded bytes. One step satisfies q y = x r for base word x,
expanded word y and next pending string r.

The minimum length of q at C entry is **four bytes**. To see why,
use the [surviving marks](PAIR_L.md). Neither A1 nor A4 can be
consumed by the dot itself. No S word consumes both together and
none starts with A4. If A1 is consumed separately then A4 is first,
and the last S word just emitted has trail A1, AE, B1 or C1.

Identify all low bytes with one symbol. This can only add
matches. At length three or less the possibilities are

* A1 A4 alone, or preceded by one high or low byte,
* A1 A4 followed by one low byte, also allowing a rotation in S,
* A4 followed by one whole S word with one of the four trails.

After the dot a further S word adds two high bytes, so a surviving
intact pair at length at most three has no such word after it.
This gives 138 candidates. Use the whole C catalogue on each of
the 19 supported single-byte pages. Add one low rotation rule.
Starting at every candidate, close under q y = x r. Each step
emits one byte and consumes at least one, so a negative lead
cannot return to alignment. Over all pages the fixed points have
36,873 states counted separately by page, none empty.

For equality start with B7 A7 A7 just before the dot. Using B7 for
the dot leaves A7 A7 A1 A4. The final ten bytes on ECI 22 are

    A7 C0 88 A7 D0 88 A7 A3 C2 BB.

The verifier checks the matching strict spelling. The [four-unit
example](FOURTH_PRICE.md) also realizes the entry in a physical
pair. This local result has no requirement on the preceding modes
or the base version.

### At least five bytes after U S

Under the U S C order with a dot on S the four-byte equality
case is impossible. This additional fact does not require
a version or price ceiling. Use the same positive lead argument
as in the [three-run proof](FORWARD_76.md#locating-the-pending-bytes).
ASCII cannot occur while that lead is positive. In particular
all strict S spellings are high, and the dot uses B7 or C2 B7.

At length four the following are the only possibilities.

* With two or more S cells the pending bytes are two whole
  S words. A4 cannot begin an S word, so A1 A4 must be one
  of the two words.
* With one S cell write the pending string as p A1 A4. Here p
  has length two. At U exit the pending UTF-8 suffix ends in
  B7 p. A positive U suffix never includes a four-byte word,
  and three consecutive continuations are impossible. Therefore
  p is a complete two-byte UTF-8 word. There are 442 possibilities
  by the active inventory argument below.

The union has 669 strings. The [marked-pair test](PAIR_L.md)
leaves only C pages 7, 21, 22 and 23, even when C length and
non-native charge have no limit. The forward closures on those
pages contain 33,682, 84,794, 729,734 and 20,166 strings,
respectively. None is empty. The test includes C3 82 A1 A4,
attained by the U S prefix with U text ط·Â and S text ·.
Adding A7 A7 A1 A4 as an extra start would permit alignment
on page 22. Attainment at five bytes remains open.

Run `PYTHONPATH=.deps:. python3 -B forward_l_entry.py`.
The [additional checker](forward_l_entry.py) regenerates the rules
and verifies both local statements. See the [log](out/replay-forward-l-entry.txt).
The price proof below only uses the four-byte bound.

## Charging both base widths

Take x = 1,857 one above the narrow version 9-L capacity and
z = 2,192 the middle version 10-L capacity. Use the [same
profiles and repricing](FORWARD_76.md#charging-the-widths). Variables
b and s count high bytes and scalars in U, h counts S cells
and m counts all high C words. Use a for the number of ASCII
scalars inside U and C and Q for any price of the outside ASCII.
We test

    Y = 76+8(b+m+a)+13h+Q ≤ 680.

An exterior ASCII-only Byte segment also satisfies the 18-bit
minimum needed by the [end calculation](FORWARD_76.md#repricing-neutral-text-at-the-ends).
In a base with declarations, reattach such a segment at the left
as unmarked Latin-1 and at the right under the current declaration.
If the base is entirely implicit, the C terminal test forces its
Byte page to be UTF-8. In that case reattach ASCII using UTF-8.
All clean ASCII has its ordinary single byte on each page. No extra
declaration is needed for either copy.

For each strict word x charge d(x) equal to its length minus one,
less one more for a potentially native Hanzi or Kanji pair. Sum d
over collections of words. Reserve k = max(0,b−3s) four-byte
identities in U as in the [earlier argument](FORWARD_76.md#reserving-four-byte-identities).
Write E = h+b−s−3k for the remaining base excess above one per
scalar and D for the remaining allowance on d. The whole C run
uses excess e, its lead at entry. The terminal is a two-byte
UTF-8 word. Each length-three C word pays two units of d, giving

    e ≤ min(E, 2m−1, m+floor(d_C/2)).

The [alignment proof](FORWARD_76.md#locating-the-pending-bytes)
gives positive lead over S and excludes ASCII in the active
interval. C entry is either contained in S or includes an earlier
UTF-8 suffix. Through 54 C words the unweighted pass table gives
minimum 9 for both languages. The nine-word lower bound itself
does not assume this word cap, since any counterexample would use
eight or fewer. The profiles then give m ≤ 54. The no-ASCII test
keeps 6,004 rows before applying the nine-word minimum. There are
24,678 additional rows allowing ASCII. Merge by m, h and E,
retaining the largest D. This leaves 3,993 triples.

The [synchronized weighted passes](FORWARD_76.md#an-additive-price-using-the-lead)
charge P′ = 2W−e, where W = n+2d_C and n counts the active C
words only. At fixed q, the smallest W is enough. It allows
at least as much remaining charge as any other route to q.

## Bounding the S charge when e ≤ 2h

Give a high byte weight one if it lies in the following set.

    {80..BF} ∖ {A4,A7,AE,AF,B0,B1}   together with ED, FF.

Give every other byte weight zero. Sum the weights over strings
and denote the result by P. For a strict word x and expanded word
y on S with all bytes high check all 347 matching rules for

    P(y) ≥ 1               P(y) ≤ P(x)+d(x).

Every active UTF-8 word has two or three bytes. No ED or FF occurs
among their leads. Indeed an unlisted identity at a positive lead
would require an earlier full emission of the same word, or proper
self-overlap, impossible in UTF-8. The same argument as in the
[active UTF-8 inventory](FORWARD_L_REPEAT.md#if-the-base-departed-earlier)
therefore applies. In a suffix of R pending U bytes at most
ceil(2R/3) are continuations. Its weight is at most this number.

If e ≤ 2h the pending bytes lie entirely inside S. At least
floor(e/2) complete S words survive in q. At U exit R ≤ E−h.
By adding the local inequalities along S, the S charge alone obeys

    d_S ≥ floor(e/2) − ceil(2(E−h)/3).

Indeed the weight at any point is the old weight plus the emitted
weight minus the consumed weight. The final weight is at least
floor(e/2). The S charge is also nonnegative.

Apply the [direct A1–FE table](FORWARD_L_UGSC.md) to this branch.
C entry length e is at least four and its non-native charge at
least three. Through m ≤ 21 that charge is at least four. Here m
includes the whole high C segment, and may exceed the actual words
needed to align. At fixed e ≤ 2h and total allowance D, set

    d₁ = min(e, D−max(0, floor(e/2)−ceil(2(E−h)/3))).

Reject if d₁ is below these C minima or e > m + floor(d₁/2).
A surviving row has weighted C price at most 2m+4d₁−e. This
lowers the largest tested price from 111 to 105 and the longest
entry from 33 to 31. The calculation uses the same bounds on
Byte ASCII and optional exterior neutral segments as before.

## Bounding the charge when e > 2h

Here a UTF-8 suffix survives alongside every S cell. The remaining
U and S words after reserving the four-byte identities number

    s−k+h = b−4k+2h−E ≤ floor((680−76−13h)/8)−m+2h−E = L.

Their strict lengths r have total excess E−e. A word of length r
pays at least 3(r−2)/2 in d. This holds even at length four,
which pays three. At least one dot pays an extra unit over this
inequality, since its strict bytes are B7 or C2 B7. Thus

    d_before_C ≥ max(0, 1+ceil(3(E−e−L)/2)).

Use min(e, D−d_before_C) as the ceiling on d_C, keeping the
[direct C minima](ROUND_PRICE.md) of four through 14 words and
three through 54. The e ≤ m+floor(d_C/2) test also applies.
This decreases the overflow weighted cutoff from 101 to 99.

The overflow automaton admits only the 30 catalogue leads in
the surviving UTF-8 suffix.
For either language, require a listed high nonidentity spelling for
every complete word of a candidate active UTF-8 suffix. Indeed the
first time that UTF-8 word was emitted at positive lead, a matching
identity would have required either a proper self-overlap or
an earlier complete emission. The same applies at the departure
itself, where the identity would not depart. A nonidentity step
can only draw strict bytes from the active UTF-8 stream, all
high and below F0. An incomplete word may keep either one or two
continuations.

## Backward search and controls

Search from q right to left. At each reverse step use r x = y v
where r, x and y are all written in reverse. The next pending
word in reverse is v. A genuine S or U transition has to be one
of these steps. Test complete and partial overlaps.

In the contained case retain the dot flag and the greatest
unspent charge at each reversed S residual. Grant the S and U
steps together up to floor((B−W)/2), where B is the maximum
m+2D allowed at this e by the contained price test. This follows
from n ≤ m and d_C + d_S + d_active_U ≤ D. After seeing the dot
allow any transition back to U at a compatible UTF-8 suffix.
The search can ignore the S length. A smaller remaining budget
at the same state cannot gain an option.

For overflow use the [earlier test](FORWARD_76.md#two-languages-for-q).
Write q = p H, where p is a nonempty UTF-8 suffix and H the
full expanded S bytes. At U exit the pending bytes are r p with r
the strict spelling of S. If t = |r|−h then

    t ≥ floor((h−1)/2)           e+t ≤ E.

Enumerate all S spellings for each possible h. Use the greatest
B = m+2D at the fixed h, e, t. Again the remaining budget
after paying W and 2d_S upper-bounds twice the active U charge.

All caches test exact keys and only eliminate dominated revisits.
In particular, a failed reverse search accounts for the whole
reachable set, including any cycles. No overflow queue needs to
be stored once tested at a price, since any later cheaper path
is still tested. Replacing any cache entry merely loses a prune.

The [small prefix controls](FORWARD_76.md#positive-controls) exercise
a contained exit after two S cells and both overflow spellings of
the dot. The contained graph must also recover A4 A1 A1 A1 B1 at
minimum W = 28.

| C page | Contained | Overflow |
|---|---|---|
| 7 | No unweighted entry | 3,390 nodes and 49 roots |
| 21 | No unweighted entry | No weighted root |
| 22 | 30,510 nodes and 699 roots | 65,479 nodes and 860 roots |
| 23 | No unweighted entry | No weighted root |

Of the 744,294 distinct contained entries, none closes in U.
No overflow derivation closes either. This excludes every expanded
price through 680 bits under the stated assumptions.
