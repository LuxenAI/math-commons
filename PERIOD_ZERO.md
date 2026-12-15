# The zero-extra-byte lower bound and its ten equality prices

Fix the Unicode text, full payload and correction level in the
[paired QR Model 2 grammars](README.md). At version 1–9 widths with
count limits relaxed, X is the strict minimum, assumed finite.
Let Y be the price of any expanded plan in which **every Byte-mode
scalar uses one byte**, so t=0. Kanji and Hanzi remain available.

For X ≥ 360 the following inequality is sharp.

    4Y−X ≥ 539

Equality is possible **exactly at Y = 608, 616, …, 680**.
All ten examples minimize Y even against plans with other counts.
Historical priority is unverified.

For an input that first fits strict version 8-L, the smallest possible
Y at t=0 is **456 bits**. The [456-bit plan](out/period-zero/456-L-expanded.png)
and [1,264-bit strict plan](out/period-zero/456-L-strict.png) use
33×33 and 49×49 modules. A [different input](PERIOD_FOUR.md) with
the same strict price reaches 449 at t=4. Each comparison preserves
its own text and bytes. Both expanded inputs need version 4-L.

## Why the price includes three more points

By [copying](V1.md), X ≤ 8Y/5 for a compatible plan, giving
4Y−X ≥ 3X/2 ≥ 540. The [implicit incompatible](V10_LOWER.md)
bound is 720. For a declared incompatible plan take a positive
interval around the shared dot and a [greedy strict Byte cover](BOUND224.md)
G. Its allocation is eight per raw byte plus 24 per strict run.
Use one run per non-ASCII scalar outside the retained interval.
The total is a multiple of eight and G ≥ X. Divide the payload
charge using the expanded lengths, since the total lengths agree.

If 4Y−X ≤ 539 then 4Y−G ≤ 536 by divisibility. Use the
[folded sweep](STAIRCASE.md) at this score, with zero extra Byte
bytes and exact retained price p through 740, followed by residues
modulo eight. The 1,616,716 forward visits give nine terminal
summaries. The reverse orientation has no initial pair. Every
terminal is aligned at both cuts, starts in Hanzi, ends in Byte,
has score 536 and has p in 608,616,…,672. There are no folded
terminals, so these prices are exact. No score is left over.

Every native cell costs 12 score units, a new opening costs at
least 48 and even packed ASCII costs strictly positive score.
Consequently no ASCII, extra native cells or other headers are
possible in a plan attaining the cutoff. The only missing words
may be singletons on the **final** Byte page.

Run a second sweep with a one-bit flag. When a noninitial strict
word 81 F7 starts a fresh greedy run, set the flag. On the next
step, discard this path if the new strict mask and the old common
mask are disjoint. Otherwise update the flag for the current
word. This removes exactly the paths we need to recognize among
the ASCII-free forward candidates, since such a discarded word
constitutes a strict run by itself. Use the ordinary folding
threshold of 369, since only absence matters. The remaining
1,186,304 visits yield **no terminal**.

In forward order the strict pair 81 F7 spells ¶. It is available
in Kanji mode on assignment 20. The single-word Byte segment uses
12 header bits plus 16 body bits. Kanji uses the same header width
and 13 body bits. Keep the declaration. This change saves three
bits without disturbing any neighboring run. In particular a
following UTF-8 byte order mark could not have relied on a Shift
JIS predecessor. Thus X ≤ G−3 and 4Y−X ≥ 539.

If two or more words followed the aligned endpoint, copying all
of them in a single strict Byte run would save at least 24 more.
They are on one declared page, so this copy is available. Equality
therefore requires Y=p or Y=p+8. The nine retained prices give
only the ten values stated above.

## The separate 8-L threshold

A strict 8-L input needs X ≥ 1249. For Y ≤ 456 the compatible
and implicit estimates suffice to rule out those branches. In the
remaining case G ≥ 1256 and 4Y−G ≤ 568. Repeat the ordinary
search without folding at p ≤ 456 and score through 568.
The 6,225,830 forward visits give sixteen summaries. Again the
reverse direction has no starts. The endpoints are aligned with
first mode Hanzi and final mode Byte. Every score is 560.

The eight points of slack cannot pay for an opening, a native
cell or an ASCII Byte. The only missing words are final Byte
singletons. If b=(Y−p)/8 such words are missing, an improved
strict cover costs at most

    4Y−560−24 max(0,b−1).

This cover is still a multiple of eight. At Y ≤ 453 even the
unimproved estimate is below 1256. At 454 the largest possible
p in that residue is 438, so at least two words are missing.
At 455 there is no matching residue. At 456 the upper limit on X
is 1264, attained.

## Replay

Run `python3 period_zero.py` after [setup](README.md) and the
linked checks. The [transcript](out/replay-period-zero.txt)
includes all three searches, the narrow and middle prices, and
the actual versions at each correction level. For instance the
[608-bit example](out/period-zero/608-L-expanded.png) has narrow
X=1893 and its [physical strict 11-L symbol](out/period-zero/608-L-strict.png)
uses 2333 bits at middle widths. The proof always uses narrow X.

[The generator](period_zero.py) constructs each example from
Hanzi on 29, Byte on 4 or 6, shared Hanzi on 30 and Byte on 22.
The [independent packing proof](cuts.py) and [decoder projection](PROJECTION.md)
check their minima. Both readers checked all 88 symbols.
