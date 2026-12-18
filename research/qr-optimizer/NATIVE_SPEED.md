# One pass for three QR count widths

The [declared solver](native_exact.py) visits **101,373** states
across 338 inputs. The previous three separate passes visit 304,119.
The [replay](out/replay-native-speed.txt) matches all **1,014 plans**,
including every assignment, mode, segment boundary and payload byte.

The [fixed-input contract](NATIVE_EXACT.md) is unchanged. The text
and two native bytes per cell are fixed. Both pinned readers must agree
on the resulting text and C++ must preserve the bytes. There is no cap
on the completed reader lead. The three count widths apply to versions
1–9, 10–26 and 27–40. The [direct checks](NATIVE_FAST.md) still decide
which inputs can skip this solver.

## Exact choices and ties

At each JavaScript cell boundary the state records the number of C++
characters completed, the pending UTF-8 prefix, assignment and mode.
Every legality check depends only on that state, the cell and the fixed
text. The count width changes the new-segment charge. It has no effect
on which edges exist. Count overflow is immaterial to a fit at the
widths of a real symbol.

Keep three prices and three parent references per state. When an edge
passes the legality checks, charge its declaration, mode header and
payload independently at each width. Each price can select a different
parent. During one layer, only the next layer changes. The stored
parents in the preceding layer are already final.

All three runs start in the same state. Given the same ordered layer,
the same edges are considered in the same order. The first encounter
inserts each successor, even if a later edge lowers its price. Updating
an existing key leaves its order intact. Consequently the next ordered
layer also agrees. Updating a parent only on a strict improvement and
selecting the first minimum terminal reproduces the individual solver's
tie decisions. Empty layers and missing terminals are common to all
three runs.

The new cache keeps at most 8,192 lists of transitions. Its key fixes
the two bytes, pending prefix, native mode and next required output
character. A nonempty emission must begin with that character. Empty
emissions survive this test. The actual position is still used to
check the rest of the emission, the reader lead and any unfinished
UTF-8 prefix. Eviction only causes a fresh computation.

## Measurements

The [control](native_speed.py) compares the three calls to the unchanged
single-width solver with one call to the new function. Each timed
sample solves the whole group from prepared cells. These are median
elapsed seconds across five warm runs on one cloud machine. Order
alternates between runs. The measurements exclude image production,
input preparation and first-time character conversion. Timing depends
on hardware and load.

| Inputs | Cells | Visits before → after | Seconds before → after | Speedup |
|---|---:|---:|---:|---:|
| 174 [shift controls](native_fast.py) | 19,504 | 113,610 → 37,870 | 0.48266 → 0.06016 | 8.02× |
| 160 [version examples](out/native-examples.zip) | 25,454 | 179,439 → 59,813 | 0.85959 → 0.09129 | 9.42× |
| 4 inputs requiring reader shifts | 3,330 | 11,070 → 3,690 | 0.05394 → 0.00647 | 8.34× |

The visit counts come from one transition lookup per state, counting
hits and misses together. The speedup also reflects early rejection
of impossible emitted characters and reusing the filtered choices.
The repeated forced-shift inputs exercise the dynamic program beyond
individual symbol capacities.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay).

    PYTHONPATH=.deps:. python3 -B native_speed.py
    PYTHONPATH=.deps:. python3 -B native_speed.py --benchmark 5
    PYTHONPATH=.deps:. python3 -B -m unittest test_native_speed test_native_pair test_native_fast

The [tests](test_native_speed.py) also compare every shared single cell,
625 four-cell combinations and every prefix of a 222-cell forced shift.
