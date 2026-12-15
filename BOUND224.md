# Sharp bit bounds through version 2-M

## Theorem

Use the same text, concatenated payload and correction level throughout.
Assume the reversible base and expanded grammars in README.md, including
a base spelling. Let X and Y be the minimum prices at narrow count widths.
Let t be an integer ceiling with 182 ≤ t ≤ 224. If Y ≤ t, then

    Y ≥ X − D(t).

| Ceiling t | D(t) |
|---|---:|
| 182–192 | 82 |
| 193–195 | 83 |
| 196–197 | 92 |
| 198–205 | 98 |
| 206–213 | 122 |
| 214–221 | 146 |
| 222–224 | 170 |

Every row is attained at or below the left edge. Combined with the
[version-one](V1.md) and [onset](ONSET.md) results this gives a sharp
saving bound for all **207** integer ceilings from 18 through 224.

At version 2-M the largest possible X is **392 bits**. The same input
attains the maximum saving of 170. Its 13 scalars end in U+00A0.

```python
text = 'ط·”Ī§Ļ§ĶввТТ\xa0'
raw = bytes.fromhex('d8b7a1a4a1b1cfa7a6a7d3d2d2c2c2a0')
```

The symbols have 33×33 and 25×25 modules, a 42.61% reduction in grid
area. Both are at M. The 222-bit lower bound on the expanded result for
this fixed pair also holds under the wider conditions of PROJECTION.md.

## Reduction

If the chosen expanded spelling has only strict Hanzi, apply the
alternating-group calculation in V1.md directly. The sharp gains in that
branch are at most 104 for t ≤ 224. The implicit search of ONSET.md covers
the full interval, so it remains to bound explicit plans containing an
ECI 30 dot. For this case write

    k = floor((t−182)/8).

We prove the stronger pair of bounds for such a plan with price Y ≤ t,

    X ≤ 232 + 32k
    X − Y ≤ 50 + 24k.

Here Y may temporarily be the cost of any such spelling. Apply the
result to a minimizing spelling to obtain the theorem. The six price
steps are witnessed by `dot_starter.POINTS`. The lower-bound search in
`bound224.py` imposes no particular starting text or segment.

## A necessary 80-bit tail

Use the oriented positive interval containing a dot from ONSET.md.
Match a base spelling x and expanded spelling y one scalar at a time.
In the chosen direction the unmatched queue consists of bytes of y.
Immediately after the dot it ends in the whole two-byte dot word.

Read the rest of this interval backward. The base now has the positive
lag. Either the endpoint was aligned, or the first reversed pair is
the crossing of a one-byte deficit into a one-byte lead. The reversed
queue immediately before reaching the dot must start with the reversed
dot word. Charge full prices except for the ECI 30 run contiguous with
the dot, whose header and declaration are prepaid. Reversing preserves
the sum of the run prices. An implicit Latin-1 prefix can occur only at
the original beginning.

For a cost below 80, no separate ECI 30 group can occur. The step next
to the far endpoint cannot be under 30, as checked in the catalogue.
A separate group therefore requires at least 20 for the far group,
41 for the separate group and 32 for an intervening declared group.
Neutral ASCII costs and rotations are relaxed as before. The function
`tail_floor` explores all possibilities below 80. It checks 6,510
and 4,612 states in the respective directions. None has the required
prefix. The tail therefore costs at least 80 beyond the chosen dot.

## A monotone price test

Each base unit is available as Byte under some declared assignment.
This holds even for native cells by the strict tables. Greedily
intersect the sets of usable assignments along the positive interval,
opening a new Byte run whenever the intersection becomes empty.
This produces a feasible cover, whether or not it is cheapest. In
reverse order the same partition can be read backward. Outside the
interval allocate one run per non-ASCII scalar. Each run costs at most
24 bits beyond its raw bytes. All ASCII can be attached to an adjacent
Byte run. At these prices count overflow is impossible, since the entire
payload uses fewer than 256 bytes even at the cheapest per-byte rate.

If a greedy run would start with U+FEFF, base feasibility supplies a
preceding UTF-8 unit in its actual Byte segment. A non-ASCII predecessor
with those UTF-8 bytes has no other available assignment, as verified
on the table. Merge the two runs if necessary. A preceding ASCII byte
can instead be attached at the front. This does not increase the
number of runs.

The total number of raw bytes is the same on both sides, so we can
charge 8 times the length of y at each position even when x and y
differ in length. If p is the expanded price accumulated inside the
retained portion and u is its allocation toward this base cover, track

    f = 4p − u.

This never decreases. An expanded singleton Byte payload costs 8 and
can receive at most 32 in the cover. Two-byte native cells cost 13
and receive at most 40. Longer Byte words have still more slack.
ASCII receives 8 and costs at least three bits per character in the
expanded spelling. Its contributions can be ignored for this test.
For a completed input 4Y−X ≥ f, including when charging an entire
retained header to a cropped run.

A violation of either proposed bound for any t ≤ 224 would require
4Y−X ≤ 523. The largest possible value for a violating absolute price
is attained by using the seven bits of slack at the end of an eight-bit
step. The script checks both inequalities for every t.

## Finite check and extension

`sweep` retains the unmatched queue, expanded assignment and mode, dot
flag, price p, intersection mask for the current base run and first
expanded mode. At the same state only the smallest f need survive.
It admits both types of endpoint, free ASCII rotation and all UTF-8
identities. It prunes only by the price ceiling, 523 test and necessary
tail costs. The forward search visits 230,133 states and the reverse
search 15,551. The ten surviving terminal summaries are all forward.
Both exterior modes are Byte and the exit is aligned. They have

    p = 182 + 8j
    u − p ≤ 50 + 24j

for j from 0 to 5. The proof does not require the entry to be aligned.

There are at most 42 extra bits s = Y−p outside these retained charges.
Every omitted Byte word of length b costs at least 8b and receives
at most 24+8b. Each omitted native segment must pay its own header,
since neither end is native. It has one or two cells and costs at
least 12+13n bits for n cells. A neutral segment pays
its full price and receives eight per character. ASCII rotations
erased inside a run can be charged as Byte or by their actual neutral
segment. The finite checks in `finish` give at most 32 floor(s/8)
extra cover bits and 24 floor(s/8) extra gain. Floors are superadditive
on summing the separate nonnegative prices. This proves the two
bounds after substituting p. The whole-grammar statement follows
by taking the maximum with the copyable branch.

## Reproduction

After setup in README.md, run the following with assertions enabled.

```sh
python3 frontier.py
python3 implicit_v2.py --wide
python3 onset.py
python3 dot_starter.py
python3 bound224.py
```

The last command regenerates all six image pairs under `out/224`.
The six minima are checked independently with `cuts.proofs` and the
expanded ones with `projection.floor`. The broadest price claim in
this note is conditional on the two grammars in README.md, including the implicit cases.
No literature-priority claim is made.
