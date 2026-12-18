# The cheapest possible shift in a declared QR symbol

A shift requires at least **2,200 unpadded bits** in an actual symbol.
Even one shift is impossible in 10-L, which has 2,192 data bits.
The first possible versions are [11-L](out/native-absolute/68-L.png),
[12-M](out/native-absolute/68-M.png), [15-Q](out/native-absolute/68-Q.png)
and [17-H](out/native-absolute/68-H.png). Each link is a rendering
of the same 68-cell input. These are feasibility results. On this
input staying aligned is cheaper. The [first version savings](NATIVE_RECORDS.md)
occur later.

## Conditions and witnesses

Use the [two-reader declared model](NATIVE_EXACT.md) on the 13,977
native cells with aligned spellings. Fix the Unicode string, raw C++
bytes and correction level within each comparison. The readers are
zxing-cpp 2.3.0 Plain and @zxing/library 0.23.0. Both plans declare
character sets. A shift begins at the first departure from a common
boundary and includes the first complete return. There is no limit
on how many completed characters one reader can get ahead.

Unpadded prices below use the indicated count widths even when the
symbol would lack capacity. Each row has a different input. The
three entries in each triple use versions 1–9, 10–26 and 27–40.

| Text and raw bytes | Segments | ECI declarations | Shifted prices | Best aligned prices |
|---|---:|---:|---|---|
| [67 cells](out/native-absolute/67.txt) | 49 | 43 | **2,103** / 2,201 / 2,299 | 1,620 / 1,685 / 1,743 |
| [68 cells](out/native-absolute/68.txt) | 48 | 43 | 2,104 / **2,200** / **2,296** | 1,633 / 1,698 / 1,756 |

The bold entries are exact minima over shifts across all eligible
inputs at the given widths. Only 1,856 bits fit in the largest
narrow symbol. Both witnesses render at 12-M, including the
[67-cell example](out/native-absolute/67-M.png) at its middle price.
The five images pass the pinned readers. Compatibility with other
readers and historical priority are open.

## A single search for all three minima

Merge adjacent cells with identical effective assignment and native
mode. By [native normalization](NATIVE_RESIDUE.md), compatible Byte
segments offer just one possible saving, one bit on a single Hanzi
cell on assignment 29 at narrow widths. For a lower bound Z grant
that discount to **every** such Hanzi segment regardless of length.
Charge 13 bits per cell, 12 for the first assignment and each change,
and headers of 12 for Kanji, 15 for Hanzi on 29 and 16 for other
Hanzi. Further splits cannot lower this relaxed price. For b = 0, 1,
2 the true cost of a given shift with s canonical segments is at
least Z + 2bs. The opener on assignment 15 and closer on 26 prevent
sharing declarations or segments with adjacent shifts or aligned
pieces. A symbol containing a shift pays at least its isolated cost.

The [run bound](NATIVE_RUN_FLOOR.md) gives s ≥ 32. To tie or beat
any bold price we therefore need

    Z ≤ max(2,103, 2,200 − 64, 2,296 − 128) = 2,168.

Test a [set of 114 residuals](native_absolute_states.txt) using the
[history bit](NATIVE_COVER.md) on the full transition graph. Each
residual consists of an unfinished UTF-8 prefix and an ordered queue
of completed scalars. The candidate set has at most two queued
characters. The search may leave the set and must remember doing so.

The opener costs 41. At a split take F = Z(prefix) − 41 and
G = Z(suffix) + 13, pricing each piece separately. Joining rebates
J bits, with 0 ≤ J ≤ 28. Equal assignments save 12 and equal modes
on that assignment also save a header. The exact total is
F + G + 28 − J. Both directions charge at least 13 per added cell.
The [integer adjustment](NATIVE_ABSOLUTE_BIAS.md) B changes by at
most 13 upwards on a forward step. Thus G + B cannot decrease on
reverse extension. Clip B to ±455 and retain F < 859 + B on the
forward side and G < 1,310 − B on the reverse side. Both roots fit.
At the first forward exit of a shift below 2,169 the suffix must
pass the reverse test, including every shorter suffix.

The [replay](out/replay-native-absolute.txt) gives 26,196,522 forward
and 25,565,794 reverse labels, reaching ten queued characters in
each direction. None of 27,429,439 long crossing fingerprints
matches. A collision could only reject disjointness. Of 18 exact
short comparisons, six joined below 2,169. Every one of those had
both histories unmarked. Consequently every qualifying shift stays
inside the proposed set.

Rebuild all 276 labelled edges within the set. For exact narrow
pricing remember whether the preceding singleton rebate must be
repaid on continuation. The [solver](native_absolute.py) computes
shortest distances in both directions and checks all edge inequalities
on 349 narrow states and 277 each for the other two widths. All
edge costs are positive. Counting paths along tight edges gives
one minimum walk for each width in this canonical labelled graph.
The check makes no claim of uniqueness of physical QR images.

## Replay

Use [the pinned setup](CORE_ORDER.md#replay) and C++17. The optional
smaller search alone excludes all narrow symbols.

    PYTHONPATH=.deps:. python3 -B native_run_floor.py
    PYTHONPATH=.deps:. python3 -B native_absolute.py --small
    PYTHONPATH=.deps:. python3 -B native_absolute.py
    PYTHONPATH=.deps:. python3 -B -m unittest test_native_absolute
