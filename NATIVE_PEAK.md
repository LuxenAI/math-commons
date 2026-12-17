# Sharp grid limits when C++ can finish two characters ahead

For the 13,977 mixed Kanji and Hanzi cells admitting an aligned
declaration, **no input fitting 26-L with a lead of at most two can
need more than 30-L when aligned**. Both capacities can be filled at
once. The [672-byte input](out/native-peak/L-fill.txt) takes exactly
[13,880 bits](out/native-peak/L-fill-aligned.png) and
[10,960 bits](out/native-peak/L-fill-best.png). Even one extra required
bit on the aligned side would contradict the bound.

## Scope and records

Use the [native reader contract](NATIVE_EXACT.md). Every input is a
nonempty sequence of prescribed two-byte cells. Require at least one
ECI declaration in each plan. Keep the same Unicode text, exact C++
bytes and correction level. The JS boundaries are fixed by the
[alignment theorem](CORE_NATIVE_ALIGN.md). The aligned reader must
also finish each C++ scalar at that exact boundary. The competitor
may have up to two more **completed** C++ scalars than JS scalars at
any such boundary. A pending UTF-8 prefix does not count. A negative
lead cannot return to zero. Both sides must fit a single Model 2 QR.

| Level | Sharp area pair | Grid area saved | Largest version drop |
|---|---|---:|---:|
| L | [28 → 24](out/native-peak/L-area.txt) | 23.27% | [5](out/native-peak/L-drop.txt) |
| M | [29 → 25](out/native-peak/M-area.txt) | 22.61% | 4 |
| Q | [36 → 32](out/native-peak/Q-area.txt) | 18.89% | 4 |
| H | [38 → 34](out/native-peak/H-area.txt) | 18.04% | 4 |

The table compares minimum versions, with grid sides 17 + 4v before
the quiet zone. The separate five-version example goes from 40-L to
35-L. Each row has its own input. The [shortest possible reduction](NATIVE_LIMIT.md)
uses 85 cells. At a lead of three [larger savings](NATIVE_DOT.md) are
possible, with a Java compatibility cost.

## Two price coordinates

Test a putative pair of versions v > u. The smaller declared plan must
fit u. The aligned price must exceed the capacity at **v − 1**, using
the widths at v − 1. This distinction matters at the band boundaries.
Write X for the aligned price at those widths and Y for the shifted
price at the widths of u. Both include all headers before termination.
The checker constructs a possibly more expensive aligned spelling
and prices the cheapest modes on the proposed assignments. Consequently
a counterexample still needs the constructed X high and the computed Y
low. Any over-capacity arithmetic uses formal prices. A calculated fit
has enough count bits because each cell costs at least 13 payload bits.

Break the competitor at common boundaries with no pending prefix.
An interval where the readers depart and then first agree is called
a shift. The [local transition proof](CORE_NATIVE_SHIFT.md) forces the
first declaration of a shift to be 15 and its last to be 26. Neither
can be shared with an aligned neighbor, which uses 20, 29 or 30.
Two consecutive shifts cannot share a declaration either. Hence
shifted prices add across intervals. Concatenating independent aligned
encodings gives an upper bound on the aligned price.

## From raw readings to bit prices

The [annotated transition generator](core_native_shift.py) enumerates
the permitted native words and their outputs on the pinned C++ pages.
Exclude the twelve words with no aligned declaration. A state holds
up to two completed scalars still awaiting JS and an unfinished
UTF-8 prefix. The [checker](native_peak.cpp) follows every transition
from the opener and then walks backward from the terminal through the
reachable set. It finds 2,105,869 reachable states, of which **45,281**
can finish. Keeping extra prefix and output possibilities for the
excluded characters accounts for 106 more initially reachable states
than in the [independent gain proof](NATIVE_LIMIT.md). Both checks find
the same number of viable states.

Use native Kanji on 20, native Hanzi on 29 and the middle dot on 30
as a concrete aligned spelling. For the competitor retain its actual
assignment. Outside the narrow band Byte cannot improve on native
for any compatible word. Add the last aligned page, last shifted page
and mode to the state. This gives 131,090 priced states with 379,966
edges including the opener. Each edge adds 13 payload bits, 12 for
each assignment change on the respective side and the applicable header
when the page or mode changes.

For narrow widths reduce every new wide header by five bits. Four
cover the width difference. The fifth allows the one-bit saving for a
singleton Hanzi run on 29. It is harmless to grant it to every run.
The minimum price of even this relaxation is **2,054 bits** per shift,
above 9-L's 1,856. No improvement can end in versions 1–9.

## Three inequalities for a shift

| Widths for X | Widths for Y | Every shift satisfies |
|---|---|---|
| Wide | Wide | 25Y − 19X ≥ 17,958 |
| Wide | Middle | 200Y − 143X ≥ 143,951 |
| Middle | Middle | 191Y − 143X ≥ 136,410 |

For each row give an edge of prices x,y the integer weight by − ax,
where a multiplies X and b multiplies Y. Starting at the opener, compute
labels d with d(start) = 0. Check every edge i → j satisfies

    d(j) − d(i) ≤ b y − a x.

Summing leaves the terminal label on the left. It is exactly the
constant in the row. The checker verifies all inequalities again in
reverse to bound the cost of a completion from any state. The proof
does not require nonnegative individual edge weights.

An ordinary aligned stretch contributes nonnegative weight in every
row. At equal widths copy its plan. In the mixed-width case a grouped
run under an aligned assignment costs at least 39 bits in the middle
band, including its declaration, and increases by at most two bits
when recoded at wide widths. A single aligned page can cover only one
native mode. Thus s bits left for aligned stretches can add at most
s + 2 floor(s/39) to X at wide widths, or s at matching widths.

## Closing the integer gaps

For a proposed v,u define L = capacity(v − 1) + 1 and U = capacity(u).
Any counterexample needs X ≥ L and Y ≤ U. The three inequalities
alone exclude 1,512 of the [1,528 pairs](out/native-peak/excluded.csv)
that could beat an area or version record after excluding narrow fits.
The other sixteen need the following finite check.

* A path through a state has weight at least its forward label plus
  its reverse label. Discard states where this exceeds bU − aL.
* For each exact Y price through U and each surviving state retain
  the largest constructed X. All future increments depend only on
  that state. A larger X at identical Y dominates a smaller one.
  Prune only when even the minimum remaining Y or the reverse weight
  bound rules out completion.
* At a terminal allow another shift to start. Ordinary stretches can
  be moved into the spare budget as an upper bound since all shift
  boundary declarations are distinct. Their contribution to X is
  bounded as above. Every further shift adds positive weight.
* Reject the proposed improvement when even this bound misses L.
  With positive Y edge increments of at most 45, a circular buffer
  of 46 layers suffices.

The [replay](out/replay-native-peak.txt) records the remaining bounds.
For example, at U = 10,960 and L = 13,881 only 2,023 states survive.
The final filtered bound falls below 13,881. These filtered values
apply to candidate violations only. The exact 13,880 example is
consistent with the pruning.

## Attainment and replay

An [87-cell frame](core_native_peak_frame.txt) places the earlier
[eight-cell loop](NATIVE_CYCLE.md) in a cheaper path through the
reader graph. The [generator](native_peak.py) uses 25 repeats and
duplicates the first loop cell for 28-L to 24-L. For the exact fill
it uses 31 repeats and replaces one 豈 spelling by 豈姣 before the
final 比亥. Each output is solved again with unrestricted lead.
Its optimal declared path has peak two, so the bound is attained
under the cap as well. A [separate whole-segment check](native_peak_verify.py)
confirms all three unpadded prices without assuming the lead limit.

All twelve images pass the [eight tested reader builds](out/replay-hanzi-readers.txt).
These ideal-image tests make no guarantee about cameras. The bounds
were derived for the specified reader contract. Priority is unverified.

With the [pinned dependencies](CORE_ORDER.md#replay) and a C++17
compiler, run from the lab root.

    export PYTHONPATH=.deps:.
    python3 -B native_peak.py
    python3 -B native_limit.py
    python3 -B native_dot.py
    python3 -B native_peak_verify.py
    python3 -B -m unittest test_native_peak
    python3 -B native_pair.py out/native-peak/L-area.txt small.png --declared --level L
