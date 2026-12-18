# The third uncopyable pair first appears at 83 scalars

All prices below require explicit declarations. The
[automatic branch](CORE_IMPLICIT.md) leaves the 64 declared fits
unchanged and admits additional inputs at smaller sizes.

Use the [declared clean BMP core model](CORE.md), with lead at most
two. A word is uncopyable when its JS scalar and bytes have no
aligned offer on a positive assignment. Require at least one such
pair other than ∥ `81 61` and 魲 `EE E3`. Either of the two earlier
pairs may occur elsewhere.

The minimum is **83 Unicode scalars**. Equality forces € `A2 E3` at
zero-based word 19, in Hanzi under ECI 20. C++ has two more completed
scalars than JS, with queue €¤. Reading `A2 E3` changes the queue to
¤｢ and leaves `E3` as a partial Shift JIS character. Every other word
has an aligned offer.

At this length there are 44,506 texts and 86,417,496 fixed text and
raw-byte pairs. Every text needs at least **162 bytes**, and every
text admits that size. The separate bit minima at 83 scalars are
2,553, 2,720 and 2,830 in the three count bands. These results price
standalone cores. The [154-byte examples](CORE_SPINE_BYTES.md)
use 84 scalars.

## All 19-H fits at 83 scalars

The 2,728-bit capacity admits 64 distinct pairs, all 162 bytes long.
They comprise 17 texts and 59 distinct raw byte strings. Grouping
pairs by their least middle-width price gives the following counts.
One example at each price passed both pinned readers.

| Bits | Spare | Pairs | Example |
|---:|---:|---:|---|
| 2,720 | 8 | 3 | [PNG](out/core-euro-short/2720.png) |
| 2,723 | 5 | 12 | [PNG](out/core-euro-short/2723.png) |
| 2,725 | 3 | 3 | [PNG](out/core-euro-short/2725.png) |
| 2,726 | 2 | 15 | [PNG](out/core-euro-short/2726.png) |
| 2,727 | 1 | 13 | [PNG](out/core-euro-short/2727.png) |
| 2,728 | 0 | 18 | [PNG](out/core-euro-short/2728.png) |

The [table](core_euro_fits.tsv) has four tab-separated fields per pair.
They give the text, raw hex, middle price and one attaining word plan.
The last field lists assignment, mode and bytes in hex for each text
position, with decimal assignment and mode values.

## Proof

Use the [ordered queue](CORE_ORDER.md), [forced endpoints](CORE.md)
and [two-entry search method](CORE_SPINE_TWO.md). From the singleton
±, explore 39 steps forward. From the two terminal singletons 豈
and 姣, explore 40 backward. Retain the unfinished prefix and its
assignment, and a flag for the occurrence of an eligible word. Test
that flag in the forward direction on both searches. If any parallel
label qualifies, allow a marked transition. An aligned singleton
rotation cannot contribute a mark or shorten a path.

The forward search visits 564,620 unmarked and 78,190 marked states.
The reverse search visits 528,730 unmarked and 28,785 marked states.
Any core of at most 83 words has at most 79 steps between its opening
and three closing words, so it would give a meeting within these
budgets. All meetings need 39 + 40 steps and a mark on the left only.
The four possible queues are 憊摸, 溏摸, 蓍摸 and 鳞摸, with no partial
prefix.

Trace every edge decreasing the corresponding flagged distance by one.
A shortest path must use such edges, since a shorter half with the same
flag would give an earlier meeting. There are 281 interior state edges.
Restore each spelling, including aligned rotations. All routes end at
豈 and all label sequences use the same € transition. Thus the flag
test introduces no spurious equality cases.

The checker rebuilds each text and verifies distinctness. Within every
slot, different byte strings are prefix-free. Their choices can
therefore be recovered from the bytes once the text is known.
Multiplying the slot counts per route and summing gives the pair
count. Including all modes and assignments gives 2,218,733,180
label sequences. The checker carries each open merged JS segment and,
separately, each open C++ assignment run through the graph. It checks
the outputs when they close, at every possible boundary.

No packed mode survives. Even three bytes per word fit the narrow Byte
count. Minimize by layer, state, raw length and previous assignment and
mode, charging each required header once. The least middle prices for
162 through 169 bytes are respectively 2,720, 2,733, 2,750, 2,766,
2,783, 2,803, 2,823 and 2,863. A reverse recurrence supplies the exact
remaining cost at each state and incoming label. Enumerate every prefix
whose cost plus that bound fits 19-H. Group completions by text and raw
bytes, retaining a least-price plan for each pair.

## Replay

Use the [pinned environment](CORE_ORDER.md#replay) from the project root.

```sh
PYTHONPATH=.deps:. python3 -B core_euro_short.py
```

The [checker](core_euro_short.py) compares the table byte for byte.
The [replay](out/replay-core-euro-short.txt) includes the six reader tests.
