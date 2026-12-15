# The complete tradeoff between strict and expanded prices

Use the [fixed text and byte contract](PERIOD_STRICT.md). At a fixed
count width, require an optimal expanded spelling with an incompatible
Hanzi cell and t ≥ 1 extra Byte bytes. Let X and Y denote the strict
and expanded bit minima on its input. A pair is dominated if another
such input at the same t and width achieves both prices at most as
large, with at least one strictly smaller.

**There are exactly two undominated pairs for each t except t = 2,
where there are three.** Evaluate the formulas first, then discard
pairs exceeding the relevant capacities. If the question asks for
the minimum version, redo the calculation with the correct width
at a change of count fields.

Write P for the [least Y](PERIOD.md) and L for the [least X](PERIOD_STRICT.md).
The two endpoints in order of increasing Y are

    (P + D, P)      and      (L, P + E).

| Versions | D at t = 1 | D at t ≥ 2 | E at t = 1 | E at t = 2 | E at t ≥ 3 |
|---|---:|---:|---:|---:|---|
| 1–9 | 50 | 74 | 16 | 16 | 11 |
| 10–26 | 72 | 104 | 19 | 27 | 19 at t = 3 or t mod 3 = 1, otherwise 11 |
| 27–40 | 70 | 102 | 19 | 27 | 19 at t = 3 or t mod 3 = 1, otherwise 11 |

The following lists **all** undominated (X,Y) at t = 2.

| Versions | Smallest Y | Interior pair | Smallest X |
|---|---|---|---|
| 1–9 | (272,198) | (232,209) | (216,214) |
| 10–26 | (328,224) | (280,243) | (256,251) |
| 27–40 | (328,226) | (280,245) | (256,253) |

For instance, at versions 10–26 and t = 2, raising the allowed
expanded price from 242 to 243 lowers the necessary strict price
from 328 to 280. Raising it to 250 gives no further gain. At 251
the necessary strict price drops to 256. The fixed-width result
concerns bit budgets. A particular pair need not require version
10 to fit in an actual symbol.

## Why there are so few pairs

The [equality](PERIOD_FIT.md), [second price](PERIOD_TIER.md)
and [third price](PERIOD_JOINT.md) proofs settle the first sixteen
prices starting at P. There are only P, P + 8 and P + 11 in this
range. At P + 8 even the least X is dominated by the first endpoint.
Together with the [strict minima](PERIOD_STRICT.md) this proves
the complete narrow row and every E = 11 case.

For the two wider rows it remains to exclude intermediate
improvements at Y < P + 19, then settle t = 2 separately. Use
the full contact lists from the [strict search](period_strict.py).
These lists were generated using only the expanded score. The
strict score test came later. Thus the lists cover *every*
candidate in the required expanded price range regardless of X.

### Wider widths through P + 18

Only t = 1, t = 3 and t mod 3 = 1 remain here. In each width
there are 32 impossible crossings on page 13, 68 aligned paths
with strict core price x ≥ P(k)+D(k), and one exceptional aligned
path. There is no reverse or implicit path. The 18 spare bits
cannot open another declared group, a native extension or an
initial unmarked Latin-1 run. All aligned final pages are
single-byte. Thus any extra Byte count is in an aligned UTF-8
prefix and its strict words must agree.

With a nonempty high prefix the strict spelling needs an extra
32-bit opening beyond the data. At k = 1 this supplies the
entire increase from D(1) to D(t). At every other k, D is constant.
Using the residue inequality for the prefix gives X ≥ P(t)+D(t)
on the 68 paths. The exceptional path has k = 3, y = P(3)+11,
x = 216. At t = 3 the remaining seven bits cannot add a high
suffix. Copying the strict core would be cheaper than y. At total
residue 1, the omitted residue charge adds eight excess bits,
making Y ≥ P + 19.

### Wider widths at two extra bytes

Search each list through P + 26 with k ≤ 2. The 96 crossings on
page 13 cannot change page and cannot catch up. Every aligned
path starts on 26 and ends on a singleton page except for two
page-29 paths already at k = 2 and δ = 24. Those have neither
a spare extra byte nor enough bits for a native extension.
No new declaration fits, and even one unmarked Latin-1 byte
with its data header would cost 28 bits. Additional ASCII cannot
decrease the strict score.

At k = 1 there must be a two-byte UTF-8 word before the core,
which adds at least 48 strict bits. At k = 2 take the core strict
price alone. On 86 paths per width this already gives 328 below
δ = 19 and at least 280 thereafter. Here δ = y−P(k) cannot exceed
the total excess. The two remaining paths have k = 2.

* At δ = 19 the strict core is cheaper. There are at most seven
  remaining bits, insufficient for any additional scalar.
* At δ = 24 the strict price is 256. The expanded price appears
  to be 248 or 250, but the text is `ط·”¤§¤Гø` with bytes
  D8B7A1A4A1B1A1E8A7A4C3B8. The optimizer moves the second
  shared cell into an ordinary Hanzi segment with the next cell.
  The prices fall to 243 and 247 respectively, with t = 1.
  The proposed t = 2 spelling fails the input-optimality test.
  Its two spare bits cannot add a scalar.

This proves the intermediate exclusions. Both endpoints have
matching examples in the earlier proofs. At t = 2 the narrow
interior example is the narrow +11 construction. For the two wider
interior examples put U+07FF before the [first wide core](PERIOD_STRICT.md)
and its UTF-8 bytes before the raw payload. Enumeration of all
factorizations and whole-segment prices verifies these examples.

Run `python3 period_strict.py` and then `python3 period_trade.py`
after [setup](README.md). The [replay](out/replay-period-trade.txt)
also compares all witnesses through t = 19. The saved contact
files in the archive let the second command run independently
of regenerating the first search. Historical priority is unverified.
