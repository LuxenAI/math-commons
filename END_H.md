# A singleton page followed by ordinary Hanzi

In a forward [positive interval](ONSET.md), take an active
single-byte assignment D and no more ASCII. If exactly 28 header
bits remain to spend, the last segment must be ordinary Hanzi H.
An ECI and Hanzi header use all 28 bits, while two new declarations
would already require 48 including mode headers. D has no second
mode. Shared Hanzi cannot close the interval. These tests use
narrow count widths.

## All possible endings

Assign d as in [the pressure bound](PRESSURE.md). Inverting all
strict Hanzi words gives the following complete list of ways to
finish. At each step q+y = x+r where q and r are pending bytes
and x and y the base and expanded words. Crossing is impossible
since a base word has at most three bytes.

| q | x | y | r | d |
|---|---|---|---|---:|
| E4 | E4 BA A5 | BA A5 | empty | 2 |
| E4 | E4 E4 | E4 E4 | E4 | 0 |
| D1 | D1 E8 | E8 E4 | E4 | 1 |
| D1 | D1 D1 | D1 D1 | D1 | 0 |

In particular, entering H needs a one-byte lead. E4 costs at least
two d and D1 at least three. Let u be the number of greedy joins
still available. Each of the two identity loops uses only page
29 on the base side, so all its iterations beyond the first are
joins. Each loop can occur in only one block. If two d remain,
there are at most u+2 Hanzi cells. Otherwise at most u+4 are
possible, including the change and terminal. Compare this bound
with the required remaining native count.

## Pulling the test back over D

Price each D word at 128d+1. Apply [the one- and two-mark
inequalities](PAIR_L.md), initializing the unit leads E4 and D1
at 256 and 384 respectively. H adds no Byte words. All orders
of D before the final switch are covered, including switching
immediately. Check each adjacent pair and the wrap pair against
the available 128d plus remaining Byte count. A singleton lead
needs the one-mark test. The verifier includes low bytes as well.

After [setup](README.md), run `python3 end_h.py`. The [replay](out/replay-end-h.txt)
rebuilds the inverse graph, derives the prices independently and
checks 2,495,232 entries on 19 pages. The search uses QR_END_H
with QR_SPAN35. On [row 60](out/replay-end-h-L658.txt) at L 658,
adding this check to the PRE30 traversal reduced forward visits
from 91,519,461 to 80,311,599. Reverse visits were zero in both.
Repeat with `python3 expanded_prices.py --case L 658 --tight --rows 60 60`
for the current combination of tests. Other reductions can change
the visit count. The argument is a necessary condition and makes
no priority claim.
