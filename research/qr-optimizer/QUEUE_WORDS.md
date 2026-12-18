# Counting strict words still needed to consume a queue

For a forward [positive interval](PRESSURE.md), let L be the pending
byte count, M an upper bound on remaining non-ASCII Byte words, and d
an upper bound on remaining base excess. Call a strict word eligible
when its spelling permits native Hanzi or Kanji. Assume all remaining
expanded Byte words are singletons. Then **at most M + d − L remaining
non-ASCII words can be ineligible**, including words paired with expanded
native cells.

Indeed, let m count remaining non-ASCII Byte words, n expanded native
cells, D the actual excess and E the eligible count. The strict length
is m + n + D + E and the expanded length is m + 2n, ignoring ASCII
which has equal lengths. At alignment L = D + E − n. A crossing only
increases the right hand side. Subtract E from m + n to get the bound.

## Scope of the search test

Use full flag 1 with 104 retained opening bits and total Byte excess
t = 0. The [checker](queue_words.py) enumerates assignment and mode
changes separately. H is ordinary Hanzi, S shared Hanzi, B halfwidth
Byte on assignment 20, K Kanji on 20, C any other singleton page.
The only first labels are H and S. An initial S can first depart only
by expanding A1 to A1 AE or A1 B1. Neither remaining byte permits
another S step or ASCII rotation. The marked dot must therefore
be in a later S. Allow even crossing terminals. The possible shapes
before inspecting internal bytes are

    HBSB HBSC HCSB HCSC HKSB HKSC SBSB SBSC SCSB SCSC SKSB SKSC
    HSBC HSBKB HSCB HSCC HSKC

In particular, a marked interval at 92 bits on K must have shape
HSBKB. Its entire exit from S uses assignment 20, impossible with
total d below 20 by [SHIFT_EXIT](SHIFT_EXIT.md).

In all these shapes, omitted native cells can only be in the initial
segment. The [ordinary Hanzi proof](FORWARD_GUARD.md) and the S
departure check above show that each omitted cell aligns individually
and has strict mask containing assignment 29. If N native cells remain
unaccounted for once only singletons are possible, their separate
contribution to the [join count](NOJOIN38.md) is at least N − 1.
Thus N can be at most one more than the unused join allowance.

## Before and through S

At 52 bits before the dot on C or K, or at 80 bits on S, consider
M ≤ 25 and remaining d < 20. The shapes and the assignment 20 bound
force a direct exit from S to one C. The singleton tail must align,
since it cannot recover from a strict crossing. It needs at least
[9 words and 3 excess](ROUND_PRICE.md). At length m the
[mixed ceiling](NATIVE_ROOM.md) gives at most m − 9 eligible C words.
Thus reserve nine ineligible words for C and one more if the dot is
still required. The catalogue verifies every dot spelling is ineligible.
On S, if A dots remain required (zero or one), L + A − d cannot exceed
the C eligibility ceiling, since all remaining S cells contribute at
most one eligible word each except the required dot. Use the high
ceiling when the queue and all future expanded bytes must be high.

Parse strict words against the known queue prefix. Project away the
new bytes but retain their lengths, strict masks, dot status, and exact
charges for excess, Kanji, joins, cells and words. Allow a switch to S
at any boundary before the dot, then to one of 7, 21, 22 or 23 after
the dot, respecting the [page minima](PAIR_L.md) and omitted cell bound.
At the switch also enforce the minimum retained native count. Stop
successfully at a partial last word, on exhaustion of the known queue,
or after 48 branching attempts. Every actual completion follows an
allowed parse up to such a stop.

## Singleton endings

At 80 or 104 bits on C after the dot, only singleton words can follow,
possibly switching to B. The last word is ineligible by enumeration.
Each step spends 3 − |x| from a budget of 2M − L, where x is its
strict spelling. Indeed these charges sum to 2m − L at alignment.
The complete strict words wholly inside the old queue cover at least
L − 2 bytes, since a word has at most three bytes and a terminal
consumes a newly emitted byte. Their ineligible count is therefore
bounded by M + d − L − 1, reserving the terminal. Minimize both
charges independently by parsing the old bytes up to L − 2 or 32,
whichever is smaller. Allow any one byte, any catalogued singleton
pair and even syntactic UTF-8 triples. At 80 bits on 22, the
[type 2 prices](PHASE_PRICES.md) also apply without an excess cap.
Their proof uses only a high queue and high singleton continuations.

Both parsers skip cases with available ASCII unless the queue and
all future bytes must be high, preventing the first ASCII rotation.
The omitted count and 92-bit checks need no ASCII restriction.
The tests depend only on the cached state and remaining allowances.
Increasing an allowance relaxes the corresponding necessary conditions
or disables the test.

## Replay

Run `python3 queue_words.py` after the [project setup](README.md).
The [log](out/replay-queue-words.txt) records checks of all trie rules, pair
prices, an independent forward walk against the backward ending test,
and positive routes through the [native ceiling examples](NATIVE_ROOM.md).
The 315- and 385-bit two-reader inputs exercise local continuations
after earlier labels outside the 104-bit scope. They demonstrate legal
suffixes, not attainment of a full-profile extremum.

With `QR_QUEUE_WORDS`, row 179 of the 660-L search falls from
33,461,020 to 10,587,659 forward visits. Both reverse counts are zero.
The tested pattern is `104 28 26 23 0 0 13 3 1 1`. This is a search
reduction for that pattern, with no claim of historical priority.
