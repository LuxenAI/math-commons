# Six sharp QR cycle rates without a reader lead cap

Over the 13,977 [aligned native cells](NATIVE_CARRY.md), a repeated
walk cannot beat any of the following ratios. Each is attained by
the [same twelve-cell turn](NATIVE_DOT.md) on two queued characters.
Both plans declare character sets and preserve Unicode and C++ bytes.
The widths correspond to narrow versions 1–9, middle 10–26 and
wide 27–40. These are formal rates before padding, symbol length and
count limits. The [finite version proof](NATIVE_FAST.md) rules out
a grid saving to any narrow destination.

| Aligned widths | Competing widths | Aligned bits per turn | Competing bits per turn | Minimum ratio |
|---|---|---:|---:|---:|
| Narrow | Narrow | 486 | 212 | 106/243 |
| Middle | Narrow | 516 | 212 | 53/129 |
| Wide | Narrow | 540 | 212 | 53/135 |
| Middle | Middle | 516 | 216 | 18/43 |
| Wide | Middle | 540 | 216 | 2/5 |
| Wide | Wide | 540 | 220 | 11/27 |

The [first certificate](NATIVE_CARRY.md) proves the last three
rows. The [new checker](native_narrow.py) proves the other three.
Its weights are separate for [narrow](native_carry_00.txt),
[middle](native_carry_10.txt) and [wide](native_carry_20.txt)
aligned widths. All inequalities use exact integers.

## One bit changes the cycle calculation

Keep the ordered pending queue, unfinished UTF-8 prefix, boundary
label and both carried flags from the first certificate. The label
stores the competing assignment and the aligned page nearest the
boundary. Label 31 is an undecided Hanzi run. On meeting a forced
page, an undecided run can adopt it. A dual cell keeps the preceding
Hanzi page. Kanji uses page 20.

At narrow widths a single page-29 Hanzi cell costs 29 bits with its
native header or 28 in Byte mode, before the declaration. Each
additional Byte cell costs three extra payload bits. For a lower
bound on the competing price grant the one-bit discount at the
start of **every** such segment, even if it grows longer. The price
is then 13 per cell, plus 12 for an assignment change and a header
for any mode or page change. The header costs 12 for Kanji, 15 for
Hanzi on 29 with the discount and 16 for other Hanzi.

For an upper bound on aligned price we must only grant attainable
discounts. When aligning at narrow widths, add a temporary label
32 for a newly opened, forced page-29 singleton. If the next cell
would continue this run, forget the label and give no discount.
If the next cell instead starts a new segment, deduct one bit
from that increment. A new singleton can itself be marked pending.
An unfinished discount at the end can be dropped. This greedy
assignment constructs an aligned plan, even where a different
choice of pages might earn additional rebates.

## Proof by summing increments

For a transition from label k and flags i,o to k′ and flags u,v,
let x be the aligned increment above, y the relaxed competing
increment and ΔD the change in the ordered queue and prefix
potential. Use the [same cancellation formula](NATIVE_CARRY.md)
on all 167,895 rules. For each of the 329 classes keep the largest
ΔD. The checker verifies

    by − ax + L(k,i,o) − L(k′,u,v) − ΔD ≥ 0.

| Aligned widths | a | b | Boundary states | Checks | Minimum |
|---|---:|---:|---:|---:|---:|
| Narrow | 1,908 | 4,374 | 162 | 13,143 | 0 |
| Middle | 14,045 | 34,185 | 119 | 9,681 | 0 |
| Wide | 530 | 1,350 | 119 | 9,681 | 0 |

For a closed walk that returns to the same queue, prefix, flags
and boundary data, both potentials cancel. Repeating a walk whose
auxiliary boundary data change instead eventually repeats those
data, since their set is finite. Dividing by the number of turns
removes the bounded effects of initial and final segments. Since
the aligned price can only decrease under minimization and the
competitor can only pay more than the relaxed charge, each row
bounds the actual cyclic ratio from below.

In the matching turn the aligned pages alternate 30 and 29.
The six 29 singletons each save a bit at narrow widths. The
shifted turn has only two Hanzi declarations and no discount
on 29. It leaves the queue ·← unchanged. The checker verifies
the [entry and exit](native_dot.txt) and solves fixed inputs with
one and two turns at all widths. Their price differences are the
table's six increments.

## Discovery and replay

For discovery, partition scalars by their previous rank in the
[four-character projection](native_three.py) and by the length of
the longest remaining path of nonidentity, single-output page-30
transitions with no pending prefix. These transitions form an
acyclic graph of maximum path length 11. Keeping that second rank
separates projected paths that could spuriously repeat. Optimize
a trial slope by linear programming and scale the resulting values
to integers. Verification uses the concrete local rules and the
supplied integers. Historical priority is unverified.

With the [pinned setup](CORE_ORDER.md#replay) run

    PYTHONPATH=.deps:. python3 -B native_narrow.py

See the [replay log](out/replay-native-narrow.txt).
