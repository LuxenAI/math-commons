# The first 18-H fit is at 84 scalars

Use the [clean BMP word model](CORE.md) and require one entire ECI 20
block consisting of `81 61` with C++ one completed scalar ahead. The
maximum completed lead anywhere in the core must equal three.
The shortest possible text has [78 scalars](CORE_TRIPLE_LENGTH.md).
At correction level H the [minimum possible version](CORE_THREE.md)
is 18. **The shortest text attaining that version has 84 scalars.**

The table gives the exact minimum unpadded bits at each fixed length.
Each entry minimizes over admissible texts and raw bytes. Comparing
rows does not measure compression of a fixed input.

| Scalars | Widths 1–9 | Widths 10–26 | Widths 27–40 | Smallest H |
|---:|---:|---:|---:|---|
| 78 | 2,412 | 2,554 | 2,662 | [19-H](out/core-triple-curve/78-1.png) |
| 79 | 2,428 | 2,570 | 2,678 | [19-H](out/core-triple-curve/79-1.png) |
| 80 | 2,428 | 2,582 | 2,688 | [19-H](out/core-triple-curve/80-1.png) |
| 81 | 2,408 | 2,557 | 2,657 | [19-H](out/core-triple-curve/81-1.png) |
| 82 | 2,405 | 2,549 | 2,650 | [19-H](out/core-triple-curve/82-1.png) |
| 83 | 2,378 | **2,510** | 2,602 | [19-H](out/core-triple-curve/83-1.png) |
| 84 | 2,302 | **2,429** | 2,515 | [18-H](out/core-triple-curve/84-1.png) |
| 85 | 2,322 | 2,457 | 2,543 | [18-H](out/core-triple-curve/85-1.png) |
| 86 | 2,325 | 2,458 | 2,546 | [18-H](out/core-triple-curve/86-1.png) |
| 87 | 2,283 | 2,419 | 2,499 | [18-H](out/core-triple-curve/87-1.png) |

At 83 scalars the lower bound misses the 2,504-bit capacity by six.
The [84-scalar witness](core_three_84.txt) leaves 75 bits free.
Its 2,429-bit segmentation also fits 11-L, 13-M and 16-Q. Thus
84 is the first length attaining **all four** minimum versions.
The [fixed-input examples](CORE_TRIPLE_FILL.md) reach every price
within eight bits below each of those four capacities.
The [byte-limit calculation](CORE_TRIPLE_WEIGHT.md) proves that
165 raw bytes suffice and are necessary at 18-H.
The 87-scalar row attains the proven minima over all lengths.
Every row fits the same three version minima at L, M and Q.

## Covering every possible split

Use the forced opening, approach, isolated event, bridge and closing
triple from the [length proof](CORE_TRIPLE_LENGTH.md). Write i for
the approach length and j for the bridge length. Then n = i + j + 5.

* A peak on the approach would require i ≤ 45 since j ≥ 37 and n ≤ 87.
  The 24 + 22 distance test finds no such approach through 46 steps.
* Thus the bridge reaches three. It needs at least 66 steps. Since the
  approach needs at least seven, 7 ≤ i ≤ 16 and 66 ≤ j ≤ 75.
* For the approach, tabulate distances back from ∥ through 16 steps
  at lead at most two. From ± allow each transition that leaves
  enough steps to finish. This includes aligned copies of singletons.
  Keep prices at every return to the target through step 16.

For the bridge, [search forward 39 and backward 36](core_triple_curve.cpp)
with separate peak flags. Include every compatible cut, even if first
encountered before step 39. The finite tables store 16,171,087 forward
and 17,140,982 reverse keys. They give 475 pairs at the cut with the
same queue and unfinished prefix and at least one peak flag.

To justify completeness, split any eligible bridge after exactly 39
steps. Its remaining j − 39 steps fit in 36. On a prefix of length
d ≤ 39, at most 39 − d pending scalars can be removed before the cut.
Therefore the ordered suffix check of the length proof passes.
An earlier visit with the same key leaves at least as much room, so
the check also passes on that earlier visit. A shortest arrival suffices
to discover the cut even if some later arrival is cheaper in bits.

For each cut, trace back 39 forward layers and each possible number
of reverse layers. At distance budget d, include every predecessor
whose stored minimum distance is **at most** d − 1. Undo each flag
by trying both prior values and checking the exact recurrence. A
rotation that fixes the queue must now be allowed. It can consume
one step in a fixed-length solution. The resulting layered graph
can contain extra arcs. The forward price calculation accepts only
complete walks of the specified length, joining flags at a recorded cut.

## Charging every word

The [checker](core_triple_curve.py) restores all assignments, modes,
payloads and copy alternatives on each arc. Keep the least charge
for every decoder state and last assignment and mode at that layer.
The fee on a label change is the new header plus 12 bits if the
assignment changes. Carry the label across the cut. Include the
forced first word with the approach and the last three with the
bridge. At both boundaries of the isolated block a fresh declaration
and header are required. For each length minimize the sum of those
two parts and the isolated Kanji cost over all splits.

The [packed-mode relaxation](CORE_BITS.md) and omitting count overflow
can only lower the bound. For each of the 30 entries the checker
finds a matching witness with no packing, serializes it with the actual
headers and checks the peak, alignment, individual JS words, whole JS
segments and C++ blocks. Both pinned readers then check an H symbol
using middle widths. The other two columns price the corresponding
words at their own count widths. These are results for the declared
model. Historical priority is unverified.

## Replay

Use the [pinned environment](CORE_ORDER.md#replay) with a C++17 compiler.

```sh
PYTHONPATH=.deps:. python3 -B core_triple_curve.py
```

The [log](out/replay-core-triple-curve.txt) includes the two component
price arrays in every band. The two distance tables use 576 MiB in
total. Decoder tables, frontiers and caches require additional memory.
