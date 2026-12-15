# Four exact version-9 limits from charging the same bytes twice

Use the [two Model 2 grammars](README.md) at versions 1–9.
Fix Unicode text, every raw byte and correction level within each
comparison. Require a strict spelling. Choose a minimum expanded
spelling of those data, over all possible values of t. It must
use a Hanzi cell incompatible with the strict grammar. Let t ≥ 1
be its extra Byte bytes, summing length minus one per Byte scalar.
Write P(t) for the [periodic minimum](PERIOD.md), and X and Y
for the strict and expanded minimum prices.

**The least strict price X is P + 18 at t = 1 and 2. For every
t ≥ 3, X ≥ P + 27.** The second bound is sufficient to settle
all four remaining joint limits. The [exact strict result](PERIOD_STRICT.md) subsequently raises 27 to 34.

| Level | Largest t with both fitting 9 | X | Y | Capacity | Next P + 27 |
|---|---:|---:|---:|---:|---:|
| L | 154 | 1,848 | 1,825 | 1,856 | 1,857 |
| M | 117 | 1,456 | 1,433 | 1,456 | 1,457 |
| Q | 79 | 1,048 | 1,025 | 1,056 | 1,057 |
| H | 55 | 792 | 769 | 800 | 801 |

Each exclusion is by exactly one bit. The [middle and wide
results](PERIOD_JOINT.md) settle the other eight limits.
The twelve statements concern this class of optimal encodings.
They do not bound t for arbitrary QR payloads without the
incompatible Hanzi condition.

## Two nonnegative scores

The useful identity comes from fixing both the raw length N and
the number of Unicode scalars S. Let h denote the expanded native
cell count, including both Kanji and Hanzi. Then

    t = N − S − h.

In addition to F = 3Y − 32t use the strict price score

    G = 3X − 32t = 3X − 32(N − S) + 32h.

This second score is additive even when scalar boundaries disagree.
On the strict side charge a Byte word of length n exactly 32−8n,
a native cell 39−32 = 7, and all neutral bodies and openings at
three times their price. On the expanded side add 32 per native
cell. Every contribution is nonnegative. Thus a *partial strict
spelling* already gives a valid bound on G when combined with its
corresponding expanded cells.

Suppose X ≤ P + 26. Then Y ≤ X, since the expanded grammar contains
the strict one. Both F and G are at most 530 + 78 = 608. For the
retained positive interval, write k for its expanded t and let w
be the number of extra strict bytes at exit, either zero or one
in the forward paths found here. Both spellings enter aligned.
For the strict bits x needed by exactly those strict words,

    G ≥ 3x − 32(k+w).

Use the minimum by [whole-segment pricing](kanji_cut.py) on that
exact word sequence, allowing all strict labels for those words.
The first strict word is D8 on page 24. Its declaration and data
opening are charged even if the segment started before the cut.
The last word requires 26. These facts are checked for every
forward contact. No fully implicit strict path can supply D8
for this letter under the allowed implicit assignments.

## Covering all candidate intervals

Run [the inverse search](period.cpp) with the [prefix
filter](PERIOD_EARLY.md) and reconstruct in **both** directions.
In the reversed scan allow the initial unmarked Latin-1 block at
the end only. It pays a data header and no declaration. Reconstruct
each retained residue through its own score minimum plus 78.
An omitted residue cannot reduce this allowance requirement by
the [residue inequality](PERIOD_GAP.md). At each step also test
the [first possible ASCII rotation](PERIOD_EARLY.md#the-first-ascii-rotation).
No partial path can afford one. The implicit search through 608
has no marked join.

The only three reverse contacts are 19 bits over the periodic
minimum at residue zero. Each enters the reversed interval from
a one-byte deficit on assignment 26. That would require the
strict words of a physical suffix to have more total bytes than
UTF-8. They cannot. Fewer than eight bits remain above the required
residue charge, so no other label can occur at that end.

There are 1,093 forward contacts. The following tests exhaust them.

| Test | Count |
|---|---:|
| A singleton page cannot undo the crossing | 404 |
| The retained strict score alone exceeds 608 | 636 |
| A crossing on Shift JIS would need another singleton | 1 |
| End costs or a cheaper strict copy rule out the contact | 49 |
| Short inputs surviving the tests | 3 |

Every crossing on page 13 or 16 leaves the strict stream ahead
by a byte. A singleton page cannot catch up, and there are at
most 23 bits left above the required residue charge. Changing
assignment and opening a data segment needs at least 24.

The 636 score exclusions have G at least 632. They require no
assumptions about the material at either exterior. The remaining
crossing on 20 has G at most 608 before charging the exterior,
but leaves BD ahead. This byte cannot start a two-byte Shift JIS
word. A singleton costs 24 score points and only 21 remain.

## The exterior of an aligned contact

The remaining 52 paths all end on a single-byte page and retain
at least three bits above P(k). With at most 23 extra bits, no
new declared group fits. The high prefix can only extend the
initial UTF-8 segment, apart from a possible undeclared Latin-1
start. A high suffix must extend the final singleton page. Extra
ASCII is allowed. There are no native exterior cells on either
of those expanded assignments.

Let u indicate a prefix with positive extra Byte count. Let b
indicate a high singleton in the suffix. Two inequalities suffice.

    G ≥ 3x − 32k + 72u + 96b
    X − Y ≤ x − y + 24(u+b)

Here y is the retained expanded price. For the first bound, if
u = 1, prefix alignment implies there is some multibyte strict
word before D8. It cannot use 24 or implicit Latin-1. Hence it
requires a declaration and a header in addition to the 24
opening charged at D8. If b = 1, the aligned strict suffix
consists entirely of singletons. Its high word cannot share 26
with the last strict core word. Charge 72 for the additional
opening and 24 for the singleton body.

For the second inequality construct a strict copy. Keep any
Latin-1 and neutral prefix. A UTF-8 prefix with high bytes can
be copied verbatim, and opening 24 at D8 costs 24 more than
appending D8B7 to 26. With no such high bytes attach any leading
ASCII to 24. Copy a high suffix on its existing singleton page
after the strict core, paying one new opening. A neutral segment
plus even one high singleton would need at least 26 bits, so
there is no interleaved neutral segment to consider there.
With an ASCII-only suffix, attach its Byte data to 26 or retain
its neutral segments. The copied UTF-8 run begins at its original
start. The strict core's final UTF-8 run has a valid start.
The count fields are ample for every fitting narrow candidate.

For each contact test all four values of (u,b). If the lower
bound exceeds 608, reject. If the upper bound on X − Y is
negative, the chosen expanded spelling could not be optimal.
The three survivors have u = b = 0 and k = t in {1,2}. Each
has x = P(k)+18 and y = P(k)+16. All omitted strict score terms
are nonnegative, giving X ≥ P(t)+18 in these cases. This proves
both lower bounds.

## Examples and replay

The short controls are `ط·”Ī”Ρџ` with D8B7A1A4A1B1CEA1D19F
and `ط·”¤§¤Гø` with D8B7A1A4A1B1A1E8A7A4C3B8. Their respective
strict and expanded prices are **200 to 198** and **216 to 214**.
The first pair both use 3-H and the second pair both use 4-H.

On a different input append eleven uppercase B characters and
their ASCII bytes to the first control. Alphanumeric mode costs
13 + 61 = 74 bits. The [274-bit strict QR](out/period-joint/edge-2-L-1-B-base.png)
needs 3-L, while the [272-bit expanded QR](out/period-joint/edge-2-L-1-B-expanded.png)
fills 2-L. This saves 216 of 841 modules. The independent
[projection](PROJECTION.md) matches the smaller price.

The replay finds **37 version changes** by appending runs of
uppercase B or digit 7 to these cores. Each chosen run fills
capacity at the smaller version and misses it by two bits in the
strict grammar at the same widths. On crossing to version 10 the
strict symbol is repriced with the wider fields. For every pair
both readers verify the rendered symbols.

The four long examples use the [narrow construction](PERIOD_JOINT.md)
with X = P + 34 and Y = P + 11. The [9-M strict
symbol](out/period-joint/9-M-base.png) fills capacity. The
[expanded symbol](out/period-joint/9-M-expanded.png) has 23 bits
free. At each next t, P + 27 already exceeds capacity. Larger t
are excluded by monotonicity.

Run `python3 period_nine.py` after [setup](README.md).
The [replay](out/replay-period-nine.txt) checks both readers on
every rendered pair. Historical priority is unverified.
