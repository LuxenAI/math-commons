# First version savings at all four correction levels

Use the [native comparison with a four-character lead](NATIVE_FOUR_SHORT.md).
The shortest input allowing a smaller version at L has 82 cells.
The other minima also stay unchanged when the lead cap rises from
three to four.

| Level | First saving in cells | Raw bytes | Version change |
|---|---:|---:|---:|
| L | 82 | 164 | 12 → 11 |
| M | 84 | 168 | 14 → 13 |
| Q | 83 | 166 | 17 → 16 |
| H | 84 | 168 | 19 → 18 |

The [three-character witnesses](NATIVE_SHORT.md) supply all four
upper bounds. It remains to exclude shorter inputs using a shift
that actually reaches four.

## Two extra cells of search

The [product search](native_four_short.cpp) follows the earlier Cartesian
queue rules with depths 36 and 46 after the opener. For a shift of
81 to 83 cells, take the cut exactly 36 transitions after the opener.
There are 44 to 46 transitions left. At each matching queue and
UTF-8 prefix require that at least one side has reached four.
The search also checks that every match has summed depth at least
80, reproving the 81-cell minimum including the opener.

Trace concrete neighbors away from each meeting, assigning layer
zero to the queue just after the opener. For a prefix ending at
layer j ≤ 36 use a depth budget d = j in the forward products.
For a suffix beginning at layer j ≥ 36 use d = 82 − j in the reverse
products. Retain a candidate if a product for the corresponding
queue and prefix is available at any depth from max(0,d−2) to d.

To see coverage, follow a genuine path of at most 83 cells reaching
four. At each step a product with the true flag covers the state at
some depth at most d, even if an earlier product suppressed a later
one. A matching product of that flag at depth less than d−2 could
replace the corresponding side and give a peak-four shift with fewer
than 81 cells. This contradicts the lower bound. During traceback
the search may ignore the flag, which can only add candidates.

The [price check](native_four83.py) restores all original labelled
edges between consecutive layers and explicitly records whether
the path reached four. It counts paths at each length and maximizes
aligned minus shifted cost using the [same price state](NATIVE_LIMIT.md).
Only complete paths with a true flag contribute. This last check
also removes any spurious combinations introduced by traceback.

## Results

The exact products give thirteen distinct meeting queues and prefixes.
Twelve have four pending characters. One has three. Reconstructing the
paths uses 769 layer-state pairs and 1,197 labelled edges.

| Cells | State paths | Labelled paths | Best gain at 1–9 | At 10–26 | At 27–40 |
|---|---:|---:|---:|---:|---:|
| 81 | 3,150 | 162,162 | −639 | −686 | −740 |
| 82 | 66,675 | 5,983,848 | −611 | −656 | −708 |
| 83 | 905,660 | 130,766,508 | −428 | −454 | −492 |

A shortest counterexample for M or H would use at most 83 cells,
and one for Q would use at most 82. It cannot contain two shifts
because every shift with peak at most four has at least 67 cells.
In every width band a shift reaching four at those lengths costs
more than aligning the same interval. The neighboring aligned
stretches cannot rescue it. They cannot share declarations with
the opening 15 or closing 26, whereas independent aligned plans
can always be concatenated. Thus any shorter improvement would
already occur under the cap of three, contrary to the
[three-character proof](NATIVE_SHORT.md).

Run with the [pinned dependencies](CORE_ORDER.md#replay) and C++17.

    PYTHONPATH=.deps:. python3 -B native_four83.py

The [replay](out/replay-native-four83.txt) records products, meetings,
path counts and gains.
