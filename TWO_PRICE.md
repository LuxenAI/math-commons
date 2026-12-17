# The least price that removes two versions

**1,449 unpadded bits** are necessary and sufficient to drop at least
two Model 2 versions from the expanded optimizer to a declared paired
plan. The minimum is attained only at **11-M → 9-M**, on exactly
**316 distinct (Unicode text, raw bytes) inputs**. They give 158
different texts, each with two raw spellings. Every one has 46 Unicode
scalars and 87 raw bytes. The previous [minimum at fixed excess](GAP_LMQ.md)
is therefore the absolute minimum for this comparison.

| Example at M | Expanded | Declared paired | Versions |
|---|---:|---:|---:|
| [Below the threshold](out/two-price/control-paired.png) | 1,727 | 1,446 | 10 → 9 |
| [At the threshold](out/two-price/core1-paired.png) | 1,736 | 1,449 | 11 → 9 |

Each row fixes the full text, raw bytes and correction level between
encodings. The two rows use different inputs. The second grid
shrinks from [61 × 61](out/two-price/core1-previous.png) to
[53 × 53](out/two-price/core1-paired.png). The examples are synthetic.
Use the [declared grammar](PAIRED.md), [clean alphabet](GAP_SAVINGS.md)
and two pinned readers. The count concerns inputs, so several masks
or segmentations of the same input count once. [Priority](PRIOR.md)
and general scanner compatibility remain open.

## Restricting the search without a length cutoff

At a winning destination the expanded price must strictly exceed
the paired price at that width. The [onset bound](EARLIEST.md)
requires at least 1,457 bits at middle widths and 1,513 at wide
widths. Through 1,449 only narrow widths remain, with the earliest
possible destinations 8-L and 9-M. By the [multi-lead exclusion](FIRST_VERSION.md)
no completed lead of two can fit through 1,456 narrow bits. No
disagreement would give an aligned copy at the same price. Two
disagreement intervals would each need at least 1,094 bits. Thus
there is just one, with lead at most one.

Write Y for the full narrow paired price and X for the full middle
expanded price. Bounding X at 1,736 excludes L, since a narrow
copy at that price fits 9-L, with capacity 1,856. At M we need
X ≥ 1,729 to miss 10-M. The capacity of 9-M is 1,456.

## Copying the exterior

Let y be the standalone narrow interval cost and x the middle
cost of its best word-preserving declared copy. Let z be the
remaining narrow budget. Suppose the exterior has b Byte segments
and p other data segments. Its budget must cover at least
20b + 18p, even allowing free declarations. The two interval
endpoints cannot share a data opening with the exterior.

The [join argument](GAP_TWO.md) permits at most one additional
12-bit declaration on each side when copying. This requires
a dependent Byte segment, since neither assignment 15 nor 26
has a native identity and declarations on packed data can be
delayed. On the suffix, the final copied 亥 uses 29. ASCII
on 26 has the same bytes on 29, so a second credit requires
at least one non-ASCII UTF-8 word, costing at least eight
additional bits on that side. Let j be the smaller of b and
two, reduced to at most one when z < 20b + 18p + 8.

Changing widths costs eight bits per Byte opening and two per
other opening. For p = 0, round z down to a multiple of four
since Byte costs and declarations are multiples of four. The
total exterior contribution to X is bounded by

    z + 8b + 2p + 12j.

With no exterior use zero. Maximize over b and p to get E(z).

## Searching the interval and recovering equality

Use the [normalized aligned row](ONE_AREA.md) on the graph through
1,449 paired bits. At each vertex and exact paired cost keep the
greatest aligned price. All outgoing price increments depend on
that vertex alone, and paired costs strictly increase. There are
2,862 vertices, 19,905 edges, 2,263,309 visited price labels
and 319 terminal prices. At total budget T maximize x + E(T−y).

| T | Maximum upper bound on X | Pairs (y,x) able to exceed 1,728 |
|---:|---:|---|
| 1,448 | 1,727 | None |
| 1,449 | 1,736 | (1,429, 1,696) at the maximum |

For the latter row 20 exterior bits remain. Reaching 1,729
requires at least 1,689 inside and a full 40-bit exterior allowance.
Only a single Byte segment with one credited declaration suffices.
The suffix cannot earn that credit at 20 bits. A prefix on 15
must contain one non-ASCII byte, since an ASCII byte could remain
undeclared.

Some non-maximal histories might also qualify. Start at paired
price 1,429 on terminal vertices requiring x ≥ 1,689. Propagate
the required copy price backwards, subtracting the edge increment
and taking the minimum over continuations. Keep a state if its
forward maximum reaches the requirement. On the resulting 115
labels replay all histories meeting the bound, retaining different
texts and bytes. Exactly four interior inputs remain, each at
x = 1,696. All four have 45 scalars and 86 bytes.

A [second search](sharp_check.py) uses a reverse recurrence,
retains all aligned labels and independently prices individual
exterior segments. It finds the same four interiors. Each accepts
96 clean one-byte prefixes on 15. The unique aligned factorization
costs 1,736 with an initial declaration. On 17 prefixes, a valid
implicit Latin-1 segment lowers it to 1,724. Each of the other
79 gives a two-version reduction. The replay decodes all
4 × 96 × 2 = 768 symbols, including the 68 one-version controls.

## Replay

After [setup](README.md) run these commands in the lab root.

```sh
PYTHONPATH=.deps:. python3 -B two_price.py
PYTHONPATH=.deps:. python3 -B sharp_check.py
```

See the [forward replay](out/replay-two-price.txt), the [reverse
replay and winning prefix bytes](out/replay-sharp-check.txt) and
the [four examples and control](out/two-price). Both searches
use the same audited spelling graph and the earlier lead exclusion.
