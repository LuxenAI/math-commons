# A sharp three-step law for incompatible Hanzi spellings

Within the [two Model 2 grammars](README.md), fix clean Unicode
text, concatenated payload bytes and correction level in each
comparison. Require a strict spelling of those data. In the expanded
spelling require at least one Hanzi cell unavailable in the strict
table for that scalar and pair of bytes. Count **t** by adding
length minus one for each Byte-mode scalar. Other modes contribute
zero. Count all headers, declarations and data in **Y**, before
termination and padding.

**For every t ≥ 1, write t−1 = 3q+r with 0 ≤ r < 3. Then**

    Y ≥ B + 32q + [0, 16, 24][r].

| Count widths | B | t = 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1–9 | 182 | 182 | 198 | 206 | 214 | 230 | 238 |
| 10–26 | 208 | 208 | 224 | 232 | 240 | 256 | 264 |
| 27–40 | 210 | 210 | 226 | 234 | 242 | 258 | 266 |

This is a minimum over inputs at the indicated widths. It allows
arbitrary segment order, ASCII, declared and undeclared spellings.
Equality is possible for every t for which the right side fits,
even requiring that the expanded plan minimize its own input
over all t. Existence of a strict spelling here does not require
that spelling to fit the same version or even version 40.
For t = 0 see [the separate theorem](UNIT_FLOOR.md).

## Equality and consequences

Prefix `ط·”¤§¤Гø` by q copies of U+1F600, then by nothing, U+07FF
or U+2603 for r = 0, 1 or 2. The raw bytes are the UTF-8 prefix
followed by `d8b7a1a4a1b1a4a7a4c3b8`. Extend the initial UTF-8
Byte segment for ط backwards over the prefix. Then use Hanzi
on 30 for ·”, Byte on 22 for ¤§¤Г and Byte on 15 for ø.

Each prefix scalar has only its UTF-8 word in either grammar.
Deleting these forced words leaves exactly one strict factorization
and two expanded ones. None admits an implicit spelling. The strict
one begins with D8 on 24 and needs six Byte runs. Its price without
the prefix is 232, 280 or 280. A nonempty prefix adds eight bits per
byte and a new opening costing 24, 32 or 32. The other factorization
starts with D8 B7 on 26 and achieves B. The prefix adds only its data
cost there. A whole-segment check and the optimizer independently
verify this factorization argument. All version-feasible lengths fit
the relevant count fields.

For t = 6 at Q the [312-bit base](out/period/t6-Q-base.png)
needs version 4 and the [238-bit plan](out/period/t6-Q-expanded.png)
needs version 3. This removes 248 modules. At each upper endpoint
of the count widths, the largest t possible is as follows.

| Version | L | M | Q | H |
|---|---:|---:|---:|---:|
| 9 | 157 | 120 | 82 | 58 |
| 26 | 1,009 | 778 | 547 | 428 |
| 40 | 2,197 | 1,731 | 1,230 | 937 |

All four version-26 examples use the entire capacity. Their
strict prices are 104 bits higher. At 40-L, the [example](out/period/40-L-max.png)
uses 23,634 bits. The next t would need at least 23,650 against
23,648 available. All four version-40 examples exceed the strict
capacity in that level. The replay checks both readers for every
fitting symbol, with raw bytes checked in zxing-cpp.

## A nonnegative score

Use F = 3Y − 32t. A Byte word of length n contributes 32−8n,
so the four possible charges are 24, 16, 8 and zero. Each native
cell contributes 39. Headers and declarations cost three times
their usual price. Every charge is nonnegative. Any omitted
material with t residue 0, 1 or 2 modulo three has score at
least 0, 16 or 8, respectively. The only positive contribution
below 16 is an eight-point three-byte word with residue 2, or a
small charge in a mode with zero residue.

The claimed lower bounds on F, ordered by **t modulo three**, are

| Widths | 0 | 1 | 2 |
|---|---:|---:|---:|
| 1–9 | 522 | 514 | 530 |
| 10–26 | 600 | 592 | 608 |
| 27–40 | 606 | 598 | 614 |

It suffices to check scores through the largest entry in each
row. The zero cost of four-byte words makes a simple cutoff on
the number of words inadequate.

## Declared spellings

Use the [interval argument](ONSET.md). The marked cell must be the
middle dot on 30. Reverse word order and bytes together when
necessary to make the expanded bytes lead the strict ones around
the dot. Keep the full positive interval, including the entry and
exit. Charge each retained non-ASCII run its header and each
assignment change its declaration, including the first declared
assignment. Each such charge was present in the full spelling.
A leading unmarked Latin-1 portion can occur only at the end in
reverse order. ASCII rotations are free.

Read the interval **back from its exit**. Write x and y for the
strict and expanded word and a and b for the queues immediately
before and after the step. For an interior step

    a + y = x + b.

At the exit x contains y at positive offset. Initialize with the
part of x preceding y, allowing one surplus byte after y for a
crossing. Inside, remove y from the end of x+b to obtain a.
Index the rules by full y and by its proper suffixes, covering
both possibilities for the length of b. At entry accept x+b = y
or the crossing from −1 to +1, when y has three bytes and ends
in the two bytes x+b. Neither boundary can itself be the dot.

An unlisted non-ASCII scalar can only be a UTF-8 identity.
A UTF-8 word cannot overlap a proper shifted copy of itself,
since its lead byte occurs only once. Thus b must end in the
whole word. Move it to the front, allowing even a superset of
UTF-8 words. A last low byte can similarly rotate to the front
for free. A four-byte word has zero body cost but cannot change
the queue length. Every length increase uses a positive charge,
so there are finitely many states within the bound.

Before reaching a dot in this inverse traversal, reserve its 39
points and its opening unless already on 30. Reserve also one
initial step costing at least eight points plus a declared Byte
opening. Every possible growing first word has at most three
bytes. A native start costs even more. The only shared starts
leave AE or B1, both high bytes, with no possible next shared
step. Thus the first run and the run with the dot are distinct.

At fixed queue, current assignment and mode, dot flag and t
residue, keep only the cheapest score. The following are the
numbers of settled states, summed over both dot flags.

| Widths | Forward | Reverse | Finite entry scores through the ceiling |
|---|---:|---:|---|
| 1–9 | 1,162,618 | 586,374 | 514 at residue 1 and 530 at 2 |
| 10–26 | 2,382,838 | 721,263 | 592 at residue 1 and 608 at 2 |
| 27–40 | 2,381,871 | 720,305 | 598 at residue 1 and 614 at 2 |

Only forward intervals reach entry. For each desired total residue
minimize the retained lower bound plus the omitted charge for
the missing residue. This gives the three stated rows, including
residue zero where eight extra points are necessary.

## Implicit spellings

Use narrow openings at all widths. Repeat the [implicit split
proof](ONSET.md#implicit-plans) with the new score through 614.
With UTF-8 the strict side grows by at most one per step. Search
both directions from alignment until the next alignment or
crossing. A marked word cannot itself start, finish or cross.
Only 24 and 35 states are reached. Neither direction reaches a
marked word. UTF-8 identities are included as above.

For Latin-1 and Shift JIS use the orientations and dead-end
checks of [the earlier verifier](implicit_v2.py). Cut on the
first charged word taking the score above 331, or on the last
one if none does. Each side without the cut word costs at most
331, allowing one duplicated header worth at most 48. Ignore
the price of that word and test all compatible joins, keeping
the dot flag on either side or the word. Here marks include
every unavailable plain Hanzi pair. Latin-1 has 526 and 342
queues, Shift JIS has 1,343 and 1,985. Neither has a marked join.

Run `python3 period.py` after [setup](README.md). The
[log](out/replay-period.txt) uses ceiling plus one when a search
has no entry at the specified residue. This is an original
derivation for these grammars. The [prior software comparison](PRIOR.md)
does not establish historical priority.
