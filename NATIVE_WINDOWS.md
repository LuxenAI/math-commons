# Sharp QR area savings with a three-character lead

**39-L to 25-L is optimal** under the assumptions below. The
[examples at all four levels](NATIVE_SHORT.md) simultaneously attain
the largest relative area saving and the largest version drop at each
level. No restriction on shift length or pattern is needed here.

Take the [same 13,977 native cells and reader model](NATIVE_THREE.md).
Both encodings must declare character sets, preserve text and bytes
and use the same correction level. The competitor can have up to
three more complete C++ characters than JS at each cell boundary.
The aligned encoding must finish each character at the same boundary
in both readers.

A shift begins at the unique opener and ends at the next common
boundary with no pending UTF-8 prefix. Let X be the minimum aligned
price at wide widths and Y the competing price at the stated widths.
The following bounds strengthen the additive term in the
[cycle inequalities](NATIVE_THREE.md). Each row certifies

    bY − aX ≥ L + R.

| Y widths | a | b | L | R | Total |
|---|---:|---:|---:|---:|---:|
| Middle | 2 | 5 | 2,720 | 4,340 | 7,060 |
| Wide | 11 | 27 | 15,300 | 23,900 | 39,200 |

Middle widths are those used at versions 10–26. Wide widths apply to
27–40. The two inequalities give lower bounds on unpadded bit count.
At middle widths the shifted price must be at least
**ceil((2X + 7,060) / 5)**. At wide widths it must be at least
**ceil((11X + 39,200) / 27)**. X uses wide widths in both expressions.
The constants suffice for the following sharp grid bounds. The
constants themselves need not be optimal.

| Level | Largest version drop | Area saved | Attaining versions |
|---|---:|---:|---:|
| L | 14 | 54.26% | [39 → 25](out/native-short/L-loop.txt) |
| M | 13 | 52.07% | [38 → 25](out/native-short/M-loop.txt) |
| Q | 12 | 48.74% | [38 → 26](out/native-short/Q-loop.txt) |
| H | 11 | 44.40% | [39 → 28](out/native-short/H-loop.txt) |

A close exclusion is 37-Q to 25-Q. That would require X ≥ 10,833
and Y ≤ 5,744, giving 5Y − 2X ≤ 7,054. Another is 38-H to 27-H,
which would give 27Y − 11X ≤ 39,189. Neither fits. All four
attaining pairs include middle dots. The [Java checks](out/replay-hanzi-readers.txt)
replace them with katakana middle dots in both images.

## Price of a join

The [checker](native_windows.cpp) uses the exact native queue rules
from the [absolute gain proof](NATIVE_LIMIT.md). In either direction
store the exact queue of at most three characters, the UTF-8 prefix,
the boundary assignment of the shifted side and one of four aligned
labels. Those labels are Kanji, Hanzi forced to 29, Hanzi forced to
30, and Hanzi with no forced page yet. The labels refer to the end
nearest the cut. A dual Hanzi cell keeps the preceding Hanzi label.
An undecided stretch adopts its first forced page. This counts one
initial declaration and one change per alternation among forced
pages within a Hanzi stretch. It works in either direction because
reversing a list preserves its number of alternations.

Write W = bY − aX. For independently priced pieces P and S meeting
at a boundary, write the combined weight as

    W(P) + W(S) − J(P,S).

On the shifted side save 12 bits if the adjacent assignments agree
and also the applicable header if both the assignments and modes agree.
On the aligned side save one wide header and one declaration if
the adjacent aligned modes match and their pages are compatible.
Undecided Hanzi is compatible with either Hanzi page. Thus J equals
b times the shifted saving minus a times the aligned saving. Only
boundary labels matter. These prices use the native mode reductions
for middle and wide widths. The cut can be inside an unfinished
UTF-8 character. The prefix state is matched exactly and assignment
26 then continues across the cut.

## A cost threshold selects the exact windows

The [Python driver](native_windows.py) projects the exact rules into
the same symbol and prefix classes as the [cycle proof](NATIVE_THREE.md).
There is no narrow-band rebate to track here. The projected graph
has 33,117 states. Construct integer labels h on reachable projected
states with h at the opener equal to its own weight. On every
edge from i to j verify

    h(j) − h(i) ≤ edge weight.

For a concrete prefix P ending at state i after projection, its excess
W(P) − h(i) is therefore nondecreasing under continuation.

* Starting from the opener, propagate least exact prefix weights while
  excess is below L. Check every terminal directly. Store each
  nonterminal crossing the threshold as a possible cut.
* For a suffix S with given boundary labels let H(S) be the minimum
  of h(i) − J(i,S) over reachable projected states i having the same
  projected queue and UTF-8 prefix at the cut. A missing minimum
  means that no real prefix can join. Work backwards from the terminal
  and retain each nonempty suffix only if W(S) + H(S) < R.
* Join the stored forward cuts and reverse labels on **exact** queues
  and UTF-8 prefixes. Subtract the correct J for each pair. No such
  join or separately checked terminal has weight below L + R.

The program scans each retained exact state again, checking every
outgoing edge against the stored labels and threshold rules.
The final join sorts both tables by the complete 57-bit residual,
keeping all distinct boundary labels at a shared residual.

For completeness, suppose a cheaper shift existed. Follow it from
the opener, retaining the least prefix price at each state. Replacing
an earlier prefix by a cheaper one with identical state cannot raise
the final weight. Either its terminal is checked or the search stores
a threshold crossing no more expensive than the proposed prefix.
At that crossing and every later boundary the original prefix excess
is at least L. Thus for its true suffix S at each such boundary,

    W(S) + H(S) ≤ W(whole shift) − prefix excess < R.

Every necessary suffix survives the reverse search, possibly with a
cheaper representative of the identical state. The exact join would
then have detected a contradiction. This argument allows cycles and
does not assume that the true shift has any particular length.

## From bit prices to grids

A version reduction needs at least one shift. Shifts and intervening
aligned stretches add as in the [cycle proof](NATIVE_THREE.md).
A stretch priced at middle widths gains at most two bits per run when
repriced at wide widths. It contributes nonnegative W. Thus the new
inequality also holds for the whole stream.

For a reduction v → u set x to one more than the capacity of v − 1
and y to the capacity of u. Monotonicity gives X ≥ x. A Y price
at the widths of u or narrower satisfies Y ≤ y. For u ≤ 9 a middle
price grows by at most three bits per segment. The only extra bit
beyond the two-bit native header increase is loss of a singleton
Hanzi discount on 29. Each segment needs at least 25 bits, so in
that case Y ≤ y + 3 floor(y/25). Apply the first bound when u ≤ 26
and the second when u ≥ 27. The driver checks all 3,120
level and version combinations with v > u. Across those combinations
2,044 would improve area or version drop. All 2,044 fail the
corresponding inequality. Grid areas are exact integer fractions
before the quiet zone. The [witnesses](NATIVE_SHORT.md) have the
same byte stream, text and correction level within each pair.

Run from the lab root with the [pinned setup](CORE_ORDER.md#replay)
and C++17. The checker uses in-memory tables. Allow one GiB.

    PYTHONPATH=.deps:. python3 -B native_windows.py

The [log](out/replay-native-windows.txt) gives the exact graph counts
and surviving capacity ceilings.
