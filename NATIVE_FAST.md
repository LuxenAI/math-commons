# When a QR reader shift cannot save a bit

For the [13,977 aligned native cells](NATIVE_CARRY.md), **every
optimal declared encoding that fits versions 1–9 stays aligned**.
Even a tie using a reader shift is impossible. This holds at all
four correction levels with no limit on the reader lead.

An [89-cell input](out/native-fast/L-9.txt) contains the shortest
known shift, including its actual 67-cell entry and exit. The
[declared optimum](out/native-fast/L-9-declared.png) fills 9-L
exactly at **1,856 bits**. The [automatic control](out/native-fast/L-9-auto.png)
uses 1,537 bits at 8-L. The control drops the ECI requirement, so
it is outside the theorem. All [eight reader builds](out/replay-hanzi-readers.txt)
preserve the text on both images. The C++ builds preserve the
raw bytes.

## Repricing without losing the Byte discount

Fix the text, its two prescribed C++ bytes per cell and the
correction level. Require ECI declarations in both plans. The
[baseline](NATIVE_EXACT.md) agrees at each character boundary, while
the competitor must agree upon completion. Write X₀, X₁, X₂ for
the optimal aligned prices at narrow, middle and wide widths.
Reprice a competing route at those widths as Y₀, Y₁, Y₂. Ignore
terminator, padding and count overflow outside each band's fits.
On any route with a shift the [carry proof](NATIVE_CARRY.md) gives

    5Y₁ − 2X₂ ≥ B = 6,365.

The proof works shift by shift and applies even if the route
fails to reduce the version. For a narrow competitor coalesce
adjacent equal assignments and modes. Convert Byte on 20 to
Kanji. On 29, a block of two or more Hanzi cells saves at least
six payload bits in native mode at an extra cost of four header
bits. A single cell can save one bit in Byte mode. Adjacent
Hanzi and Byte pieces on 29 can be merged into one native
segment for no extra cost. Count any remaining Byte singleton
as a Hanzi segment when repricing. Middle and wide prices use
native mode throughout.

For n cells let m count runs of the underlying native mode.
On the competitor let e count assignment runs, s count segments
and h count Hanzi segments including those discounted singletons.
Within each assignment the modes alternate. Each split not caused
by an assignment change uses a mode boundary. Thus 2h ≤ s + e
and s − e ≤ m − 1. Charge 12 per assignment, at least 12 per
segment and at least three extra per Hanzi segment. Then

    Y₀ ≥ 13n + 12(s + e) + 3h ≥ 13n + 9(s + e + h)
    Y₁ ≤ Y₀ + 2s + h ≤ Y₀ + (Y₀ − 13n)/9 + m − 1.

If the narrow competitor tied or beat alignment and fit one
symbol, Y₀ ≤ X₀ and Y₀ ≤ 1,856. Repricing an aligned wide
plan of r segments saves at least four bits per segment. Hence
X₂ ≥ Y₀ + 4r with r ≥ m. A [shift needs at least 67 cells](NATIVE_MINIMUM.md).
Combining these facts gives

    5Y₁ − 2X₂ ≤ 3Y₀ + 5(Y₀ − 13n)/9 + 5(m − 1) − 8r
                ≤ 3·1856 + 5(1856 − 13·67)/9 − 8
                < 6,108.

That contradicts the shift bound. A narrow aligned fit also
precludes a shifted improvement in the other price bands. Its
wide price is at most 1,856 + floor(5(1,856 − 13·67)/27) = 2,038
if a shift is possible. Indeed a Kanji header with declaration
increases from 24 to 28, and a discounted Hanzi header with
declaration from 27 to 32, so overhead grows by at most 5/27.
Now B > 3X₂ implies Y₂ ≥ Y₁ > X₂ ≥ X₁.

## A local shortcut for longer inputs

The [encoder](native_pair.py) first computes the ordinary aligned
plan. A shift starts with ”± and ends on 亥. If the interval
from the first possible opener through the last possible closer
has fewer than 67 cells there is no shift, even on the larger
13,989-cell alphabet. The remaining price check requires aligned
spellings for every cell.

For one shift with r aligned segments, X₁ ≤ X₂ − 2r and
X₀ ≤ X₂ − 4r. Also Y₂ ≥ Y₁ + 2m. Therefore

    5(X₂ − Y₂) ≤ 3X₂ − 10m − B
    5(X₁ − Y₁) ≤ 3X₂ − 10r − B
    50(X₀ − Y₀) ≤ 32X₂ − 200r + 45(m − 1) − 65n − 9B.

The last line uses the narrow repricing inequality above.
Since r ≥ m it suffices to check the first and last lines.

Compute both scores for the entire possible interval by clipping
the original aligned wide plan to it and charging each remaining
segment its full header and declaration. Redundant segments can
only increase either score, since a surplus segment adds at least
28 to X₂ and one to r, leaving m unchanged. Extending the interval
by one cell adds 13 to X₂ and either zero or one new segment.
A new segment adds at least another 28. The mode run count
increases by at most one. Substitution shows both right sides
can only increase. The two interval scores therefore upper-bound
the corresponding scores for every contained shift.

If both are negative, replacing each shift by its aligned spelling
strictly improves the candidate. The shifted endpoints use 15 and
26, which cannot merge with adjacent aligned assignments or with
each other. New aligned joins can only save bits. The encoder
can return the direct plan in all three bands. Otherwise it keeps
the [full search](native_exact.py), including on possible ties.
Different equally priced aligned spellings may use different segments.

## Eight more exclusions in the version table

The narrow theorem eliminates 10-L to 9-L, the last surviving
narrow destination. For an aligned start v from 11 to 27 write
x = capacity(v − 1) + 1. A proposed destination holds y bits.
X₁ ≥ x, X₁ ≤ 13n + 30r and 13n ≤ y force
r ≥ ceil((x − y)/30). Therefore X₂ ≥ x + 2r. Apply the same
matching parity check to this stronger threshold. For instance,
26-M to 18-M needs at least 4,567 bits and has room for 4,504.
The [log](out/replay-native-fast.txt) lists seven middle-width
exclusions, leaving 781 of the original 3,120 reduction proposals.

## Implementation comparison

In a [separate control](out/replay-native-middle-prior.txt) Segno
1.6.6 accepts the automatic segments supplied by this optimizer.
For the 89-cell case its default text input gives 10-L with the
original text and different raw bytes. Its raw input gives 8-L with
the original bytes and different text. With the supplied segments
both readers pass at 8-L. On this input the automatic size estimate
is 1,481 bits, 56 below the actual 1,537. Four subset bits per Hanzi
segment account for the difference. The [258-cell case](NATIVE_MIDDLE.md)
gives a 76-bit difference, also four per Hanzi segment. Neither
control tests an explicit ECI requirement. These results are
specific to these interfaces and establish no historical priority.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay). The last command also
needs [Segno 1.6.6](NATIVE_TUNED.md#prior-implementation-check).

    PYTHONPATH=.deps:. python3 -B native_fast.py
    PYTHONPATH=.deps:. python3 -B -m unittest test_native_fast
    PYTHONPATH=.deps:. python3 -B native_middle.py
    PYTHONPATH=.deps:. python3 -B native_middle_prior.py

The [driver](native_fast.py) compares 174 fixed inputs at every
width with the original full solver. All 522 prices agree. The new
path skips 150 searches on this targeted set, including the exact
9-L fill. The sample includes real shifts, short apparent shifts
and repeated possible endpoints. Its skip rate need not generalize
to other input distributions.
