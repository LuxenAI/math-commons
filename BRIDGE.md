# Using both sides of a change in character-count widths

See [PRESSURE.md](PRESSURE.md) for a second weighting that improves
the version 10 consequences and settles version 10-M.

Let X and Z be the minimum base prices at the version 1–9 and 10–26
widths respectively. Let Y be the narrow price of an expanded spelling
with at least one declaration and a Hanzi character outside the strict
base table. Use the exact text and concatenated bytes in README.md, with
a base spelling available. Relax count limits for these numeric prices.

**Then 22Y ≥ 8X + 40 ceil(X/8) − 6Z + 2,494.** This constant is sharp. For every
n ≥ 32 the construction in STAIRCASE.md and LONG_PRICES.md has X = 32n−8,
Z = 40n−16 and Y = 8n+113, attaining equality. This is a mathematical
price statement. The capacities of actual QR versions still apply.

The negative sign on Z matters. A small increase in the base price
across the change of widths limits how much the expanded encoding can
save. This gives stronger restrictions on base version 10, where X has
to exceed one capacity and Z has to fit the next.

## The cost of changing widths

Choose **one** base plan attaining Z. Let N be its byte length, a the
number of ASCII scalars, and U the number of two-byte base words
potentially usable in native mode. We may count all words with a
reversible assignment of 20 or 29 as eligible, even if the strict
Hanzi restriction would prevent native mode. Then

    4X − 3Z ≤ 8N + 15U + 5a.

Reprice that very plan at narrow widths. Allocate an ECI charge with
the segment it opens. There is no reason to declare on a neutral
segment. The optimizer charges a declaration only when entering an
assigned mode. Declarations cost at most 12 per opening.

* A Byte segment contributes at most 8 bits per byte, since
  4(12+12) − 3(20+12) = 0 for its overhead.
* For k Kanji the charge is at most 13k+18 ≤ 31k. For k Hanzi it
  is at most 13k+22, also ≤ 31k when k ≥ 2. A single explicit Hanzi
  with assignment 29 is available as Byte at narrow widths for 28
  instead of 29 bits before the declaration. This reduces its charge
  by four to 31. An implicit singleton has no declaration and already
  satisfies the bound.
* Numeric and Alphanumeric segments contribute their data bits plus
  8 and 7 respectively. Each is at most 13 per ASCII scalar.

Here 31 = 2×8 + 15. Any further improvement to the narrow plan only
strengthens the inequality. No agreement between the segment boundaries
of minimizing plans at the two widths has been assumed.

## A nonnegative score

Write h for expanded native cells, t for excess bytes beyond one per
non-ASCII Byte scalar, J for all expanded segment headers and declarations,
and P for the expanded data bits spent on ASCII. Thus P ≥ 3a. Put
E = N − (number of scalars) = h+t and d = E−U ≥ 0. This equality of
total excess uses the exact payload requirement. It holds even when
the two plans assign different numbers of bytes to a character.

Use the greedy base Byte cover of BOUND224.md on the chosen Z words.
Write G for its price, eight times the byte length plus 24 per run.
This is a feasible upper bound, so G ≥ 8 ceil(X/8).
Let u be the number of saved openings relative to one per non-ASCII
scalar. The same cover and the width calculation imply

    S = 4Y − G ≥ 4J + 12h + 24t + 24u + 4P − 8a
    B = 4X − 3Z − Y ≤ 18h + 15t − 15d + 13a − P − J.

Taking 5S−2B gives

    22Y − 5G − 8X + 6Z ≥ 22J + 24h + 90t + 120u + 30d + 22P − 66a.

Every term is nonnegative once the last two are combined. In particular,
d can be counted **on the base side** by charging each non-ASCII word
its own length minus one, less one more if eligible. This is important
where one side leads locally by several bytes.

Since G is a multiple of eight we can round **just the G term**
up from X in the final bound. The separate occurrence of X in B comes
from native repricing and need not be divisible by eight. For example
at L the capacity failure gives X ≥ 1,857 and G ≥ 1,864. The seven bits
of rounding are worth 35 points in the calculation.

## Exhaustion

Apply the positive-interval reduction of ONSET.md and BOUND352.md to
the required ECI 30 middle dot. Keep the score on that interval only.
ASCII can rotate the queue for free. Greedy joins on an interval
cannot exceed the savings of a full cover because the outside words
can be paid for separately. Fixed-page and terminal-label exclusions
are unchanged. The search counts narrow headers at 22 per bit, including
the 24-point body cost of the required dot.

The BRIDGE variant of sweep.cpp needs only the minimum score at each
state, with no price or residue dimension. Growth of the pending queue
costs at least 24 per new byte, and no position can improve a score
infinitely often. As soon as even the cheapest page change is too
expensive on a final single-byte page, the remaining search can use
that page's index alone. Its entire local queue is exhausted before
clearing any of its visited entries. Reprocessing a state after clearing
can only repeat work. The test admits no terminal with score ≤ 2,493
in either orientation.

## From the score to a symbol

For a base minimum version 10 at a fixed correction level write C9
and C10 for its two adjacent capacities. We have X ≥ C9+1 and Z ≤ C10.
Apply the displayed inequality to the declared incompatible case.
For an incompatible implicit plan use [the separate bound](V10_LOWER.md)
4Y−X ≥ 704. For a copyable plan the alternating-page argument of V1.md
gives X ≤ 8Y/5. The smallest of the three lower bounds is valid for
every plan. Wider expanded headers cannot decrease this price.

| Level | Previous price floor | New calculation | Stronger of the two |
|---|---:|---:|---:|
| L | 585 | 615 | **615** |
| M | 481 | 505 | **505** |
| Q | 385 | 404 | **404** |
| H | 326 | 323 | **326** |

Run `python3 v10_lower.py` and `python3 bridge.py` in the configured
lab. The latter regenerates the transition catalogue and reverse checks,
compiles the score search and checks equality on six examples. The
price floors here are lower bounds across inputs. Matching individual
examples are only claimed where explicitly indicated in VERSIONS.md.
