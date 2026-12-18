# Six-version reductions at Q and H are impossible without the middle dot

[Strict explorer](out/native-strict-prices.html) · [All 160 bounds](out/native-strict-prices.csv) · [Grid arithmetic](out/replay-native-strict-grid.txt) · [New cut](NATIVE_STRICT_MOVE.md)

A strict QR symbol at Q or H can save **at most five versions**,
even with no limit on reader lead. A four-version saving is
[attained at both levels](NATIVE_STRICT_PEAK.md). Whether five
can be attained at either level remains open. The only remaining
six-version candidates are 31, 32 and 38–40 at L and 38–40 at M.
The proposed destination in each case is six versions lower.

| Move ruled out | Shifted bit floor | Capacity | Miss |
|---|---:|---:|---:|
| 32-M → 26-M | 8,552 | 8,496 | 56 |
| 37-M → 31-M | 11,761 | 11,640 | 121 |
| 39-H → 33-H | 7,309 | 7,208 | 101 |
| 40-H → 34-H | 7,772 | 7,688 | 84 |
| 37-L → 31-L | 14,761 | 14,744 | 17 |
| 38-Q → 32-Q | 8,949 | 8,920 | 29 |
| 39-Q → 33-Q | 9,385 | 9,368 | 17 |
| 40-Q → 34-Q | 9,849 | 9,848 | 1 |

A [further endpoint check](NATIVE_STRICT_ENDPOINTS.md) raises
43 intermediate floors and proves that all eight remaining
six-version moves would require exactly one shift. At 38-L and
38-M at most 29 characters can lie outside that shift.

The last four exclusions use the stronger W bound. The floors
are necessary prices. Their attainment is unknown. The maximum
possible M area saving is **28.60%** at 28-M → 23-M.

## Comparison

Use one Model 2 QR symbol on the [13,976 strict cells](NATIVE_STRICT.md)
with standard aligned assignments, excluding the middle dot. Fix
the Unicode text, two prescribed bytes per cell and correction
level within every comparison. Both plans declare character sets.
An aligned plan completes every scalar at the same cell boundary
in both readers. Its competitor must agree by the end. The pinned
readers are zxing-cpp 2.3.0 Plain and @zxing/library 0.23.0.
The proof makes no assumption about the maximum number of completed
characters by which C++ can get ahead. It makes no priority claim.

## Two charges on the same walk

For a shift from first departure to first full return let n be the
number of cells, r the number of maximal native mode runs and
d = n − r. Let e count effective assignment runs, including the
opener. Let t count assignment changes inside a mode run and h the
number of those changes in Hanzi. For any shift in a single symbol,

    D = 91d + 258e + 301t + 86h ≥ 13,839
    W = 91d + 301e + 401t + 100h ≥ 18,072.

D is the [earlier charge](NATIVE_STRICT.md) with a larger search.
For W, every extra declaration costs 301 units and a split inside
a Kanji or Hanzi run adds 401 or 501 respectively. These are the
integer parts of 301 times the corresponding wide bit costs divided
by the 12-bit declaration cost. Each charge is at least as high as
before, including the opener.

Reuse the [integer weights](native_strict_weights.txt) and the
[verified local inequalities](NATIVE_STRICT.md#integer-weights-for-the-pending-characters)
for D. Increasing the adjacency charges preserves both nonnegative
extension inequalities and the join inequality. In the old formulas
for F and G use the new charge and increase the opener offset by
100 × 43 from 26,673 to 30,973 for W. Writing S for either charge
and c for its offset, the exact split always satisfies

    F + G ≤ 100 S − c + n − 1.

The [original two searches](out/replay-native-strict-grid-cuts.txt) use the 128,358 strict transitions remaining after
the occurrence trim. On the W reverse side it also tests whether
a pending UTF-8 prefix can have a predecessor. Keep the residual
if the prefix can clear within seven backward steps or any path
can take seven steps. The opener has empty prefix, so every real
prefix passes. Reaching a temporary size limit keeps a candidate.
All queued states are compared exactly within each search.

| Charge | Forward cutoff | Reverse cutoff | Forward labels | Reverse labels | Distinct crossing fingerprints |
|---|---:|---:|---:|---:|---:|
| D | 613,000 | 746,000 | 25,511,251 | 29,217,264 | 33,220,738 |
| W | 710,500 | 857,500 | 28,370,123 | 43,497,020 | 37,126,264 |

There is no terminal in either forward search. At the first exit
of a real walk, the prefix must reach the forward cutoff even after
substituting the least retained predecessor price. The exit
fingerprint tests only the queue and pending prefix. Neither
crossing set intersects the corresponding reverse set. A collision
could only reject the test. So G must reach the reverse cutoff.
The largest data capacity gives n ≤ floor(23,648 / 13) = 1,819.
Substitution and rounding upwards give D ≥ 13,839 and W ≥ 15,972.

The [new proof](NATIVE_STRICT_MOVE.md) changes the position of the
cut according to the pending characters. Its verified local bounds
give 100W + n − 1 ≥ 1,808,973. With n ≤ 1,819 this yields
W ≥ 18,072. The rest of the calculation uses this stronger floor.

## Turning both charges into bits

For any proposed reduction the competitor must contain a shift.
Let δ be the number of Hanzi runs minus the number of Kanji runs
in the entire input. Then δ is −1, 0 or 1 and r + δ is even.
A shift begins and ends in Hanzi, so o = 1 − δ counts Kanji
endpoints requiring separate outside stretches. The [boundary
argument](NATIVE_RUN_GRID.md) shows the shift keeps all its charges
on concatenation. Consequently D and W hold for the whole path
when e is replaced by e − o. Also

    n ≥ 67 + o,   e ≥ 31 + o,   e + t ≥ 33 + o,   e ≥ 1 + t,   0 ≤ h ≤ t ≤ d.

These use the [minimum length](NATIVE_MINIMUM.md), [declaration
cut](NATIVE_RUN_FLOOR.md) and [second run charge](NATIVE_RUN_GRID.md).
The [absolute shift floor](NATIVE_ABSOLUTE.md) excludes every narrow
destination. For starting version v ≥ 11 put x = capacity(v − 1) + 1.
Let A = 41 for v ≤ 27 and 43 thereafter. Let B = 29 or 31 for
a middle or wide destination. Every reduction requires

    A r + 2δ + 13d ≥ x
    Y ≥ B r + 2δ + 13d + 12e + (B − 15)t + 4h.

The [grid verifier](native_strict_grid.py) minimizes the right
side of the second inequality. For each d and δ choose the least
r with the right parity meeting the first inequality and the length
test. For each t and h take the least e meeting both charges and
the other lower bounds. Stop increasing t when even the unavoidable
declarations and cheapest splits reach the best overhead so far.
An [inverse check](test_native_strict_grid.py) instead minimizes
h for given t and e, then maximizes the aligned price at a fixed
competing budget. It agrees at both sides of each price boundary
and on all 3,120 moves.

## Combining the two alphabets

The [strict arithmetic](out/native-strict-grid.csv) leaves **360**
possible smaller destinations out of 3,120. The strict alphabet is
a subset of the [larger alphabet](NATIVE_RECORDS.md), so the larger
alphabet's unrestricted version floor also applies. It eliminates
no additional destinations after the new cut.

Compare the maximum of both floors with each attained [lead-two
version](NATIVE_STRICT_PEAK.md). This settles 74 versions. At a
settled version the price must exceed the preceding capacity. For
a drop it must also pay the strict shifted floor. The larger
alphabet's bit floor applies whenever it proves the very same
minimum version. At starts through 10 even 10-L cannot hold a shift,
so the direct aligned results are exact. Together the tests settle
58 minimum bit prices without a lead limit.

## Replay

Use [the pinned setup](CORE_ORDER.md#replay) and C++17. Reproduce
the linked declaration, absolute, run and larger-alphabet checks
for the imported bounds. The last command needs the strict price
archive and the larger-alphabet records.

    PYTHONPATH=.deps:. python3 -B native_strict_grid.py --cuts
    PYTHONPATH=.deps:. python3 -B native_strict_move.py 6950 10830
    PYTHONPATH=.deps:. python3 -B native_strict_grid.py
    PYTHONPATH=.deps:. python3 -B -m unittest test_native_strict_grid
    PYTHONPATH=.deps:. python3 -B native_strict_peak.py
    PYTHONPATH=.deps:. python3 -B native_strict_atlas.py
    PYTHONPATH=.deps:. python3 -B -m unittest test_native_strict_atlas
