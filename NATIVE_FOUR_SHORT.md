# How soon can a fourth completed character matter?

Use the [same two-reader native contract](NATIVE_SHORT.md). Each of
the 13,977 cells has a Unicode scalar and two fixed raw bytes and
admits an aligned declaration. Require an explicit declaration on both
sides. Count completed C++ scalars ahead of JS at the fixed cell cuts.

**The shortest version saving still takes 82 cells. The shortest
shift with peak exactly four has 81 cells.** A shift
begins when the readers leave a common boundary and ends when they
first agree again with no pending UTF-8 prefix. The [earlier
proof](NATIVE_SHORT.md) handles peaks of at most three. Consequently
for a peak of at most four the shortest shift remains 67 cells.

## Enumerating queues in products

Start after the unique opener ” on 15, leaving ± queued. The local
rules from [the native table](native_limit.py) specify the UTF-8
prefix before and after the step, the consumed JS scalar and the
completed C++ string. The latter has length zero, one or two. When
the queue is empty and a prefix is pending the special rules consume
no queued character and require the C++ output to match JS.
The empty queue without any prefix is terminal.

The [C++ checker](native_four_short.cpp) groups queues as Cartesian
products of up to four nonempty sets of symbols. A product also has
a fixed prefix and a flag recording whether four has been reached.
Products represent every combination of their entries. The checker
stores equal sets under a single integer identifier.

* Forward, the head determines the possible outputs. The remaining
  positions are independent of this choice. For each new prefix and
  output length, append all possible outputs. Split two-character
  outputs by their first character, keeping precisely the allowed set
  of second characters for that first character.
* Backward, try each possible number of emitted characters. Remove
  that suffix, then prepend all characters that can emit an element
  of its product and leave the specified prefix. Group them by their
  incoming prefix. The untouched positions are independent of the
  removed suffix. An empty-queue rule requires no untouched positions.
  Discard a predecessor with four entries and a pending prefix. The
  transition that starts an unfinished scalar emits nothing and thus
  reduces the lead. While the prefix is pending every step completes
  just one scalar, so four cannot recur until the prefix is empty.
* In each layer merge products identical except at one coordinate by
  taking the union there. This operation preserves the exact union of
  queues. Discard identical products previously reached at no higher
  cost in cells. There is no requirement for products to be disjoint.

## Meeting and tracing

For any shift of at most 81 cells there are at most 80 steps after
the opener. Split after at most 35 steps with at most 45 left. The
forward and backward sets must have a common queue and prefix, and
one of the two flags must record four. Match products only at equal
length and prefix. Index the reverse products by the characters
present at each position. For any forward product choose one
position with the fewest candidates. Check the remaining coordinates
for a nonempty intersection of their actual symbol sets. A 64-bit
residue mask only rejects obviously disjoint sets.

The two balls contain 2,195,979 forward and 1,895,899 reverse
products. Every match occurs at full depth 35 + 45. The only concrete
meeting queues are 窶性Α厄 and 瓴性Α厄, both with empty prefix.
Thus no shorter peak-four shift is possible. Conversely, a concrete
state in overlapping products has a path on each side, which can
be joined because all necessary prefix state is retained.

Trace back from those two meetings one exact transition at a time.
At distance d from the corresponding endpoint keep a queue if it
belongs to a product reached in layer d. This cannot discard a
shortest route. If its product had been suppressed by an earlier
one, the earlier occurrence would give a shorter shift through the
same meeting. The meeting itself already forces peak four, so the
flags are unnecessary while tracing.

## Can the shortest shifts save any bits?

The [Python checker](native_four_short.py) joins each pair of
successive layers by trying all original labelled rules. The graph
has 134 layer-state pairs. Ignoring the edge labels gives 155 edges
and 3,150 state paths. Restoring all assignment and cell choices
gives 172 edges and 162,162 labelled paths. This counts paths,
including those with identical text.

Use the [aligned cost row and shifted labels](NATIVE_LIMIT.md).
For fixed layer, queue, prefix, normalized aligned row and shifted
label, keep the largest accumulated aligned price minus shifted
price. Later increments depend only on this state. The best gains
are −639, −686 and −740 bits in the three width bands, respectively.
The narrow prices are formal since these shortest shifts exceed
the largest narrow capacity.

The [example](out/native-four-short/input.txt) reaches peak four
with the [listed assignments](out/native-four-short/cells.txt).
Its [shifted plan](out/native-four-short/shifted.png) uses 2,777 bits
at 12-L, while the [aligned plan](out/native-four-short/aligned.png)
uses 2,091 at 10-L. Both pass the pinned readers.

**The shortest version saving therefore remains 82 cells when the
lead cap rises to four.** At 81 cells or fewer a peak-four shift
takes the entire stream and cannot save bits. Every remaining case
has lead at most three and is covered by the [earlier minimum and
82-cell witness](NATIVE_SHORT.md). The [two extra layers](NATIVE_FOUR83.md) settle each level separately.

Run with the [pinned dependencies](CORE_ORDER.md#replay) and C++17.

    PYTHONPATH=.deps:. python3 -B native_four_short.py

The [replay](out/replay-native-four-short.txt) shows products,
meeting counts, path totals, prices and image checks.
