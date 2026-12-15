# When the character boundaries first matter

Assume the two grammars of README.md and require a base spelling for
the exact same text and bytes. An expanded plan is called incompatible
if at least one Hanzi unit is unavailable with those bytes in the strict
base Hanzi table. This property concerns the chosen plan. It does not
mean the input as a whole lacks a base spelling.

**The minimum narrow-band price of an incompatible plan is 182 bits.**
The check covers all base-feasible inputs in the stated grammars.
`ط·”¤§¤Гø` attains 182 at raw bytes `d8b7a1a4a1b1a4a7a4c3b8`.
At M its base price is 232, so it goes from version 3 to 2. The wider
decoder projection also certifies that 182 is the best price for
that fixed input.

## Implicit plans

`implicit_v2.py --wide` excludes every incompatible implicit plan through
352 bits. The sign convention and unit table are those of V1.md.
For UTF-8, direct positive-prefix searches in both orientations suffice.
For Latin-1 the lag cannot change sign within an excursion. The script
excludes one orientation by checking the absence of a terminal positive
step. For Shift JIS the lag can only switch from positive to negative,
and a negative suffix would require an impossible positive start in
reverse order. This leaves one orientation in each case.

For the remaining orientations, charge only the non-ASCII payloads
and their indispensable headers. Select the first charged unit taking
the cost above T=floor((cap+16)/2), or the last charged unit if none
does. The prefix before this unit costs at most T. The suffix costs
at most cap−T+16, allowing for a duplicated header. Discarding the
central unit's price can only help. In the forward search a step obeys
q+p=s+r. Reversing both order and bytes and swapping p,s gives the
backward equation. Both sides are enumerated, permitting free ASCII
rotations. A solution requires a central transition between their two
residuals and an incompatible cell somewhere on the path. None occurs.

## Declared plans

The incompatible scalar is necessarily the dot in a native ECI 30
segment. Let x be the base word and y the expanded word at any scalar.
Visit the matched text in the direction that makes the expanded
concatenation longer on both sides of that dot. This direction exists.
The dot cannot meet an aligned endpoint, as checked in the tables,
and its length difference is at most one. It cannot cross zero in a
single step without reaching it.

Take the maximal interval with positive expanded lag around the dot.
Include its entering and leaving steps. These can be crossings rather
than alignments. Every step changes lag by at most two, so the only
crossing on entry is −1 to +1, with a three-byte y and one-byte x
in the middle of y. Every such start is allowed. At exit the base can
catch up or overtake by one. No further constraint is imposed on the
discarded portions. Charging the retained runs their complete headers
and declarations is safe. Each retained run was present in the
original stream and cropping cannot create extra runs. A Latin-1
prefix can only occur at the end in reversed order since its
single-byte words cannot start positive lag.

The search in `onset.py` keeps positive unmatched bytes r, the current
assignment and mode, and a flag for whether the dot has appeared.
It matches x against r+y. At a common state a cheaper prefix dominates
for finding the first possible cost. The tables cover all reversible
units and permit free ASCII rotation. UTF-8 identities outside the
catalogue are added by periodic extension as in V1.md.

Two pruning inequalities are checked. Removing two pending bytes costs
at least eight bits. A future dot costs 13 plus a header and declaration
unless already under 30. Immediately after it, the queue ends in the
full two-byte dot word since no base choice can overlap just the first
byte. One more cell cannot close the queue. The only candidate would
be a three-byte base word beginning with those two bytes and ending in
the matching expanded singleton. The table checks that none exists.
Nor can a G cell finish a positive interval, since no longer base word
ends with a shared cell. Thus at least two cells are needed after the
dot, one outside G. They cost at least 40 bits forward or 28 in
reverse, which allows a Latin-1 prefix. Free rotations cannot move the
two high bytes past the front.

At the 182-bit limit the forward check settles 5,526 pre-dot states
and 10,549 post-dot states. The reverse counts are 51,861 and 290.
The least admitted closure costs 182, and the verified witness gives
the matching upper bound.

## Consequences

Through 181 bits the copying proof of V1.md now applies without any
incompatible-cell exception. For the ceiling of 153–159 bits the
sharp saving remains 69. The next sharp savings are 70 at 160, 81
at 167 and 82 at 180. `onset.steps` checks all ceilings and witnesses.

At version 2-Q the capacity is 176 bits. Even allowing the best
alternation, a price of 257 in the base is impossible. Relative to
the fixed group minima the only increments below 10 are 0, 5 and 8.
The maximum base price is 256 and `｢山･川･海｣!` attains it at 175
expanded bits. It drops from version 3 to version 2.

Run `python3 implicit_v2.py --wide` and `python3 onset.py`.
