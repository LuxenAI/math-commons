# A 67-cell minimum without a lead cap

[134-byte input](out/native-minimum/input.txt) · [Shifted 11-L](out/native-minimum/shifted.png) · [Cell plan](core_native_shift.txt)

Across **all 13,989 shared native cells**, the shortest nontrivial
shift has exactly **67 cells**. This includes the middle dot and the
twelve cells lacking an aligned declared spelling. There is no assumed
limit on how far the readers get apart.

Use the [native reader contract](NATIVE_EXACT.md). Fix the Unicode
text and the raw bytes of the automatic Kanji and Hanzi stream.
In a declared reading the JS boundaries must still coincide with
the original two-byte words. A shift begins where C++ departs from
this alignment and ends at the first subsequent common boundary
with equal completed counts and no partial character. A lone
aligned word does not count.

The [witness](CORE_NATIVE_SHIFT.md) has peak two. Its shifted reading
costs 2,295 bits at 11-L and passes both pinned readers. The result
concerns when a shift can occur. It does not assert that the shift
is cheaper or that reaching five is possible at that length.

## A finite peak bound from the number of cells

Use the [local transition proof](CORE_NATIVE_SHIFT.md). The only
opener is ” on assignment 15. This leaves ± in the queue of completed
C++ scalars still awaiting JS. A negative completed lead cannot recover.
Each further rule has an incoming UTF-8 prefix p, a consumed queue
head c, a resulting prefix r and a string t of up to two completed
characters to append. When the queue is empty and a prefix is pending,
use the special continuations with no queue head or appended character.

The [Python driver](native_minimum.py) first eliminates impossible
symbols and prefixes. Work backwards from empty, treating the available
characters and prefixes as independent sets. Admit p and c once r
and all characters of t are admitted. Keep a zero marker for missing
characters. Retain all rules meeting the condition. Then start forward
from ± with empty prefix and admit r and the characters of t whenever
p and c have been admitted. Repeat until the rules stabilize. Induction
along any actual shift in each direction proves that every step
survives. This leaves 8,443 nonzero symbols, 365 prefix states including
empty, and 125,637 rules.

Set g(empty) = 0. For nonempty prefixes set g to 1 if some rule can
close the prefix and to 2 otherwise. The [C++ checker](native_minimum.cpp)
finds integer character costs V by downward relaxation. It then
verifies V(0) = 0 for the absent head, V(c) ≥ 3 for every actual
character, and on every rule

    V(c) + g(p) ≤ 1 + sum of V on t + g(r).

The untouched queue positions cancel. Summing up to the empty
terminal proves that the remaining number of cells is at least the
sum of V on the queue plus g of its prefix. A queue of length q
therefore needs at least 3q more cells. It already took at least q
cells to build because one step can increase the lead by at most one.
Every shift reaching q consequently has length at least **4q**.
In particular all shifts of at most 66 cells have lead at most 16.

## Exhaustion through 66 cells

After the opener split the remaining 65 steps into at most 29
forward and at most 36 backward. Use the [Cartesian product
search](NATIVE_FOUR_SHORT.md) with up to sixteen positions. Keep a
fixed prefix and a set of possible scalars at each queue position.
Merge products only if all but one position agree. For two-character
outputs the forward search fixes the first scalar before grouping the
second. The reverse search strips a compatible output suffix before
restoring a possible head. It can ignore states at lead sixteen with
a pending prefix. Starting the prefix reduced the lead by one and
continuing it cannot increase the lead. The reverse implementation
keeps separate products by whether five was reached, and accepts
**both** histories at the meeting.

At forward depth d discard a product if d plus the cheapest remaining
cost in it exceeds 65. Compute this cost using the least V at each
position plus g of the prefix.

For the last seven forward layers there is another necessary test.
Start with all reverse products. At each queue length and g value
take the union of the allowed characters at each position, forgetting
correlations and the exact prefix. Extend this relaxed table backwards
one step at a time, keeping earlier possibilities. For each possible
output suffix, test membership position by position. Carry over every
untouched position and add the restored head to the appropriate
incoming class. Include the special empty-queue rules. This procedure
can only add possibilities. At forward depth d, a successful product
must overlap the table extended by 29 − d steps on every coordinate.

The retained balls contain 1,650,788 forward products and 3,359,171
reverse products. Test intersections at identical lengths and exact
prefixes, indexing one position and checking all remaining symbol
sets. The 31,966,234 indexed candidates give **zero matches**. Every
shift of at most 66 cells would produce such a match, including a
shorter shift split at the terminal itself. Together with the witness
this proves the minimum.

## Replay

Use the [pinned dependencies](CORE_ORDER.md#replay) and C++17.

    PYTHONPATH=.deps:. python3 -B native_minimum.py

The [log](out/replay-native-minimum.txt) records the counts and the
image check.
