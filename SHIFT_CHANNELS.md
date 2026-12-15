# The Shift JIS crossing needs at least 944 narrow bits

Use the same family and hypotheses as [the prefix bound](SHIFT_PREFIX.md).
The full text, raw payload and correction level agree within every paired
comparison. Measure the prefix up to the marked dot, excluding the dot
and discounting any opening shared with it. The achievable total price
at narrow widths now lies in **[944, 1,011]**. Each of the five entry
queues has a different continuation problem.

| Queue before assignment 20 | Narrow cost on 20 | Middle | Wide | Narrow prefix excluded through |
|---|---:|---:|---:|---:|
| B7 D4 B3 D7 E9 97 E9 A1 A4 | 464 | 472 | 472 | 318 |
| DC C4 BB 8B E6 B3 F3 A1 A4 | 426 | 440 | 440 | 356 |
| DC C4 BB 8B F5 B9 F3 A1 A4 | 465 | 483 | 485 | 317 |
| DC C4 BB C7 F8 B3 F3 A1 A4 | 426 | 440 | 440 | 356 |
| DC C4 BB D4 A2 B9 F3 A1 A4 | 465 | 483 | 485 | 317 |

Run the [minimum-excess shortest path](SHIFT_EXIT.md) on each entry
separately. For all three possible base spellings of the dot, exclude
the prefix price in the last column. Every row now needs at least
357 + 41 + 426 + 120 = 944 bits including the dot, the crossing
and [restoration of alignment](AFTER_SHIFT.md). For example, the
first row needs at least 319 + 41 + 464 + 120 = 944.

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
The 15 narrow tests made 67,132,316 calls after the preliminary cuts,
of which 18,796,910 passed the cache and supplier filters. The price of the verified example is unchanged.
The interval still spans 67 bits. Run `python3 shift_channels.py --cap 345`
to reproduce the earlier 933-bit exclusion. The new run increases
the tested price while keeping the earlier supplier inequalities.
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
that the prefix exclusion decreases. The 15 tests made 71,592,612
calls passing the length test, and 21,457,053 passed the cache
and supplier filters. The input regenerated to the same 126,874
queues and 156,766 forward labels. We matched the complete table
and the control paths byte for byte, and verified all 5,173,278
supplier inequalities and all five complete prefixes.
