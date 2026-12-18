# An initial three-bit exclusion with no reader lead cap

The [context-sensitive bound](NATIVE_CONTEXT.md) now raises the
40-L price floor to 9,797 bits and excludes 24-L.

**An aligned input requiring 40-L cannot fit 22-L**, even if the
readers can get arbitrarily far apart. For the full set of 13,977
aligned Kanji and Hanzi cells including ·, any declared version
reduction must obey

    463Y − 143X ≥ 510,000.

X is the minimum aligned unpadded bit count at wide widths. Y is
the competing price at middle widths. For a wide candidate, reprice
its segments with middle headers even if some counts would overflow.
This relaxation only lowers the competing price. Both plans use at least one
ECI declaration, preserve the same Unicode text and exact C++ bytes,
and fit one Model 2 symbol at the same correction level. Use the
[pinned reader contract](NATIVE_EXACT.md). The baseline requires
agreement at every character boundary. The competitor must agree
at the end.

To require 40-L the aligned price must be at least 22,497. Then
Y is at least ceil((143 × 22,497 + 510,000) / 463) = **8,050**.
One further bit follows from parity. Both native prices have a
13-bit payload per cell, even headers and 12-bit declarations.
[Replacing Byte segments](NATIVE_EXACT.md) by their native modes
never increases either price at these widths. Use the minimum aligned
price and the reduced competing price, which therefore have the same
parity as the cell count. Any competing plan costs at least this much.

At Y = 8,050 the inequality forces X ≤ 22,497 because
463 × 8,050 − 143 × 22,498 = 509,936. This leaves odd X and even Y,
which is impossible. The resulting lower bound is **8,051 bits**.
Version 22-L holds 8,048 bits. The stronger proof also excludes 8,051.

For each parity, the smallest admissible X gives the weakest bound
on Y. The verifier tries the two consecutive X values starting at
the capacity threshold, rounds each Y up to the matching parity
and uses the smaller result.

## What this rules out

The [driver](native_queue_bound.py) checks all 3,120 level and version
pairs with a version reduction. For an old version v use X ≥ one
more than the capacity of v − 1. For a proposed version u at least
10 use Y ≤ capacity(u). For u below 10 add at most three bits for
each of at most floor(capacity(u)/25) segments, as in the [width
proof](NATIVE_WINDOWS.md). Grid areas exclude quiet zones.

| Level | Best demonstrated | Area ceiling | Drop ceiling | Pair at the ceiling |
|---|---:|---:|---:|---:|
| L | 54.26% | 64.28% | 17 | 38 → 21 |
| M | 52.07% | 62.08% | 17 | 40 → 23 |
| Q | 48.74% | 60.30% | 16 | 39 → 23 |
| H | 44.40% | 57.34% | 15 | 39 → 24 |

The examples are [optimal with lead at most four](NATIVE_CAPS.md).
The unrestricted ceilings are necessary conditions. On the smaller
alphabet that excludes the middle dot, the [six-version ceiling](NATIVE_UNBOUNDED.md)
still applies.

## A potential that charges each waiting character

The proof works one shift at a time. A shift begins at the first
departure from a common boundary and ends at the next complete
return. The opener is ” on 15, leaving ± queued. Use the
[local transition rules](CORE_NATIVE_SHIFT.md) and the
[price of joining two pieces](NATIVE_WINDOWS.md#price-of-a-join).
At middle and wide widths Byte segments can be replaced by native
ones without raising cost. For the shifted stream coalesce compatible
neighbors. For the aligned stream charge each Kanji run on 20 and
count alternations among forced Hanzi pages in each Hanzi stretch.
A dual Hanzi prefix of a stretch can defer its choice.

A residual consists of the UTF-8 prefix p and the full queue Q of
characters already completed by C++ and waiting for JS. A boundary
label l gives the shifted ECI and the aligned label, which is 20,
29, 30 or 31 for undecided Hanzi. Forward and reverse labels refer
to the ends nearest the join.

Use scale S = 10,000 and price W = S(463Y − 143X). The supplied
[integer certificate](native_queue_weights.txt) gives one number V
per scalar and prefix, and one number L per boundary label. A line
with two integers gives a signed key and V. Positive keys are
Unicode scalars. Negative keys denote the corresponding positive
prefix identifier in the [rule table](native_limit.py). Zero has
value zero. Lines with three integers give shifted ECI, aligned
label and L. Define

    D(p,Q) = V(−p) + sum of V(c) over the characters c of Q.

For a forward piece P ending at label l use the adjusted cost

    F(P) = W(P) − D(p,Q) − L(l) + 3(length(P) − 1).

It is zero immediately after the opener. For a suffix T beginning
at label s, let J(l,s) be the scaled join rebate. Use

    H(s) = min over l of L(l) − J(l,s),
    G(T) = W(T) + D(p,Q) + H(s) + 3 length(T).

The terminal suffix starts with no label and J = 0. For matching
pieces of a shift with n cells,

    F(P) + G(T) ≤ W(whole shift) + 3(n − 1).

The queue terms cancel, and H takes a minimum that includes the
actual left label. For a transition consuming c and emitting t,
the change in D is the change of prefix weight plus the weights of
the output characters minus V(c). Special empty-queue rules use
zero input and zero output weights. Thus this difference is local,
independent of the rest of the queue and its length.

The verifier computes the largest such change for each of the 52
cell labels. It checks **every combination** with the 56 boundary
labels, also checking the initial empty suffix in reverse. In both
directions the adjusted cost increases by at least one integer
unit per extension. This includes all 167,895 local rules, with
no assumption about the largest lead.

## Obtaining and checking the numbers

For discovery, assign variables to V and L, a variable z per cell
label, and a trial ratio α. Use unscaled units. Require z to dominate
the local change in D of each rule with that label. For every
previous boundary label l and cell label k, calculate the new label
l' and price increments dx, dy by the exact join formula. Impose

    z(k) + L(l') − L(l) + α dx ≤ dy.

A numerical linear program maximizing α suggested 143/463. Scale
the candidate character and label weights by 463S and round. Shift
all label weights by one common constant to normalize the opener.
The small correction of three scaled units covers the rounding.
The replay relies solely on integer comparisons. Neither numerical
optimality nor a claim that this ratio is sharp is needed.

## Separating the exact searches

Propagate minimum F below 220,000S and minimum G below 290,000S
by a heap. Retain exact scalar tuples, prefixes and labels. Recheck
all relaxations after each search. No retained prefix is terminal.
Record every residual reached by a forward step crossing its limit.
The [replay](out/replay-native-queue-bound.txt) gives

| Item | Count |
|---|---:|
| Prefix labels | 1,895,615 |
| Suffix labels | 2,029,866 |
| Crossing residuals | 3,122,436 |
| Crossing residuals also in the suffix search | 0 |

Both searches happened to reach lead 11 among retained labels. No
queue length test is used. If a complete shift had adjusted price
below 510,000S, follow it while substituting minimum prices at
identical states. Either its terminal is retained or it crosses the
forward limit. At the crossing the original prefix has already paid
at least 220,000S. The suffix and all its shorter suffixes cost less
than 290,000S by monotonicity. That forces an intersection at the
exact residual, contradicting the check.

Every cell costs at least 13 bits. Even the largest symbol has room
for at most 1,819 such cells. The total correction is less than S.
Since 463Y − 143X is integral, each shift contributes at least
510,000. A smaller version requires a shift. The opening and closing
assignments cannot be shared with neighboring aligned stretches,
which contribute nonnegative weight. Concatenating independent
aligned pieces gives an upper bound on X. This proves the inequality
for the entire symbol.

Run from the lab root with the [pinned setup](CORE_ORDER.md#replay).

    PYTHONPATH=.deps:. python3 -B native_queue_bound.py

An [independent cross-check](native_queue_audit.py) minimizes over
all choices for dual Hanzi cells on test strings and compares the
result with **131,072** split prices. It also regenerates one set
of residuals for every local rule in both directions, including
the special empty-queue continuations. See the [audit log](out/replay-native-queue-audit.txt).

    PYTHONPATH=.deps:. python3 -B native_queue_audit.py

Historical priority remains unverified.
