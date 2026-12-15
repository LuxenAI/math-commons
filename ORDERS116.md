# The seven forward orders at 116 and a byte bound

Work inside the [retained positive interval](SHORT_LABELS.md).
Assume 116 retained header bits, no excess Byte bytes, fewer than
87 non-ASCII Byte words, and d below 20. Use H and S for ordinary
and shared Hanzi, K and B for Kanji and Byte on assignment 20,
and C for a declared single-byte assignment. Compress repeated
labels, ignoring ASCII. Each comparison preserves text, payload
bytes and correction level.

## The budget up to the middle dot

[Enumeration](hs_price.py) gives the following orders after excluding
a final suffix confined to 20 by the [20-unit test](SHIFT_EXIT.md).
A reverse start needs a multibyte UTF-8 word. Forward, a leading S
cannot contain the mark. Only the displayed S next to the end of the
second row can contain it there.

| Orders | Cumulative header bits | Necessary base excess |
|---|---|---|
| H S B K C, H S K B C | 28, 56, 80, 92, 116 | At least one d at the terminal |
| H B K S C, S B K S C, H K B S C, S K B S C | 28, 52, 64, 92, 116 | At least three d in C |
| H S C K B | 28, 56, 80, 104, 116 | Two d at the terminal |

In the first and third rows, when the interval contains at most
24 native cells, reaching the dot requires three d by the [H to S
test](HS_PRICE.md). The second row uses the [direct C
bound](ROUND_PRICE.md) even when ASCII occurs. These charges hold
at intermediate cuts, so an unmarked prefix need not try a next
label that violates the remaining budget.

Write n for remaining native cells, a for remaining ASCII, D for
remaining d and U for remaining joins, all upper bounds. Suppose
the mark has yet to appear. Until and including the dot the base
can consume at most

    2n + a + floor((D−1)/2)

bytes when no B group remains before the dot. Each native word
has at most two base bytes unless it spends two d on a triple.
The final word always spends one d or more. When B is still
possible before the dot, add at most

    U + 1 + 3 floor(max(0,D−3)/2).

Indeed a B word is either a literal one-byte halfwidth character
or a three-byte UTF-8 alternative spending two d. With c such
alternatives the identities occupy at most c+1 blocks, each saving
all but one opening. This also holds for the remaining part of a
partially read B. It gives at most U+1+c literal bytes and 3c
other bytes. The first bound already reserved c extra bytes in
its floor term since the direct C needs three d. This leaves
the stated addition. The replay verifies the B catalogue.

If the known queue already fills this space, one of B7 or 50
must occur there. Every base spelling of the dot contains one of
those bytes. A queue ending in the middle of the dot cannot
escape this test because the count includes all bytes of the dot.

## Other short changes

The [label replay](short_labels.py) checks the following cuts
independently of the previous seven orders.

* Reverse, with 104 retained bits, the only prefixes before S
  are F or F H. Here F means UTF-8 and G means Byte on 29.
  With 116 bits also allow F H G and F G H. These last two
  have only a direct single-assignment exit, which requires
  [at least five d](LAST_GROUP.md). In each case S is unique.
* Forward, before the mark, subtract 24 bits from the remaining
  header cost if already in S and 52 otherwise. With fewer than
  20 d, an extra 12 leaves only B K S C, K B S C and H G S C,
  counting the current group. An extra 16 leaves only G H S C.
  An extra 20 leaves nothing. A suffix confined to 29 cannot
  undo A4. One confined to 20 spends at least 20 d.
* A forward terminal other than C costs two d or more. With 12
  header bits remaining it cannot be C. With 24 remaining from
  a Byte label, the only way to include another native word is
  B K B, again ending off C.

## Replay

Run `python3 short_labels.py`, `python3 hs_price.py` and
`python3 expanded_prices.py --case M 545 --tight --rows 29 37` after
[setup](README.md). The flag is `-DQR_FIVE116`. See
`out/replay-orders116.txt`. Examples below count queue visits
before the optional [join-dependent test](NOJOIN38.md).

| Tight input | Forward visits | Reverse visits |
|---|---:|---:|
| M 545 pattern 29 | 395,249 | 0 |
| M 545 pattern 30 | 125,409 | 0 |
| M 545 pattern 31 | 9,252 | 0 |
| Q 445 pattern 44 | 124,873 | 75 |
| M 545 pattern 37 | 395,246 | 2,494,423 |

Before the short-change cuts, pattern 44 used 90,072,311
forward and 113,311 reverse visits. Pattern 37 used 5,853,091
and 15,155,238. These individual exclusions do not establish
a new general price floor.
