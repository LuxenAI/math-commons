# First bit price that saves a QR version

Compare the [paired declared grammar](PAIRED.md) with the previous
expanded optimizer at a fixed correction level. Each comparison
preserves the Unicode text in both pinned readers and every raw byte
in C++. Among all successful Model 2 plans in this model that save
at least one version, the least unpadded paired prices are

| Level | Minimum T | Expanded → paired versions | Expanded bits | Scalars | Bytes |
|---|---:|---:|---:|---:|---:|
| L | **1442** | 9 → 8 | 1553 | 46 | 88 |
| M | **1388** | 10 → 9 | 1612 | 44 | 84 |
| Q | **1559** | 13 → 12 | 1649 | 45 | 85 |
| H | **1515** | 15 → 14 | 1577 | 44 | 84 |

These synthetic witnesses give first prices over inputs. The
[bit-saving threshold](EARLIEST.md) can be smaller, since a price
improvement may leave the version unchanged. This proof allows all
paired lead changes and uses the same assumptions as the
[multiple-lead search](MULTI_LEAD.md). Historical priority is unverified.

## Which capacity matters?

Let v be the destination in the table. No smaller destination wins
by the earlier [onset proof](EARLIEST.md). Every plan costing less
than T in a larger version would also fit v after narrowing count
fields. Below 1,559 bits, even a segment using the entire stream
has fewer than 256 Byte bytes or native cells, 512 Alphanumeric
characters or 1,024 digits. The prices cannot increase on narrowing.

It suffices to bound the expanded price at v for every paired plan
with price below T. Write K for this version's capacity. A plan
without any divergent interval copies directly. Two intervals
already exceed the ceiling by the [standalone minimum](QUEUE_MEET.md).
They cannot share their opening declarations, since one ends on 26
and the next begins on 15. We first exclude even a single interval
that reaches a completed lead of two.

## Longer queues

Use the [ordered-queue enumeration](MULTI_LEAD.md) with a potential
on the current queue. For each character c, take f(c) from
[the table](lead_potential.txt), with missing entries zero. The
two columns are the decimal Unicode value and the signed price.
Let P(q) be the sum over characters in q. When the next word consumes
c and appends s and t, allowing any to be absent, add

    f(s) + f(t) − f(c)

to its body charge in **both** traversal directions. The cumulative
changes are +P at a forward cut and −P at a reverse cut, so they
cancel. Add f(±) to the first word and subtract f(豈) or f(姣) from
the terminal triple. A copy rotation has change zero. The table was
fitted to increase charges on common forward and reverse queues,
subject to nonnegative charges. Its derivation is unnecessary for
verification. The [C++ replay](multi_lead.cpp) checks every adjusted
charge, including the empty-queue transitions. The usual dominance
test remains valid because the potential depends only on the queue.

| Versions | Forward F | Reverse B | Duplicate allowance D | Excluded through |
|---|---:|---:|---:|---:|
| 1–9 | 665 | 818 | 28 | 1456 |
| 10–26 | 676 | 913 | 32 | 1558 |

These budgets use **one extra forward word**. In the real interval,
take the first word, walking backwards from the terminal triple,
whose inclusion takes the standalone adjusted suffix price above B.
If there is no crossing before the initial word, the two searches
meet immediately after that initial word. Otherwise the adjusted
suffix including the crossing costs at least B + 1. Cutting just
before it duplicates at most one declaration and the largest data
header. When a packed segment splits, its rounding may cost an extra
bit, but its smaller header leaves room for this inside D. The
unfinished C++ prefix at the cut is retained. Thus for a total
price at most F + B + 1 − D the prefix before the crossing costs at
most F.

The forward search reaches that prefix or a dominating label. Its
next word reaches a key in the reverse search, possibly above the
forward budget. The checker probes *all* such extra keys against
the full reverse table. A skipped singleton copy has identical
keys on both sides. At least one side has reached two characters,
including when the crossing itself reaches two. The search checks
the whole isolated charge, including synthetic copies, and bounds
each excess above F by that charge. The upper charges are 101 and
109 bits respectively, including up to 32 body bits for a Byte
word and a full declaration and header. Synthetic rotations cost
at most 16 body bits and have no potential change. The extra step
must be tested even above the original unweighted peak. Neither the ordinary intersection nor
the extra keys produce any qualifying contact.

## Restoring the outside words

Use the one-lead [dynamic program](earliest_dp.py) for the remaining
divergent interval. Even admitting all native labels, it finds no
uncopyable word on a surviving path. Let y be the standalone paired
interval price, C its cheapest aligned copy and d the cost of the
remaining data. Include the first declaration of the interval in y.
Charge any duplicate declarations or openings conservatively, so
y + d ≤ T − 1. Let A(k) and G(k) be upper bounds on C and C − y
respectively for y ≤ T − 1 − k, obtained from the price frontier.

As in the [join argument](EARLIEST.md), headers cannot merge across
the ends. Each nonempty side costs at least 18 bits. A replacement
can require at most one extra declaration per side. These four cases
bound the full expanded price.

* Without outside words use A(0).
* With outside words and no declaration loss use T − 1 + G(18).
* For d ≥ 36 use T − 1 + G(36) + 24.
* Otherwise only one segment is outside. To require an extra
  declaration it must be Byte on 15 before the start or on 26 after
  the end. Neither assignment has a native identity, and a packed
  segment can defer or omit its declaration. The possible segment
  charges d below 36 are 20 or 28 at narrow widths and 28 at middle
  widths. Use A(d) + d + 12 for each.

| Level | No outside | No loss | At least 36 | One Byte segment | K |
|---|---:|---:|---:|---:|---:|
| L | 1551 | 1523 | 1547 | 1535, 1535 | 1552 |
| M | 1455 | 1445 | 1431 | 1455, 1455 | 1456 |
| Q | 1646 | 1643 | 1644 | 1643 | 1648 |
| H | 1576 | 1576 | 1558 | 1546 | 1576 |

Every upper bound is at most K. The Q witness illustrates the last
case. Its leading Æ is a Byte AF on 15. Keeping this assignment for
the following Hanzi ” saves a declaration. At version 12 the old
price exceeds capacity by exactly one bit.

## Replay

After the [onset checks](EARLIEST.md), run
`PYTHONPATH=.deps:. python3 -B first_version.py` on a little-endian
system with a C++20 compiler. The [checker](first_version.py) rebuilds
the word catalogue, runs both weighted exclusions, tests all four
upper bounds and verifies the attained prices. For each fixed input
the JavaScript search excludes implicit decoding. The first byte
cannot return the first scalar as Latin-1, forcing an initial ECI.
An unrestricted [joint pass](TRANSFER_FLOOR.md) recovers the paired
prices. The aligned [cut proofs](cuts.py) recover the previous prices.
Both readers check all eight PNGs. Inputs and segment traces are
written to `out/first-version`.
