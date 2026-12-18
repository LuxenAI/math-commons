# A width bound when the C++ reader leads by two

Take a single interval of different scalar boundaries in the declared
part of a [paired plan](paired.py), with the [pinned readers and clean
alphabet](QUEUE_MEET.md). At the ends of the interval, and nowhere
inside, both readers have consumed the same bytes and completed the
same text. Assume that at some JavaScript word boundary inside it C++
has completed at least two extra scalars. There is no upper bound on
this lead in the model.

Let Y be the standalone price in bits at versions 1–9, including the
first declaration. Let Δ count the extra bits in the same list of
segments when repriced at versions 10–26. Each Byte segment adds eight
bits and every other data segment adds two. Then

    Z = Y − (5/2) Δ ≥ 1,042.

The bound is integral. This is the multiple-lead case used by
[PREFIX_AREA.md](PREFIX_AREA.md). Sharpness and historical priority
are open.

## Accounting for each segment

Keep the declaration cost of 12. Subtracting the width penalty gives
these data charges before relaxation.

| Mode | Original header | Adjusted header | Body |
|---|---:|---:|---|
| Numeric | 14 | 9 | Standard digit groups |
| Alphanumeric | 13 | 8 | Standard pairs |
| Byte | 12 | −8 | 8 per byte |
| Kanji | 12 | 7 | 13 per cell |
| Hanzi | 16 | 11 | 13 per cell |

For a segment of k Byte words with word lengths bᵢ, the contribution is
8 Σ bᵢ − 8. Charge each word 8 min(bᵢ, 2) − 8 and set the Byte opening
cost to zero. This drops at least 8(k − 1) bits for k ≥ 1 and leaves
every word nonnegative. Combine the packed modes as in
[MULTI_LEAD.md](MULTI_LEAD.md), with opening cost 8 and body charges
of at most three per digit and five per other character. Keep native
cells and their adjusted openings.

Use the same [audited transitions](multi_lead.py), including native
identities. The only retained Byte transitions have an unfinished
Shift JIS prefix on 20. Their bodies cost zero or eight. A copying
Byte or packed step at empty prefix rotates the pending queue. Charge
zero if the character has a one-byte or packed spelling, eight
otherwise. A singleton rotation can be omitted since the queue and
lead are unchanged. The omitted body charge is nonnegative.

Treat all such rotations as Byte mode, carrying the last retained
assignment. Their own opening is free. Between different retained
assignments charge one declaration, including when separated by
rotations. An opening on returning to a native mode is necessary
after a rotation. So is a packed opening when the next retained word
is packed, since retained packed moves use 25 and there is no packed
identity on 25. These arguments apply in reverse too. Equivalently
the reduced price charges each surviving run once and each change
of retained assignment once. Deleting singleton rotations may merge
runs, which can only decrease the charge.

## A certificate for the two searches

Use the [ordered queue](QUEUE_FLOOR.md) q of already completed C++
characters and an unfinished prefix p, whose nonzero ID includes the
assignment. Add a flag for any visit to a queue of length at least
two. The [integer table](pressure_potential.txt) assigns weights P
to scalar values and to prefix IDs offset by 65,536, with omitted
indices zero. Define

    Φ(p,q) = P[65536 + p] + Σ_{c in q} P[c].

To each forward-oriented step add Φ(after) − Φ(before), in both
searches. A rotation has zero change. The [checker](prefix_pressure.py)
regenerates the 1,203,932 transitions and verifies every adjusted body
charge is nonnegative. This permits cost buckets even when a move is
free. New labels in the current bucket are processed until it empties.
The table was chosen to reduce the number of states reached within
budget. Only the integer inequalities matter for the proof.

The [forced endpoints](BLOCK_FLOOR.md) have the following charges.
The table includes the potential at the cut with opposite signs for
the two orientations. Both ends of the whole interval have potential
zero.

| Side | Words | Assignment | Before adjustment by Φ | Adjusted |
|---|---|---:|---:|---:|
| Forward | ” | 15 | 12 + 11 + 13 = 36 | 36 + P[±] = 50 |
| Reverse | 豈比亥 | 26 | 12 + 7 + 11 + 39 = 69 | 69 − P[豈] = 78 |
| Reverse | 姣比亥 | 26 | 12 + 11 + 7 + 11 + 39 = 80 | 80 − P[姣] = 87 |

At equal p,q keep the [usual dominance rule](MULTI_LEAD.md). A
replacement must preserve a set flag and save at least the cost of
opening the discarded label from the replacement. For labels u,v
this cost is

    C(u,v) = 12 [assignments differ] + header(v) [u differs from v].

The checker verifies C(u,w) ≤ C(u,v) + C(v,w) on every label triple.
If a rotation intervenes, both modes become Byte for free and at most
12 bits for a differing assignment remain to be covered. Potential
differences depend only on the common queue and prefix and the next
transition.

## Meeting across a whole extra edge

At any cut after the first word and before the final triple, the two
standalone prices add to at most Z + 23. The potentials cancel. The
only possible duplicated openings are one declaration and one data
header, costing at most 12 + 11. Set forward budget F = 416 and
reverse budget R = 647. If Z ≤ 1,041, this sum is at most
1,064 = F + R + 1.

Start with the opening word. If the forward price first exceeds F
before entering the final triple, cut immediately after that crossing
word. The reverse price is at most R. Otherwise cut just before the
triple, whose reverse seed costs at most 87. The [search](multi_lead.cpp)
checks both common states within budget and every single extra forward
successor against the reverse states. A cheaper replacement prefix
may bring the successor within budget, in which case the ordinary
intersection covers it. At least one side must have its flag set.
Neither endpoint hides a lead of two.

The [replay](out/replay-prefix-pressure.txt) has 1,040,318 forward keys
and 1,163,358 reverse keys. All six common keys have only single-lead
histories. There is no flagged contact across an extra edge. Exact
queues are compared after hashing and buffer sizes are asserted.
This excludes Z ≤ 1,041.

Run `PYTHONPATH=.deps:. python3 -B prefix_pressure.py` on a little-endian
system with a C++20 compiler.
