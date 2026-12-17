# A two-character lead first saves bits at 46 excess bytes

For each JavaScript word end, count how many more Unicode scalars
the C++ reader has completed. Require this lead to reach at least
two. Let K be the number of raw bytes minus the scalar count.
With the [declared comparison](GAP_SAVINGS.md), reaching that
lead needs **K ≥ 45**. Saving any bits then needs **K ≥ 46**.
A lead of at least three needs K ≥ 51, with sharpness open.

Here are the largest savings over the expanded optimizer when
the paired plan must reach lead two. Each price is computed at
fixed count widths. A negative number is the least extra cost
with its sign reversed.

| K | Versions 1–9 | 10–26 | 27–40 |
|---:|---:|---:|---:|
| 45 | −22 | −10 | −18 |
| 46 | 18 | 32 | 26 |
| 47 | 56 | 74 | 70 |
| 48 | 78 | 98 | 95 |
| 49 | 109 | 132 | 132 |
| 50 | 131 | 156 | 156 |

At K = 46 the [16-Q](out/gap-multi/k46-b1-previous.png) and
[15-Q](out/gap-multi/k46-b1-paired.png) symbols contain the
same 64 scalars and 110 bytes at level Q. They use 2,372 and
2,340 bits. At K = 50 the [19-H](out/gap-multi/k50-b1-previous.png)
and [18-H](out/gap-multi/k50-b1-paired.png) symbols contain
68 scalars and 118 bytes at H. The paired plan fills all 2,504
bits of 18-H and the expanded plan needs 2,660. Historical
priority and applicability to other readers are unverified.

## Weighted cut with zero-cost steps

Use the [ordered queue transitions](MULTI_LEAD.md), including
all 1,203,932 audited edges. An improving plan has exactly one
disagreement interval through K = 50 since each costs at least
30. The same is true for any plan reaching lead two, whether
or not it improves the price. The queue q holds completed C++
characters that JavaScript has yet to read. Prefix p stores an
unfinished C++ word and its assignment.

For each JavaScript word charge one unit if native or a
multibyte Byte word, zero otherwise. A synthetic rotation pays
zero when a packed or single-byte spelling exists and one
otherwise. The sum is at most K. The opening word ” costs one
and leaves ±. The mandatory final triple costs three and starts
with 豈 or 姣. A skipped singleton rotation leaves q and p
unchanged, cannot raise the lead and has nonnegative cost.

Let Φ be the sum of the [integer weights](gap_potential.txt)
of all characters of q with multiplicity, plus the weight at
65536+p if p is nonempty. Omitted entries are zero. As in the
[shortest-lead proof](SHORT_LEAD.md), replace a charge z by

    3z + Φ(after) − Φ(before).

Frequencies in short forward and reverse searches suggested
the weights. Only the integers and the edge inequalities matter
for the proof. The [traversal](gap_multi.cpp) verifies each
adjusted charge lies between zero and 17. A rotation leaves Φ
unchanged. Include the opening at 3 + Φ and the triple at
9 − Φ for their respective singleton queues. The potential
cancels on a complete path. Every path of interest thus costs
at most 150 in this measure.

Search backward to cost 96 and forward to 53. At each exact
(p,q), retain a minimum distance with either lead history and
a separate minimum for histories that have reached two. A
cheaper flagged history can replace an unflagged one.
Run each cost bucket to exhaustion, including arrivals at
that same cost. Hash collisions compare the exact prefix and
ordered characters. The buffer and hash limits are asserted on
all retained insertions. No oversized state is pruned.

If the prefix before the last triple costs at most 53, meet
there. Otherwise meet just after the first step crossing 53.
The rest costs at most 150 − 54 = 96, and at least one side is
flagged. At every forward arrival, including one step beyond
the budget, look up the reverse minimum with the flag if
required. Accept a meeting only when the total is at most 150.
The reverse search visits 6,782,478 keys, the forward search
5,394,126. There are 15 distinct flagged meetings.

## Recovering every relevant step

At each meeting, allow each side up to 150 less the minimum
charge on the other side among qualifying matches. Reconstruct
all possible prefixes by following incoming edges. Subtract
the edge price from the allowance and require a forward
distance to the predecessor within that remainder. Reconstruct
the suffixes symmetrically. All predecessors before a crossing
were inside the forward budget. Every suffix state is inside
the reverse budget. At a repeated key retain the largest
allowance. In this reconstruction either flag suffices and
edges from different walks can be combined.

The resulting 323 transitions never exceed lead two, proving
the claim about three. Restore all permitted labels from
[the exact word search](short_lead.py), including omitted
singleton copies and the fixed ending. The 638 resulting
choices have no packed words or empty input scalars and each
admits an aligned declared spelling on its actual raw bytes.

Update the [normalized aligned price vector](GAP_SAVINGS.md)
after every word. The state also records (p,q), previous
paired mode and assignment, and the lead flag. At fixed state
and exact excess retain the largest aligned copy price C
minus the paired price Y. This time a word with l bytes
consumes exactly l − 1 units, so reprocess improvements from
single-byte words before advancing to the next excess.
A finite run to closure supplies an upper bound even if
the edge reconstruction included extra walks.

No flagged endpoint appears below 45. For each interval excess
h from 45 through 50 the three maxima are the table entries
minus 12. When h = K the [join bound](GAP_SAVINGS.md) allows
at most a twelve-bit prefix credit. When h < K, allow at most
24 at both joins together. The checker verifies that the
first alternative is largest in every column. Each witness
realizes the twelve-bit credit with Ą on C0.

## Comparison and replay

The one-lead maxima exceed these bounds throughout. The following
table therefore gives the maxima with unrestricted lead as well.
[The optimizer](paired.py) uses them only on the clean alphabet.
For each maximum the replay tests both the exact winning ceiling
and a ceiling one bit below.

| K | Versions 1–9 | 10–26 | 27–40 |
|---:|---:|---:|---:|
| 45 | 222 | 240 | 240 |
| 46 | 234 | 252 | 252 |
| 47 | 246 | 264 | 264 |
| 48 | 258 | 276 | 276 |
| 49 | 270 | 288 | 288 |
| 50 | 281 | 300 | 300 |

The checker recomputes these comparisons by the one-lead
recurrence. At narrow widths and K = 49 or 50, the best
choice takes an interval costing K − 1, prefixes Ą on C0 and
appends é on C3 A9, collecting both join credits.

For the multi-lead table the [generator](gap_multi.py) records
the complete paired path and verifies the expanded price by
[all aligned factorizations](cuts.py) and an independent last
segment calculation. Every positive saving is also checked by
the unrestricted declared search and the [two-position
calculation](TRANSFER_FLOOR.md). At K = 45 the lead requirement
forces a more expensive plan, so its trace is replayed directly.

All eighteen pairs of images are checked by both pinned
readers with identical text, required raw bytes and correction
settings within each pair. Narrow-width prices exceed every
available capacity in that band. Their exact segment choices
are replayed at 15-L with the longer count fields. The middle
and wide cases are replayed with their priced count widths.
The [log](out/replay-gap-multi.txt) reports prices and actual
symbol bits separately. The plans are saved beside the images.

After [setup](README.md) run
`PYTHONPATH=.deps:. python3 -B -u gap_multi.py`
on a little-endian system with a C++20 compiler.
