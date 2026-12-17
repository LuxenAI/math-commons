# The largest grid reduction from the Latin-1 prefix extension

Over all Model 2 versions and correction levels, [the new prefix
option](PREFIXED.md) can reduce area by **exactly 408/2809, or
14.524742%**, compared with the previous paired optimizer. A
[53 × 53 grid](out/prefixed/8-L-previous.png) becomes
[49 × 49](out/prefixed/8-L-prefixed.png). Area counts modules
before the quiet zone. Hold text, raw bytes and correction level
fixed for each comparison.

| Level | Attaining example | Area saved | Upper bound |
|---|---|---:|---:|
| L | 9 → 8 | 14.524742% | 14.524742% |
| M | 10 → 9 | 13.542629% | 13.542629% |
| Q | 13 → 12 | 11.258139% | 12.018509% |
| H | 28 → 26 | 12.018509% | 12.018509% |

At Q only 28 → 26 could improve the displayed example. This
uncertainty does not affect the global maximum. The
[one-lead proof](PREFIX_Q.md) and [unpacked proof](PREFIX_Q_MULTI.md)
restrict a possible improvement to an interval containing both
a lead of at least two and a packed capital letter. The
[packed proof](PREFIX_Q_PACKED.md) raises the necessary lead to four. The result uses
minimum version in each grammar under the clean alphabet, spelling
tables and [pinned reader contract](GAP_SAVINGS.md). A rejected
rendering cannot raise a grammar price. The [witness checks](check_prefixed.py)
also require the actual readers to accept every image. Priority
and compatibility with arbitrary scanners remain open.

## Which destinations could improve the record?

An aligned extended plan is already available to the expanded
optimizer, including the initial Latin-1 Byte segments and packed
data before its first declaration. A strict improvement over the
previous paired optimizer must therefore include a disagreement
interval. Every such interval lies after the first declaration.
The [onset proof](EARLIEST.md) applies unchanged. In its exterior
argument an implicit Byte prefix still costs at least one opening
and payload, can be copied without alteration and cannot share a
data header with the first Hanzi cell on assignment 15. The first
possible destinations are 8-L, 9-M, 12-Q and 14-H.

The [width and capacity argument](PREFIXED.md) permits at most
one version except at destinations 9 and 26, where it permits two.
A one-version saving decreases as the destination grows. Even a
two-version saving at 26 removes at most 2,000 of 16,641 modules.
It remains to exclude a previous version of 11 for a new destination
of 9 at L or M.

## Two ways to bound a 9 to 10 header increase

Let Y be the extended plan's narrow price. Let Δ be the increase
obtained by changing only the count fields from narrow to middle.
Each Byte segment adds eight bits and each other data segment
adds two. The [prefix conversion](PREFIXED.md) yields a previous
plan with middle price at most Y + 12 + Δ. If the extended plan
fits 9 but the previous plan misses 10, Δ must be at least 326
at L or 262 at M, rounding upwards to an even number.

Two disagreements cannot fit, since each needs at least 1,094
bits and the first declarations are distinct. At a JavaScript word
boundary the lead counts additional C++ scalars already completed.
Consider the one disagreement interval between joint alignments.

### At most one completed scalar ahead

Convert the prefix to assignment 3 and merge adjacent Byte runs
on the same assignment. Write P for this new narrow price and D
for its count increase. We still have P ≤ Y + 12, and D must meet
the same respective lower bounds to miss version 10.

On the standalone interval let p be its narrow price and d the
change in count fields. Then **2p − 7d ≥ 1,654**. Use the full
[one-lead graph](earliest_dp.py). The opening contributes
2 × 41 − 7 × 2 = 68. Give each subsequent edge twice its narrow
cost less seven times its increase. A Byte opening can yield a
negative edge. The checker computes candidate distances by repeated
relaxation, then verifies the opening value and every inequality

    distance(v) ≤ distance(u) + edge(u,v).

Summation bounds the charge at the terminal. All 20,410 retained
edges are checked, without a price or length cutoff.

Each exterior Byte segment contributes at least −16. A declaration
contributes 24 and any other segment at least 22. Within either
exterior, pair every Byte segment except a possible initial one
with its preceding declaration or non-Byte segment. Reserve the
first interval declaration even if it occurs in the prefix.
If reserving it removes a Byte predecessor, that prefix still has
an initial declaration from conversion. More directly, for b Byte
segments at least b−1 intervening declarations or other segments
remain after reserving one declaration, since there was also a
declaration before the first Byte segment. Thus the total
exterior charge is at least −32.

This gives 2P − 7D ≥ 1,622. A miss would give at most
2(1,856 + 12) − 7 × 326 = 1,454 at L or
2(1,456 + 12) − 7 × 262 = 1,102 at M.

### Two or more completed scalars ahead

Use the unconverted plan. The [weighted queue exclusion](PREFIX_PRESSURE.md)
gives p − (5/2)d ≥ 1,042 on this interval. Every exterior data
segment has nonnegative charge, including an implicit Byte segment
of at least 20 bits. Charge the first interval declaration exactly
once, possibly from the prefix. Thus the full Y − (5/2)Δ is at least
1,042. A miss would give at most 1,041 at L or 801 at M.
The one-bit strict inequality at L closes the last case.

## Replay

After [setup](README.md), export `PYTHONPATH=.deps:.` and run

```sh
python3 -B prefix_pressure.py
python3 -B prefix_area.py
python3 -B check_prefixed.py
```

The [multi-lead replay](out/replay-prefix-pressure.txt) and
[area replay](out/replay-prefix-area.txt) check the two bounds
separately. The latter enumerates all 156 possible destinations
through version 39, using exact area ratios. The [reader log](out/replay-prefixed.txt)
reports both prices, capacities and fixed payloads.
