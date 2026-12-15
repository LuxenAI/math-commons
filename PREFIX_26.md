# Two sharp prices after 26 characters

For the [681-bit example](681_L.md), fixing only 26 Unicode scalars
and 52 raw bytes already forces **681 bits** if the base needs version
10-L. This statement also holds at **684 bits** for a different
prefix. The following argument derives the second result first,
then gives the adjustments for [681 bits](#the-681-bit-example).

Take the first 26 Unicode scalars and the first 52 raw bytes of the
[684-bit example](684_L.md). Allow **any completion and any
segmentation** in the [two Model 2 grammars](README.md). If the
optimized base needs version 10-L, the minimum expanded price in
this family is exactly **684 bits**. The example attains it. The
result leaves three more characters free than the first prefix
proof. No assumption about the sign or length of a byte lead is
needed.

Run `python3 prefix_26.py` for both lower bounds. Run
`python3 v10_684.py` and `python3 v10_681.py` for attainment. Both check
both readers and the raw payload. The lower bound uses the fixed
text and bytes within each comparison. It makes no priority claim.

## Two prices for the remaining text

Suppose an expanded spelling costs at most 683 bits. The script
examines all ways the prescribed words could consume the fixed
bytes, including a last word that straddles the cut. There are no
straddles. A base prefix uses 43 bytes, beginning with assignment
24. Its 917-bit minimum ends in Byte. An expanded prefix using 43
bytes costs at least as much. The only other expanded factorization
uses 52 bytes. Here are its least relaxed narrow prices, including
openings paid before the cut.

| Active mode | Assignment | Bits |
|---|---|---:|
| Hanzi | 29 | 421 |
| Byte | 29 | 436 |
| Hanzi | implicit, UTF-8 Byte | 369 |

The pending queue is `D4 B1 A1 A1 C1 A1 AE A1 C0`. Write M for
the remaining expanded bytes and k for the remaining non-ASCII
scalars. With the [Byte copy](PREFIX_28.md#the-prescribed-part),
the base can use at most 917 + 8×9 + 8M + 24k narrow bits. The
first suffix word starts with D4, so it cannot be ASCII or U+FEFF.
The same continuation and count arguments apply as before. To
exceed the 1,856 bits of version 9-L we require

    8M + 24k ≥ 868.

Call the left side the charge. Per expanded data bit, its maximum
is 4 on a non-ASCII singleton and at most 40/13 elsewhere.

## No declarations

With UTF-8 for Byte, there are no non-ASCII singletons. Three new
openings would leave at most 683−369−36 = 278 body bits. These
can contribute at most 278×40/13, below 868.

The first return to alignment must occur in Hanzi. This follows
from the [native endpoint check](PREFIX_28.md#a-short-inverse-test-for-implicit-paths).
Until that return, the plan starts and ends in Hanzi and may use
at most one intervening mode. Working backward from the return,
the only positive queues in Hanzi are E4 and D1. Neither ends in
an ASCII byte or a UTF-8 continuation, so the intervening mode
could only be Kanji.

Undo Hanzi, optionally Kanji, then Hanzi. Include every reverse
step, allowing all counts and ASCII rotations. For successor r
and base and expanded words x and y, the predecessor is x+r with
a matching suffix y removed. The three phases reach **20 states**
in all. Every queue has length at most three. This cannot produce
the required nine bytes.

## Declared paths

The remaining 262 bits at 40/13 do not suffice. A singleton
requires a change from 29 and a new Byte opening, leaving **238
bits**. A second assignment change would leave 214, and 4×214
is below 868. Two further mode openings are impossible for the
same reason. This covers repeated splits as well. There are two
possible kinds of assignment producing the singleton.

### Shift JIS

Write h for additional native cells, w for double-byte Byte words,
s for non-ASCII singletons and a for ASCII. The possible assignments
are 29 and 20. Relax all optional headers except a lower bound on
the price of ASCII. Necessary inequalities are

    13h + 16w + 8s + min(8a, 12+3a) ≤ 238
    40(h+w) + 32s + 8a ≥ 868.

For each of the 63 singletons the base has its page-20 identity
and a three-byte alternative. Changing one removes two pending
bytes. Other non-ASCII words add at most one each, so at most
c = floor((9+h+w)/2) singletons change. All unchanged singletons
can be copied under 20. An intervening native segment cannot
separate two Byte portions on 20 since that would require two
extra openings. ASCII can join adjacent runs. At most c+w
interruptions therefore split the s−c or more identities. Deduct
24×max(0,s−2c−w−1) for guaranteed joins. The 33 profiles above
give a corrected maximum of **760**, below 868.

### Single-byte pages

Before switching, allow any ordinary Hanzi continuations and an
optional Byte word on 29. Every such Byte pair loses 24 units
relative to four times its 16 data bits. Using Byte there also
costs at least 12 bits, even if it extends the 436-bit prefix,
which costs 15 extra. A second Byte pair would therefore lose
at least 96 against a total allowance of 4×238−868 = 84.
Each Hanzi loses 12, so at most seven cells can occur. The
queue cannot empty in seven steps. Every emitted pair is high,
so no first ASCII step is possible there.

For each compatible step q+y=x+r retain r, permitting the one
optional Byte pair anywhere. With h Hanzi and g Byte pairs leave

    L = 238 − 13h − 16g − 12[g>0].

Require 40(h+g)+4L ≥ 868 and L ≥ 8. There are 378 entrance
paths, including the empty path. While the queue remains positive
on the single-byte page, there can be no first ASCII step there
either. The lead can only decrease or stay fixed and cannot cross
zero. It must reach zero within floor(L/8) words.

For each entrance and page test every adjacent ordered pair and the
wrap with [two-mark distances](PAIR_L.md) at unit cost. Then apply
[synchronized passes](ROUND_PRICE.md) with an automaton accepting
only the actual ordered queue. The first test leaves 271 paths on
page 7, 378 on 22 and three on 24. None of the **652** ordered
checks reaches alignment in time.

As a control, the attaining path adds three Hanzi and enters page
22. Its budget here is 24 words. Increasing the limit to 25 returns
exactly 25, the length in the example.

## The 681-bit example

A [stronger result](PREFIX_24.md) now needs just 24 scalars and
48 bytes. This shorter argument uses 26.

Take just the first 26 scalars and 52 bytes of [this input](681_L.md).
The two expanded prices are again 421 and 436 with declarations,
or 369 in implicit Hanzi. This time the base consumes 44 bytes for
926 bits and leaves an eight-byte lead, `A1 AE B1 A1 EC BA A1 D3`.
The same upper bound on a base Byte copy requires

    8M + 24k ≥ 1,857 − 926 − 8×8 = 867.

Assume an expanded price through 680. The implicit calculation
allows at most two more openings, and the same inverse closure
cannot reach eight bytes. On a declared path leave at most 235
bits after the mandatory new Byte opening and declaration. For
Shift JIS, use c = floor((8+h+w)/2). The 20 profiles reaching
867 before the join test contribute at most 680 after it.

The margin 4×235−867 = 73 permits six further native pairs or at
most one Byte pair on 29. The 654 paths yield these ordered tests.

| Single-byte page | 4 | 7 | 21 | 22 | 23 | 24 |
|---|---:|---:|---:|---:|---:|---:|
| Tests | 15 | 336 | 152 | 652 | 7 | 18 |

Exactly **one** of the 1,180 cases can align in time. It uses four
ordinary Hanzi pairs `A1 AE A1 C0 A1 EC A1 C2`, hence the first
30 characters and 60 bytes of the example, followed by assignment
22. Here alignment needs at least 21 C words and the remaining
price is at most 235−4×13 = 183. No ASCII can occur before
alignment. After 21 words only 15 bits remain, too few for even
the shortest Numeric or Alphanumeric segment. At most 22 Byte
words can be present, including aligned ones.

The [prefix replay](v10_681.py) gives a 1,070-bit narrow base plan
at this longer cut with ten bytes left over. Consequently

    X ≤ 1,070 + 8×10 + 32×22 = 1,854.

Version 9-L still fits. One more bit on the expanded side raises
the remaining budget to 184 and permits exactly the 23 words in
the verified example. The proof needs no search over arbitrary
suffix text beyond this point.
