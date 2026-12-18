# Two filters for forward intervals with 24 header bits left

The following are necessary conditions on the positive queue q
in [the version 10 traversal](NARROW_L.md). Both apply before the
cache check, require no extra history and preserve every possible
completion. The first also applies immediately after emitting the dot.

## A direct exit with at most 35 Byte words

Suppose shared Hanzi S is active before the exceptional dot, or has
just emitted it. No ASCII allowance remains. There are 24 header
bits left, at most 35 remaining non-ASCII Byte words and four or
five remaining units of d. As in [ENTRY_SPAN.md](ENTRY_SPAN.md),
this forces S followed by a single-byte page C ending in alignment.
The [Shift JIS exclusion](SHIFT_EXIT.md) applies up to 19 d. The
[terminal tests](LAST_GROUP.md) rule out other multibyte assignments
and strict crossings on C. Only pages 7 and 22 survive the
[adjacent-pair test](ROUND_PRICE.md).

For four d require every byte of the current queue to be high.
For five d require every byte to belong to this set in hexadecimal.

    A1 A4 A5 A6 A9 AE B1 B5 B7 BC BE C0 D0 D3 DE

This alphabet is tested directly. Its choice targets openings using
pages 4 and 6, with no hypothesis about earlier labels. In either
case S and C emit only high bytes, so only high base words can match.

Run the [ordered reverse passes](ROUND_PRICE.md) with literal bytes
and the [recovery procedure](THIRD_PRICE.md), retaining each
entrance to C at its least C word count for each exact d on C.
Use high words only. Through 35 words the minimum d on C is three.
At exactly five d spent on C, none can be spent before C within
this suffix. For an intact dot the prefix of the C entrance before
A1 A4 is an unconsumed part of the queue just after the dot. Its
letters must be in the displayed set. In a split entrance no such
prefix remains. No analogous restriction is put on the shared
pairs following the dot. Page 7 yields no entrance.

| d on C | Intact entrances on 22 | Split entrances on 22 |
|---:|---:|---:|
| 3 | 121 | 10 |
| 4 | 24,132 | 20 |
| 5, restricted prefix | 1,964 | 40 |

For an S step q+y = x+r with known r, undo y at the right and
prepend x. If r has length one, x must end with the first byte
of y and q is x without that byte. After the dot, length one is
impossible. A1 A4 remains intact or A4 comes first followed by
at least one shared pair. Try every possible position of the dot
and undo the earlier S cells to closure, recording the minimum
C count at each queue and d budget. The reverse search terminates
because a length increase requires a positive d, and the number of
states at bounded length is finite.

At a budget of five the reverse closure can drop queues with a
letter outside the displayed set. Any earlier step still within
budget must spend zero d. The verifier checks every zero-d S
rule from the alphabet, including a possible overlap of one byte
into its own output. Each preserves the alphabet. Thus the
discarded queues could never have come from a qualifying input.
At smaller budgets the closure keeps all high queues.

| Remaining d | Queues in S before the mark | Queues just after the mark |
|---:|---:|---:|
| 4 | 24,984 | 24,232 |
| 5 with restricted alphabet | 1,819 | 1,508 |

For instance, at four d the queue B7 A1 A7 before the dot needs
at least 27 C words. B7 ED A7 needs only ten, attained in
[the zero-join example](FOURTH_JOIN.md). The cheaper nine-word
exit from B7 A1 A7 [uses five d](SHORTEST_EXIT.md).

## Page 22 followed by one more assignment

Suppose instead that the current page is 22, q is high and
the pattern has no ASCII or excess Byte bytes. With exactly
24 header bits left the next declaration must start another Byte
run or a terminal Kanji run. The latter cannot end a forward
interval by [the terminal catalogue](SHORT_LABELS.md). Consider
each other singleton assignment separately, including the
halfwidth Byte words of page 20. There are 19 possibilities.

For each candidate final page compute the [one- and two-mark
prices](PAIR_L.md) with charge 128d + 1 per word. Allow a strict
terminal crossing by also including the shortened two-byte rule
at the same charge whenever a three-byte x has its middle byte
equal to y. The catalogue verifies that no such crossing rule is
lost by the high-byte restriction.

Initialize the same calculation on page 22 with **the prices of
the candidate final page**. Permit any number of page 22 steps,
including zero, before the switch. The local price inequalities
hold at each step and the new initialization guarantees the
inequality across the switch. Therefore the current budget of
128 times remaining d plus remaining Byte words must cover every
adjacent pair in q, including the wrapped pair. At length one it
must cover the single mark. At least one final page must pass all
these tests.

## Replay

Run `python3 span35.py` after the cited prerequisites and use
`-DQR_SPAN35` in the traversal. The [replay](out/replay-span35.txt)
reconstructs [the queue table](span35.inc) and compares it byte
for byte. Use `--write` to regenerate it. The replay imports the
C++ two-page prices, independently calculates every final-page
price and checks both switch and step inequalities over the
2,495,232 entries. This proves necessity only. A surviving queue
can still fail other constraints.
