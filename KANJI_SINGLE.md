# When the first Hanzi segment changes the last Kanji price

Keep the [isolated Kanji assumptions](KANJI_CUT.md) and require
every non-ASCII **Byte-mode scalar of the expanded minimum** to
take one byte. Thus t = 0. There is no constraint on the byte
lengths of the strict spelling. The retained interval ends on
page 20 Byte. The cut removes exactly one Kanji opening, no
declaration and no other header. Let k count the omitted Kanji
cells. The exact minimum expanded prices, before padding, are

| Versions | Possible k | Price in bits | First price |
|---|---:|---:|---:|
| 1–9 | 4–118 | 320 + 13k | 372 |
| 10–26 | 5–815 | 356 + 13k | 421 |
| 27–40 | 6–1,791 | 362 + 13k | 440 |

The grammar still allows multibyte words as competing encodings.
In particular a cheaper competitor with t > 0 invalidates a proposed
minimum with t = 0. Ties are sufficient.

## Why the first segment matters

Since expanded words have at most two bytes, a positive interval
can begin only at alignment. For the entire catalogue the only
starts are A1 → A1 A6, A1 AE or A1 B1 on 29 and A1 → A1 AE
or A1 B1 on 30, in Hanzi mode. No reverse start exists.

At narrow widths the first Hanzi segment of the **complete**
plan must have at least two cells. If it is a singleton, the
identical pair can be sent in Byte mode on 29. All three pairs
are available there. The price without the declaration falls
from 16+13 to 12+16. No additional declaration can be needed.
The first retained label is also the first complete label,
since the only lost opening is at the opposite end. Page 30
has no other mode, so changing the first declaration cannot
raise the price of the next one. This applies even to the two
shared starts. See also the [one-unit case](CLOSURE.md).

When the next retained word changes label, charge a further
13 bits for a cell omitted on the left. Otherwise the second
cell is already included. The other widths permit a singleton
since Byte costs 20+16 there. The change in this condition is
enough to change which example attains the minimum.

## Exhaustion

From the 182,170 word rules keep the 51,868 that satisfy the
Byte condition. Unlisted UTF-8 identities cannot be used. Follow
[the page-20 search](KANJI_WIDTHS.md) with the same aligned
endpoint, the extra reservation for an intervening declaration
and the initial adjustment above. Only the first step can cost
41 at narrow widths. Keep this case distinct in the dominance
key until processing the next word. Once the adjustment has
been applied every other state with the same pending bytes,
last label and mark status has the same available continuations.
Ignoring the adjustment in the inverse lower bound is safe.

| Versions | Inverse cap | Inverse queues | Forward states | Minimum before restoring Kanji |
|---|---:|---:|---:|---:|
| 1–9 | 110 | 494,574 | 1,431,967 | 308 |
| 10–26 | 124 | 1,094,831 | 1,629,555 | 342 |
| 27–40 | 124 | 1,089,964 | 1,726,608 | 346 |

Restore 12, 14 or 16 opening bits and 13k more data bits.
Merging Kanji into Byte still gives the minimum-length condition
3k ≥ the opening. The respective largest k follow from capacities
1,856, 10,960 and 23,648 at L. The next cell exceeds each limit.

## Examples

Append k copies of 漢 and k copies of 8A BF to the corresponding
prefix. Each comparison fixes both strings and the correction level.
Different rows may use different inputs.

| First Hanzi cells | Text prefix | Hex prefix |
|---:|---|---|
| 2 | `”±ĄĄˇ”·§ЎЄЇЁŠ¯īŊ｡` | `a1b1a1c0a1a1b7a1b1a1a4a7a1aaafa8a9afefbda1` |
| 1 | `‘źĽĄˇ·ĄĪĄЯҐпЅ｡` | `a1aebca5a1b7a1a4a1cfa5dfa5efbda1` |

The first template opens with two ordinary Hanzi on 29, then
Byte on 4, two shared Hanzi on 30 and Byte on 22, 6 and 20.
The second opens with one ordinary Hanzi on 29, then Byte on 4,
the marked dot on 30 and Byte on 6, 21, 22 and 20. Both end in
Kanji on 20. Neither prefix contains any initial byte of a possible
spelling of 漢. Each copy must use 8A BF by the
[extension argument](KANJI_WIDTHS.md#one-input-pattern-attains-each-row).
This proves equality at every k once the price at the shortest
length is verified independently.

| First cells | k | Level | Base bits | Expanded bits | Grid side |
|---:|---:|---|---:|---:|---|
| 2 | 4 | L | 556 | 372 | 33 → 29 |
| 2 | 4 | M | 556 | 372 | 37 → 33 |
| 2 | 4 | Q | 556 | 372 | 41 → 33 |
| 2 | 4 | H | 556 | 372 | 49 → 41 |
| 2 | 5 | Q | 569 | 385 | 41 → 37 |
| 1 | 67 | Q | 1,281 | 1,227 | 61 → 57 |
| 1 | 469 | Q | 6,509 | 6,459 | 129 → 125 |

With one initial cell and k = 5 at 4-Q, changing only that
initial segment from Hanzi to Byte saves one bit, 375 to 374.
Thus this apparent t = 0 solution fails optimality. At fixed
10-Q with k = 5 the one-cell template reaches 421 while the
two-cell template takes 423. At fixed 27-Q with k = 6 the
corresponding prices are 440 and 442.

Run `python3 kanji_single.py` after [setup](README.md).
The [replay](out/replay-kanji-single.txt) tests the catalogue,
whole-segment prices, the separate decoder projection on the
small examples and all three searches. It checks 37 renderings
including the one-bit control, ties and all three upper endpoints.
Both readers check text and level, and the binary reader checks
the payload. This derivation makes no historical priority claim.
