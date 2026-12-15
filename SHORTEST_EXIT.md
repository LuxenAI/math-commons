# The shortest forward exit on one single-byte page

The [forward family](DIRECT_PRICE.md) has a sharp minimum of
**283, 315 and 317 unpadded bits** in the three QR Model 2 count
width bands. There is **no limit** on excess bytes in this result.

Use the paired grammars and [reader contract](README.md). Both
spellings of each input have the same Unicode text, raw bytes and
correction level. In the forward direction the expanded spelling
leads at a shared Hanzi middle dot. From that dot it stays on shared
Hanzi S and then uses one declared single-byte assignment C until
alignment. ASCII is allowed. The [positive interval](ONSET.md) may
begin at a crossing. Earlier labels are unrestricted. We minimize
the cost of a full expanded spelling with this property over inputs.
Other routes, including the [182-bit example](ONSET.md), exist.

## How much does the constraint on the base matter?

For each non-ASCII base word on C, count the bytes beyond one,
discounting one if it is a two-byte word eligible for strict Hanzi
or Kanji. Sum to obtain d. The following table gives exact minima,
with the minimum physical version at each correction level.

| Cap on d | Versions 1–9 | 10–26 | 27–40 | L | M | Q | H |
|---|---:|---:|---:|---:|---:|---:|---:|
| [2](DIRECT_PRICE.md) | 881 | 901 | 905 | 6 | 7 | 9 | 10 |
| [3](THIRD_PRICE.md) | 361 | 381 | 385 | 3 | 4 | 4 | 5 |
| [4](FOURTH_PRICE.md) | 287 | **315** | **317** | 3 | 3 | 4 | 4 |
| 5 or more, including unlimited | **283** | **315** | **317** | 3 | 3 | 4 | 4 |

Below two there is no exit. The last four bits saved at narrow widths
leave five spare bits at 4-H. They do not change that version.

## The 283-bit input

The text is `”šХ¨·”А€§Р€§ЈВ§`. The third character is Cyrillic
U+0425. The 21 bytes are shown in order. Each price includes a
12-bit declaration and the appropriate mode and count header.

| Text | ECI | Mode | Payload in hex | Bits |
|---|---:|---|---|---:|
| ” | 28 | Byte | A1A8 | 40 |
| š | 26 | Byte | C5A1 | 40 |
| Х | 29 | Byte | A7B7 | 40 |
| ¨·” | 30 | Hanzi | A1A7 A1A4 A1B1 | 67 |
| А€§Р€§ЈВ§ | 22 | Byte | C088A7D088A7A3C2A7 | 96 |

The first six base words are A1, A8, C5, A1A7, B7, A1. The unmatched
expanded bytes just before the dot are B7 A1 A7. At entry to C they
are A7 A1 A4 A1 B1. The matching base suffix spends five d and aligns
on its ninth word. The prescribed base costs 528 bits. Optimizing
it independently yields 480. At L and M the symbol goes from version
4 to 3, at Q from 5 to 4 and at H from 6 to 4. The H grid has 1,089
modules instead of 1,681, a 35.2% reduction excluding the quiet zone.

All three width prices of this input, 283, 317 and 319, match the
optimizer, [projection](PROJECTION.md) and [packing bound](cuts.py).
The two [four-unit examples](FOURTH_PRICE.md) attain the smaller
middle and wide minima. The inputs in different rows can differ.

## Why larger d cannot help

Apply the [pair filter and synchronized passes](ROUND_PRICE.md).
Even granting free S predecessors only pages 7, 21, 22 and 23 remain.
For the part on C give each non-ASCII word eight bits. Inverting
the matching steps starts from one high byte and inserts only base
bytes at least 64. ASCII rotations can only copy existing bytes.
Thus digits are impossible here. Charge A–Z five bits and all other
possible ASCII eight, allowing free extra headers. Call the resulting
lower charge W. Split on W and keep the actual byte values throughout.

**W ≤ 112.** Collapse the excess coordinate in the pass matrices.
Trace every affordable derivation, with the [same recovery and
dominance rules](THIRD_PRICE.md), through 14 possible heights.
There are 25 entry queues on page 7 and 6,394 on page 22. None
splits the dot. Pages 21 and 23 have none. Invert all possible S
words and rotations following the dot [as before](FOURTH_PRICE.md).
This leaves 20,754 possible pre-dot queues. Keep the greatest
remaining allowance per queue. The two-ended prefix proof rules
out every join at all three ceilings.

**W ≥ 113.** Deduct 113 and the C opening from each ceiling. The
remaining allowance is small enough to run forward over arbitrary
prefixes. Start at every positive opening or crossing. Track the
unmatched bytes, last assignment and mode, and whether this is the
chosen dot. A dot can also be passed without selecting it. Allow
free ASCII rotations. Charge every other data word, header change
and declaration. Include UTF-8 identities outside the catalogue
[as in the two-unit proof](DIRECT_PRICE.md). With the chosen dot
behind us, only S words and rotations can precede C. The cheapest
visit to each state dominates, since suffix feasibility depends only
on the state. Every entry to C ends with S after ignoring rotations.

Group the queues by this lowest prefix charge. For each group build
a prefix tree with a common accepting sink. Keep both choices when
an accepting edge also leads to a longer string. This recognizes
exactly the listed queues. Intersect it with the same pass calculation
for each C page, with the remaining bit allowance after paying the
prefix and the C opening. No intersection is affordable. There is
no search width or state cutoff.

| Ceiling | Short case forward limit | Long case prefix limit | Long case states | Entry queues | Tree and page checks |
|---:|---:|---:|---:|---:|---:|
| 282 | 107 | 145 | 14,332 | 159 | 36 |
| 314 | 125 | 169 | 26,502 | 215 | 52 |
| 316 | 127 | 171 | 26,180 | 213 | 60 |

Run `python3 shortest_exit.py` and `python3 shortest_witness.py`
after the earlier checks in [README.md](README.md). The second
script emits both spellings and optimized images in `out/shortest`
and tests both pinned readers. This is a derivation for the specified
grammars. [The implementation survey](PRIOR.md) leaves historical
priority unverified.
