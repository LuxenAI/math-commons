# The exact cost of a periodic reader lead

For each positive integer q, let C++ stay q completed characters
ahead of JavaScript throughout a repeatable part of a declared QR
stream. For the [13,977 aligned native cells](NATIVE_FOUR.md), the
minimum shifted to aligned bit ratio **depends on the parity of q**.
All positive even leads have the same minimum. At odd leads of
three or more the ratio approaches the even value from above.

This result fixes every JS scalar and its two raw bytes. Both plans
require an ECI. Compare unpadded cyclic prices X for the aligned
optimum and Y for the competing reading, including the wraparound
transition. Equivalently take the linear terms under arbitrarily
many repetitions at the specified count widths. This formal pricing
omits QR capacity limits. Entry and exit are separate from this
theorem. See the [finite examples](NATIVE_SHORT.md) for actual
single symbols.

## Formula

Use the X row at the aligned width and the Y row at the competing
width. The table covers all six comparisons in which the competing
width band is no higher than the aligned one.

| Quantity | 1–9 | 10–26 | 27–40 |
|---|---:|---:|---:|
| A | 81 | 86 | 90 |
| B | 106/3 | 36 | 110/3 |
| δ | 1 | 0 | 0 |
| X for the ten-cell lead-one period | 385 | 410 | 430 |
| Y for the ten-cell lead-one period | 291 | 314 | 334 |

For q = 1 divide the last two prices as Y/X. Otherwise put
k = floor(q/2) and d = q mod 2. The sharp minimum is

    R(q) = (k B + 13d) / (k A + (13 + δ)d).

For example, against wide aligned prices at middle shifted widths,
the minimum is **2/5** at every positive even lead, **49/103** at
lead three and **85/193** at lead five.

## Attainment

For q ≥ 2 repeat blocks of q Hanzi cells. Each block contains k
copies of · followed by x, alternating as ·x·x and so on.
If q is odd append one extra x. Use these six choices of x in turn.

    ←   ∩   ℃   ⊥   ￥   ＄

Read every cell on 30 except ℃ on 28. The dot reproduces itself.
Each x yields the next x in the ring and ＄ yields ←. Hence each
output equals the input q positions ahead. The cyclic queue returns
to its starting state. An aligned plan must alternate 30 on the
dots with 29 on the other runs. Each single x between dots thus
costs A together with the following dot. The extra x in the odd
case adds 13 payload bits and cancels a singleton discount of δ.
Each pair contributes 26 shifted payload bits per block and two
declarations with headers per six blocks. If two copies of ℃ are
adjacent they share one declaration and one header. This gives B,
plus 13 for the extra x. At q = 1 the [two-page construction](NATIVE_EVEN.md)
uses a ten-cell turn. The [checker](native_parity.py) prices the
cycles directly, including all singleton discounts.

## Why dots stay in place

A constant completed lead forces exactly one output per cell.
A fresh word cannot emit a character and start an unfinished UTF-8
scalar. With a prefix throughout a period all the scalars have two
UTF-8 bytes, since none is ASCII and the average length is two.
The [finite check](out/replay-native-parity.txt) finds 20 candidate
rules. A cycle needs identical sets of incoming and outgoing prefixes
and identical sets of consumed and emitted scalars. Applying these
two necessary tests twice leaves no rule.

For complete words draw an arc from each JS scalar to its C++ output.
Stepping q positions at a time gives closed walks, so retain only
arcs internal to strongly connected components. Exactly 15,958
of 26,258 arcs survive. The only recurring arc involving · is its
self-loop on 30. Thus the dot positions repeat every q cells, even
if the period has a different length. Taking a common multiple
of q and the period makes the following averages finite.

## Pricing the gaps

Suppose the period contains a dot. Each gap starts just after a dot
and includes the next dot. Let g count the non-dots in the gap.
Both readers have a fixed Hanzi boundary label on 30 at each dot.
This allows charging every gap independently, including transitions
into its final dot.

Let R denote the proposed minimum at the current q ≥ 2. A gap with
g = 0 contributes 13(1 − R) to Y − R X. For g = 1 and g = 2 the
following bounds hold **on average over all copies at one position
modulo q**.

| g | Lower bound on Y − R X |
|---|---:|
| 1 | B − R A |
| 2 | B + 13 − R(A + 13 + δ) |

Here is the finite certificate for the averages. Mark a component
active if it has a recurring Hanzi arc read on 30 but forced to
29 when aligned. There are five such components with 21 scalars
in total. Activity of a position does not change on advancing q
steps. Give every active scalar the integer rank from the
[earlier projection](native_three.py), computed without dot arcs.
In a gap let Δ be the mean output rank minus input rank over its
active positions, or zero when none is active. Over repeated copies
of the same gap this difference telescopes to zero.

The checker groups all recurring non-dot arcs into 18 classes by
page, native mode, allowed aligned pages, activity and rank change
on active positions. For every one- and two-position combination it
uses the [exact segment charges](native_limit.py) and verifies

    Y − R X ≥ entry in the table + (B − 26) Δ.

Testing the two endpoints B/A and (B + 13)/(A + 13 + δ) suffices
because both sides are affine in R. This checks 684 inequalities per
band pair. Requiring no compatibility between adjacent classes only
enlarges the tested set.

For g ≥ 3 the lead is at least four, so R ≤ R(5). Each pair of
native mode changes obliges Y to pay both native headers, allowing
a one-bit discount for narrow Hanzi. X can pay both of its headers
and declarations and at most two additional Hanzi openings in the
whole gap, one at each dot boundary. Inside non-dot stretches use
20 on Kanji and 29 on Hanzi. The checker confirms the two shifted
headers cover R times the aligned pair. If h is the aligned Hanzi
header plus declaration, it also checks

    52(1 − R(5)) > 2h R(5).

These gaps therefore contribute at least 13(g − 3)(1 − R).

For even q all the bounds just obtained are nonnegative. For odd
q = 2k + 1 ≥ 3 put D = R A − B, which is positive. Then
kD = 13(1 − R) − Rδ. The dot pattern occupies an odd number of
cells, so at least one gap has even g. A gap with g = 0 covers
k losses of D. A gap with g = 2 covers k − 1 losses. Any larger
even g contributes at least 13(1 − R), also enough. In each case
the remaining space permits no more than that many gaps with g = 1.
Thus summing over the q positions gives Y ≥ R X.

## Cycles without a dot and the lead-one exception

Without dots use 20 and 29 on the aligned side. If modes alternate
at all, each pair of mode changes costs Y at least both shifted
headers, less at most one narrow singleton bit. X pays at most
its two headers and declarations. There are at least two payloads
per such pair. The checker verifies that this ratio exceeds R(3)
in all six comparisons. Extra payloads only increase the lower bound.
A single mode has ratio at least one.

When q = 1 the dot pattern is either all dots or absent. In the
second case, write n for length, r for cyclic mode changes and e
for cyclic assignment changes. In a run of one page at most two
positions can use the [bounded mode for that page](NATIVE_PERIOD.md),
by the verified ranks. Hence r ≤ 5e, including one boundary per run.
If there is only one page the mode cannot vary on a cycle.

For r > 0 the ordinary aligned spelling costs at most 41r or 43r
at middle or wide widths, plus 13(n − r). At narrow widths at
least r/2 − (n − r) Hanzi runs are singletons. Thus X is at most
38.5r + 14(n − r). For Y charge one native header at each mode
change and 12e. At narrow widths each page-29 run contains at most
two Kanji positions, so at most three singleton Hanzi segments can
need a discount after coalescing. At most e/2 runs use page 29.
The effective declaration term is at least 10.5e. Substituting
e ≥ r/5 yields the last row of the formula table per ten changes,
plus 13(n − r). All lead-one ratios are below 13/14, so the extra
payloads cannot improve the minimum.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay) and run

    PYTHONPATH=.deps:. python3 -B native_parity.py

The verifier checks the rank inequalities and constructions through
lead 64. The formula and proof apply at every positive integer lead.
The [entry and exit construction](NATIVE_CLOSE.md) closes each period
into a finite reading. Historical priority is unverified.
