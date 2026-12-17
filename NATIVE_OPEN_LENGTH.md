# How many characters are needed to reach the smallest grid?

[Compare 102 reductions](out/native-open-lengths.html) · [All lengths and proof limits](out/native-open-length.csv) · [Inputs, plans and 204 PNGs](out/native-open-length.zip) · [Forward replay](out/replay-native-open-length.txt)

For each of the 102 starts allowing a version drop, fix its
[minimum destination](NATIVE_RECORDS.md). With a lead of at most
three completed characters we now know the fewest cells reaching
that grid and the lowest price at that length. **96 inputs are shorter**
than the previous minimum-bit examples. The total difference is 641
characters. A shorter input may require more headers and bits.

| Reduction | Earlier cells | Fewest cells | New aligned bits | Bits at fewest cells | Spare bits |
|---|---:|---:|---:|---:|---:|
| 12-L → 11-L | 83 | 82 | 2,596 | 2,574 | 18 |
| 39-L → 25-L | 504 | 498 | 21,618 | 10,196 | 12 |
| 40-L → 26-L | 523 | 512 | 22,500 | 10,888 | 72 |
| 38-M → 25-M | 377 | 372 | 15,944 | 7,970 | 30 |
| 37-Q → 26-Q | 264 | 256 | 10,836 | 6,032 | 0 |
| 39-H → 28-H | 228 | 227 | 9,139 | 5,287 | 1 |

Use one QR Model 2 symbol with explicit ECI and the 13,977 eligible
native cells. Each example fixes text, C++ bytes and correction level
between its aligned and competing plans. The earlier and shorter
examples are different inputs. An aligned plan agrees in both
readers at every cell. A competing plan must agree at the end.
The [six extra builds](out/replay-native-open-length-readers.txt)
and the two pinned readers all checked the 204 images. Six builds
matched every text and four C++ builds matched every byte. Both Java
controls replaced all 14,034 middle dots with U+30FB. The shorter
13-L, 15-M and 18-Q examples contain no middle dot.

## A finite search that covers every possible improvement

For start v and destination u put x = capacity(v − 1) + 1 and
y = capacity(u). Compare aligned price X at the widths of v − 1
with competing price Y at the widths of u, before padding.
A feasible input has X ≥ x and Y ≤ y. The [normalization](NATIVE_RECORDS.md)
at these widths permits native segments. Reprice both paths at
middle widths as P and M. For n cells use

    B = 25n + M − P.

On concatenating shifts and ordinary intervals B is at least the
sum of their scores. Aligned pieces may merge. The competing
declarations cannot merge with a shift at either end. An ordinary
interval of k cells contributes at least 25k. A shift goes from
first departure through first full return. The twelve-cell loop
adds 516 to P and 216 to M, leaving B unchanged.

At lead three a [two-sided search](native_length_cut.py) applies
the [cut closure proof](NATIVE_CUT.md) with both widths middle.
The opener costs 25. Every extension adds 25 plus the competing
charge minus the aligned charge. The length term is additive, so
the same join subtraction applies. The [projected price bounds](native_windows.cpp)
are checked on all abstract edges. The [full search](out/replay-native-length-cut.txt)
uses thresholds 961 and 1,483. It checks 27,783,583 prefix
labels including first exits and 33,987,684 suffix labels. Every
shift below 2,444 uses only the [5,826 recovered residuals](native_length_states.txt).
The least joined score is 1,967. The [smaller replay](out/replay-native-length-cut-small.txt)
at 775 and 1,299 gives the same minimum. Thus all shift contributions
are positive and each is bounded above by the score of the whole input.

To rule out a shorter solution put N equal to the exhibited length
minus one and use the capacity y. To rule out a cheaper solution at
the same length set N to that length and y to one less than the
exhibited price. If u ≤ 26 put m = y. Otherwise a competing path
with s segments has M = Y − 2s and Y ≤ 13N + 32s, with s ≥ 32.
Hence

    M ≤ m = min(y − 64, floor((15y + 13N)/16)).

Write Z for aligned wide price and r for its segment count.
For v ≥ 28 take z = x. Otherwise Z ≥ z = x + 2 max(1,ceil((x − 13N)/30)).
This follows from P ≤ 13N + 30r and Z = P + 2r. By the
[transfer proof](NATIVE_TRANSFER.md) we have

    r ≤ min(N, floor((m + 8Z − 18 − 1,355)/373)).

Get a lower bound p for P = Z − 2r by using that upper bound on
r for Z equal to z and z + 1 and taking the lesser answer. Raising
Z by two can increase the floor by at most one, so this covers all
larger Z. For v ≤ 27 also require P ≥ x. The resulting ceiling
25N + m − p is at most 2,383 on shorter proposals and 2,400 on
cheaper proposals. Both are strictly below 2,444.

## Finding a witness and proving its length

The [forward solver](native_open_length.py) keeps the residual,
last competing assignment and mode, normalized aligned price row
and whether a shift occurred. At full agreement it allows another
opener or any of the five ordinary classes defined by mode, actual
assignment and set of aligned assignments. Representatives of a
class have identical transitions and charges. The graph has 17,010
states and 48,371 edges. It permits ordinary cells on either side
of a shift and permits multiple shifts.

For every width pair the [search](native_length_search.hpp)
checks integer inequalities on all edges, exactly as in the
[strict length proof](NATIVE_STRICT_LENGTH.md). At a fixed state
and length a prefix with at least as much X and no more Y can
replace another. The search accepts only after a shift and a
return. It tries successive length caps until a path meets both
thresholds, then takes the smallest Y at that length. The initial
bounds alone prove 11 lengths. The search retained 23,922,571
prefixes across the 102 starts. Each output is independently
repriced at all three count widths and checked in both readers.

The CSV distinguishes a length proof from a joint proof, which
also settles the price at that length. For unrestricted lead we
also test the [unrestricted cutoffs](NATIVE_FLAG.md) on
43m − 18p, 5m − 2z and, for a wide destination, 27y − 11z.
When any ceiling is strictly below the respective cutoff, all
shifts lie in the earlier 629 residuals, a subset of this graph.
Otherwise the length claim is limited to lead three. Historical
priority is unverified.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay) and C++17. The two cut
commands independently verify the search coverage. For a faster
replay of the lengths the stored residual list suffices.

    PYTHONPATH=.deps:. python3 -B native_length_cut.py --pilot
    PYTHONPATH=.deps:. python3 -B native_length_cut.py
    PYTHONPATH=.deps:. python3 -B native_open_length.py
    PYTHONPATH=.deps:. python3 -B native_winners_readers.py --length
    PYTHONPATH=.deps:. python3 -B native_length_atlas.py --extended
    PYTHONPATH=.deps:. python3 -B -m unittest test_native_open_length test_native_length_atlas

## Independent reverse check

The [audit](native_open_length_audit.py) reads the same 5,826
residuals. It reconstructs predecessor edges by matching each rule's
output against a suffix of the queue and restoring the consumed scalar
at the front. It allows all five ordinary boundary classes. At least
one shift must finish. Reading from right to left, the first forced
page of a Hanzi run fixes the page through any ambiguous cells until
another forced page conflicts. Each conflict requires a split and this
greedy choice achieves that count. The competing price uses the
actual assignments. This gives 16,873 states and 48,111 edges.

At exactly k cells put h = 43 or 45 according to the aligned widths.
The [second solver](native_open_length_audit.cpp) uses two nonnegative
integer quantities

    d = (hk − X)/2,     e = (Y − 13k)/2.

At each vertex it computes the minimum of ad + be over walks of
**exactly** t further steps to agreement. The value at zero is zero
at accepting vertices and infinity elsewhere. Each further layer
takes the least edge contribution plus the previous value at the
successor. It uses eight pairs (a,b) in {(1,0), (0,1), (1,1),
(2,1), (1,2), (2,3), (3,2), (3,1)}. Reject a continuation whenever
the remaining budgets cannot pay one of these minima.

These bounds alone settle 31 lengths and four joint minima. The
largest remaining gap is two cells. For exact answers try lengths
in increasing order. At a fixed step and vertex keep the least e
for each exact d. Future increments depend only on the vertex, so
this loses no optimum. At the first feasible length, minimizing e
also minimizes Y. The executable receives only capacity thresholds
and the earlier examples' lengths. Its [replay](out/replay-native-open-length-audit.txt)
matches all 102 lengths and all 102 secondary prices. The check
shares the residual coverage proof with the forward search.

    PYTHONPATH=.deps:. python3 -B native_open_length_audit.py
