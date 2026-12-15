# Two-mark bounds on mixed Byte endings

Use a [positive interval](NARROW_L.md) in either scan direction.
Let D be the active declared single-byte page, q its nonempty queue,
m the remaining number of non-ASCII Byte words and d the remaining
base excess. Assume no ASCII rotations remain. The queue may still
contain low bytes from earlier assignments.

With **24 retained header bits left and d at most two**, the rest
consists of zero or more D words and one new assignment. This is
because changing from D needs a declaration and a data header.
The cheaper unmarked Latin-1 transition, available only at the
reverse end, would use just 12 bits. D itself cannot change mode
without changing assignment. The final label therefore uses a
12-bit data header. In the forward direction the same procedure
also covers **no remaining header** at any d by taking D itself
as the final page.

## Terminal prices

A singleton final page C uses the [one- and two-mark
distances](PAIR_L.md) at cost 128d + 1 per word. Include every
base spelling in scan order, including those with low bytes.
A strict crossing can only have a three-byte base word x whose
second byte is the expanded byte y. Include the two-byte prefix
of x as an extra rule at the same charge, permitting it anywhere
on C. This relaxes the crossing constraint.

For the other final pages, every shortening consumes two d by
[the terminal catalogue](LAST_GROUP.md). Hence all predecessors
on that last assignment have zero d. Try every terminal matching
y inside x at a positive offset, so the prior queue is the part
of x before y. From a known queue r, solve q+y = x+r by removing
y at the right and requiring q to be nonempty. Close the states
under these zero-d inverse steps, even allowing both modes on
one page. The complete sets in **scan order**, in hexadecimal,
are as follows.

| Direction | ECI 20 | ECI 29 | ECI 26 or 28 |
|---|---|---|---|
| Forward | EF, EF BD, BD EF, F1 | E4 | none |
| Reverse | AF, BD | 82 | none |

Missing UTF-8 identities cost at least one d, so they cannot
extend a zero-d closure. Give each queue in the table a price
of 256. This charges the two d while allowing every word on
the last assignment free of the word count, including Kanji.

## Before changing assignment

For each marked letter, internal adjacent pair or pair across
the two ends, take the minimum terminal price across final
pages. This allows separate choices of page for different
marks. Use those prices as the starting values for the D
distances. A switch has zero cost in this calculation. A D
step touching a mark transfers it to y. One touching both
marks merges them. As in [the earlier two-page test](SPAN35.md),
a step touching neither mark may be ignored.

A queue of length one must cover its letter's distance. A
longer queue must cover each internal pair and the pair
from the last letter to the first. The available budget is
128d + m. Each check is necessary. The test makes no claim
that a surviving queue is feasible.

## Replay

After [setup](README.md) run `python3 two_end.py` with assertions
enabled. The [checker](two_end.py) rebuilds the terminal catalogue,
computes singleton prices independently in Python and checks the
C++ switch and step inequalities for every neighbour from 00 to FF.
The [replay](out/replay-two-end.txt) covers 4,990,464 entries per
direction, including the tables before the switch. Enable the
traversal with `-DQR_TWOEND` alongside `-DQR_SPAN35`.
