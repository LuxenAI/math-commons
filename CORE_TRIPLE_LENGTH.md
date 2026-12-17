# A peak lead of three requires exactly 78 scalars at minimum

In the [declared clean BMP model](CORE.md), take one core between
successive points where both readers are aligned. Require an entire
ECI 20 block consisting of `81 61` while C++ has completed one scalar
more than JS. This word reads as ∥ in JS and ‖ in C++. Other occurrences
are allowed. At each JS word boundary count the completed C++ scalars
minus the completed JS scalars, even when C++ has an unfinished character.

When the maximum of these counts is **exactly three**, the minimum text
length is **78 scalars**. This is 14 more than the [64-scalar
minimum at peak two](CORE_ORDER.md). The proof caps the lead at three.
It makes no claim about larger peaks or historical priority.

## Two witnesses at the minimum length

| Witness | Raw bytes | Bits at widths 1–9 | 10–26 | 27–40 | Verified image |
|---|---:|---:|---:|---:|---|
| [Search trace](out/core-triple-length/trace.txt) | 154 | 2,511 | 2,677 | 2,787 | [12-L](out/core-triple-length/trace.png) |
| [Compact spelling](out/core-triple-length/compact.txt) | 152 | 2,414 | 2,554 | 2,662 | [11-L](out/core-triple-length/compact.png) |

Both witnesses have the required event at zero-based position eight.
Each price is the unpadded cost of the indicated segmentation.
The [separate bit proof](CORE_TRIPLE_PRICE.md) shows that the compact
spelling also attains both the middle and wide bit minima at this length.

The [peak-three price bounds](CORE_THREE.md) exclude every smaller
version at the following three correction levels, even with unrestricted
length. One 78-scalar input attains all three version minima as well.

| Level | Previous capacity | Smallest version | Capacity | Spare bits |
|---|---:|---|---:|---:|
| L | 2,192 | [11-L](out/core-triple-length/compact.png) | 2,592 | 38 |
| M | 2,320 | [13-M](out/core-triple-length/compact-M.png) | 2,672 | 118 |
| Q | 2,360 | [16-Q](out/core-triple-length/compact-Q.png) | 2,600 | 46 |

The [price calculation at 78 scalars](CORE_TRIPLE_PRICE.md) shows
that 18-H falls 50 bits short and 19-H suffices.

## Splitting at the isolated event

Use the forced endpoints in [CORE.md](CORE.md). An opening ” leaves
the singleton ±. The approach goes from ± to ∥. The isolated word
then replaces ∥ by ‖. The bridge goes from ‖ to either 豈 or 姣.
Three final words beginning with that scalar and ending in 比亥
close the core. Each named singleton has no unfinished prefix.

The [ordered calculation](core_order.py) checks the unrestricted
minima of seven approach steps and 37 bridge steps. At least one of
these two parts has to reach three. The opening, isolated event
and closing triple cannot do so.

| Part required to reach three | Forward layers | Reverse layers | Stored forward states | Stored reverse states | Result |
|---|---:|---:|---:|---:|---|
| Approach | 20 | 18 | 130,754 | 29,700 | No path through 38 steps |
| Bridge | 34 | 32 | 5,154,762 | 5,885,509 | Minimum 66 steps |

A peak of three on the approach therefore costs at least
1 + 39 + 1 + 37 + 3 = 81 scalars. A peak of three on the bridge
costs at least 1 + 7 + 1 + 66 + 3 = 78. The reconstructed path and
the [explicit list of compact words](core_triple_length.txt)
both attain the latter count.

## Why the finite searches suffice

Keep the complete ordered queue of pending scalars, the unfinished
C++ prefix with its assignment if present, and a flag recording any
visit to queue length three. Each step costs one scalar. A copy at
a complete boundary rotates the oldest entry to the back. A self-loop
can be removed without losing a peak because the unchanged state already
has the same queue length.

Use the [forward and inverse word tables](core_bits.py), forgetting
their prices. The [Python checker](core_triple_length.py) rechecks
inverse moves against the forward choices. When the predecessor has
only an unfinished prefix, its completed queue must be empty.
The [C++ search](core_triple_length.cpp) tries each possible emitted
suffix of zero, one or two scalars in reverse. Removing zero from a
three-entry queue cannot admit a predecessor. Restoring a consumed
letter would exceed three, and restoring an empty queue would leave
three unmatched entries.

There is one shortcut for a two-scalar inverse. The checker enumerates
all two-scalar outputs of the explicit reverse tables and checks that
they end without an unfinished prefix. For the remaining possibilities
in `Graph.suffix`, a shifted Shift JIS pair supplies just one scalar.
A word of at most two bytes completing a prior UTF-16BE or UTF-8
prefix must spend at least one byte finishing its first scalar. To emit
a second scalar, exactly one byte remains. Only an ASCII scalar in UTF-8
can fit, and no bytes remain for a further prefix. Thus the inverse
lookup is needed only for the enumerated pairs or an ASCII second
scalar, with no unfinished prefix in either case.

The state key holds three 16-bit BMP entries and an interned 15-bit
prefix index plus the flag. Zero padding is unambiguous because the
clean alphabet excludes the null character. The hash table compares
the full keys. It aborts on excess occupancy. Breadth-first search
stores the least distance to each state, including the flag.

For budgets F and R, any path of length at most F + R can be split
after at most F steps with at most R steps left. Join equal queues and
unfinished prefixes when either flag is set. A shorter arrival with
the same flag preserves that condition. When one or two forward
steps remain, the search applies the ordered pruning rule from
[CORE_ORDER.md](CORE_ORDER.md). At most that many old letters can
leave the front of the queue. Some suffix after deleting zero up to
that many entries must be a prefix of a reverse queue. Testing only
the first two entries of each surviving suffix is a necessary condition.
The final forward layer is tested directly against the reverse table,
so its states are excluded from the stored counts. Equal minimum-distance
meetings at the same state and pair of flags are counted once. The 34 + 32
split has one such meeting. It can still represent multiple paths.

## Replay

Use the [pinned environment](CORE_ORDER.md#replay) and a C++17 compiler.
From the project root run

```sh
PYTHONPATH=.deps:. python3 -B core_triple_length.py
```

The [recorded run](out/replay-core-triple-length.txt) includes both
finite searches. The checker recovers a path by following decreasing
distances on both sides. It verifies every JS word, complete JS segments,
C++ assignment blocks and lead counts, then checks both pinned readers
on each PNG. C++ must recover all prescribed bytes. The two bridge
distance tables allocate 144 MiB in total for keys and distances.
The frontiers, move caches and decoder tables use additional memory.
