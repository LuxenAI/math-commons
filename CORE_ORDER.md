# A unique shortest core and a sharp 15-character penalty

Consider the clean BMP word model in [CORE.md](CORE.md). JavaScript
reads one scalar per word. C++ reads all the bytes under each declared
assignment together. A core runs between two successive boundaries
where both readers have completed the same number of scalars and
C++ has no unfinished character. The lead counts completed C++ scalars
minus completed JS scalars.

Require a whole ECI 20 block consisting of the single word `81 61`
while C++ is one scalar ahead. JS reads ∥ and C++ reads ‖. Other
occurrences are allowed.

* Reaching **either** minimum of 49 scalars or 94 bytes forces the
  [same text and bytes](out/core/input.txt). The lead never exceeds
  one at either minimum. This leaves room for different mode choices.
* If the lead ever reaches two, the minimum rises to **64 scalars**.
  This costs at least 15 extra characters even if arbitrarily large
  leads are permitted elsewhere. A [127-byte example](out/core-gap/input.txt)
  attains 64 with peak lead exactly two.

Both claims concern this reader behavior under the stated assumptions.
They do not bound arbitrary QR codes. The arguments and finite certificates
were derived here. Historical priority remains unverified.

| Example | Peak lead | Scalars | Bytes | Price at actual widths | Verified image |
|---|---:|---:|---:|---:|---|
| Unique shortest pair | 1 | 49 | 94 | 1,517 bits | [8-L](out/core/witness.png) |
| Shortest with a larger lead | 2 | 64 | 127 | 1,994 bits | [10-L](out/core-gap/witness.png) |

Both images pass zxing-cpp 2.3.0 Plain and @zxing/library 0.23.0 under
Node 24.22.3. C++ also returns every prescribed byte. The second
row certifies a minimum character count. The [bit proof](CORE_RATES.md)
also establishes exact minimum versions at that length.

## Keeping queue order in the proof

Use the endpoints, unfinished prefixes, inactive-character invariant
and inverse transition table of [CORE.md](CORE.md). Track the ordered
queue of completed C++ scalars waiting for JS. An aligned copy at a
complete C++ boundary takes the oldest scalar to the back. Charge this
single rotation one unit, a lower bound in both scalar and byte searches.
A positive self-loop can be omitted since it cannot occur in a shortest
path. Other steps cost one scalar or one to two bytes as checked in
[CORE_BYTES.md](CORE_BYTES.md).

**Ordered pruning rule.** Suppose the current queue is q and h units
remain to reach the cut. At most h entries can be removed from the
front. Appended entries always go behind the survivors, including on
the rotation step. For some k from zero to h, the suffix
of q after dropping k entries must therefore be a prefix of some reverse
queue. A two-byte edge can spend two units while removing only one entry.
Testing only k = h could miss an earlier survivor. This also holds for
a partially read C++ character. An empty suffix always passes.
The test uses complete queue prefixes with multiplicity and order.

## Why both minima are unique

The [ordered search](core_order.py) splits the path into the forced
opening ”, the approach from ± to ∥, the event, the bridge from ‖ to
豈 or 姣, and the three final words. The endpoint checks imply each of
those last three words is fixed once its starting scalar is specified.

| Charge | Approach | Forward budget | Reverse budget | Forward states | Reverse states | Sole meeting |
|---|---:|---:|---:|---:|---:|---|
| Scalars | 7 | 18 | 19 | 32,529 | 63,061 | 夙 at 18 + 19 |
| Bytes | 14 | 34 | 37 | 141,120 | 116,977 | 夙 at 34 + 36 |

Every bridge of at most 37 scalar steps meets the first cut.
For a bridge of at most 70 bytes, take the last point costing at
most 34 from the left. If another edge follows, its cost is at most
two, so the chosen point has cost at least 33. At most 37 bytes
remain. Thus every competitor through equality meets the second cut.

The [replay](out/replay-core-order.txt) traces all predecessors decreasing
the distance by exactly the edge charge, on both halves and on the
approach. Every shortest path has shortest subpaths. The sole meeting
is the singleton 夙 with no pending bytes. The trace is unique, uses
no relaxed rotation and ends at 豈. The checker enumerates all word
labels joining consecutive states. It finds a single spelling on each
step outside the fixed event and endpoints. The event itself fixes the
two bytes and the outputs. Its spelling can use either Kanji or Byte.
Thus a shortest real core must have this same sequence of text and
raw bytes, and the decoded image proves attainment.

## Why reaching two costs at least 15 more scalars

The [second search](core_gap.py) adds one flag to each state, recording
whether that half of the path has reached lead two. The two searches
meet on a queue and prefix if their states agree after dropping the flags.
A meeting is relevant if either flag is set. Shorter visits dominate
only with the same flag. Rotations preserve queue length, so the
self-loops omitted above cannot set a new flag.

| Portion | Forward bound | Reverse bound | Forward states | Reverse states | Relevant meetings |
|---|---:|---:|---:|---:|---:|
| Approach | 11 | 11 | 2,441 | 581 | 0 |
| Bridge | 25 | 26 | 3,993,378 | 3,522,103 | 0 |

The flagged search uses a tighter test because each step consumes
exactly one front entry. If a shortest qualifying path reaches the
forward step budget, choose the cut exactly there. All h remaining
steps to the cut then occur. If the whole path is shorter, cut at
its end, where only one entry remains. In that case any queue of
length greater than h before the cut is impossible, since fewer than
h removals remain. This justifies testing only k = h for the flagged
unit-step searches, including the peak-three check in the bit proof.

The opening and terminal words have lead at most one. The event starts
and ends with a one-scalar lead. A larger lead must therefore occur in
the approach or the bridge. In the first case the total is at least
1 + 23 + 1 + 37 + 3 = 65. In the second it is at least
1 + 7 + 1 + 52 + 3 = **64**.

The [64-word witness](core_gap.txt) has two isolated `81 61` blocks.
At word offset 8 the lead is one and at offset 38 it is two. The
[replay](out/replay-core-gap.txt) checks these positions, reconstructs
the lead at every word, compares whole declaration blocks and JS
segments, and decodes the rendered PNG. Its 64 scalars establish equality.

## Replay

Use CPython 3.12, Node 24.22.3, npm and a C compiler. The first mapping
check fetches pinned zxing-cpp sources. Run the commands from the
extracted project root. The last search stores several million states.

```sh
python3 -m pip install --target .deps -r requirements.txt
npm ci --ignore-scripts --no-audit --no-fund
export PYTHONPATH="$PWD/.deps"
python3 -B core_order.py
python3 -B core_gap.py
```

For the separate proofs that relax rotations to zero cost, run
`python3 -B core_floor.py` and `python3 -B core_bytes.py`. Those also
check the broader one-lead statement and its bit bound.
