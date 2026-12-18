# A ten-word exit and a change of optimum at larger count widths

In [the same forward family](DIRECT_PRICE.md) allow at most four
units of non-native excess on the last single-byte assignment C.
The minimum complete expanded cost is **287 bits at versions 1–9,
315 at 10–26 and 317 at 27–40**. This case has two different inputs
for the three width bands. Text, bytes and correction level are
held fixed within each comparison.

## Two examples

| First characters before the common tail | Narrow | Middle | Wide |
|---|---:|---:|---:|
| `”±ĄĄˇЁ·` | **287** | **315** | 319 |
| `”±ЁĄ§§ˇ§§·` | 289 | **315** | **317** |

Both end with `§А€§Р€§ЈВ§` on ECI 22, bytes
`a7c088a7d088a7a3c2a7`. Both enter C with queue A7 A7 A1 A4.
The first prefix uses two ordinary Hanzi cells on 29, three Byte
words on 4, one Byte word on 29 and the shared dot on 30.
At narrow widths the complete price is 54 + 48 + 40 + 41 + 104.
The second uses three Byte words on 29, six Byte words on 6 and
the shared dot on 30. At wide widths its price is 80 + 80 + 45 + 112.

The first input fits **4-H with one bit left**. Its optimized base
fills 6-H exactly. For comparison the second needs 5-H. All three
columns of the table match both the optimizer and the independent
[projection](PROJECTION.md). The earlier [packing bound](cuts.py)
is weaker for the second input, giving 287, 307 and 311 bits.

## Why no cheaper input in the class works

The [three-unit bound](THIRD_PRICE.md) already exceeds all three
targets, so exactly four d must be spent on C. The adjacent-pair
check leaves pages 7 and 22 only. Use the same literal-byte reverse
passes and enumeration of all derivations under a bit cap. The
largest C allowance after paying the minimum earlier group, the
shared dot, both declarations and headers is 196. Page 7 gives no
queue. Page 22 gives 2,137 intact and three split queues.

In an intact queue the dot pair occurs exactly once. Write the
queue as z followed by A1 A4 and the subsequent shared words and
ASCII rotations. For every choice of base words for that suffix,
concatenate their bytes in order to get x. The queue before the dot
must be a base word for the dot followed by x and then z. This
follows by concatenating the matching equations. In a split queue
A4 occurs first. Parse everything after it as the suffix. The last
byte of x must be A1, so delete that last byte and take z empty.
Charge 13 bits per shared cell after the dot and the same lower
ASCII charges as in the three-unit computation.

As before, keep the greatest remaining price at each pre-dot
queue. Join the forward and backward tables at any common queue,
crediting the header and declaration on a merge. No join fits
the following ceilings. F is the forward price through which the
table is exhaustive.

| Versions | Ceiling | C allowance | C queues | Pre-dot queues | F | Forward states | Reverse states |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1–9 | 286 | 181 | 1,167 | 4,011 | 105 | 14,061 | 335,719 |
| 10–26 | 314 | 196 | 2,140 | 7,473 | 125 | 24,788 | 415,064 |
| 27–40 | 316 | 194 | 2,140 | 7,473 | 127 | 24,788 | 237,552 |

Run `python3 fourth_price.py` and `python3 fourth_witness.py`
after the three-unit proof. The witness replay tests both inputs
at all four correction levels and separately emits both spellings
at versions 10 and 27 at L. Both readers verify all symbols.
The images are in `out/fourth`. Historical priority is unverified.
