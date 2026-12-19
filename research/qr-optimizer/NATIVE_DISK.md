# A disk-backed search raises the QR gain cutoff to 2,150

[Engine](native_disk.cpp) · [Driver](native_disk.py) · [Recorded run](native_disk_gain.txt) · [Length and price bounds](NATIVE_FRONTIER_COUNTS.md)

Every shift with B = 25n + Y − X below **2,150** stays at a completed
lead of at most three, with no limit on lead in the search. The
[earlier cutoff](NATIVE_GAIN.md) was 2,074. The frontier tables gain
the following at unrestricted lead.

| Quantity | Cutoff 2,074 | Cutoff 2,150 |
|---|---:|---:|
| Shortest lengths proved, of 102 | 64 | 88 |
| Minimum prices proved, of 743 | 652 | 724 |
| Reductions with every listed price exact | 68 | 92 |
| Of these, with the first length proved too | 60 | 86 |
| Sum of the 743 price gaps in bits | 4,543 | 841 |
| Sum of the 102 length gaps in cells | 108 | 41 |

The 14 open lengths are each within five cells of a known input.
The largest price gap is 236 bits, at 34-L → 23-L with 379 cells.
At 40-L the shortest input reaching 26-L has between 508 and 512
cells. The model, readers and scores are those of the [gain
proof](NATIVE_GAIN.md). Nothing here is reviewed by a different owner.

## Why a different search order gives the same table

The [in-memory engine](native_carry.cpp) visits labels in price order.
It stores a label when some stored label reaches it at a price inside
the window, and keeps the least such price. That table is the least
fixpoint of one relaxation rule. Edge prices are nonnegative, so any
order of relaxation ends at the same labels and the same prices.

The [disk engine](native_disk.cpp) uses this freedom. It splits labels
into hash partitions, each with a record file and a slot file. A sweep
loads one partition at a time, applies the candidates waiting for it,
expands every label whose price changed and appends the successors to
the queue of their partition. It stops when a sweep sends nothing.
Several partitions run in parallel.

Crossings and joins are then computed from the final prices.

* One pass over the forward table emits every successor outside the
  window. Short ones become exact contacts. Long ones become 64-bit
  fingerprints, sorted and deduplicated per partition.
* One pass over the reverse table compares each short label with the
  contacts and looks up each long label among the fingerprints.

The in-memory engine expands each label once at its final price, so
both produce the same crossings and the same comparisons. Transitions,
windows, biases, history marks and join prices come from
`native_carry.cpp`, which the new file includes unchanged.

## Agreement with the in-memory engine

Every count below is identical in the two engines.

| Run | Forward labels | Reverse labels | Fingerprints | Short comparisons | Covered joins |
|---|---:|---:|---:|---:|---:|
| B below 1,455, split 550 | 276,807 | 421,926 | 282,434 | 0 | 0 |
| B below 1,750, split 690 | 9,003,564 | 7,447,116 | 11,079,667 | 0 | 0 |
| D below 7,533 on 715 residuals | 270,613,789 | 285,560,316 | 314,842,587 | 601 | 101 |

The short crossing counts and least joined scores also agree. The
[third run](NATIVE_SAVING_COVER.md) took 31 minutes and 8.9 GB in
memory. On disk it took 9 minutes and 0.9 GB. It also found a marked
join at 888 × 7,540. The 715 residuals therefore stop being
sufficient at D = 7,540 at the latest.

## The run at 2,150

| Quantity | Value |
|---|---:|
| Strict target, scaled by 4,440 | 9,546,000 |
| Split | 855 and 1,295 |
| Forward labels | 605,057,399 |
| Reverse labels | 684,766,457 |
| Largest completed leads seen | 13 and 12 |
| Distinct long crossing fingerprints | 735,083,645 |
| Short comparisons | 1,454 |
| Joins below the target, all unmarked | 1,073 |
| Marked joins below the target | 0 |
| Long fingerprint matches | 0 |
| Least joined score | 8,733,480 = 4,440 × 1,967 |

The least score is the known sharp floor of 1,967. The run used 92
forward and 57 reverse sweeps, 30 minutes of running time, 1.9 GB of
memory and at least 33 GB of disk with 1,024 partitions and 8 threads.

Unlike the in-memory engine, this one does not abort on a marked
join. It reports the least marked score and the least score bound of
any long fingerprint match. The certified cutoff is the smaller of
the target and those two values. A long match at a reverse label has
forward price at least the forward window there, which bounds its
score from below. Here neither occurred, so the cutoff is the target.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay) and C++17. The work
folder needs about 40 GB free for the last command.

    PYTHONPATH=.deps:. python3 -B native_disk.py gain 1750 690 --bits 4
    PYTHONPATH=.deps:. python3 -B native_disk.py cover 7533 639
    PYTHONPATH=.deps:. python3 -B native_disk.py gain 2150 855 --bits 10 --work WORK --log native_disk_gain.txt
    PYTHONPATH=.deps:. python3 -B native_frontier_counts.py
    PYTHONPATH=.deps:. python3 -B native_frontier_formula.py
    PYTHONPATH=.deps:. python3 -B native_frontier_counts_audit.py
    PYTHONPATH=.deps:. python3 -B -m unittest test_native_frontier_counts_audit
    PYTHONPATH=.deps:. python3 -B native_frontier_atlas.py

The forward relaxation, the inverse sweep and the direct formula
agree on all 845 bounds at the new cutoff. The frontier scripts read
the cutoff from the [recorded run](native_disk_gain.txt). They do not
repeat the search.

## Limits

* One run on one laptop. No review by a different owner. No Lean.
* The result rests on the [gain proof](NATIVE_GAIN.md) and the
  [history argument](NATIVE_COVER.md). Only the search order and the
  storage are new.
* The fixpoint argument is written above and checked by the three
  exact agreements. It has no separate formal proof.
* A cutoff of 2,200 would prove 95 lengths and 738 prices. Labels grow
  about 1.2 percent per unit of B, so that run needs roughly 60 GB of
  disk. This machine had 77 GB free.
* A machine that sleeps pauses the run. Keep it awake.
