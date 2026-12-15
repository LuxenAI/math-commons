# A reverse interval with an undeclared Latin-1 end

Use the [paired Model 2 grammars](README.md) with the same text,
raw bytes and correction level in each comparison. Take the positive
interval around a shared middle dot, scanned **in reverse**.
Charge its own narrow headers and declarations, including both
boundary steps. Suppose the headers total 88 bits, adjacent
strict words cannot share a Byte assignment, and d ≤ 4. Each
strict word contributes its length minus one to d, with one point
deducted for an eligible native pair.

**The interval needs at least 71 declared single-byte words and
693 unpadded bits.** This lower bound permits arbitrary numbers
of shared Hanzi and UTF-8 words. It is local to the stated
interval. Sharpness and historical priority are open.

## The physical order

By [the 88-bit classification](SHORT_LABELS.md) and
[the terminal constraint](PREFIX76.md#at-least-fourteen-words-with-the-unmarked-terminal)
the only physical order is

1. One undeclared Latin-1 word C3, with strict word C3 83.
2. Byte on a single declared assignment C among 7, 21, 22 and 23.
3. Shared Hanzi S on 30, including a middle dot.
4. Byte in UTF-8 on 26, called F.

All non-ASCII expanded words consist entirely of high bytes.
In reverse the first positive lead is high. A first ASCII step
would have to match a low byte against it. Thus there are no
ASCII rotations, and every retained strict word also consists
only of high bytes. The strict words have disjoint consecutive
assignment masks because there are no saved joins.

Read in physical order. After C3 the strict side leads by 83,
has used one d and has last mask {26}. For pending bytes q,
strict word x and expanded word y, solve q+x = y+r for the
next residual r. At C the first byte of q uniquely specifies y.
Remove it and append each affordable x.

## From C to S

At the end of C the queue must contain the contiguous pair A1 A4.
In reverse, the dot leaves A4 A1 in the lead. The only reverse
strict S word containing A4 is A4 BC EF. It cannot consume either
the A4 alone or the pair. See `pair_l.reverse_seed`.

Use the [two-mark distances](NOJOIN38.md) with only A4 A1 as an
unwrapped initial pair. The distance is a lower bound on the cost
of reaching a pair, or a single descendant after a merge, in the
reverse queue. Every C step costs 128d plus one, and unmarked
moves are free in the distance calculation. At physical C depth n
keep a queue only if its reversal has some such descendant within
128(4−d used)+70−n. At equal queue, mask and d a shorter prefix
admits every continuation of a longer one.

The search visits only the initial state on 7, 21 and 23. On
22 it retains 964,032 states including the initial one. Of these,
211,359 contain the pair. Each has spent at least three d.
This leaves at most one through S and F.

## No completion

Keep the queue, last mask, d and a phase. Read shared pairs
until the dot. Before the first dot the pending bytes must
still contain A1 A4. After the dot allow any further shared
pairs and any switch to UTF-8. Only F can end the interval.
Accept when y equals q+x or has it as a proper prefix. The
latter allows the crossing boundary.

Unlisted scalars have only their UTF-8 identity, of length at
most two given the one remaining d. Such a word cannot overlap
itself properly. Thus an unlisted word can only move a complete
two-byte prefix of q to the end. Every S and F step is
nonincreasing in queue length since a three-byte strict word
would cost two d. Mark each state once. The traversal reaches
28,894 states after the dot and 29,482 in F. None finishes.

A positive control with incoming A1 A4 E7 81 B8 E5 admits the
following physical continuation with four d already spent.

| Mode | Expanded | Strict |
|---|---|---|
| S | A1 A4 | B7 |
| F | E7 81 B8 | BE C4 |
| F | E5 B7 BE | 8B D0 |
| F | C4 8B | A5 |
| F | D0 A5 | C5 |
| F | C5 BE | BE |

This tests the exit machinery with a supplied queue, independently
of reachability from C. With 70 or fewer C words excluded, even
the shortest remaining counts cost 88 + 8(1+71+2) + 13 = 693.

Run `python3 terminal83.py` after [setup](README.md) for
[the full check](out/replay-terminal83.txt). In the version
10-M traversal the [1,230th pattern](out/replay-M546-row1230.txt)
at 546 bits has at most 40 Byte words in total, two native cells,
14 excess Byte bytes, zero joins and four d. Both directions
are now excluded before visiting any prefix. Use
`python3 expanded_prices.py --case M 546 --tight --rows 1230 1230`.
