# The sharp real coefficient is 85/23

Fix a Unicode string, its full raw payload and the correction level
under the [paired Model 2 grammars](README.md). Let X be the minimum
strict price and Y any expanded price at version 1–9 count widths,
ignoring count overflow. Assume a strict spelling exists. Let t be
the sum of byte length minus one over Byte-mode scalars in this
expanded plan. For **X ≥ 267**, at every length,

    Y ≥ 2 ceil(X/8) + 115 + (85/23)(t−1).

The bound also applies without the threshold on X if the plan uses
an incompatible Hanzi cell. Round the whole right side up to obtain
an integer lower bound. The coefficient is **largest possible** for
these fixed first two terms. Historical priority is unverified.

At t=1 the [cycle examples](STAIRCASE.md) give equality for every
length parameter from 32 onward. At t=24, eight copies of U+1F600
give X=Y=268. The right side is 68+115+85=268. The earlier best
integer coefficient gives 252 on that example. The [coefficient
check](SLOPE_CEILING.md) proves both that upper limit and the
inequality for all copyable and implicit plans. It handles declared
incompatible plans with retained k ≤ 8 and with total t ≥ 15.
This note closes the gap.

## A small set of possible segment orders

Use the [positive interval](ONSET.md) about the incompatible dot on
assignment 30, chosen in either direction. Denote by k its retained
extra Byte count. It remains to exclude 9 ≤ k ≤ t ≤ 14.
Let J be the full opening price including declarations, h the full
native cell count and u the number of greedy strict joins inside
the retained interval. The [Byte cover](BOUND224.md) G is a multiple
of eight at least X, and by the [score calculation](EXCESS_SLOPE.md)

    4Y−G ≥ 4J + 12h + 24u + 24t.

Thus any failure requires 23(J+3h+6u)+53t < 2560. Since J ≥ 76
and h ≥ 1, the limits are as follows.

| t | J+3h+6u at most | h+2u at most | Strict extra bytes at most |
|---:|---:|---:|---:|
| 9 | 90 | 4 | 13 |
| 10 | 88 | 4 | 14 |
| 11 | 85 | 3 | 14 |
| 12 | 83 | 2 | 14 |
| 13 | 81 | 1 | 14 |
| 14 | 79 | 1 | 15 |

The final column is h+t by equality of total payload lengths.
Here strict extra bytes count every strict word's excess over one,
including native cells. In particular J ≤ 87. The [label
enumeration](SHORT_LABELS.md) through this limit leaves the
following orders in scan order. The middle S is shared Hanzi
containing a mark, and C is a single declared one-byte assignment.

* Forward, Byte on 26, 28 or 29, then S, then C.
* Reverse, Byte on 26, then S, then C.

Indeed, endings on 20 fail the [forward](SHIFT_EXIT.md) or
[reverse](LAST_GROUP.md) exit check through 15 strict extras.
H S C has no extra Byte bytes. There is no room for another
opening, which would cost at least 12 beyond 76. The first cut is
aligned. The 28 and 29 words cannot grow a deficit into a positive
lead in one step. On 26 every strict word is at most as long as its
expanded word, so there cannot be a preceding strict lead. On C
the expanded lead never increases, so the final cut also aligns.
All retained extras occur in the first group.

## Searching with no length cutoff

The [checker](slope_large.cpp) starts at each aligned first pair
where the strict word x is a proper prefix of the expanded y.
The queue q stores unmatched expanded bytes in scan order.
A normal step consumes x from q+y, leaving a positive remainder.
An exit requires equality x=q+y. Permit ASCII rotations whenever
the front byte is low. Track the common assignment mask of the
current strict run. Intersecting a nonempty mask with the next one
saves a strict opening when the intersection is nonempty. Charge
two units for that join and one per native cell. Use the table for
k in place of t, a relaxation since its limits are nonincreasing.

For reverse starts with the same q and k, use the intersection of
all initial masks. If empty, force the next word to start a new run.
Shrinking the available assignment set cannot lower the minimum
number of strict runs. Thus it can only reduce the number of
charged joins, since longest compatible prefixes minimize the
number of runs. There are eight distinct reverse starts after this
merge. Unlisted UTF-8 identities can rotate a whole UTF-8 word.
Such a word has no proper self-overlap, since only its first byte
is a lead. A nonempty shorter queue cannot match it against itself.
The UTF-8 test allows a superset of valid words.

**Prefix test.** Try to parse only the pending bytes, ignoring
appended bytes. Accept this test on the mark, queue exhaustion,
a partial final word or expiration of the lookahead work limit.
A real path supplies such a parse. On 26 all pending bytes are
high, so the dot must use B7 or C2 B7 in physical order. A1 50
would require a low byte. With an eventual count j, current count k
and r units still available, at most 2(j−k)+3(r−1) bytes can
precede the dot. Each new UTF-8 word consumes at most twice its
extra count, and each pre-dot native word at most three bytes.
Maximize over feasible j, allow one additional position for the
other byte of the dot, and never require a B7 beyond the known
bytes. Once S starts there are no new extras.

**Suffix test.** For each assignment C use the [adjacent-pair
projection](PAIR_L.md) on every internal pair and the wrapping
pair, or on the sole byte. Include ASCII and extra terminal
possibilities in this relaxation. Next use the circular interval
grammar from [the endpoint checker](narrow_l.cpp). It replaces a
strict substring x by its one-byte output y, permitting arbitrary
rotations. If x ends in y, the remaining prefix can also reduce
to a stop. A successful queue history gives a parse of some
rotation to this stop, as each contraction combines adjacent
cyclic intervals. The chart includes unary closure. Both tests
are necessary only. The final work list performs the actual
queue transitions, with free low-byte rotations and join costs.

For fixed first assignment and k, retain the lowest charge for
each queue and mask. On C use the greatest remaining allowance at
each assignment, queue and mask. Here k never changes and has no
further effect. The test seeks any contact. The first stage is
bounded by extra count and the middle by native charge. The last
cannot grow the queue. Evicting memo entries allows revisits but
never removes waiting work. The exhausted runs report no contact.

| Direction | First-group visits | S visits | C boundaries | Final visits |
|---|---:|---:|---:|---:|
| Forward | 27,650,656 | 40,532,069 | 14,223,966 | 650,023,394 |
| Reverse | 65,315,768 | 83,769,967 | 28,632,212 | 3,580,608 |

## Replay

Run `python3 slope_ceiling.py` and `python3 slope_large.py` after
[setup](README.md) and the linked proofs. The latter regenerates
182,170 rules and both pair tables. Its `--controls` option runs
the arithmetic, catalog, a known completion from A7 A7 A1 A4 and
positive and negative prefix tests. It skips the two exhaustive
searches. The [full transcript](out/replay-slope-large.txt)
combines the controls and both instrumented search directions.
Visit totals can depend on traversal and eviction order.
