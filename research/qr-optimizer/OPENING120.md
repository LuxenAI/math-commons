# A four-unit lower bound at 120 retained header bits

Consider a forward positive interval around a shared-mode middle dot as in
[SHORT_LABELS.md](SHORT_LABELS.md). If the retained header cost is 120 and
the expanded interval emits at most **15 non-ASCII words on pages 29 and
30 combined**, then **d ≥ 4**. Here d sums the base byte count minus one
for each scalar, with one further unit discounted for a strict native pair.
The condition holds in particular when h + t ≤ 15. There is no restriction
on the number of joins or the number of ASCII words.

Enumerate compressed labels with the first, last and crossing rules of
[short_labels.py](short_labels.py). S cannot mark the first or last
group. An exit confined to 29 cannot undo the A4 left by the marked S.
All 41 surviving layouts use only 29 and 30 through the dot. In the 12
including a declared single-byte page C, all other groups use 29 and 30,
and only 29 may follow C. No low byte can be introduced before or during C,
so no first ASCII rotation is possible there.

Suppose d ≤ 3. Every terminal spends at least one unit. Enumerate all
prefixes on 29 and 30 with d ≤ 2, allowing arbitrary switches. For a
queue q and word pair (x, y), require q+y = x+r with r nonempty.
With n words and e units of d left, at most 2n + floor(e/2) bytes can
be consumed, since a three-byte x costs two. If q already fills that
space before the dot, it must contain B7 within that prefix. Every
high-byte spelling of the dot includes B7. Keep the least d reached
so far at each queue and mark status.

Of 237,812 keys, 25,782 marked queues require two units and 808 require
one. Every one-unit queue has length at least three. A terminal off C
spends two units and removes at most two bytes. When there is no C,
all steps between the dot and this terminal must therefore cost zero.
None can shorten a queue, even allowing ASCII.

For a C exit, either C reaches a terminal directly or C leaves a queue
for page 29. The latter must be E4 or D1 by the page-29 closure and costs
at least two units. Every direct C terminal starts with a one-byte queue,
including crossings. Charge its actual cost. At most one unit remains
for interior merges on C. Each step replaces a prefix by one letter at
the back. On a circle the merged letters occupy consecutive positions.
Use the [cyclic reduction](CYCLIC_G.md) on every rotation, closing
singleton substitutions freely and testing binary merges at all splits.
A triple already costs two units. A preliminary test propagates each
terminal cost back to each letter of a producing rule, adding the rule
cost and ignoring its other inputs. Only 1,026 queue and page pairs pass
that test. No rotation reduces within the available cost.

After the [setup](README.md), run `python3 short_labels.py` and
`python3 opening120.py`. See `out/replay-opening120.txt`. The 545-M
pattern with 13 native cells, at most one excess Byte byte, two joins
and two d took 182,931,345 forward visits before this cut. Sharpness
at four units and historical priority are open.
