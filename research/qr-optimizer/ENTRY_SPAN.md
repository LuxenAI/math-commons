# Exact prices by the number of unmatched bytes

Take a [direct forward exit](NOJOIN38.md) from the shared Hanzi
middle dot into one declared single-byte assignment C. The base
and expanded encodings have the same text, bytes and correction
level. Work in the positive interval and take the queue just
before the marked dot to be arbitrary. After that dot, additional
shared Hanzi cells S may precede C. Assume no ASCII from the
dot through closure and at most three units of base excess d,
counting each base byte beyond one per scalar and discounting
one per eligible native pair. There is no limit on joins or Kanji.

Let n be the queue length **immediately before entering C**.
Here are the least possible C word counts and the least data
prices including the dot, any further S cells and all of C.
These are local bounds given an incoming queue. No cost is assigned
to the earlier text, mode openings or declarations.

| n | Minimum C words | Minimum data bits | One entry queue in hex |
|---:|---:|---:|---|
| 4 | 15 | 133 | 8B A7 A1 A4 |
| 5 | 19 | 165 | 8B 81 98 A1 A4 |
| 6 | 24 | 205 | 8B A1 84 7D A1 A4 |
| 7 | 34 | 285 | 8B A1 A1 84 7D A1 A4 |
| 8 | 40 | 333 | A1 84 42 81 7D 84 A1 A4 |
| 9 | 44 | 365 | 84 84 46 84 52 A1 A7 A1 A4 |
| 10 | 46 | 381 | 84 84 46 84 84 85 A1 A7 A1 A4 |

A length outside 4–10 requires **at least 48 C words** if possible
at all. Each displayed minimum uses a single S cell. For example,
at length seven start with B7 8B A1 A1 84 7D. The dot consumes B7
and emits A1 A4, leaving the fourth queue above. The full word
sequences appear in `out/replay-entry-span.txt`.

## Exhaustion

A C segment exceeding 47 words already costs at least 384 bits
before the dot. Through 47, the [ordered pass](ROUND_PRICE.md)
and [terminal](LAST_GROUP.md) arguments force page 22, exact
alignment and three d in C. Thus every S word starting with the
dot spends zero d. No first ASCII rotation is allowed here.

Each word consumes x and emits y with q+y = x+r. Undo all C paths
from the three terminal seeds, storing just (queue, d) at the
earliest possible depth. At equal state all continuations of a
later path also work for the earlier one. For each trial
predecessor use the [two marked letters](NOJOIN38.md#pruning-by-two-marked-bytes)
with the remaining budget of 128 per d and one per C word.
This necessary test remains valid after dropping the join cap.
It leaves 664,487 states at the 47-word ceiling.

At d = 3 try every zero-d inverse S path back to a marked dot.
The dot outputs A1 A4 and no zero-d S input contains A4. The
rightmost A4 therefore moves toward the back by two places with
each non-dot inverse S. All queues here have at least two bytes
because the dot leaves at least two and zero-d S cannot shorten
a queue. Thus reversing a pair never misses a step that borrowed
part of its own output. There are 1,781 different C entry queues
and 2,037 possible queues immediately after the mark. The checker
also follows the minimizing paths forward to alignment.

## Testing shorter suffixes

At most 37 C words leave 260 possible entries and 314 possible
queues just after the mark. Undo the dot and any earlier zero-d
shared words until no new queue is found. This gives 385 queues.
The replay checks that each inverse state in this last closure
still has at least two bytes. Give each the minimum C count
reachable through a dot. The [checked table](entry_span.inc)
stores both the before and after data.

These tests also apply to a forward traversal having at most
three d **remaining** when the mark is about to be read and a
single 24-bit change left after S. A final label on 20 is excluded
by [the Shift JIS test](SHIFT_EXIT.md). A suffix on 29 cannot
consume A4 and the other multibyte pages cannot close. At most
37 Byte words remain and no further ASCII is allowed. If the
allowance first drops to three at the dot itself, replace the
input spelling of that dot by B7 for the local test. Every possible
dot spelling leaves the two emitted bytes intact. This replacement
keeps the residual identical and requires no earlier prefix
consistency for a necessary suffix test.

With an earlier Byte group on 4 or 6 still active, and exactly
52 header bits left before the dot, invert any number of zero-d
words of that page from the premark set. Only S and a final
assignment can still open. Charge one per inverse word against the
total remaining Byte count, including C. The closures through 37
words have 84,018 and 24,157 queues and maximum lengths six and
seven, respectively. The Python and C++ calculations use the scalar
map and the serialized transition list respectively.

After [setup](README.md) run `python3 last_group.py`,
`python3 round_price.py`, `python3 nojoin38.py` and
`python3 entry_span.py`. The flag for the traversal is
`-DQR_SPAN37`. Historical priority has not been established.
