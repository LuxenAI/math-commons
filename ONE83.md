# The reverse Latin-1 exit with one possible Byte join

Use the [fixed text and raw-byte contract](README.md) with fixed level.
Consider the [reverse positive interval](TERMINAL83.md) with 88 bits
of retained headers and declarations. Charge d for each excess strict
byte over one per scalar, discounting one for every pair eligible for
native mode. A join saves a Byte opening by grouping consecutive
strict words on a common assignment. Count the **maximum** number
of such savings possible on the displayed strict words.

| Condition | Minimum C words | Minimum retained Byte words | Bit lower bound |
|---|---:|---:|---:|
| No joins and d ≤ 4 ([previous proof](TERMINAL83.md)) | 71 | 73 | 693 |
| At most one join and d ≤ 4 | 56 | 58 | 573 |
| No joins and d ≤ 5 | 31 | 33 | 373 |

These are necessary conditions on the interval. The last column
adds 88 bits, one shared cell, the C words at eight bits each,
one unmarked byte and at least two UTF-8 bytes. No attainment
or priority claim is made.

## Applying the join limit in the other direction

By the [label classification](SHORT_LABELS.md) and the
[unmarked terminal proof](PREFIX76.md), in physical order the
interval starts with Latin-1 C3 and strict C3 83, then uses a
declared singleton page C, shared Hanzi S including a dot, and
UTF-8 F. The only possible C pages are 7, 21, 22, 23. The same
classification applies through d = 5. The first unmatched byte
is 83 and all subsequent bytes are high, ruling out ASCII rotations.

For each strict word take the mask of assignments that can emit
its bytes for the corresponding scalar. In a run retain their
intersection. When the next word keeps it nonempty, extend the run
and count one join. Otherwise start a fresh run. This maximizes
joins because any first run ends no later than the greedy one.
Truncating a competing partition after the longest first run leaves
at most its previous number of remaining runs, and induction
finishes the proof. Mask intersections are independent of order
within each run. Reversing a whole partition therefore preserves
the optimum. This permits using the same maximum-join budget in
physical order as in the reverse traversal. The intersection
must be carried across the C to S and S to F cuts.

## Finite verification

Run the [terminal search](terminal83.py) with these mask states and
the stated budgets. In C, queues can merge only when their bytes,
current intersection, d and consumed join count all match. At a
repeat the shorter C prefix permits every continuation of the longer
one. Use the [two-mark distances](NOJOIN38.md) on the reversed queue
to test if the contiguous A1 A4 needed at S can still appear. Keep
every possible S entry and explore S and F without limiting their
lengths. A missing UTF-8 identity of length n needs n−1 d and a
full copy already in the queue, by the unique position of its
lead byte. Test all such lengths up to four. All state bounds use
nonnegative costs, and the search fails immediately on a terminal.

| C limit | d | Joins | Page 22 states | Entries | Before dot | After dot | In F |
|---|---:|---:|---:|---:|---:|---:|---:|
| 25 | 4 | 1 | 10,892 | 846 | 846 | 187 | 189 |
| 30 | 5 | 0 | 198,050 | 10,649 | 10,880 | 1,612 | 1,771 |
| 45 | 4 | 1 | 675,165 | 120,810 | 126,607 | 17,789 | 18,291 |
| 55 | 4 | 1 | 2,378,193 | 435,324 | 446,790 | 62,310 | 64,092 |

All other pages stop at the initial state. No search reaches a
terminal. As a positive control supply the previous proof's known
queue with its join budget exhausted. It still reaches the F exit.

For the 447-bit 10-Q search, rows 2,176–2,181 all have 88 header
bits. The first row allows 27 Byte words and one join at d ≤ 4.
The sixth allows 26 Byte words and no join at d ≤ 5. Neither is
possible. The [six-row check](out/replay-one83-Q447.txt)
also rules out the forward orientation with the earlier label test.

Run `python3 one83.py` after [setup](README.md). See the
[standalone replay](out/replay-one83.txt). Reproduce the rows with
`python3 expanded_prices.py --case Q 447 --tight --rows 2176 2181`.
