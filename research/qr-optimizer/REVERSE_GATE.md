# Reverse cut with zero d, no saved openings and no ASCII

Use the declared incompatible grammar of NARROW_L.md. Retain the
positive interval in reverse order. Let its retained headers cost at
most 120 bits. Assume d = u = a = 0 and h+t ≤ 13 in the retained interval.
The reverse interval is impossible.

Every non-ASCII base word has length at most two. A terminal must use
one expanded byte and two base bytes, with no strict crossing. In
physical order this requires y to be the first byte of x. The
catalogue gives only declared C pages 9, 15 and 21, leaving respectively
AE, B1 and A6 in hexadecimal. An unmarked Latin-1 ending cannot supply
such a terminal at d = 0.

The reverse start uses UTF-8. The assignments 26, 30 (shared Hanzi S)
and C cost 76 bits already. Two more declarations would cost at least 48 additional bits. Only one more assignment
fits. Between S and C the only possibilities are no other page or a
single D. The test allows every explicit Byte assignment D, including
the corresponding native words on 20 and 29. A second shared group
alone would cost another 28 bits with a declaration, and on page 30
only S is allowed.

Read from that terminal in physical order. The base has a positive
lead q and the next step matches q+x = y+r. In reverse order the expanded
lead starts at zero or below. It increases by at most the excess
expanded bytes above one per scalar. This bounds every retained
length |q| by h+t ≤ 13. Every consecutive pair of base assignment masks is disjoint.
Otherwise one common assignment on this pair saves an opening,
contradicting u = 0. At entry to S the pending q must contain A1 A4
as a contiguous substring. Indeed the reverse dot leaves A4 A1,
and neither byte can be touched in further reverse S steps by
pair_l.reverse_seed. Reversing the residual gives the claimed order.

Close the finite set of (q,last mask) under C and then D. There is
no bound on the number of scalar steps. On a single-byte page y
is a prefix of q. On page 20, 26, 28 or 29 the catalogue gives
|x| ≤ |y| at d = 0. If y is longer than q then |r| < |x| ≤ 2 and the
queue cannot regain the length needed for the dot while on D.
Consequently only y-prefix steps need be considered. To skip an
impossible D, start with all bytes in the C residuals and repeatedly
add the bytes of x whenever every byte of y is present. A missing
A1 or A4 rules out this D.

The checker in `reverse_gate.py` reaches 1, 73,607 and 2 states
on the three C pages. Seven D closures remain after the letter test.
None reaches the required substring. This includes the reverse Q432
row with h = 4, t = 9, independent of the allowed Kanji count.


## New exclusions at M and Q

Run `python3 reverse_gate.py` and `python3 expanded_prices.py` after
the [previous tests](README.md). At Q the replay also applies the
[Shift JIS word count](EXPANDED_PRICES.md) to the 76-bit cases
at 432 and higher. As before, this requires 4 ≤ h ≤ 31 and at most
two ASCII characters. For example with b=26, t=12, u=1 and d=4,
a Shift JIS exit must spend at least eight extra bytes. At most
five extra bytes and joins together remain for the initial Byte
and shared Hanzi prefix, which needs more than ten. This forces
a single-byte exit. Each pattern is checked in both directions.

| Price excluded | Profiles | Header patterns | GB tests | New lower bound |
|---|---:|---:|---:|---:|
| 432-Q | 2,814 | 359 | 23 | 433 |
| 534-M | 3,050 | 246 | 45 | 535 |

At 432-Q the earlier reverse search visited 647,809,848 states
on one 100-bit pattern with h=4, t=9, 26 Byte words and a two-Kanji
limit. The closure covers that entire pattern independently.
The best [examples](VER10.md) remain 463 and 554 bits respectively.
