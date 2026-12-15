# Moving one quotation mark saves a QR version

A three-bit saving takes a real level H symbol from **41×41 to
37×37 modules**. The encoded text and all 34 payload bytes stay
the same. The [paired Model 2 readers](README.md) recover the same
text and H level. The C++ reader additionally checks the exact bytes.

| Encoding of the same input | Bits | Version | Grid |
|---|---:|---|---|
| Strict optimum | 656 | [8-H](out/period-43/8H.png) | 49×49 |
| Expanded with the quote in Byte | 369 | [6-H](out/period-43/6H.png) | 41×41 |
| Expanded with the quote in Hanzi | 366 | [5-H](out/period-43/5H.png) | 37×37 |

The right double quotation mark U+201D uses bytes A1 B1 in both
segments. Move it from the start of the Byte segment on 29 to
the end of the shared Hanzi segment on 30. Both segments remain
nonempty. The body drops from 16 to 13 bits with no new header.
Version 5-H has room for 368 bits. This removes 312 modules, or
18.56% before the quiet zone, relative to the longer expanded plan.
This is a synthetic boundary case. The optimizer already considers
both positions.

## A sharp limit at 43 extra bits

Use narrow counts, a strict spelling and the [periodic minimum
P(t)](PERIOD.md) for incompatible Hanzi. Let X be the strict
minimum and Y the price of an expanded plan with an incompatible
cell. Count t ≥ 1 by adding the number of bytes beyond one per
Byte-mode scalar. Assume Y ≤ P(t)+43.

| Expanded plan | Lower bound on Y | Attaining X and Y |
|---|---|---|
| Any | **X−287** | 656 and 369 at t=14 |
| Minimum for its input across all plans | **X−263** | 632 and 369 at t=14 |

The second example is a different input, with
[7-Q strict](out/period-43/7Q.png) and
[4-Q expanded](out/period-43/4Q.png) symbols.
At 42 bits of allowance the [sharp limit](PERIOD_Q14.md) was
239 in both cases. The improved H plan above has t=13 and
366−P(13)=56, outside the 43-bit hypothesis. Historical priority
of the bounds is unverified.

## Proof

Use the [same retained interval](PERIOD_Q14.md) with k extra
bytes, expanded cost y, and δ=y−P(k). The score is 3Y−32t.
Use all 58,631 forward and 608 reverse paths through 659.
An independent incompatible interval is still excluded since
2·514−84 > 659. The implicit search through 731 still applies.

**Crossings.** There are 20,645 forward crossings on 13, 1,620
on 16 and 461 on 20. For the 416 reverse deficits on 26 the
minimum δ is 19. Only δ=19 could admit a preceding assignment
change costing 24. Every such reverse path has k divisible by
three. Since 3P(k)−32k=522, at most 530−522=8 score points
remain after this change. A different page requires at least 16
for a non-ASCII word, and ASCII cannot cause the deficit. UTF-8
alone cannot create it.

On 16 and 20 the same 24-bit change would leave at most 16
score points, even allowing the widest residue difference.
An ordinary singleton costs 24 score points. The required bytes
83, 97 and BD cannot begin UTF-8. On the other multibyte pages
the only non-ASCII words still affordable have length two and
cost 16 points apiece. One would have to close the one-byte
deficit immediately, by having the strict singleton equal its
second byte. The catalogue check finds zero such matches among 322 Shift JIS,
94 GB2312 and 157 Big5 words. Even one BD repetition or a
transition to the EF deficit on 20 before the assignment change
would consume 24 points.
A Kanji segment on 20 still requires 25 bits including the header.
On 13 at most 40 bits remain. The [two possible Shift JIS
continuations](PERIOD_35.md) leave C4 or F0. Neither can begin
a further Kanji. A declared Byte opening followed by a Kanji
opening and cell costs at least 49 bits. In the other direction
a declared Kanji followed by a Byte opening also costs 49.
Thus the previous exclusions continue to apply.

**Aligned exits.** For the 192 reverse alignments, charge an
independent 24-bit Byte opening per strict scalar and even two
additional boundary openings. Every resulting saving is at most
263. For the 35,905 forward alignments price the displayed
strict words by [whole segments](kanji_cut.py). Allow a full
24-bit opening at entry. At exit allow another on 29 in Byte
mode, or on a singleton page if δ+8 ≤ 43. A native ending on
29 has δ ≥ 32 and cannot add another cell. All other exterior
material can be copied by the earlier argument.

For δ ≤ 42 the resulting upper saving is at most 260, allowing
the larger exterior budget. At δ=43 all but one path give at most
263. The exception has k=8, y=305 and ends on 22. Its possible
saving is 287. It contains the adjacent shared dot A1 A4, then
Byte words A1 B1 and A1 E8 on 29. No ASCII can intervene.
At most 16 score points remain, short of one ASCII Byte word
or a separate mode header. The quotation-mark move above applies
to every occurrence of this path. It contradicts minimum price
for its input. This proves both inequalities.

## Replay

After [setup](README.md) run `python3 period_q14.py --rebuild`
to regenerate the path list, or use the copy in the archive.
Run `python3 period_43.py` to check the bounds and render both
examples. The [log](out/replay-period-43.txt) records the
independent checks. For the two expanded minima the disjoint-cut
lower bounds give only 358 and 364. Testing all whole segments
over both factorizations gives 366 and 369 respectively. The
independent projection also returns 366 and 369.
