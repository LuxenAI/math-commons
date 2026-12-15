# A lower bound that grows with the extra Byte count

Fix the same Unicode text, concatenated raw bytes and correction
level in the [paired Model 2 grammars](README.md). Let X be the
least strict bit price at narrow count widths. Let Y be the price
of **any** expanded plan, measured at narrow widths. Count t by
summing the number of bytes beyond one per Byte-mode scalar.
Native cells contribute nothing to t. Assume the input admits a
strict spelling. Ignore count limits for the bit-price model.
Any price fitting a physical symbol of versions 1–9 respects
the corresponding limits.

For X ≥ 267 the following bound holds for all lengths.

    Y ≥ 2 ceil(X/8) + 112 + 3t.

A second calculation gives 2 ceil(X/8) + 113 + 2t, which is
one bit stronger at t=0 and much faster to check.

Both bounds apply without a threshold on X if the expanded plan
contains an incompatible Hanzi cell. There is no hypothesis on
segment order or how far Y lies above the periodic minimum.
The coefficient of t gives extra information beyond the
[earlier affine bound](STAIRCASE.md) for t ≥ 2. The intercept at
this coefficient is sharp. Holding the value at t=1 fixed, three is the [largest whole-number
coefficient](SLOPE_CEILING.md). The [sharp real coefficient](SLOPE_LARGE.md)
is 85/23. Historical priority is unverified.

For example, a strict version 7-Q symbol must have X ≥ 609,
so at t=15 this bound forces Y ≥ 311. For this particular
version pair the [short-interval calculation](PERIOD_Q15.md)
is stronger. The value of this inequality is its coverage
over all X and t.

## Declared incompatible plans

Use the [greedy strict cover](BOUND224.md) of any strict spelling.
Allocate eight bits per raw byte plus 24 per declared Byte run.
The total G is a multiple of eight with G ≥ X. At a cut we may
use separate runs on either side. The following quantity is bounded
below by the sum of its charges on a retained positive interval.

    F = 4Y − G − λt, with λ = 12 or 8.

Keep an expanded lead in either orientation around the shared
Hanzi dot. A non-ASCII Byte word of length n adds (24−λ)(n−1) to
F before joins. A native cell adds 4·13−16−24 = 12. Every saved
strict opening adds 24. Retained headers and declarations add four
times their bit price. All omitted charges are nonnegative. In
particular ASCII scalars have equal length on both sides and cost
at least three bits per scalar, so their rotations may be free.
The payload charges use expanded lengths globally. Equality of raw
lengths justifies this even at a boundary crossing.

A violation has F ≤ 456−λ, since the full score is a multiple
of four. This gives ceilings of 444 and 448. Search from every growing first pair, including
crossings, using the [finite sweep](sweep.cpp). The state keeps
the nonempty pending bytes, current page and mode, common strict
assignment mask, whether a mark has occurred, first mode and
initial crossing flag. A transition cancels the strict word from
the front of the pending bytes followed by the expanded word.
When the strict mask intersects the next mask, intersect and add
24. Otherwise start a fresh run. The longest compatible prefix
minimizes the number of runs. Both exact alignment and crossing
are accepted exits after the mark.

Only the smallest score for a common state matters. Neither the
absolute price nor its residue affects the suffix, so all prices
can share a single search table. Every increase of queue length
costs positive score. Zero-price steps cannot increase length.
A score cutoff therefore bounds the finite set of states even
when the number of scalars is unbounded. The implementation may
evict stored entries and visit them again. Eviction never removes
a scheduled expansion. The run must empty its work list.

The [tail tests](BOUND352.md) still apply. Before the dot
reserve its 12-point body, its opening unless already on 30,
and at least one later assignment change worth 96. In reverse,
an implicit Latin-1 tail cannot be the sole exit. After the dot
on a singleton page, fewer than 96 points forward or 48 reverse
preclude changing the label. At short queues use the exact
same-page reachability test. Longer queues are expanded on that
page without a price or word limit. The bounded-price lookup
is inactive in this search. There is no terminal contact in
either direction, so F ≥ 460−λ.

## Undeclared incompatible plans

The [implicit bound](IMPLICIT_PRICES.md) gives 4Y−G ≥ 800.
At t ≥ 1 there is also a Byte header, a Hanzi header and a cell,
giving 4Y−G ≥ 124+24t directly. Subtracting λt from the larger
of these bounds suffices at every t. The replay checks the integers
through the crossing of the two lines and the subsequent slope.

## Copyable plans

It suffices to show 4Y−8 ceil(X/8)−λt ≥ 460−λ. At Y ≥ 360 use
X ≤ 8Y/5, from [copying the mode groups](V1.md), together with
t ≤ 3Y/32 and 8 ceil(X/8) ≤ X+7. Each four-byte word contributes
three to t at price 32 and shorter words have smaller ratios.

At Y < 360 use X ≤ Y except for implicit Shift JIS. In that case
let n be the count of Shift JIS groups and k the number of
Hanzi groups. The groups alternate after ignoring neutral segments.
With n positive, k is between n−1 and n+1. A Shift JIS group with
e extra bytes costs at least 20 if e=0, otherwise 12+16e, since
every extra byte comes from a two-byte word. A Hanzi group costs
at least 29 and a group with multiple cells at least 42. Thus

    r = Y − 20n − 29k − 8t − 8 max(0,t−n) ≥ 0.

A single Hanzi cell can be copied as declared Byte on 29 for
12+12+16=40 bits, at most eleven more than its original price.
Other groups add at most 12. Hence X ≤ Y + 12n + 11k + min(k,floor(r/13)). The finite
check maximizes X for every Y,t under these conditions. The largest
X escaping the inequality is 266 for λ=12 and 265 for λ=8.

## Attainment and checks

The [cycle family](LONG_PRICES.md) has t=1, X=32n−8 and Y=8n+113
for n ≥ 32. This gives equality at every n in the price model.
The [strict](out/excess-slope/58-strict.png) and
[expanded](out/excess-slope/58-expanded.png) L symbols at n=58
cost 1,848 and 577 bits. The replay also checks n=32 through 35
in both readers.

Run `python3 excess_slope.py` after [setup](README.md) and the
implicit and cycle proofs. Add `--slope 8` for the smaller check.
The runs use the same transition list and fixed-page index.
Traversal counts include revisits after table eviction.

| λ | Forward visits | Reverse visits | Accepted contacts |
|---|---:|---:|---:|
| [12](out/replay-excess-slope-12.txt) | 51,622,942 | 54,857,599 | 0 |
| [8](out/replay-excess-slope-8.txt) | 993,601 | 1,591,609 | 0 |
