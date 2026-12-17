# Exact QR prices from two readers' character counts

An [821-byte test](out/parallel-low/triple-input.txt) shrinks from
[40-L](out/parallel-low/triple-old.png) to [30-L](out/parallel-low/triple-new.png).
The earlier fixed-payload optimizer needs 22,558 bits. The experimental
encoder needs **13,317 bits**, leaving 563 bits free at 30-L. Both
readers recover the same 672 Unicode scalars and level L. C++ returns
the exact prescribed bytes. Version 29-L has 13,048 bits, a shortfall
of **269**. The grid is still 137 × 137, down 40.09% in area from
177 × 177, excluding the quiet zone.

This is a new synthetic stress test. The improvement comes from
constructing more favorable input pairs for the [existing opt-in
encoder](parallel_word.py). The earlier 780-byte example still needs
32-L. The original URL and ordinary text workloads have separate
constraints.

## A lower bound without the second reader's position

A single table of **30 integer weights** proves the exact minimum
unpadded bit count in the widest header band for **25 fixed inputs**.
The total of their absolute values is 174, the least possible even
among real weights for this relaxation. The number 174 measures the
weights. It is separate from the number of QR bits.

The model and pinned readers are those in the [ten-version
proof](PARALLEL_TEN.md). Use zxing-cpp 2.3.0 Plain and @zxing/library
0.23.0 in Node 24.22.3, standard Numeric, Alphanumeric, Byte, Kanji,
subset-1 Hanzi and ECI in one clean Model 2 symbol. Exclude FNC1,
structured append, normalization and malformed streams. Each row
fixes its own complete text, raw C++ bytes and level L.

| Input bytes | Earlier optimizer | C++ interval bound | Local JS check | Weighted bound and verified price |
|---:|---:|---:|---:|---:|
| 808 | 22,521 | 13,106 | 13,543 | 13,637 |
| 809 | 22,526 | 13,082 | 13,519 | 13,613 |
| 811 | 22,499 | 13,063 | 13,426 | 13,517 |
| 813 | 22,498 | 12,994 | 13,372 | 13,463 |
| 818 | 22,559 | 12,880 | 13,272 | 13,369 |
| 814 | 22,624 | 12,936 | 13,276 | 13,373 |
| 820 | 22,511 | 12,870 | 13,256 | 13,353 |
| [821](out/parallel-low/short-input.txt) | 22,526 | 12,781 | 13,220 | **13,317** |
| [821](out/parallel-low/triple-input.txt) | 22,558 | 12,793 | 13,220 | **13,317** |

A C++ interval alone already excludes 29-L on the first three rows.
The remaining six need a stronger test. The last column matches
rendered witnesses in every row. See [all 25 checks](out/replay-parallel-counts.txt)
and the [new images and prices](out/parallel-low/prices.json).

### Construction and proof

1. First exclude an implicit stream using the [prefix check](parallel_reverse.py)
   or the [full implicit JS pass](js_floor.js). With any explicit ECI,
   a preceding C++ Latin-1 prefix would start with Ø instead of ط.
   Thus a declaration is required before the first data.
2. Use vertices (i,p) recording just the consumed raw bytes and matched
   C++ scalars. Generate every possible nonempty ECI block from the
   [pinned C++ scalar graph](parallel_full.py). A block must decode
   to the next prescribed C++ substring. The graph includes all
   relevant assignments, relaxing aliases to their cheaper equivalents.
   Charging the cheapest legal data modes independent of JS gives
   the first bound. The check compares the two narrower bands separately
   against 9-L and 26-L.
3. For each block, try every data segmentation, including cuts inside
   C++ scalars. Keep a JS output if the whole block's JS text occurs
   **anywhere** in the target. Forget where it occurs. Consecutive
   blocks may reuse, skip or reorder occurrences. This is a relaxation
   of every valid encoding. A path pays all data headers, packed
   payload bits and at least 12 bits per declaration.
4. For each edge let d(c) be the count of scalar c on the JS side
   minus its count on the C++ side. Add the sum of w(c)d(c) to its
   bit price. On every successful stream the counts agree at the
   end, so these additional charges cancel. The shortest weighted
   path is therefore a lower bound for **any** set of real weights.
   Negative charges are safe because the raw offset strictly increases.
   No running JS position or character histogram is required.
5. The [checker](parallel_counts.py) replays the same table on all
   inputs. Each bound equals the verified optimum. The [full forward
   and reverse checks](out/replay-parallel-low.txt) also agree on the
   81 prices across nine new inputs, three routes and three widths.

The general method is Lagrangian relaxation of equality constraints.
The particular graph, weights and finite optimality certificate are
the results here. Unlike a [bound based on UTF-8 length classes](TEXT_BOUNDS.md),
these charges use the difference between two actual decodings.

### Why 174 cannot be improved

The [certificate](parallel_counts.json) includes 25 paths in the
relaxed graphs. For a path with ordinary cost b in a case whose
verified minimum is P, every successful set of weights must satisfy
the inequality

```text
sum_c w(c) d(c) >= P - b.
```

The verifier follows every stored edge from start to finish. Multiply
each inequality by its positive integer multiplier and add. On the
right the weighted deficits sum to **2,958**. On the left every
combined coefficient has magnitude at most **17**. Consequently

```text
2,958 <= 17 sum_c |w(c)|,    so    sum_c |w(c)| >= 174.
```

The supplied weights attain equality. This proof concerns total
absolute weight for this specific graph and these inputs. The fewest
possible nonzero weights and the maximum QR reduction remain open.

To find the table, repeatedly solve for minimum absolute weight
subject to the paths seen so far, then add the cheapest violating
paths. The table first fitted to 19 examples missed the 818-byte
case by three bits. Refitting on 21 kept the same total absolute
weight. The 814-byte, 820-byte and both 821-byte cases then passed without
further changes. Only integer arithmetic is needed for replay.

The last two inputs came from changing three groups of alternate
spellings together while keeping the exterior bytes fixed. One
uses a one-byte insert and the other needs no insert. This allows a single old spelling to consume
multiple bytes. It leaves the [49-scalar middle](PARALLEL_WORD.md)
and the equality of the two raw streams intact. Saving more bits
on a different input does not lower a proven minimum on an earlier one.

## Replay and compatibility

Use CPython 3.12, Node 24.22.3, npm and a C compiler. The first
mapping check downloads a SHA-256-pinned zxing-cpp source archive.
Run without Python optimization so that the assertions execute.

```sh
python3 -m pip install --target .deps -r requirements.txt
npm ci --ignore-scripts --no-audit --no-fund
export PYTHONPATH="$PWD/.deps"
python3 -B -m unittest test_parallel_word
python3 -B parallel_counts.py
python3 -B parallel_low.py
python3 -B parallel_word.py out/parallel-low/triple-input.txt result.png --level L
```

For all earlier images run the [ten-version replay](PARALLEL_TEN.md).
On Linux x86-64 with a JDK, run `python3 -B reader_prior.py fetch`
and `python3 -B reader_prior.py low` for the [additional readers](out/replay-reader-low.txt).
Six of eight tested reader versions recovered the text and correction
level. All four C++ versions preserved every byte. Java ZXing 2.3.0
and 3.5.3 rejected all 27 tested earlier, Byte and optimized matrices.
Use only with tested readers. Camera performance is unknown.

The [prior implementation review](PRIOR.md) covers existing segmentation
and ECI work. Neither that review nor the exact certificate establishes
historical priority. A further Crossref lookup returned HTTP 403,
so it contributed no evidence about the literature.
