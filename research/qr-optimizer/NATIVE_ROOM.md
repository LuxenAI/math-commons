# How many native words can the last assignment contain?

Consider a forward positive interval in the [paired grammar](README.md).
The expanded spelling uses the shared Hanzi assignment S through
the exceptional middle dot, followed by one declared singleton
page C until alignment. The base spelling of each non-ASCII scalar
can use any of its strict words x. Count a word as eligible if x can
use strict Hanzi or Kanji. It need not actually be encoded in that mode.

**With at most 14 non-ASCII C words, at most four are eligible.
If the entry queue contains only high bytes, at most two are eligible.**
Both bounds are sharp. Here is the full local result for 9 through 25
words. The incoming queue is free before the dot, subject to the positive
comparison through S. The table allows arbitrary ASCII rotations and
places no limit on base excess or joins.

| Maximum C words | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Any entry | 0 | 1 | 2 | 2 | 3 | 4 | 4 | 4 | 5 | 5 | 6 | 6 | 6 | 7 | 7 | 8 | 8 |
| High entry | 0 | 1 | 2 | 2 | 2 | 2 | 3 | 3 | 3 | 3 | 4 | 4 | 5 | 5 | 5 | 6 | 6 |

## Computing and attaining the ceilings

Use the [synchronized passes](ROUND_PRICE.md) over the two possible
entry languages. The two-mark certificate leaves only pages 7, 21, 22
and 23. For each matrix cell and exact C count, retain the **largest**
eligible count. Composition adds counts and scores, taking the maximum
over all intermediate states and count splits. The terminal costs
one word and earns zero. A full pass rewrites at least one high byte,
so at most 24 full passes precede the last partial one.

For mixed queues, identify all low bytes with zero and include a free
rotation of zero. This permits every actual step. The [earlier high-only
calculation](FORWARD_SWAP.md) applies when all entry bytes are high.
An ASCII step would have to match a low byte at the front, which
cannot occur while all appended words are high.

[The replay](native_room.py) checks an ECI 22 example at the first
occurrence of every score in each row. It starts with B7 followed by
the S words that follow the dot, then the arbitrary prefix of the
desired C entry. Matching B7 against A1 A4 and each following S word
against itself gives precisely that entry. The checker then matches
the C payload with an independent forward factorization. For example
the entry `8451aba1ec845fa7a1a4` and C payload
`d08ea7dec0a4a1ecd088a7a3c2a0` attain four with 14 words.
These local witnesses require no ASCII rotations. They do not assert
that every entry is reachable from an aligned full message.

## A necessary test before S

In the 100-bit retained header search, once 48 bits are spent before
S there are 28 left for S and 24 for a final assignment. Call the
current label D. The same final assignment is forced while on S
at 76 bits. At most six remaining units of non-native excess rule
out a [multibyte exit](SHIFT_EXIT.md), and a
[singleton crossing](LAST_GROUP.md) is impossible. Thus C must align.
In the initial UTF-8 group at 24 bits we can test just the possibility
of a detour through D before S. Such a detour spends 24 bits and has
the same accounting. This leaves the alternative of going directly
from UTF-8 to S, with more freedom after S.

Let L be the current queue length, M at most 25 the remaining
non-ASCII Byte word budget, d at most six the remaining base excess
budget, and A one if the marked dot is still required, zero otherwise.
For a non-ASCII word the excess is its base length minus one minus
its eligibility. The catalogue checks that a non-singleton assignment
can contract the queue by at most its excess, even on a one-byte
Shift JIS word. The dot contracts it by one less. A singleton
assignment can contract by its excess plus one per eligible word.
ASCII has no effect on length. Therefore

    R = L + A − d ≤ eligible words in D plus eligible words in C.

Only a singleton D can contribute to the right side beyond the C
table. If M is below nine or d below three, C is already impossible
by the [direct-exit minima](ROUND_PRICE.md). For C count m the table
never exceeds m−9. Even with one eligible word per Byte word of D
we need R ≤ M−9.

Suppose a singleton D remains possible and all current bytes are high.
Any intervening UTF-8, D, S and C outputs in this branch are high.
No ASCII can intervene. Let P count the maximum number of disjoint
adjacent pairs of old queue bytes that could be eligible D words.
Take the earliest available pair repeatedly. Replacing the first pair
of an optimal packing by this one preserves all later pairs. Before
D is known, allow the union over all singleton pages.

* If every remaining strict D word fits wholly in the old queue,
  the required R is at most P plus the C table entry for M.
* Otherwise stop immediately before the first D word extending beyond
  the old queue. The complete eligible D words consumed at most 2P
  bytes. Each other complete D word consumed one plus its excess.
  The part of the spilling word still inside the old queue has length
  at most one plus its excess. C needs at least three excess units.
  Thus for w complete ineligible D words we have
  L ≤ 2P + w + 1 + d − 3. If additional UTF-8 words are possible,
  include them in w and replace w on the right by 2w since each can
  consume two plus its excess. In either case R ≤ M − 9 − w.

The checker rejects the detour only if both alternatives fail. While
the first label remains UTF-8 it uses the mixed ceiling to admit
unknown multibyte choices for D. Once the detour is excluded, the
[known-prefix parser](PREFIX_PRICE.md) applies up to the dot,
reserving one excess unit for any forward terminal. The spare budget
is at most five. The new tests use only upper budgets and the current
state and apply equally to retained intervals with omitted headers.

## Replay

Run `python3 native_room.py` under the [project setup](README.md).
It also compares all 65,536 pair masks with the C++ table and checks
the positive 350-H fixture with both readers and a zero-excess negative
control. The optional search guard is `QR_NATIVE_ROOM`, with the
prefix parser enabled by `QR_ONE`.

For the single 447-Q row `100 7 5 22 10 0 5 2 0 1`, the guard reduces
forward visits from 338,900,295 to 26,023,238. Reverse visits remain
12,910,638. Across rows 908 through 936, forward visits fall from
593,235,351 to 171,187,838 with the same 208,309,984 reverse visits.
The two runs used identical input patterns. Use
`python3 expanded_prices.py --tight --case Q 447 --rows 908 908`
with the guard enabled for the first row, or replace the final 908
with 936 for the full range. These rows alone give no global exclusion.
No historical priority is claimed.
