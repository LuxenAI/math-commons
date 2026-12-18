# How early can the shared middle dot occur?

In a forward positive interval, use expanded non-ASCII words on 29
(ordinary Hanzi H or Byte G) and 30 (shared Hanzi S) through the
marked middle dot. Allow arbitrary switches and ignore joins.
If the base excess d through that dot is zero, **the marked word
must be at least the 35th non-ASCII word**. The statement is a
necessary condition. Attainment and priority are open.

Here d counts the bytes of each base spelling x beyond the first,
discounting one for a strict native pair. The expanded spelling y
has two high bytes. A step starting a positive interval must gain
a byte. It therefore starts aligned with a singleton x equal to
the first byte of y. A strict crossing would need a gain of at
least two. The three possible residual bytes are A6, AE and B1.

## A bound on when a newly emitted byte can be used

The residual q is the excess of the expanded string over the base
string in scan order. Each step satisfies q+y = x+r with r nonempty.
Only high bytes can occur in q, so no first ASCII rotation can
occur. Under d = 0, x has at most two bytes and the dot requires
the singleton B7. The alternate pair A1 50 has a low byte and C2 B7
would spend a unit. The actual transition test permits a two-byte
x to borrow from its own y when q has length one.

Let L include all remaining steps through the dot. First check
whether B7 can begin a word within the known q in fewer than L
preceding steps. Otherwise parse through the end of q, allowing
the last x to overhang by one byte without checking that byte.
Suppose this takes D steps. If the B7 that will be consumed was
emitted at zero-based step i of this parse, at least 2i output
bytes precede it. At most one has been consumed by the overhang.
It takes at least i further steps to pass them because each x
uses at most two bytes. If B7 first comes from a later emission,
use i ≥ D.

Compute two separate minima over the prefix parses. Let A be the
least D and B the earliest index emitting B7, or infinity if none.
A successful continuation requires

    A + min(A, B) < L.

The minima may come from different parses. This only weakens the
test. The strict inequality leaves one step to consume B7. A
breadth-first search keeps the first visit to each surviving q
since later visits have fewer steps left and no additional moves.
There are 3,008,275 distinct retained queues. At depth 25 only
ten new ones remain and at depth 26 none remain.

## Two applications to short layouts

Use the [endpoint enumeration](short_labels.py) including
crossings. In the following tests assume h+t ≤ 34. The number of
non-ASCII words on 29 and 30 is bounded by h+t since each G uses
one excess Byte byte.

* With 92 retained header bits, fewer than 87 Byte words and d ≤ 3,
  the [exit tests](ROUND_PRICE.md) and [page 20 test](SHIFT_EXIT.md)
  leave G H S C and H G S C. The direct single-byte exit C needs
  three d. This leaves zero for the dot. At 120 bits with d ≤ 1,
  every [possible opening](OPENING120.md) uses 29 and 30 through
  the dot and every terminal spends at least one d.
* With 116 bits, d ≤ 1, t ≤ 2 and fewer than 87 Byte words,
  C must be the terminal and cannot directly follow S. The 20
  possible compressed orders each have a single S. In 16 orders
  the part before S uses only H and G. Four remain, namely F S G H C,
  F S H G C, T S G H C and T S H G C. F and T are Byte on 26 and
  28. They consume one excess Byte byte each time they occur, and
  so does G. This fixes both excess units and all header prices at
  the changes.

In the tight 657-L search, pattern 19 has 116 header bits, 13–17
native cells, 38 Byte words, two excess Byte bytes, two joins and
one d. The forward traversal fell from 181,169,167 to 3,457 visits
using the four orders. Reverse visits remained at 1,682,161.

After [setup](README.md) run `python3 mark_reach.py`,
`python3 short_labels.py` and `python3 opening120.py`.
See `out/replay-mark-reach.txt`, `out/replay-labels34.txt`
and `out/replay-opening120.txt`. The traversal uses
`-DQR_MARK34 -DQR_OPENING120`.
