# Sharp area savings for the paired optimizer

The opt-in [paired optimizer](paired.py) can shrink an expanded
symbol dramatically. Even with independent reader positions, the
largest possible savings **against the original base optimizer**
remain exactly the following, before the quiet zone.

| Correction | Base → paired | Least retained area | Greatest saving |
|---|---|---:|---:|
| L | [40](out/aggregate/40-L.png) → [16](out/aggregate/16-L.png) | 729/3481 | 79.057742% |
| M | 33 → 13 | 4761/22201 | 78.555020% |
| Q | 33 → 13 | 4761/22201 | 78.555020% |
| H | 39 → 16 | 6561/29929 | 78.078118% |

This closes the [aggregate gap](AGGREGATE.md) for this encoder.
The aggregate theorem still covers a wider class of mode streams.

## Domain

Take the original [base grammar](README.md), with feasible text and
raw bytes, and a verified expanded result or a successful declared
route of [paired.py](paired.py). Keep the two readers, exact text,
C++ raw bytes and correction level fixed. Use clean text excluding
U+FEFF and U+FFFD. The candidate assigns one JS word per scalar from
`js_options`. In particular it permits the full 7,117 raw Hanzi cells,
including the twelve without a declared aligned spelling. All ECI
changes occur at complete word boundaries on both sides. Leading
undeclared data on this route is ASCII. C++ characters may straddle
JS words inside a declaration. No fixed lead or preselected
segmentation is required.

Let Xᵢ be the minimum base price and Yⱼ the candidate's actual
unpadded price, using count widths i and j. Call a route divergent
if the two readers consume different numbers of bytes for some
corresponding text scalar. This definition compares raw offsets
at equal text indices, even when only one reader has reached that
text index at a given point in the symbol.

For a divergent route containing a Byte segment we have the new bound

    5Yⱼ − Xᵢ ≥ 585, 665, 705

in increasing order of **candidate** width, simultaneously for all
base widths. The proof gives 40 more at narrow base widths. The
constants suffice for sharp area results. Their own optimality is
open.

## First and last disagreement

Run `PYTHONPATH=.deps:. python3 -B offset_cost.py`. The
[verifier](offset_cost.py) regenerates the word lists and calls the
C++ converter. All Byte words decode identically under their own
assignment. UTF-8 covers the remaining Unicode scalars directly.
ASCII packed characters use single bytes. UTF-16BE on 25 could
only match an ASCII character using a zero byte, which is absent.

If all corresponding word boundaries agree, the only native
matches are 6,872 Kanji on 20, 7,104 ordinary Hanzi on 29 and 114
shared Hanzi on 30. The expanded optimizer can copy them all.
Any declaration on a packed mode may be postponed to the next
dependent word. The ASCII prefix can be copied on the undeclared
Latin-1 prefix. Thus the [earlier area bound](VERSIONS.md) applies.

Otherwise take the first scalar at which raw ends differ. At its
common start both readers have the same assignment. A compatible
shorter C++ spelling must consume exactly the first byte of a
native word. A longer one must be three-byte UTF-8 beginning with
that native word. The other declared C++ assignments consume at
most two bytes per BMP character. A supplementary JS character
already uses its own UTF-8. Testing every native cell leaves

| First scalar | Mode | Assignment | JS bytes | C++ bytes for this scalar |
|---|---|---:|---|---|
| ˇ | Hanzi | 21 | A1 A6 | A1 |
| ‘ | Hanzi | 9 | A1 AE | A1 |
| ” | Hanzi | 15 | A1 B1 | A1 |
| 缂 | Hanzi | 26 | E7 BC | E7 BC 82 |
| 鬯 | Kanji | 26 | E9 AC | E9 AC AF |

Apply the same test backwards at the last scalar whose starting
offsets differ, where the ends agree. No one-byte suffix works. The [boundary check](block_floor.py) also rules out a final one-byte JS unit completing a shifted Shift JIS pair.
The **only** longer spelling is 亥 on 26. C++ uses E4 BA A5 and
JS uses BA A5. The previous JS word must end in E4. It cannot
be packed or a complete UTF-8 Byte word. Its first byte must
end the UTF-8 spelling of the preceding character. Only 比,
Kanji 94 E4, works. Its UTF-8 spelling is E6 AF 94. Consequently
the preceding JS word ends in E6 AF. Neither AF alone nor a
longer valid UTF-8 word with that suffix is possible. This leaves
豈 in Kanji or 姣 in Hanzi, both on E6 AF. The six bytes must all
be under 26 because neither reader permits an ECI cut within a
word. Those three native cells give two complete C++ characters.

## At least three declarations with useful data

Restrict attention to the interval from the first disagreement
through the last. Its raw endpoints are common text boundaries.
The last three native words above lie entirely inside it since
their earlier raw boundaries differ. Group by actual declarations,
clipping just the outer blocks at those endpoints.

In a 26 block the C++ output cannot have more scalars than JS.
Packed and UTF-8 Byte words are independent, since their starts
are never continuation bytes. Within native words each first
byte is high. Every ASCII second byte ends a group of an odd
number 2k−1 of high bytes since the previous ASCII or run start.
These bytes emit at most k−1 UTF-8 scalars, so including that
ASCII the group emits at most k. An even high suffix of length 2k
emits at most k. The final six bytes identified above begin on
both a UTF-8 and a JS word boundary, so their block loses at least
one scalar strictly.

* If the first disagreement is on 26, a different block must gain
  a scalar to compensate. It needs a native cell. Byte words
  and packed characters alone cannot increase length. This gives
  three blocks, including the two distinct occurrences of 26.
* Otherwise the first assignment is 9, 15 or 21 and the first cell
  is Hanzi. After the split C++ is ahead, and the pending text
  consists of characters in the single-byte assignment's alphabet.
  The block cannot decrease this lead. Any intervening Byte-only
  blocks rotate the queue, as do Byte and packed words before the
  first native cell on 26. A native run on 26 must start with a
  high UTF-8 lead byte C2 through F4. In all three alphabets the
  verifier finds **no** pending character with such a native
  spelling. Some intervening declaration must therefore contain a
  native or packed word.

## Paying for the discrepancy

Use the [aggregate charge](AGGREGATE.md) with the worst base header.
A native cell pays at least 5 × 13 − 48 = 17 into 5Y − X.
Each Byte byte pays at least zero. Each declaration pays 60.
Every non-packed header pays five times its width. For a packed
segment subtract the copied base header and allow four times its
payload.

For middle candidate widths the terminal block contributes at
least 60 + 5(14 + 18) + 3 × 17 = 271. A Byte header contributes
100 separately. In the first case two other blocks with native
cells each contribute at least 60 + 5 × 14 + 17 = 147.
In the second case the first Hanzi block contributes 167 and
the intervening block at least 138, allowing a single packed
digit. Consequently

    5Y − X ≥ 271 + 100 + min(147 + 147, 167 + 138) = 665.

The same calculation on all nine width pairs gives the stated
bounds. Without Byte, the aggregate charge gives 13X ≤ 48Y
directly, since even the widest packed header plus payload costs
less than twice its narrow counterpart.

## Capacity check

Let the base first fit version b and consider a smaller candidate
w whose area ratio would improve on the table. Put P equal to the
capacity at b−1 and Q equal to capacity at w. Base failure requires
X > P. Candidate success would require Y ≤ Q. Therefore
5Q − P must be **strictly greater** than the discrepancy bound.
The [replay](out/replay-offset-cost.txt) checks all 1,098 such
version pairs. The closest case is 38-M → 15-M with 5Q − P = 664.
The no-Byte inequality also excludes every one of these pairs.

The synchronous branch and all four equality constructions use
the [original sharp version theorem](VERSIONS.md). The paired
optimizer retains those verified paths. The independent-position
branch cannot attain a smaller ratio. This proves equality in
each row. Historical priority of the proof is unverified.
