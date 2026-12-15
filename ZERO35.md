# A four-d reserve and a necessary byte before the dot

Consider a forward [positive interval](NARROW_L.md) before the
marked dot. A Byte page D is active, 52 retained header bits and
four units of base excess d remain, and no ASCII remains. Require
a nonempty queue of high bytes (80–FF hexadecimal). D may be a
declared singleton page, UTF-8 on 26 or the two-byte page 29.

Opening shared Hanzi S costs 28 bits, and the required final
assignment costs the other 24. Changing mode on 29 before S
would leave insufficient room. The [single-page exit](LAST_GROUP.md)
and [Shift JIS](SHIFT_EXIT.md) bounds force a direct singleton
exit C. The remaining labels therefore consist of the continuation
of D, S including the marked dot, then C. Every output in these
labels is high, and so every matched base spelling x is high.

## Through 36 Byte words with at most one join

If at most 36 non-ASCII Byte words and at most one greedy join
remain, **the mark and the suffix starting there cost at least
four d**. Otherwise the [three-d theorem](NOJOIN38.md) would
require at least 37 C words. The greedy joins of any suffix by
itself are bounded by the remaining join allowance. All earlier
D and S steps thus cost zero d.

Both high dot spellings, B7 and C2 B7, need B7 in the queue.
Neither can borrow it from the dot's A1 A4 output. A zero-d S
step cannot introduce a missing B7. Every output containing it
requires it in x, and a step borrowing the first byte of its
output can never borrow B7. On singleton D the only zero-d
spelling changes that introduce B7 are A1 or A1 A6 on pages 4
and 6, and C7 on page 7. Consequently **every other singleton
page D requires B7 already in the queue**, regardless of how
many D and S steps precede the mark.

## Through 35 Byte words with no joins

For the stronger queue test use D on 22, 26 or 29. The same
reserve applies. Even spending one d on the mark itself is
impossible. In that case substitute B7 for its base C2 B7 and
remove the initial C2 of the incoming queue. This preserves
the positive queue after the mark. The new suffix would have
at most three d, and changing its first mask can introduce at
most one join. This contradicts the same 37-word bound. This
local substitution need not be realizable by a preceding QR
prefix.

Take the four-d pre-dot prices of [SPAN35.md](SPAN35.md) as
lower bounds at the start of S. Undo any number of zero-d D
steps, charging one Byte word each. An unlisted UTF-8 identity
would itself cost positive d and cannot be needed. Each D step
satisfies q+y = x+r, with r given and y the expanded word.
If y is a suffix of r, prepend x to the remainder of r. If
y extends into x, then x has two bytes and its final byte is
the first of y. The positive prior queue q consists of the
first byte of x. Both cases are tested.

As in [PRE30.md](PRE30.md), the masks of consecutive D words
must be disjoint. Ignore restrictions across the D boundaries.
At a fixed queue and last prepended mask, an earlier arrival
in increasing order of total D and C count dominates a later
one. The result gives necessary prices, with no sufficiency
claim for the complete input.

| D | Queues priced through 35 words |
|---|---:|
| 22 | 164,367 |
| 26 | 26,838 |
| 29 | 55,125 |

## Replay

After the cited checks run `python3 zero35.py` with assertions.
The [verifier](zero35.py) checks the B7 introduction rules and
recomputes the three queue tables from the scalar mappings. It
compares all [246,330 entries](out/replay-zero35.txt) to the C++
search on serialized words. Use `-DQR_ZERO35` together with
`-DQR_PRE30 -DQR_SPAN35 -DQR_SPAN37`.
