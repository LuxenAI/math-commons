# Excluding version 10-H for the Shift JIS crossing

Use the [minimum-excess crossing family](SHIFT_PREFIX.md). For a
complete expanded spelling the **middle-width price is at least
977 bits**. The 1,043-bit narrow example takes 1,145 at these
widths. At correction H the minimum grid is now version 11 or 12.
The result concerns the specified crossing pattern only.

| Level H | Capacity | Reason |
|---|---:|---|
| Version 9 | 800 | Narrow lower bound 881 |
| Version 10 | 976 | Middle lower bound 977 |
| Version 11 | 1,120 | Open |
| Version 12 | 1,264 | Verified example at 1,145 |

## Proof

Use the [five entry queues](SHIFT_EXIT.md) and the same fifteen
pre-dot targets. At middle widths a shared Hanzi declaration,
header and dot cost 12 + 18 + 13 = 43. Shift JIS with recovery
needs [at least 579 bits](AFTER_SHIFT.md). Consequently every
solution through 976 would have to reach one of the targets with
at most 354 additional bits before the shared dot. The term
*additional* permits the last prefix label to merge with the dot.

Use the integer byte weights, word surpluses and suffix recurrence
from the [narrow proof](SHIFT_PREFIX.md) with the actual mode headers
20, 14 and 18 for Byte, Kanji and Hanzi. The inequality per word
is unaffected by the count width. Alternatively one can bound
any prefix by twelve times the number of pending bytes, since all
weights are at least 72 in sixths of a bit.

The forward search through 141 bits reaches 126,874 queues and
156,766 states. A separate C++ reverse traversal checks the full
target set depth first. It checks direct opening edges and attempts
a join at every affordable state. Only when the remaining allowance
plus 12 plus the header of the following label fits the forward cap
is the join test alone sufficient. This is the same
[split argument](THIRD_PRICE.md) as before. A larger allowance at
identical queue and next label subsumes a smaller one. Both caches
compare full keys. A hash collision may evict a result, in which
case the search repeats work. No branch is lost through eviction.

Checking UTF-8 structurally can add invalid identities, a relaxation.
A valid unlisted scalar cannot overlap itself properly, since its
first byte cannot be a continuation byte. The partial-word option
is used only when estimating the supplier cost of a queue.

The reverse run made 545,264,752 calls passing the length test.
9,612,849 passed both the visit and price filters. No join succeeded.
Thus the price is at least 355 + 43 + 579 = **977**.
An independent reverse run at narrow widths also excludes all fifteen
targets through 293. It made 9,381,521 calls and expanded 168,389.
Counts can vary with the C++ hash implementation.

## Reproduction

Run `python3 shift_depth.py` after `python3 shift_prefix.py` and the
earlier checks. The script regenerates and checks both transition
files, compiles with assertions and requires all fifteen targets to
pass at each width. See `out/replay-shift-depth.txt` for the
checkpoint log. The middle-width run can take several minutes.
Historical priority has not been established.
