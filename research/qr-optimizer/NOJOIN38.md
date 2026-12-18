# Sharp prices for zero through three joins at a direct exit

Use the [paired-reader contract](README.md) and the forward positive
interval of [NARROW_L.md](NARROW_L.md). Begin at a marked middle dot
in shared Hanzi S. Stay in S for any further cells, then finish on one
declared single-byte page C, at the first alignment or crossing. Allow
an arbitrary positive queue at the dot. From the dot through the end,
assume no ASCII and at most three d. Each base word x contributes its
length minus one to d, discounted by one for an eligible native pair.

The minimum C word count drops by **21 words, or 168 data bits, when
a second join is allowed**. Include the dot and the entire remaining
interval when counting joins. These are sharp bounds for this suffix.
The measured full inputs differ across rows. Each comparison fixes
the same text, raw bytes and M correction level in both encoders.

| Join cap | Minimum C words | States checked | Strict bits at narrow / middle widths | Strict version | Expanded minimum bits | Expanded version |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 38 | 10,836 | 1,522 / 1,873 | 11 | 665 | 5 |
| 1 | 37 | 41,735 | 1,466 / 1,801 | 11 | 657 | 5 |
| 2 | 16 | 699 | 810 / 982 | 6 | 502 | 4 |
| 3 or more | 15 | 768 | 754 / 910 | 6 | 494 | 4 |

## Why the reverse search counts the right joins

A base mask contains all strict Byte assignments producing x for
the current scalar. A run of words can share a Byte assignment if
their masks have a common bit. Extend each run greedily while this
intersection stays nonempty. A successful extension is one join.
The greedy run count is minimal. Its first run reaches at least as
far as the first run of any partition. Remove that greedy run from
the partition and repeat on the remaining suffix. Consequently the
count is invariant under reversal. For a prefix followed by a suffix,
their minimum run counts sum to an upper bound on the combined run
count. Their separate join counts therefore sum to a lower bound
on the combined joins. This justifies applying the suffix bound to
the remaining allowance even if an earlier word shares a bit.

## Ordered suffix check

For counts below 87, [ROUND_PRICE.md](ROUND_PRICE.md) and
[LAST_GROUP.md](LAST_GROUP.md) force page 22, exact alignment
and at least three d in C. Thus S has zero d from the marked dot
onward and the base dot is B7. Those same checks give at least
15 words with no ASCII for every join cap.

For the smaller join caps, work backward from every aligning C rule.
Write q+y = x+r for a forward step, with y the one-byte expanded
output and r the next queue. At alignment, x ends in y and the
initial reverse state contains the rest of x. For an interior step
remove y from the back of r and prepend x. Keep queue, common mask
of the current reverse run, joins and d used. The first visit has
the smallest word count by breadth-first order. All subsequent
possibilities depend only on those four entries.

After each depth test for a preceding S suffix. From the dot to C
the queue has length at least two since the dot leaves A1 A4 and
zero-d S words cannot shrink it. Undo S pairs from the back by the
same rule, tracking joins, until a dot can be undone. No zero-d
base S word contains A4, and the only S output containing A4 is
the dot itself. The rightmost A4 therefore approaches the back by
two places on every non-dot inverse step.

## Pruning by two marked bytes

Use the [two-mark argument](PAIR_L.md) in the forward direction.
At entry to C, A1 A4 survives internally, or A4 is first and the
last byte is A1, AE or B1. The C1 case needs two d in S. Place
marks on these two letters. A C step that consumes a marked letter
transfers the mark to its output. If it consumes both, keep one
descendant. Ignore steps touching neither and charge 128d + 1 on
every step used. Dijkstra's algorithm bounds the cost of reaching
each ordered pair or merged letter.

For an internal pair, consuming only its first member requires that
member to be last in x. Its replacement is now at the back, and the
second member is first. From such a wrapped pair, consuming only the
second member requires it to be first in x, and the replacement goes
immediately after the first mark. A merge consumes both adjacent
letters inside x, or the entire queue for a wrapped pair. With one
mark, any occurrence in x can supply it. These possibilities cover
every real step. A reverse state must contain some such pair or
descendant reachable within the remaining cost, including the
remaining C word allowance. This relaxation is only a rejection test.

## Witnesses and replay

Two eight-scalar openings found by matching forward and backward
queue searches leave B7 B7 AE A7 and B7 8B A7 before the dot.
The verifier reconstructs the rest from the first accepting depth,
checks every queue step and the forward join count, and independently
checks uniqueness of the strict word factorization. The verified
minimum expanded plan has the same last two segments in each case.
Its opening saves one further bit in each of the first two rows
compared with the explicit opening used for construction.

After [setup](README.md) run `python3 last_group.py`,
`python3 round_price.py` and `python3 nojoin38.py`. The last command
checks both readers on the strict, constructed and optimized symbols.
See `out/replay-nojoin38.txt` and `out/join-0-minimum.png` through
`out/join-3-minimum.png`. Historical priority and the general minimum
over full inputs remain open.
