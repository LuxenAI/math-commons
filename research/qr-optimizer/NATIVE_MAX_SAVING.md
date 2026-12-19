# How many QR bits can reader alignment cost?

[Interactive comparison](out/native-savings.html) · [All 160 starts](out/native-max-saving.csv) · [105 positive examples](out/native-max-saving.zip) · [Smallest grids](out/native-grid-saving.csv) · [102 pairs on those grids](out/native-grid-saving.zip)

A **547-character** input fits 40-L with one bit left under cell-by-cell
alignment. Requiring agreement at the end lets it fit 26-L with 21 bits
left. This saves **12,708 unpadded bits** and 53.27% of grid area before
the quiet zone. No input in the declared model can save more bits.

| Level | Cells | Versions | Aligned bits | Optimized bits | Saved | Ceiling |
|---|---:|---|---:|---:|---:|---:|
| L | 547 | 40 → 26 | 23,647 | 10,939 | 12,708 | 12,708 |
| M | 439 | 40 → 28 | 18,667 | 9,159 | 9,508 | 9,508 |
| Q | 319 | 40 → 29 | 13,327 | 6,987 | 6,340 | 6,340 |
| H | 250 | 40 → 30 | 10,202 | 5,726 | 4,476 | 4,476 |

Use one QR Model 2 symbol, mandatory ECI and the [13,977 eligible
cells](NATIVE_EXACT.md). Each comparison fixes Unicode text,
the two raw bytes per cell and correction level. Optimize the version
and then the bits within each version separately for the two plans.
Both pinned readers must return the text and C++ must return the
bytes. Each input above is constructed. The result concerns this model
and makes no prediction for a typical URL. Historical priority is open.

## When the objectives agree

Fix the aligned start and level. Maximize the bit saving over eligible
inputs. Now require the competing plan to reach the [smallest possible
grid](NATIVE_RECORDS.md) for that start. In both problems each pair
preserves its own input. Inputs from different rows can differ.

| Start | Destination without the grid constraint | Best saving | Minimum destination | Best saving on minimum grid |
|---|---:|---:|---:|---:|
| 21-Q | 19 | 898 | 18 | 898 |
| 36-M | 25 | 7,718 | 24 | 7,268 |
| 39-L | 26 | 12,024 | 25 | 11,634 |
| 40-L | 26 | 12,708 | 26 | 12,708 |

At 21-Q the two examples each use 118 characters. Their bit counts
are 4,088 → 3,190 and 4,058 → 3,160. The second fits version 18,
whose capacity is 3,176 bits. The savings agree exactly. At 36-M
the 450-bit difference is the largest possible penalty for insisting
on the smallest grid. Comparing the upper endpoint of the first
saving to the lower endpoint of the second proves this even where
an optimum is open.

Of the 102 starts with a grid reduction, **50** can attain the two
objectives together and **52** require a tradeoff. For equality, a
witness at the minimum grid may reach the unconstrained upper bound.
Alternatively, if the start capacity minus an exhibited grid saving
fits the minimum destination, every maximizer already fits it. This
second argument covers 25-L since 10,208 − 4,446 = 5,762 ≤ 5,768.
For a tradeoff the first achieved saving exceeds the second ceiling.

The last case settled is 38-H. One input uses 9,129 → 5,289 bits,
one bit too many for 28-H. A second uses 9,122 → 5,286 and fits 28-H.
Both savings are now [proved maximal](NATIVE_SAVING_COVER.md), so
insisting on 28-H costs exactly four bits of saving.

## What is proved at arbitrary lead

The [first search](native_max_saving.py) has matching bounds on all
160 starts. It finds 105 positive gains, including three starts with no
possible grid reduction. The [second search](native_grid_saving.py)
fixes the minimum destination and has matching bounds on all 102.
The three price comparisons below leave four starts with an interval.
The [coverage run at 7,533](NATIVE_SAVING_COVER.md) closes each one
at its lower end.

| Start | Any destination | Smallest destination only |
|---|---:|---:|
| 25-L | 4,446 (was 4,446–4,452) | 4,446 (was 4,446–4,452) |
| 37-H | 3,644 | 3,460 (was 3,460–3,472) |
| 38-H | 3,840 (was 3,840–3,852) | 3,836 (was 3,836–3,852) |
| 40-H | 4,476 (was 4,476–4,484) | 4,348 |

### Three price comparisons

A gain requires a shift between two successive agreements.
[No shift fits versions 1–9](NATIVE_ABSOLUTE.md). A competing plan
can use the aligned spelling, so its best version cannot increase.
In each remaining width pair let X be the aligned optimum at the
**actual** aligned version and Y the competing price at the actual
destination. Reprice with those header widths throughout the proof.
Middle means 10–26 and wide means 27–40. The [normalization and
join argument](NATIVE_RECORDS.md) allows native modes, merges adjacent
compatible segments and handles formal repricing outside a band.

| Widths | a | b | Gain step q | Outside floor f for bY − aX |
|---|---:|---:|---:|---:|
| Middle, middle | 18 | 43 | 2 | 63,663 |
| Wide, middle | 2 | 5 | 2 | 7,482 |
| Wide, wide | 11 | 27 | 4 | 42,157 |

The [unrestricted cuts](NATIVE_FLAG.md) give these floors on a
shift leaving the 629 original residuals. They still hold outside
the larger set used below. The score of a whole plan is at least
the sum over its shifts and exterior aligned pieces. No competing
merge is possible at a shift boundary and pricing alignment separately
can only overestimate X. Each piece contributes nonnegatively.
Both prices agree with the cell count modulo two, or modulo four for
two wide widths. Thus X − Y is a multiple of q.

Let U be the start capacity and V the competing budget. For the first
problem V is the largest capacity of the competing band at the given
level. For the second use the exact capacity of the minimum grid.
Substituting g = X − Y into the score in two ways gives

    g ≤ q min(⌊((b−a)U − f)/(bq)⌋, ⌊((b−a)V − f)/(aq)⌋).

Take the maximum of zero, this outside bound, and the best graph gain
over applicable bands. The [discounted bound](NATIVE_SAVING_BOUNDS.md)
also settles 21-Q and removes 4,454 at 25-L.

### Exact search inside 715 residuals

The [residual file](native_max_saving_states.txt) contains all 629
covered residuals. The [cut extraction](native_saving_states.py)
uses windows of 2,875 and 4,658 on the [lead-three graph](NATIVE_CUT.md).
Their sum is 7,533. It visits 7,547,747 prefix and 9,083,225 suffix
labels. Closing the 143 and 140 meeting labels gives 715 residuals.
This extraction covers D < 7,533 at completed lead through three.
The [unrestricted run](NATIVE_SAVING_COVER.md) confirms that no shift
with D < 7,533 leaves these 715 residuals at any lead.

Retain all local transitions between these residuals. At agreement,
allow the five ordinary classes and the forced shift opener. As in the
[length search](NATIVE_OPEN_LENGTH.md), a state also remembers the
normalized row of aligned prices, the last competing assignment and
mode, and whether any shift has occurred. Multiple shifts and ordinary
exterior cells are allowed. The result has 1,648 states, 4,063 arcs and
ten accepting states.

The [forward solver](native_max_saving.cpp) starts at price pair (0,0).
For every arc u → v with increments d and t, extend the minimum Y at
(u,X) to (v,X+d) by adding t. The aligned increment is between 13 and
45. Induction on X proves every entry, since further transitions depend
only on the stored state. Entries above 23,648 in either price cannot
fit and may be dropped. Restrict X to the capacity interval of the
start. At versions 10 and 27, omit the previous-version test for this
upper bound since the widths change. For each X use the smallest Y
at any accepting state. Relax the destination's lower endpoint too.
An exact plan that meets the relaxed maximum proves attainment.

The [reverse solver](native_max_saving_audit.py) reconstructs emissions
in the opposite direction, stripping matching suffixes and restoring
the consumed head. Within a Hanzi run remove the cells permitting both
pages, then count changes between consecutive remaining pages. Each
forces a split, and assigning the intervening flexible cells to an
adjacent page realizes this count. The reverse graph has 3,243 states,
7,928 arcs and nine accepting states. Its independently computed tables
agree on all 21,828 + 21,934 + 21,934 entries by SHA-256 of ordered
ASCII price pairs. The [reverse replay](out/replay-native-max-saving-audit-expanded.txt)
also checks the extrema in a graph with just one isolated shift.

### Attainment and replay

Trace each positive example, solve both plans again at all three widths
without a lead restriction, check the actual first fitting versions,
pack the segments and decode both rendered symbols. The 55 zero rows
use a single repeated Kanji run and are checked directly by the price
solver. The archives contain the positive examples. The two pinned
readers pass all 414 PNG checks. Among the [additional readers](out/replay-native-max-saving-readers.txt)
the three C++ builds also return the exact bytes. Both Java builds
replace U+00B7 with U+30FB, including in the [grid examples](out/replay-native-grid-saving-readers.txt).

Use the [pinned setup](CORE_ORDER.md#replay) and run in this order.

    python3 -B native_saving_states.py
    python3 -B native_saving_cover.py
    python3 -B native_saving_bounds.py
    python3 -B native_max_saving_audit.py --expanded
    python3 -B native_max_saving.py
    python3 -B native_grid_saving.py
    python3 -B native_winners_readers.py --saving
    python3 -B native_winners_readers.py --grid

See the [first log](out/replay-native-max-saving.txt) and the
[minimum-grid log](out/replay-native-grid-saving.txt). The independent
[coverage pilot](out/replay-native-saving-cut-pilot.txt) uses a lower
threshold and provides no additional unrestricted conclusion.
