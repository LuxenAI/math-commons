# Peak four first occurs at 84 scalars

In the [declared clean BMP model](CORE.md), the shortest marked core
whose maximum lead is **exactly four** has **84 Unicode scalars**.
This adds six to the [peak-three minimum](CORE_TRIPLE_LENGTH.md).
Larger peaks are outside this result.

The lead at a JS word boundary is the number of completed C++ scalars
minus the number of JS scalars. Count completed characters even if C++
also has an unfinished prefix. A core runs between consecutive boundaries
with zero lead and no unfinished prefix. Require an entire ECI 20 block
of `81 61` entered at lead one. JS decodes ∥ and C++ decodes ‖.
Additional such blocks are allowed.

## Attainment

The [84 words](core_four.txt) use [168 bytes](out/core-four/input.txt).
The event is at zero-based offset 8. The lead is four after words
25 through 42 inclusive. The [segments](out/core-four/input.segments)
take 2,653, 2,823 and 2,937 unpadded bits at the three count widths.
The images were decoded by zxing-cpp 2.3.0 Plain and @zxing/library
0.23.0. Both return all 84 scalars and C++ also returns every byte.

| Image | Capacity | Spare bits |
|---|---:|---:|
| [12-L](out/core-four/L.png) | 2,960 | 137 |
| [14-M](out/core-four/M.png) | 2,920 | 97 |
| [17-Q](out/core-four/Q.png) | 2,936 | 113 |
| [20-H](out/core-four/H.png) | 3,080 | 257 |

These versions are the first that fit this segmentation. The proof
minimizes scalar count. It makes no claim of historical priority.

## Lower bound

Use the [forced endpoints](CORE.md#reducing-a-core-to-a-queue) and
[ordered minima](CORE_ORDER.md). The opening leaves ± pending. The
approach from ± to ∥ takes at least seven words. The event leaves ‖.
The bridge from ‖ to 豈 or 姣 takes at least 37 words. Three final words
finish the core. All these endpoint queues are singletons without a
partial character. Only the approach or the bridge can reach four.

| Required peak | Part | Forward depth | Reverse depth | Meeting |
|---|---|---:|---:|---|
| 3, control | Bridge | 33 | 32 | No |
| 3, control | Bridge | 34 | 32 | Yes |
| 4 | Approach | 24 | 22 | No |
| 4 | Bridge | 36 | 35 | No |
| 4 | Bridge | 37 | 35 | Yes |

A peak on the approach requires at least 1 + 47 + 1 + 37 + 3 = 89
scalars. A peak on the bridge requires at least 1 + 7 + 1 + 72 + 3 = 84.
The latter meeting has queue 雯‘惟 and no unfinished prefix. The
supplied witness independently attains this bound.

## Exact search with products of sets

A state holds the unfinished C++ prefix and assignment, an ordered
queue, and a flag for having reached the prescribed peak. Reject queues
above that peak and forbid simultaneous alignment inside either part.
Keep the [peak-three forward and inverse moves](CORE_TRIPLE_LENGTH.md#why-the-finite-searches-suffice),
including the checks for an empty queue and the two-output filter.

For each fixed prefix, queue length and flag, represent a set of queues
by a union of Cartesian products of scalar sets. In forward order a
move consumes the first coordinate when present and appends zero, one
or two letters. Its possibilities depend only on the prefix and the
consumed letter. Thus, within one product, take the union over that
letter while leaving all other coordinates unchanged. Preserve any
dependence between two output letters by grouping on the exact first
letter and storing the corresponding set of second letters. A complete
copy moves the first coordinate unchanged to the end.

In reverse, store the queue in the opposite order. Remove zero, one or
two leading coordinates, look up every possible removed tuple and
append a restored input letter. A predecessor with no completed input
is possible only if no coordinates survive. When the queue is full,
removing zero cannot produce a legal predecessor. Copies rotate in
this order as well.

Products agreeing on all coordinates except one merge by taking a
union on that coordinate. Each such step is an exact set identity.
Sets are interned by full equality. Products may overlap, so the volume
in the log sums product sizes with multiplicity.

To meet, require equal prefixes and lengths, at least one peak flag,
and a nonempty intersection in each corresponding coordinate after
reversing one side. For large groups, index the smaller side by
coordinate and letter. For each query product choose a coordinate with
the fewest candidate postings and check every candidate in all
coordinates. A genuine match must share a letter there.

Each singleton endpoint admits a one-word UTF-8 copy self-loop. Thus
a search layer of depth d includes every arrival in at most d steps.
Any path of length at most the sum of the two depths can be split
within their budgets. Padding the two halves independently preserves
the flag. This proves both exclusions, with the known peak-three
minimum serving as a control.

The [19-H threshold](CORE_FOUR_CURVE.md) requires two more scalars and 171 raw bytes at that length.

## Replay

Use the [pinned environment](CORE_ORDER.md#replay) and a C++17 compiler.
Run from the project root.

```sh
PYTHONPATH=.deps:. python3 -B core_four.py
```

The [checker](core_four.py) rebuilds the decoder tables and compiles
the [search](core_four.cpp). The [recorded run](out/replay-core-four.txt)
includes both lower bounds and checks the individual JS words, merged
segments, C++ blocks, lead sequence and four PNGs.
