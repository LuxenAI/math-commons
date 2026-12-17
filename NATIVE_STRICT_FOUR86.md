# Reaching four costs at least 345 extra bits through 86 cells

A strict first-return shift whose maximum completed lead is exactly
four costs more than aligning the same interval at every QR width
through 86 cells. The [replay](out/replay-native-strict-four86.txt)
maximizes aligned price minus competing price over the 13,976 strict
cells, preserving Unicode and prescribed bytes. Negative values are
losses in bits.

| Shift cells | Versions 1–9 | 10–26 | 27–40 |
|---:|---:|---:|---:|
| 81 | −639 | −686 | −740 |
| 82 | −611 | −656 | −708 |
| 83 | −428 | −454 | −492 |
| 84 | −400 | −424 | −460 |
| 85 | −372 | −394 | −428 |
| 86 | −345 | −364 | −396 |

Apply the [strict symbol projection](NATIVE_STRICT.md) and the
[Cartesian product search](NATIVE_FOUR_SHORT.md). After the forced
opener, split at 40 further cells with at most 45 remaining. The
forward and reverse balls contain 1,376,780 and 1,766,315 products.
Each keeps its peak-four history bit. Intersect at equal prefix and
queue length, requiring at least one side to have reached four. Every
overlap costs at least 80 cells after the opener. The 525,306,025
indexed candidates give 36 distinct meeting residuals.

Trace toward each endpoint as in the [83-cell proof](NATIVE_FOUR83.md).
At prefix layer j use budget j up to the cut. At suffix layer j use
budget 85 − j. A true partial path is represented by a product at a
depth no larger than the budget. It cannot be represented with the
same history bit more than five cells earlier, since substitution
would then give a peak-four shift shorter than 81 cells. Retaining
both histories in that six-depth window covers all possibilities.

The [driver](native_strict_four86.py) restores the strict labelled
rules over 2,760 layer-residual pairs, giving 5,010 edges. It tracks
the aligned price state, previous competing assignment and mode,
and whether the path reached four. Maximizing total gain for each
state and retaining only genuine peak-four returns gives the table.

A longer input through 86 cells cannot contain two shifts. Aligned
neighbors cannot share declarations with the opening assignment 15
or closing assignment 26. An aligned replacement can be concatenated
without penalty beyond its own cost. Thus a peak-four shift cannot
produce a smaller symbol within this input limit. The argument does
not cover shifts reaching five or more.

Run with the [pinned dependencies](CORE_ORDER.md#replay) and C++17.

    PYTHONPATH=.deps:. python3 -B native_strict_four86.py

Use `--replay` to reuse the [checked residual cover](out/native-strict-four86.txt)
and rerun path counting and pricing only.
