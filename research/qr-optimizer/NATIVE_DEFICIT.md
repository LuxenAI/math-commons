# A 270-bit deficit in every shifted input

[Search log](out/replay-native-deficit.txt) · [Driver](native_deficit.py) · [Independent checks](test_native_deficit.py)

Use the [declared native model](NATIVE_RECORDS.md) with 13,977 cells,
including the middle dot. Each pair fixes Unicode text, raw C++ bytes
and correction level within one QR Model 2 symbol. The aligned version
agrees at every cell boundary. A shift starts at a departure from
agreement and ends on the first complete return. There is **no limit
on reader lead** in this proof.

For n cells let r count minimum aligned segments and k the number of
aligned Kanji segments. Put d = n − r. A path containing a shift
satisfies

    d ≥ 2
    43n − Xmid  = 30d + 4k ≥ 270
    45n − Xwide = 32d + 4k ≥ 276.

Here X denotes the aligned cost at the indicated count widths before
padding. The wide bound follows by adding 2d and rounding up to the
next multiple of four. A version reduction requires a shift. At 40-L
the aligned price at 39-L widths must be at least 22,497 bits, so any
reduction requires at least ceil((22,497 + 276)/45) = **507 cells**.
This applies even if only a one-version reduction is requested.

| Proposed move | Earlier counting floor | New floor | Attained length at lead three |
|---|---:|---:|---:|
| 13-L → 12-L | 69 | 76 | 86 |
| 27-L → 19-L | 255 | 262 | 269 |
| 34-L → 23-L | 369 | 375 | 379 |
| 38-L → 25-L | 457 | 463 | 468 |
| 39-L → 25-L | 481 | 487 | 498 |
| 40-L → 26-L | 501 | 507 | 512 |

The [updated bounds](out/native-frontier-bounds.csv) use the [joint calculation](NATIVE_FRONTIER_COUNTS.md).
The earlier counting floors use D ≥ 7,482, A ≥ 63,663 and E ≥ 42,113
on a proposal outside the covered graph. Including both new tests
raises 92 of the 102 floors by a total of 554 cells before any extra
cut on B. The numerical bounds need not be attainable. Historical
priority is unverified.

## Aligning pages in either direction

An aligned Kanji run uses assignment 20. In Hanzi a cell allows 29,
30 or both. For each Hanzi run ignore ambiguous cells when counting
forced page changes. Each change then requires a new segment. This
count is attainable by extending the first forced page back through
leading ambiguous cells and keeping each page until the next conflict.
A run with no forced page uses one segment. Thus the count is the
same from either direction. This is the [aligned pricing rule](NATIVE_TRANSFER.md)
at middle and wide widths.

Keep the boundary page, using 31 as an internal marker when a Hanzi
run has no forced page yet. A compatible cell extends the run and
contributes one to d. Otherwise it starts a new segment, contributing
one to k if it is Kanji. Every increment is nonnegative. At a join
the least aligned segment count cannot exceed the sum of the two
separate counts. Likewise the least aligned price cannot exceed the
sum of separate prices. Thus both d and 43n − Xmid are at least the
sum of their values on the pieces. Any lower bound on a single
shift passes to the whole input.

## Two cuts on the complete queue

Use the [local rules and occurrence trim](NATIVE_CARRY.md). Each
extension remembers the exact ordered queue, unfinished UTF-8 prefix
and boundary page. The 128,960 retained rules reduce to 128,035 when
identical rules differing only in the competing assignment are merged.
This charge depends only on the aligned pages. The opener on 15
leaves ± pending and an undecided Hanzi page. Its charge is zero.
The reverse search starts at the empty terminal.

| Charge | Exclusive forward / reverse limits | Prefix labels | Distinct exit fingerprints | Suffix labels |
|---|---|---:|---:|---:|
| d | 1 / 1 | 344 | 301 | 20 |
| 30d + 4k | 94 / 176 | 4,485,916 | 8,113,220 | 5,315,701 |

The [integer search](native_costcuts.cpp) retains the least charge for
each exact label below its limit. It processes pending states in
increasing charge, including zero-cost continuations. The array limit
is checked by assertion. Neither forward search reaches a terminal.
Every forward extension at or above the cutoff records a fingerprint
of the queue and unfinished prefix. None matches a reverse label in
the corresponding row. Collisions could only prevent acceptance.

Suppose a complete shift has charge below the sum of the limits.
Consider its first prefix with no stored price at most its actual
charge. Such a prefix exists since the terminal is absent. Extending
the stored predecessor takes the same edge at no greater cost, so
this extension must reach the forward limit. Its exit fingerprint
was recorded. The actual suffix must cost less than the reverse
limit by the join inequality. Its nonnegative increments imply that
the reverse search reaches the same residual, contradicting the
disjointness check.

## Replay

Use [the pinned dependencies](CORE_ORDER.md#replay) and C++17.
The tests enumerate every sequence of up to six page classes,
exhaust the actual aligned choices and check all joins. They also
repeat the first cut directly with Python tuples and page sets.

    PYTHONPATH=.deps:. python3 -B native_deficit.py
    PYTHONPATH=.deps:. python3 -B -m unittest test_native_deficit
