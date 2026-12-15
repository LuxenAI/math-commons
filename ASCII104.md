# The first high byte in a full 104-bit forward interval

Use the [paired QR Model 2 comparison](README.md) and fix the text,
complete raw bytes and correction level within each pair. Suppose the
base first fits version 10. Consider the [forward positive interval](PRESSURE.md)
containing a shared Hanzi dot. Retain all 104 opening bits, with
zero excess t in non-ASCII Byte words. Let h count expanded native
cells, b count non-ASCII Byte words and a count ASCII characters.
Assume that at most 16 bits remain after paying 104 + 13h + 8b.

Here are two necessary conditions. Historical priority is unverified.

* At a return to alignment on a final Byte word, the middle base
  price Z satisfies **Z ≥ 8N + 32R − 5U − 4K** under the declaration
  test below. In particular no opening allowance for an implicit
  prefix is needed.
* With native Kanji before the marked S and exactly 52 opening bits
  spent on arrival at Kanji, **h ≥ 24, b+a ≥ 33 or d ≥ 8**, where
  d is total strict excess outside eligible native words.

Use the [endpoint code](ascii104.inc) via QR_ASCII104 with
[the interval traversal](narrow_l.cpp). At flag 1 with 104 bits the
[profile grouping](additional.py) and [dominance check](narrow_l.py)
preserve h, b and t. The target price Y is fixed by the driver.
Numeric and Alphanumeric segments cost at least 18 bits. Thus all
ASCII belongs to Byte mode, and the exact count a is
(Y−104−13h−8b)/8. The implementation checks the equality and
0 ≤ a ≤ 2. The tested prices are 448 at Q, 549 at M and 661 at L.

## Why the first high word forces a declaration

Write H for ordinary Hanzi on 29, K for Kanji on 20 when naming a
mode, S for shared Hanzi on 30 and C for a declared single-byte page.
The [full label check](QUEUE_WORDS.md) forces H or S first. Any
omitted native words are in the initial H or S segment.

Write q for unmatched expanded bytes. The next strict and expanded
spellings x and y leave r satisfying q y = x r. At a first departure
from zero the positive possibilities are exactly the following.

| Opening | Strict x | Expanded y | Strict Byte assignment |
|---|---|---|---:|
| H | A1 | A1 A6 | 21 |
| H or S | A1 | A1 AE | 9 |
| H or S | A1 | A1 B1 | 15 |

As in [the aligned-end calculation](FORWARD_GUARD.md), a negative
departure leaves 82, which the next native cell cannot consume.
A native step changes the lead by at most one. The entire inverse
closure of the empty queue through H and S has only D1 and E4 as
positive predecessors. None of the three positive departures can
return to zero before the retained interval. Therefore the omitted
initial words align one by one. Each has strict length two, an
assignment on 29 and no matching Kanji spelling.

Let N = 2h+b+a. For the chosen middle-optimal strict plan let R
be the minimum number of Byte assignment runs after dropping ASCII.
Let U be the number of strict words eligible for native mode and K
the number of these eligible for Kanji. Test

    8N + 12(h+b+a) + h < x₀,

where x₀ is one above the narrow version 9 capacity. A wholly
implicit plan could keep its segment boundaries and guesses at
narrow widths. Charge eight bits per byte and one 12-bit header
per scalar. This covers every mode except a possible extra bit per
singleton Hanzi. There are at most h such cells because total excess
over one byte per scalar is h. This copy would violate x₀. The
chosen plan therefore declares.

In the [encoder grammar](optimize.py) the only implicit Byte prefix
before a declaration uses Latin-1. Its native modes also require a
declaration before a later switch. Neither a two-byte aligned
initial cell nor any of the A1 departures can use that prefix.
Consequently every non-ASCII scalar lies under a declaration.
Grouping non-ASCII words according to the most recent declaration
gives a valid Byte assignment partition since native words admit
their own page in Byte mode. The number of declarations is at
least R. So is the number of Byte and native segments combined.

## Counting the middle price

Each declaration costs 12. Take a further 20 per Byte or native
segment and eight per byte. In a Kanji segment of length j the
saving relative to this charge is 6+3j ≤ 9j. In Hanzi it is
2+3j ≤ 5j. Any Numeric or Alphanumeric segments of the base cover
at most two ASCII characters altogether and cost at least eight per
character at middle widths. Therefore

    Z ≥ 8N + 32R − 5(U−K) − 9K.

At a precise aligned terminal the checker uses R ≥ h+b−u where u
is the allowed number of joins. For retained strict excess d,
U ≤ h−d. Each omitted initial native cell has no Kanji eligibility.
After alignment the remaining expanded Byte words are singletons,
so each strict word matches its singleton and contributes no K.
Thus the retained K count, including the closing word, is enough.

The check is restricted to the precise pass. That pass separates the
initial assignment, matches Byte and Kanji counts for cache dominance
and retains the smaller d. Decreasing d only lowers the test's
right-hand side. No other page or reversed arrival is discarded.

## Kanji before the dot

The [52-bit label check](QUEUE_WORDS.md) gives H K S C or S K S C
when the 52-bit prefix ends on K before the marked S. The apparent
ending on 20 alone is excluded through seven d by the
[Shift JIS bound](SHIFT_EXIT.md). The initial S departure is also
a legal H departure. All three initial segments are native. Since
the opening price is fully retained and the ASCII can occur only
in Byte mode, the first possible ASCII rotation is in the final C.

The [HKS32 proof](HKS32.md) already admits this case if b+a ≤ 32.
Its forward native search is unchanged. The exact C searches allow
low rotations with prices at most eight per character and total
allowance 256. Even when all ASCII is retained this covers the tail.
The C entrance is still a suffix of the native pairs. Thus the
forward and reverse halves of that proof apply without relaxing any
native transition.

## A contact at the 10-Q boundary

Row 441 at Y = 448 admits an apparent solution before the endpoint
test. It retains 15 of 16 native cells, all 16 high Byte words,
four joins, d = 6 and K = 0. Add one aligned initial Hanzi cell and
one final ASCII exclamation mark. The resulting full expanded plan is

| Page | Mode | Hex payload |
|---:|---|---|
| 29 | Hanzi | D6D0 A1B1 B1B1 A1C0 A1C0 A1B1 C0A1 A1C0 C0A1 A1AE C0C0 A1B1 A1AE C0C0 A1B1 |
| 4 | Byte | B7 AE A1 C0 A7 |
| 30 | Hanzi | A1A4 |
| 22 | Byte | A1 B1 C0 88 A7 D0 88 A7 A3 C2 A0 21 |

With N = 49, R ≥ 28 and U ≤ 10 the middle price is at least
392+896−50 = **1,238 bits**, six above version 10-Q capacity.
The strict minima are 1,059 at narrow widths and 1,247 at middle
widths. The independent [disjoint cuts](cuts.py) certify 1,059
and at least 1,242. The expanded optimum is exactly 448 by cuts
and [projection](PROJECTION.md). Both readers check the [11-Q
base](out/ascii104/base.png) and [5-Q expanded symbol](out/ascii104/expanded.png).

For row 394 at 549-M the same calculation with h = 17, b = 27,
a = 1, u = 3 and d = 6 gives Z ≥ 1,753−4K. At most 1,728 bits
fit, so K must be at least seven.

## Replay

Run `PYTHONPATH=.deps:. python3 -B ascii104.py` after the
[HKS32 replay](HKS32.md). The [driver](ascii104.py) checks the
word inventory, alignment and costs, exercises the C++ guards and
reconstructs the physical pair. See the [log](out/replay-ascii104.txt).

The command `python3 expanded_prices.py --case Q 448 --tight --rows 441 441`
rechecks the former obstruction in both directions. The traversal
retries with exact counts and finishes at 569,989 forward visits
and zero reverse visits. These checks concern the stated patterns.
A floor for all orders needs the remaining rows and prefix tests.
