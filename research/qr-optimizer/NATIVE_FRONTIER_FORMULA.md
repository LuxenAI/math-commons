# A direct bit floor at a character limit

[Formula checker](native_frontier_formula.py) · [845 endpoints](out/native-frontier-bounds.csv)

A single evaluation at a character limit gives the same lower
endpoints as both [integer sweeps](NATIVE_FRONTIER_COUNTS.md) on
this table. No segment counts, declarations or shorter inputs need
to be enumerated for a price query. This agreement is checked on the
table. The formula may give a looser bound for other parameters.

Use the [same native contract](NATIVE_RECORDS.md). Each pair compares
the same Unicode text, C++ bytes and error correction level on one
Model 2 symbol with explicit ECI. Use the 13,977 eligible cells, the
pinned readers and prices before padding. Let v be the aligned
version, u its minimum attainable competing version and N the cell
limit, with 10 ≤ u < v ≤ 40 and N ≤ 887. Set x one bit above the
capacity at v − 1.

## Three width cases

First take an actual length n. A strict improvement over the
[lead-three frontier](NATIVE_FRONTIER.md) must have B = 25n + M − P
at least the certified cutoff. That is 2,150 by the [disk-backed
search](NATIVE_DISK.md). The worked numbers below use the earlier
2,074 of the [coverage proof](NATIVE_GAIN.md) and remain valid bounds. Here P and
M are the aligned and competing middle prices. Write Z and Y for
their wide prices. P, M and B have the parity of n. Z and Y are n
modulo four. Round the B cutoff up to the parity of n to get g.

* At v ≤ 27 require x ≤ 43n − 270 by the [deficit](NATIVE_DEFICIT.md).
  Round x up to the parity of n to get p. Then M ≥ p + g − 25n.
  Since P = 13n + 30r − 4k with r ≥ 3 segments and k ≥ 1 Kanji run,
  Z = P + 2r is at least z₀ = x + 2 max(3, ⌈(x − 13n + 4)/30⌉).
* At v ≥ 28 take z₀ = x and round x up to n modulo four to get z.
  Require z ≤ 45n − 276 by the wide deficit. For u ≤ 26 the
  [Kanji credit identity](NATIVE_KANJI_CREDIT.md) gives
  112M ≥ 105z + 110g + 2,946 − 2,709n. Divide by 112 and round up
  to the parity of n.
* At u ≥ 27 keep z₀, z and the wide deficit test from the second case.
  If s is the competing segment count, a the extra Kanji segments and
  h the boundaries with unchanged assignment, Y − Z = 32(s − r) − 4a − 12h.
  Since M − P = Y − Z − 2(s − r), eliminating s − r gives

      16(B − 25n) = 15(Y − Z) − 4a − 12h.

  The [forced ending](NATIVE_RUN_FLOOR.md) gives h ≥ 1, and a ≥ 0.
  Therefore Y ≥ z + (16(g − 25n) + 12)/15. Round up to n modulo four.

In every case 5M − 2Z ≥ 7,482 by [coverage](NATIVE_FLAG.md).
Take the maximum of the applicable price floor and ⌈(7,482 + 2z₀)/5⌉.
This is valid for Y as well since Y ≥ M.

It suffices to evaluate at n = N. When n increases by one, p, g and z
can each increase by at most one. Both deficit tests relax and z₀
never increases. The first price expression decreases by at least
23. Before rounding, the second decreases by at least
(2,709 − 105 − 110)/112, the third by at least (16 × 24)/15 − 1.
The final rounding adds less than four in any case.

Cap the result at the exhibited price and take the maximum with
the [unrestricted minimum without a length limit](NATIVE_RECORDS.md).
For a shortest-length question, find the first limit passing both the
deficit and price tests or use the attained length if it comes first.

## Inverting the price test with one rounding check

For a bit budget y the first cell limit passing the test also has a
direct expression. Use the cutoff G before adjusting parity. Start with
a lower bound of 67 by the [minimum shift proof](NATIVE_MINIMUM.md).
Take the maximum with every applicable ceiling below.

* If v ≤ 27, set t = ⌊(5y − 7,482 − 2x)/4⌋. The D test requires
  t ≥ 3 and n ≥ ⌈(x + 4 − 30t)/13⌉. Also require
  n ≥ ⌈(x + 270)/43⌉ and n ≥ ⌈(x + G − y)/25⌉.
* If v ≥ 28, require 5y ≥ 7,482 + 2x and n ≥ ⌈(x + 276)/45⌉.
  At u ≤ 26 include ⌈(105x + 110G + 2,946 − 112y)/2,709⌉.
  At u ≥ 27 include ⌈(16G + 12 + 15(x − y))/400⌉.

Failure of a condition independent of n excludes the whole range.
Otherwise let n₀ be the maximum above. Evaluate the original test once
at n₀. If it fails, use n₀ + 1. Discard values above 887. The result
is the first surviving limit for this relaxation. Cap the length bound
at the attained length as before.

To see why a single extra cell suffices, first ignore congruences.
The displayed ceilings are exactly the rearranged inequalities.
For any n, congruences increase x or G by at most one for parity
and x by at most three modulo four. They can lower the allowed y by
at most one or three respectively. In the first case a 25-unit
increase covers at most two units of rounding. For the wide deficit
45 covers at most three. For the other two cases 2,709 covers at
most 105 × 3 + 110 + 112 = 537, and 400 covers at most
16 + 15 × 6 = 106. The D test was already exact before rounding.

The extra cell is necessary at 14-M → 13-M. With 2,672 bits the
unrounded test allows 83 cells. At 83 the price floor is 2,673 bits.
The 84-cell example fits, proving the minimum.

## Two wide destinations

At 40-M → 27-M with 412 cells x = 17,729, z = 17,732 and g = 2,074.
The third case requires at least 8,960 bits after rounding, matching
the exhibited price. At 40-Q → 28-Q with 296 cells x = 12,657 and
z = 12,660. The floor is 6,980 bits against a capacity of 6,968.
Thus the 297-cell example is shortest even with unlimited reader lead.

Historical priority is unverified. After reproducing the
[table](NATIVE_FRONTIER_COUNTS.md), check every endpoint with

    PYTHONPATH=.deps:. python3 -B native_frontier_formula.py
