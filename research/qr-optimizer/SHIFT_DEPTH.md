# Version 11-H is sharp for the Shift JIS crossing

Use the [minimum-excess crossing family](SHIFT_PREFIX.md). For a
complete expanded spelling the **middle-width price is at least
977 bits**. A 1,107-bit construction fits version 11-H. This
proves version 11 is the smallest grid at this level.
The result concerns the specified crossing pattern only.

| Level H | Capacity | Reason |
|---|---:|---|
| Version 9 | 800 | Narrow lower bound 881 |
| Version 10 | 976 | Middle lower bound 977 |
| Version 11 | 1,120 | Verified example at 1,107 |
| Version 12 | 1,264 | Earlier example at 1,145 |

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

## Reaching the minimum grid

The new input has 55 Unicode scalars and 89 raw bytes. Its prefix
through the marked dot is `”š禳çĻГأ§幕坐ÃˇмФЛЧјГѓ·`. In particular
`§幕坐` occupies a single Hanzi segment. This leaves the same queue
DC C4 BB C7 F8 B3 F3 A1 A4 as in the [earlier example](SHIFT_PREFIX.md).
That example is a different input. Each new row below preserves all
55 scalars, all 89 bytes and the level between encoders.

A reverse search scored candidate prefixes by their price, the number
of pending bytes and the availability of cheap spellings of adjacent
bytes. It favored words that can continue a segment already open to
their right. This heuristic is used only to find examples. Verification
uses the complete matched word list in `shift_witness.py`.

At middle widths the prefix uses seven Byte segments with 24 bytes in
total and two Hanzi segments with four cells in total. The price is

    7 × (12 + 20) + 24 × 8 + 2 × (12 + 18) + 4 × 13 = 528.

The complete price is the prefix plus 440 for Shift JIS and 139 for
recovery. The [projection](PROJECTION.md) independently gives the
same fixed-input optima at all widths, 1,014, 1,107 and 1,113.

| Level | Optimal base version | Base bits | Expanded version | Expanded bits |
|---|---:|---:|---:|---:|
| L | 9 | 1,594 | 6 | 1,014 |
| M | 11 | 1,858 | 8 | 1,014 |
| Q | 13 | 1,858 | 9 | 1,014 |
| H | 16 | 1,858 | 11 | 1,107 |

At H this reduces the side from 81 to 61 modules, a 43.3% reduction
in grid area excluding the quiet zone. The family minimum in bits
remains between 977 and 1,107 at middle widths.

## Reproduction

Run `python3 shift_depth.py` after `python3 shift_prefix.py` and the
earlier checks. Run `python3 after_witness.py` for the new fixed-input
proof and both-reader tests. The H images are in `out/high`.
The depth script regenerates and checks both transition
files, compiles with assertions and requires all fifteen targets to
pass at each width. See `out/replay-shift-depth.txt` for the
checkpoint log. The middle-width run can take several minutes.
Historical priority has not been established.

The [five entry costs](SHIFT_CHANNELS.md) and the stronger initial
byte test now give a narrow lower bound of 933. The current traversal
groups certain equal-cost choices. Earlier visit counts describe the
ungrouped replay in this report.
