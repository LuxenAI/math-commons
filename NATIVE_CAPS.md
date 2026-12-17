# Maximum grid savings at a four-character lead

The optimal grid reductions stay the same when the completed reader
lead grows from three to four. A [twelve-cell loop](NATIVE_SHORT.md)
attains both the maximum area reduction and the largest version drop
at every level.

| Level | Versions | Grid side | Bits | Area saved | Better pairs excluded |
|---|---:|---:|---:|---:|---:|
| [L](out/native-short/L-loop.txt) | 39 → 25 | 173 → 117 | 21,632 → 10,124 | 54.26% | 481 |
| [M](out/native-short/M-loop.txt) | 38 → 25 | 169 → 117 | 15,992 → 7,890 | 52.07% | 495 |
| [Q](out/native-short/Q-loop.txt) | 38 → 26 | 169 → 121 | 11,409 → 6,029 | 48.74% | 518 |
| [H](out/native-short/H-loop.txt) | 39 → 28 | 173 → 129 | 9,152 → 5,284 | 44.40% | 550 |

Use the [same contract](NATIVE_FOUR.md) with the 13,977 aligned
native cells and a required ECI declaration in both plans. Within
each pair the Unicode text, raw C++ bytes and correction level stay
fixed. The baseline finishes every character at the same byte offset
in both pinned readers. C++ can get up to four completed characters
ahead of JS in the competitor, then the readers must agree at the end.
Grid area excludes the quiet zone. Both tested Java readers change
· to ・ on the four synthetic examples.

## Bit inequalities

Let X be the minimum aligned price at wide widths and Y the price
of a competing stream with at least one shift. A shift begins at a
departure from a common boundary and ends on the first complete
return, with no pending UTF-8 prefix. Before terminator and padding,

    5Y − 2X ≥ 7,055     at middle Y widths (versions 10–26)
    27Y − 11X ≥ 39,190  at wide Y widths (versions 27–40).

These are sufficient constants for the grid result. Only the version
and area maxima are claimed sharp. A 40-L to 25-L reduction would need
X ≥ 22,497, hence Y ≥ 10,410. Equality would force X = 22,497,
contradicting the [matching parity](NATIVE_QUEUE_BOUND.md) of the
two native prices. Thus Y ≥ 10,411, a deficit of at least **203 bits**
against capacity 10,208. This strengthens the [one-bit exclusion](NATIVE_FOUR.md).

The closest Q and H exclusions have one unit of weighted slack.

| Proposed pair | X at least | Y at most | Largest score allowed by capacities | Required |
|---|---:|---:|---:|---:|
| 37-Q → 25-Q | 10,833 | 5,744 | 7,054 | 7,055 |
| 38-H → 27-H | 8,769 | 5,024 | 39,189 | 39,190 |

## Exact checks

Use the [four-character projection](NATIVE_FOUR.md) and the
[two-ended price argument](NATIVE_WINDOWS.md). For each score W
the [C++ checker](native_windows.cpp) verifies a prefix potential h
on all 718,503 projected labels. It checks h at the opener and
h(v) − h(u) ≤ W(u → v) for every edge. The excess W(P) − h(P)
of a prefix P cannot decrease. The exact searches retain the full
queue, pending prefix, shifted assignment and aligned boundary label.

| Y widths | Prefix threshold L | Suffix threshold R | Prefix labels | Suffix labels | Cut labels |
|---|---:|---:|---:|---:|---:|
| Middle | 2,695 | 4,360 | 55,734,036 | 117,251,925 | 42,894,032 |
| Wide | 15,100 | 24,090 | 47,742,874 | 71,244,817 | 37,174,413 |

Expand prefixes until their excess reaches L. Check any terminal
directly. When pricing a suffix S backwards, retain it if

    W(S) + min_i (h(i) − J(i,S)) < R.

The minimum covers every projected prefix label i with compatible
queue and pending prefix. J is the [join rebate](NATIVE_WINDOWS.md#price-of-a-join)
for combining pieces. If a shift had score below L + R, its suffix
at the crossing and every later suffix would pass this test. Keeping
a cheaper prefix of identical state can only delay the crossing
or give a directly checked terminal. Re-expanding both closed tables
verifies every relaxation and every threshold decision.

Join the cut and suffix labels on the full exact queue and pending
prefix. The hash table starts all equal residuals at the same slot
and probes linearly with no deletion. Scan to the first empty slot,
checking the exact keys and applying J separately to every matching
pair. At wide widths there is no match. At middle widths there are
**three matches**. Their lowest score is **7,263**, safely above 7,055.

A version saving needs at least one shift. Aligned stretches have
nonnegative weight at both comparisons and cannot share a declaration
with a shift's opening 15 or closing 26. Concatenating independently
aligned pieces provides a feasible aligned price, so the inequalities
extend to the whole input.

For proposed versions v → u use X ≥ capacity(v − 1) + 1 and
Y ≤ capacity(u) at the relevant widths. For u ≤ 9 use middle pricing
and allow three extra bits per segment, at most floor(capacity(u)/25)
segments, as in the [width proof](NATIVE_WINDOWS.md). The [driver](native_caps.py)
compares exact fractions for 3,120 candidates. All 2,044 that would
improve either metric fail the necessary inequality.

## Replay

With the [pinned setup](CORE_ORDER.md#replay) and C++17, allow about
six GiB of available memory. Both large checks run sequentially.

    PYTHONPATH=.deps:. python3 -B native_caps.py

See the [exact log](out/replay-native-caps.txt). The [separate
unrestricted bound](NATIVE_QUEUE_BOUND.md) allows larger leads.
