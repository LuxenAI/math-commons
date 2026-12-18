# A lower bound for shifts reaching five or more

Every [native declared shift](NATIVE_MINIMUM.md) reaching at least
five queued characters takes **at least 75 cells**, or **150
raw bytes**. This covers all 13,989 automatic native cells and
permits arbitrary higher peaks. The proof bounds the first possible
shift of this kind. It does not establish attainment or a price saving.

## Coverage

Use the same two-reader contract, first return to alignment and
[local transition rules](CORE_NATIVE_SHIFT.md) as for the
[67-cell minimum](NATIVE_MINIMUM.md). We reuse its rule pruning,
including the middle dot and twelve cells lacking an aligned declared
spelling. The [checker](native_five_min.cpp) verifies again that
every character cost is at least 3 and each step can reduce the sum
of costs plus the prefix cost by at most 1. Building a queue of
length q also took at least q steps. Hence a shift in at most 74
cells has peak at most floor(74/4) = 18. The allocated queue
covers every such peak.

After the unique opener ” using assignment 15, start the forward
search with ± and no pending prefix. Search at most 34 more cells.
In reverse, start from an empty queue and no prefix and take at most
39 steps. Since 74 = 1 + 34 + 39, every shift in range has
a split covered by these searches. For a very short shift the split
can be the terminal itself.

Apply the [Cartesian product rules](NATIVE_FOUR_SHORT.md) to both
searches. The exact prefix, queue length and a flag recording
whether five has been reached on this side are part of the state.
A two-character emission is grouped by its first character to
preserve the relation with its second. Only products identical
except for one coordinate can merge by a union there. An identical
product previously reached at a smaller depth covers every possible
continuation. A pending prefix at the full allocated queue length
is unnecessary in reverse. Starting the prefix reduced the lead,
and the lead cannot increase while the prefix is pending.

At forward depth d use the least character cost in each position
plus the prefix cost as a lower bound on the remaining cells. If that
bound exceeds 73 − d the product cannot be useful.

## Projecting possible completions

Project the entire reverse search onto each individual queue
position at each length and each prefix **cost**, forgetting
the exact prefix and the history flag. This is table zero. To
extend a table by one step retain all its contents and try all
reverse rules whose emitted suffix passes the individual position
tests. Copy the unchanged tail positions and add each possible
restored head, grouping by the incoming prefix cost. Include
rules for an empty queue with a pending prefix. These operations
may add spurious combinations but retain every concrete predecessor.

At forward depth d with k = 34 − d between zero and 17, require
overlap at every position with table k. Indeed, a shift in range
has at most 39 + k steps left. After the forward search, apply
table zero to every proposed meeting, including earlier layers.
This final check is only for joining, so a queue whose completion
needs more than 39 cells could still have been expanded.

The retained searches contain 9,370,607 forward and 13,686,003
reverse products. For equal lengths and exact prefixes, index the
reverse products by individual characters at each position. With a
nonempty queue, choose the forward position giving the fewest
indexed candidates and check every other position for intersection.
Test empty queues directly. Require at least one side to have reached
five. There are **zero matches** after 935,113,579 indexed candidates.

## Replay

Use C++17 and the [pinned packages](CORE_ORDER.md#replay).

    PYTHONPATH=.deps:. python3 -B native_five_min.py

The [driver](native_five_min.py) rebuilds all rules and checks for
zero matches. The [log](out/replay-native-five-min.txt) gives the
layer and join counts.
