# At least 43 joins, regardless of exit length

Consider the [forward direct family](DIRECT_PRICE.md) with at most
two d on the single-byte assignment C. The base spelling needs at
least **43 greedy joins from the dot through alignment**. This holds
for arbitrary C length, arbitrary shared Hanzi cells after the dot
and arbitrary ASCII rotations. There is no d cap in S or earlier.
The shortest possible C tail has 87 non-ASCII words. Reaching 43
joins takes at least 88.

| Join allowance | Versions 1–9 | Versions 10–26 | Versions 27–40 | C words at the minimum |
|---|---:|---:|---:|---:|
| 42 or fewer | impossible | impossible | impossible | — |
| 43 | **910** | **930** | **934** | 88 |
| 44 | **889** | **909** | **913** | 88 |
| 45 or more | **881** | **901** | **905** | 87 |

Each number minimizes unpadded bits of a **complete expanded
spelling** on this route. As in [NOJOIN38.md](NOJOIN38.md), d
charges base bytes beyond one per non-ASCII scalar, less one for
each eligible two-byte native word. A greedy join occurs when the
intersection of active base assignment masks stays nonempty at the
next scalar. Otherwise reset to its mask. Skip ASCII. This is
equivalent to minimizing the number of runs of compatible masks.
The longest feasible first run can replace any shorter first run
without increasing the number of remaining runs. Reversing a
sequence preserves the optimum and thus its total joins.

## A signed charge for runs

By [ROUND_PRICE.md](ROUND_PRICE.md), only C on ECI 22 can work.
Mark each non-ASCII C word whose base mask contains 22. Give a
marked word charge +1, every other non-ASCII C word −1, and every
ASCII rotation zero. If there are g marked and b unmarked words
ignoring ASCII, there are at most b+1 blocks of marks. Each block
can form a single compatible run, so C alone has at least

    g − b − 1

joins. Appending or prepending more masks cannot decrease the
join count. This lower bound can be propagated additively through
substitutions without carrying any mask intersection.

Write q for the unmatched expanded bytes on entry to C. The two
queues previously isolated through 104 C words were

    A4 A1 A1 A1 B1
    A4 A1 AE A1 B1

In fact every other q needs **at least 89 joins**, even if we drop
the 104-word ceiling.

## A finite induction for an unbounded number of passes

Use the [synchronized reverse passes](ROUND_PRICE.md). Reversing a
C word replaces the last byte y by its base word x at the front of
the queue. A complete pass over all old bytes replaces them in their
original order. The final partial pass replaces a suffix V of the
old queue U V by W, producing W U. Require U to be nonempty. A
complete last pass is represented instead by an extra full pass
and V empty.

Use the entrance automata of [DIRECT_PRICE.md](DIRECT_PRICE.md).
One checks an intact dot. The other checks a split dot and excludes
exactly the two queues above. The replay verifies the exclusion by
comparing every reachable pair of automaton states with the literal
prefix test. Every C alignment consumes a two-byte base word against
a singleton, spends one d and leaves in reverse one of C2, D0 or
D1. Thus the rest of the reverse substitutions have at most one d.
Their x has length one or two. All low bytes can be identified with
one symbol because only a rotation can emit one.

For every possible letter a keep a table indexed by start state,
end state and d in {0,1}. Entries lower-bound the cost for a given
number of full passes followed by a partial pass. The two copies of
the automaton handle U and W. In the first layer allow the following.

* In the first copy read the letter unchanged for zero. If this edge ends in
  an accepting state, it may instead switch to the start of the
  second copy.
* In the second copy rewrite a into x once and read x, paying the
  rule's charge and d.

A path from state i in the first copy to the corresponding i in the
second reads U then W and certifies acceptance of W U. At each next
layer, for each rewrite a into x, concatenate the previous entries
for the letters of x and add the rule's charge and d. Minimize at
each key, dropping only d above one. Signed costs preclude pruning
by partial price. For an accepted root, subtract two from the result
to account for the terminal word's −1 and the block formula's −1.

The replay independently checks each transition inequality by
direct enumeration, without the constructor's index. For every rule
and every compatible sequence of previous entries, the new table
has the resulting key at a value no greater than their sum plus
the rule charge. At the indicated last layer the checker uses that
**same table on both sides** of all the inequalities. Consequently
the last table is a valid lower bound for every later layer by
induction. No convergence or finite maximum length is assumed.

| Entrance language | Last layer | Conclusion over all layers |
|---|---:|---|
| Intact dot, zero costs | 22 | No accepted root |
| Other split queues, signed costs | 55 | At least 89 joins |

## Exact search for the two exceptions

The exceptional queues have only high bytes. C emits only high
bytes until a low byte becomes available to rotate, which cannot
happen here. Traverse all forward states (queue, d) from both
entrances. For each pair of base and expanded words x and y,
require q+y to start with x, and use the remaining bytes as the
next queue. Keep d at most two. The [single and adjacent-pair
inequalities](PAIR_L.md) prune states that could never align.
There are 10,147 retained states and 17,477 edges.

Walk the graph backward from alignment in increasing word count.
At each state and active intersection keep an arrival only if its
joins improve every earlier one. This is safe since a continuation
from the same intersection adds exactly the same joins. When a
layer has no improvements no longer path can help. Both entrances
have the single incoming reverse intersection {22}. Only these
nondominated C prices remain.

| Entrance | 87 words | 88 words |
|---|---:|---:|
| A4 A1 A1 A1 B1 | 46 joins | 45 joins |
| A4 A1 AE A1 B1 | 44 joins | 43 joins |

## Charging the opening

Undo S as in the [881-bit proof](DIRECT_PRICE.md). Each entrance
requires the dot and then two shared Hanzi cells. The last base
word consumes A1 of the dot, leaving A4 at the front. Enumerating
all base choices gives 30 pre-dot queues. Extend each reverse
intersection through the shared cells and dot. At 88 C words,
14 pre-dot queues attain 43 joins. They are exactly the 14
attaining 44 joins at 87 words.

Across the 30 pre-dot queues the prefix before the S opening costs
at least 94, 104 and 106 bits by width. For the 14 qualifying queues
it costs at least 115, 125 and 127. The backward prefix calculation
allows every earlier assignment and free ASCII rotations. It
credits merging any earlier S cells into the same header. At 44
joins the extra 21 bits needed to use 87 words exceed the cost of
one more C byte. Thus 88 words are cheaper. Add two declarations,
the S and C headers, 39 shared data bits and eight bits per C
word to obtain the first table.

For allowances of 45 or more use the unrestricted
[881-bit result](DIRECT_PRICE.md). This also covers allowances
large enough to admit the other split queues.

## Examples and replay

For the two 88-word inputs the first group is ordinary Hanzi on 29
with A1 B1 A1 C0. Both end with the same C bytes on page 22,
listed as `BODY` in [the verifier](direct_join.py).

| Joins | Byte on 4 | Shared Hanzi on 30 | Queue before the dot |
|---:|---|---|---|
| 43 | B7 A1 B7 | A1 AE A1 A4 A1 AE A1 B1 | B7 A1 AE |
| 44 | B7 A1 | A1 A4 A1 AE A1 B1 | B7 A1 |

The extra byte and earlier shared Hanzi cell in the first example
cost 21 bits. They allow the cell after the dot to have the base
spelling A1 AE instead of A1, saving one join. The 45-join example
is the earlier 881-bit input. These are different inputs. Every
comparison of strict and expanded versions preserves the full
text, payload bytes and correction level.

| Joins | Strict bits by width | L versions | M versions | Q versions | H versions |
|---:|---|---|---|---|---|
| 43 | 2,072 / 2,468 / 2,476 | 11 → 6 | 13 → 7 | 16 → 9 | 18 → 10 |
| 44 | 2,000 / 2,385 / 2,391 | 11 → 6 | 13 → 7 | 16 → 9 | 18 → 10 |
| 45 | 1,944 / 2,313 / 2,319 | 11 → 6 | 12 → 7 | 15 → 9 | 18 → 10 |

Run `python3 direct_join.py` after the prior checks. The
[replay](out/replay-direct-join.txt) verifies the induction,
all three price rows and 33 PNGs in `out/direct-join/` on both
readers. It compares the fixed-input prices with the independent
packing bounds in both grammars and the expanded projection in
every width band. Priority remains unverified.
