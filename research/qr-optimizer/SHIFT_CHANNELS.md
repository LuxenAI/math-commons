# The Shift JIS crossing needs at least 952 narrow bits

Use the same family and hypotheses as [the prefix bound](SHIFT_PREFIX.md).
The full text, raw payload and correction level agree within every paired
comparison. Measure the prefix up to the marked dot, excluding the dot
and discounting any opening shared with it. The achievable total price
at narrow widths now lies in **[952, 1,011]**. Each of the five entry
queues has a different continuation problem.

| Queue before assignment 20 | Narrow cost on 20 | Middle | Wide | Narrow prefix excluded through |
|---|---:|---:|---:|---:|
| B7 D4 B3 D7 E9 97 E9 A1 A4 | 464 | 472 | 472 | 326 |
| DC C4 BB 8B E6 B3 F3 A1 A4 | 426 | 440 | 440 | 364 |
| DC C4 BB 8B F5 B9 F3 A1 A4 | 465 | 483 | 485 | 325 |
| DC C4 BB C7 F8 B3 F3 A1 A4 | 426 | 440 | 440 | 364 |
| DC C4 BB D4 A2 B9 F3 A1 A4 | 465 | 483 | 485 | 325 |

Run the [minimum-excess shortest path](SHIFT_EXIT.md) on each entry
separately. For all three possible base spellings of the dot, exclude
the prefix price in the last column. Every row now needs at least
365 + 41 + 426 + 120 = 952 bits including the dot, the crossing
and [restoration of alignment](AFTER_SHIFT.md). For example, the
first row needs at least 327 + 41 + 464 + 120 = 952.

## Charging for a byte before the first visible word

As in [the earlier argument](SHIFT_PREFIX.md), let P be the additive
byte potential in sixths of a bit. Write f(l,r) for the cost of
opening label l when reading backward from r. For a prefix ending
with label l and nonempty expanded lead q, define

    D = 6 (prefix bits − 12 − header(l)) − P(q).

Appending an edge with words x,y, new label r and data price c raises
D by exactly δ + 6 f(l,r), with δ = 6c + P(x) − P(y) ≥ 0. The opening
of the new label is left unpaid. Free ASCII rotations keep D unchanged.

Compute a lower bound A(b,l) on D when byte b is in the queue, also
allowing the transition to l before emitting the next word. Start
with every possible initial residual q, including crossings, at
6c − P(q) for each of its bytes. Use these nonnegative directed arcs.

* Moving to r while retaining a byte costs 6 f(l,r).
* Under label r the first byte of x can reach every byte of y at cost δ.

The second step is valid since a nonempty queue must already start
with the first byte of x. A surviving byte uses just the first arc.
ASCII and unlisted UTF-8 identities create no new byte. A positive
queue matching a UTF-8 identity must hold the whole word, since no
proper suffix begins with its lead. Induction proves that shortest
distances lower-bound every real occurrence.

Suppose the first visible word is missing k leading bytes of y.
If the preceding queue was nonempty, it held all of x except possibly
a proper suffix matching a prefix of y of length at most k. Take
the largest such overlap and require the rest of x. The new initial
charge is δ plus the maximum A(b,r) on those required bytes. Allow
a genuine start separately whenever the visible part fits in its
initial residual. For a visible UTF-8 identity only charge for the
known bytes. A visible ASCII rotation requires that same byte.
Use the greater of this necessary charge and the previous initial
bound, minimizing across choices. Later suppliers are unchanged.

If a reverse step creates x followed by a known tail, that tail itself
is a suffix of the expanded stream. Before evaluating the entire new
queue one can add P(x) to the existing lower bound for just the tail.
The full potential still counts every byte once. The tail recurrence
merely ignores more earlier surplus.

## Charging each complete supplier

Take a particular visible suffix of a pending queue. Only the first
visible word can be partial. Every later visible word y is complete,
so the equation q+y=x+r at the time it was appended must have consumed
x entirely from the preceding queue q. Otherwise an initial part of y
would already be missing from the visible suffix. In particular each
byte of x had to be present in that preceding queue.

For such a step on label l, define

    M(x,l) = max A(b,l) over bytes b of x.

Let V(l) be the lower bound on the surplus through the preceding
visible words, including the transition to l. The contribution through
this step, with the current opening still unpaid, is bounded below by

    max(V(l), M(x,l)) + δ.

Both arguments to the maximum concern the same prior surplus. Adding
them could double count it. When x varies, keep all nondominated pairs
(δ,M+δ) for a given y,l. Minimizing δ alone would lose the dependence
on the source. The recurrence is increasing in V, so taking minima at
each earlier stage preserves the inequality. For a free ASCII rotation
use the same test with δ=0, since that byte must already have been
present. A UTF-8 identity requires every visible byte of the word.

This applies also when only a suffix of an earlier queue is being
priced. That is the test used before adding x back at a reverse split.
The independent checks below cover these splits in five complete
examples. At the earlier ceiling 345, using the same forward table
and target offsets, this rule reduces calls from 20,157,901 to
13,465,332 and expanded states from 5,683,080 to 3,929,323.

## Grouping identical byte transitions

For declared single-byte assignments 3–13, 15–18 and 21–24, combine
edges with identical x,y into an assignment set. Each assignment has
only Byte mode. Keep the intersection of adjacent sets when possible.
If it is empty, open the new set at full price. This takes the longest
possible constant assignment run in backward order. Any shorter run
can be extended up to that endpoint by trimming the next run or
removing it entirely. All changes cost the same, including a switch
to any outside assignment. At the exact forward split the previous
label can merge precisely when it lies in the current set. Other labels
retain the original mode and assignment prices. This relaxation can
choose different scalars for identical byte pairs, which is harmless
when excluding the whole family. Actual witnesses require exact text.

The memo key includes the full queue and assignment set. A greater
remaining budget dominates. The [exact split](SHIFT_DEPTH.md) remains
the same because all labels in a set share the same opening cost.

## Checks

Run `python3 shift_channels.py` after the earlier checks. It regenerates
the narrow forward table through 131 bits. Five complete witness
prefixes are positive controls. Each must pass the supplier tests, the
opening test and a merge with the exact forward table. To run only
those controls at middle widths, use
`python3 shift_channels.py --band 1 --controls-only`.
The 15 narrow tests made 105,322,111 calls after the preliminary cuts,
of which 31,205,713 passed the cache and supplier filters. The price of the verified example is unchanged.
The interval still spans 59 bits. Run `python3 shift_channels.py --cap 345`
to reproduce the earlier 933-bit exclusion. The new run tests a higher
price and strengthens the supplier inequalities.
The forward table, targets, word prices and five control paths were
regenerated and matched byte for byte before accepting the result.

The [paired example checker](after_witness.py) verifies a 465-bit
prefix through the dot. Its 57 scalars and 91 raw bytes give prices
1,011, 1,102 and 1,106 at the three count widths. The independent
[reader projection](PROJECTION.md) also requires adjacent native pairs
to emit consecutive JavaScript text. Valid native pairs decode
independently. A mode or segment boundary introduces no text in
between. The projection now matches all three prices.

| Correction | Base version and bits | Expanded version and bits |
|---|---:|---:|
| L | 8, 1,487 | 6, 1,011 |
| M | 10, 1,710 | 8, 1,011 |
| Q | 13, 1,710 | 9, 1,011 |
| H | 15, 1,710 | 11, 1,102 |

The prefix search is heuristic and the lower bound is independent
of its search limits. No priority claim is made.

The control run also checks all reached forward labels. Each exact
prefix price gives an upper bound on the byte charge for every byte
in that queue. Adding each possible following header gives a test
of the whole supplier bound. All 7,899,738 narrow and 5,173,278
middle comparisons pass. See `out/replay-supplier-checks.txt`.

## Middle-width exclusion

The middle count widths require at least **1,005 bits**, including
the shared dot, the Shift JIS crossing at minimum excess and the
return to alignment. Only this family is covered. The [grouped
input](PROJECTION.md#an-adjacency-example) costs **1,102** at
these widths. The minimum grid remains version 11-H since the
capacity of 10-H is 976 and 11-H holds 1,120 bits.

Run `python3 shift_channels.py --band 1`. Use the table above with
the middle Shift JIS costs. Relative to the lowest cost of 440,
the five offsets are 32, 0, 43, 0 and 43 bits. For each of the
three base spellings of the dot the prefix exclusions therefore
run through 350, 382, 339, 382 and 339 bits respectively. In the
second and fourth cases the full price is at least

    383 + 43 + 440 + 139 = 1,005.

The other three use a larger crossing cost by the same amount
that the prefix exclusion decreases. Before the complete-supplier refinement,
the 15 tests made 71,592,612
calls passing the length test, and 21,457,053 passed the cache
and supplier filters. The stronger replay can visit fewer states.
The input regenerated to the same 126,874
queues and 156,766 forward labels. We matched the complete table
and the control paths byte for byte, and verified all 5,173,278
supplier inequalities and all five complete prefixes.

## Wide-width exclusion

For the count fields of versions 27–40 the same crossing family
needs at least **1,017 bits**. The grouped input costs **1,106**.
The version band sets the header widths here. The example also fits
smaller versions with different widths.

Run `python3 shift_channels.py --band 2`. The five crossing costs
are 472, 440, 485, 440 and 485. Subtracting the offsets from 390
excludes prefix prices through 358, 390, 345, 390 and 345 for
each spelling of the dot. The dot needs 45 bits and restoration
needs 141. In the third case, for example,

    346 + 45 + 485 + 141 = 1,017.

The 15 checks used 94,436,100 calls and expanded 29,616,283
states. The independent controls cover 125,150 queues, 154,850
forward labels, 5,110,050 supplier inequalities and five complete
prefixes. See `out/replay-shift-wide.txt`.
