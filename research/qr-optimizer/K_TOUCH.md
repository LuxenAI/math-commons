# Sharp local prices after the last reverse Kanji

Take a reverse [positive interval](NARROW_L.md) with a pending pair
A4 A1 in scan order. Allow any surrounding queue bytes. Suppose the
first word to consume its A4 is the **last Kanji K**, followed only
by one declared singleton assignment C until alignment or crossing.
Include K in the budget of four d and in the count of greedy joins.
Use no ASCII steps from K onward. Each base word costs its length
minus one in d, with a discount of one for an eligible native pair.

| Maximum joins | Minimum C words | Data bits for K and C | d of witness |
|---:|---:|---:|---:|
| 0 | 41 | 341 | 4 |
| 1 | 31 | 261 | 3 |
| 2 | 28 | 237 | 3 |
| 3 | 24 | 205 | 3 |
| 4 or more | 23 | 197 | 3 |

These minima are local. The bits count one 13-bit K and eight bits
per C word, excluding headers. Each row has its own incoming
queue and its own C words. Reaching those inputs from an empty
queue in a complete symbol is a separate question.

At **three d** the last four rows stay sharp. The zero-join case
is impossible at any length. Through 37 C words, every completion
needs at least three d. Equality there requires base C9 A4 against
expanded A1 8F on K in scan order and C on page 7.

## Checking the tail

Let x be the strict spelling and y the expanded spelling, both in
reverse scan order. Inspect every position of x on all 23,282 K rules.
A matching A4 A1 could lie inside x or A4 could be the last byte of
x. Only the latter occurs, always with exactly one preceding byte.
There are 231 possibilities. K consumes that byte and A4, leaving
a queue of the form **A1, arbitrary bytes, y** with y two bytes long.

1. Apply [the two-mark test](PAIR_L.md) to the internal pair y and
   to the wrapped pair from its last byte back to A1. Charge K plus
   the larger bound. A strict crossing on C can consume just a
   prefix of x. Include every such truncation at full cost. Only
   14 combinations survive at four d on pages 7, 21 and 22. None
   of these pages has a crossing.
2. Use [synchronized passes](ROUND_PRICE.md) with an automaton for
   the queue above. It reads A1, loops on arbitrary bytes, then
   reads the two bytes of y. Both are high on every surviving K.
   Allow low bytes in the queue and charge any ASCII step more
   than the word cap. No candidate reaches 22 words or fewer.
   At three d or less only three candidates survive the pair test.
   Repeating the pass check through 37 gives the equality condition
   above and excludes two d.
3. To check the join prices, store the queue in physical order
   and undo C from the terminal. For physical base spelling X
   and expanded byte a the root is X without its first byte if
   X starts with a and is longer. An interior inverse step takes
   a queue beginning with a, drops a and appends X. Keep queue,
   d, join count and current run mask. When the queue ends in A1
   and begins with a surviving K output in physical order, with
   length at least three, append K to the mask calculation too.
   The join count is invariant under reversal, and joins in a
   contiguous piece lower-bound the additional joins needed for
   it, by [the greedy partition argument](NOJOIN38.md).
4. Visit states in increasing C length. An earlier visit to the
   same state admits every continuation of a later one. Beyond
   24, 28, 31 and 41 C words respectively, drop paths with at
   least 3, 2, 1 and 0 joins, since they cannot improve those rows.
   The searches visit 623,607, 177 and 1,225 states. At three d
   and zero joins a separate closure with no length cutoff exhausts
   its 3,917 states on page 7. No other page passes the pair test
   at this budget.

## Use in the traversal

Enable `-DQR_LATE4 -DQR_K_TOUCH`. Require reverse mode K, 24 header
bits left, no available ASCII and at most four remaining d. By
[LATE4.md](LATE4.md) the pair must be touched in K. Even allowing
a change of mode within page 20 and unmarked Latin-1 at the end,
that whole continuation cannot finish from a queue containing the
pair. Otherwise changing assignments uses the full 24 bits. After
the touching K, a multibyte terminal cannot close directly from a
queue starting with A1 and of length at least three by the same
catalogue. Thus if the touching K uses the last available native
cell, the remaining label must be C.

The checker selects the last A4 A1. For offsets up to 32 it parses
the strict bytes preceding the two-byte K spelling, keeping the
least number of K words for each exact d. The bytes are already
pending, so no intervening output can change this prefix. If the
touching K could leave a native cell, the checker permits further
search. Otherwise it tests the table at the remaining join and
word allowances, including the touching K in the d budget. It
ignores joins made by earlier K words. Larger offsets keep the
original consumption test alone.

Run `python3 late4.py` and `python3 k_touch.py` after setup. The
[replay](out/replay-k-touch.txt) includes five exact queue witnesses,
recomputed C++ charges on every K rule, and acceptance and rejection
controls around the traversal boundaries.
