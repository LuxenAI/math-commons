# A 1,051-bit example and the cost of restoring alignment

Use the [Shift JIS crossing family](SHIFT_EXIT.md) at the exact
minimum of 20 units of excess on assignment 20. After the crossing,
allow **any continuation in the expanded grammar**. The base is
ahead by BD. The interval must eventually return to alignment or
cross the other way because the concatenated bytes agree.

| Minimum price, including openings | Versions 1–9 | 10–26 | 27–40 |
|---|---:|---:|---:|
| Shift JIS through crossing | 426 | 440 | 440 |
| From crossing to next alignment or crossing | 120 | 139 | 141 |
| **Together** | **546** | **579** | **581** |

The minima in a column hold simultaneously. The second row counts
additional bits even if assignment 20 is still active. The third
row concerns a portion of the symbol. A different calculation
certifies the complete fixed-input prices below.

## How the 24 bits were saved

The [first example](SHIFT_EXIT.md) spent 529 bits through the dot.
A search over earlier spellings found a **different input** reaching
the same queue in 505. Its prefix is `ظøÃøΓε该х该§ηžÃˇмĻЧјГѓ·`.
From the dot onward the two examples have identical characters and
identical expanded data. Each comparison holds the entire text,
raw bytes and correction level fixed between the two encoders.

At narrow widths 505 + 426 + 120 = **1,051**. This fits 9-Q by
five bits. The earlier input cost 1,075 bits at those widths,
which would miss 9-Q by 19. The new input has 56 Unicode scalars
and 90 raw bytes. At Q the grid falls from 69×69 to 53×53,
a 41.0% reduction in area excluding the quiet zone.

| Level | Optimized base version | Base bits | Expanded version | Expanded bits |
|---|---:|---:|---:|---:|
| L | 9 | 1,599 | 6 | 1,051 |
| M | 11 | 1,852 | 8 | 1,051 |
| Q | 13 | 1,852 | 9 | 1,051 |
| H | 16 | 1,852 | 12 | 1,158 |

The expanded prices at each count width are 1,051, 1,158 and
1,162. All three match the [decoder projection](PROJECTION.md).
The prefix search produced a witness. Its search limits are
irrelevant to the proofs of the local and fixed-input prices.

## What can happen after BD?

Call the base and expanded words x and y. While the base leads by q,
the next lead r satisfies q+x=y+r. Continue on assignment 20,
allowing both Byte and Kanji. From BD the complete set of possible
nonempty leads is BD and EF BD BD. Neither can align or cross on
that page. Both begin with high bytes and cannot rotate ASCII.
Reaching the second requires at least one additional data byte.

Thus some different assignment is required. Take the first later
alignment or crossing and scan backward to this switch, reversing
the bytes as well. This gives an interval where the expanded side
leads in scan order. Include every possible initial step, allowing
a strict crossing. Keep the positive residual, most recent assignment
and mode, and charge all declarations and headers, including the
opening at the switch. The implicit prefix is impossible here since
20 was already declared in physical order. ASCII rotations are free
and the algorithm also includes uncatalogued UTF-8 identities.

A path must finish on an assignment other than 20, reaching BD
or BD BD EF in scan order. Add eight bits for the second target.
A cheapest visit to a state dominates since all further costs and
target conditions depend only on that state. Enumerate integer
prices through one less than each claimed minimum. The three
searches exhaust 51,510, 225,275 and 225,270 states. No target
is affordable.

## Equality in four characters

Use `НЭ葸ľ`. The expanded segments are BD CD on assignment 7,
DD DF on 29 and C4 BE on 26. The base words are CD, DD, DF C4
and BE. Prepending the extra BD to these base words gives exactly
the expanded bytes. Alignment first occurs at the last character.
At narrow widths each segment costs 40. At wider widths use Hanzi
for the middle character, paying 43 or 45 between two 48-bit
Byte segments.

Run `python3 after_shift.py` and `python3 after_witness.py` after
[the earlier checks](README.md). The latter renders both matched
symbols at versions 9, 10 and 27, checks both readers, and writes the
optimized symbol pairs to `out/recovery`. Historical priority remains
unverified.
