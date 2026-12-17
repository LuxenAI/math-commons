# An initial one-bit exclusion at version 25-L

The [stronger bound](NATIVE_CAPS.md) increases the margin to 203
bits and settles all four correction levels.

Allow C++ to finish **up to four characters** ahead of JavaScript.
On the 13,977 aligned native cells, the maximum area reduction at L
is **54.26%**, and the maximum drop is **14 versions**. The same
[39-L to 25-L input](out/native-short/L-loop.txt) attains both.
Compare the [173 × 173 grid](out/native-short/L-loop-aligned.png)
with the [117 × 117 grid](out/native-short/L-loop-best.png).
Quiet zones are excluded.

Use the [native reader contract](NATIVE_EXACT.md). Each example fixes
the text, two raw bytes per scalar, and error correction level. Require
at least one ECI in each plan. The baseline has common scalar boundaries
throughout. In the competitor count completed scalars at JS boundaries,
excluding any pending UTF-8 prefix. The two pinned readers recover the
same text at the end, and C++ must also recover the exact bytes.
The attaining example contains middle dots, which both Java builds
read as katakana middle dots in both images.

## A capacity obstruction

Write X for the minimum aligned bit count at wide widths and Y for
the competitor at middle widths, before terminator and padding.
A version reduction must satisfy

    5Y − 2X ≥ 6,050.

For 40-L to 25-L, the aligned plan must fail to fit version 39-L.
That requires X ≥ 22,497. Thus Y ≥ ceil((2 × 22,497 + 6,050) / 5)
= **10,209 bits**. Version 25-L holds **10,208**. This is a
necessary lower bound. The one-bit margin does not assert that a
10,209-bit plan exists.

For other version pairs apply the [same width argument](NATIVE_WINDOWS.md).
At proposed old version v use X ≥ capacity(v − 1) + 1. At proposed
new version u use Y ≤ capacity(u) for u ≥ 10, since middle widths
cost no more than wide ones. For u ≤ 9 add three bits per possible
segment, allowing floor(capacity(u) / 25) segments. The [driver](native_four.py)
compares exact integer area fractions. All 481 version pairs that
would improve either L result are excluded. This check leaves twelve pairs at
other levels. The [larger certificate](NATIVE_CAPS.md) excludes them all.

| Level | Attained area reduction | Ceiling | Version drop ceiling | Better pairs left |
|---|---:|---:|---:|---:|
| L | 54.26% | 54.26% | 14 | 0 |
| M | 52.07% | 54.26% | 14 | 2 |
| Q | 48.74% | 51.08% | 13 | 3 |
| H | 44.40% | 48.74% | 12 | 7 |

The [separate short-input proof](NATIVE_FOUR83.md) establishes exact
first reductions for all four levels. None first requires reaching
a four-character lead.

## Certificate

Start with the [three-character construction](NATIVE_THREE.md) and
increase the completed queue capacity to four. In addition to
the previous classes, give ” and ˇ a common class of their own and
give … a separate class. Preserve the native mode, shifted ECI and
allowed aligned pages on every transition. Replacing symbols by their
classes maps every genuine walk into this graph. The [first check](native_three.cpp)
verifies all six previous slope inequalities on 1,635 projected rules,
1,102,095 states and 20,986,973 edges. Each limiting ratio is still
attained by the same [twelve-cell period](NATIVE_DOT.md).

For the stronger additive term apply the [two-ended price proof](NATIVE_WINDOWS.md)
with weight 5Y − 2X. The projected potential on 718,503 states
satisfies all the edge inequalities and agrees with the opener price.
Use prefix excess threshold 2,210 and suffix threshold 3,840. The
[second check](native_windows.cpp) keeps the full exact queues and
UTF-8 prefixes. Each scalar fits a distinct nonzero 14-bit identifier.
When a UTF-8 prefix is pending the queue has at most three entries.
Starting the prefix consumes a character and emits none. Continuing
it emits at most one per word. Thus the fourth slot can hold a pending
prefix with an additional flag, with no collision between the two uses.

The checker re-expands all 10,011,928 retained prefix labels and
18,393,043 suffix labels. Each terminal encountered in the forward
search meets the bound. The 6,009,708 distinct crossing keys have
empty intersection with the suffix keys, even after dropping prices
and boundary labels. A cheaper shift would have reached a directly
checked terminal or supplied exactly such an intersection because
prefix excess cannot decrease. The thresholds add to 6,050.
The opener on 15 and closer on 26 cannot share a declaration with
an adjacent aligned stretch. Those stretches have nonnegative
weight. Concatenating independent aligned optima is feasible, so
a smaller symbol with one or more shifts obeys the same inequality.

Run with C++17 and the [pinned setup](CORE_ORDER.md#replay).

    PYTHONPATH=.deps:. python3 -B native_four.py

The [replay](out/replay-native-four.txt) lists the scores, state
counts, all remaining candidate pairs and closest exclusions.
