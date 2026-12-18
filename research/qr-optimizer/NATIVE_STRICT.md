# A one-bit exclusion for strict 29-Q to 24-Q

For the [strict native comparison](NATIVE_RUN_GRID.md), the
minimum aligned price of an input requiring 29-Q must be at least
6,969 bits. To fit 24-Q a competing plan would have to spend at most
5,312. **Every such reduction needs at least 5,313 bits.** The
bound applies without limiting either reader's lead. Attainment of
the lower bound is open.

This comparison fixes Unicode text, two raw bytes per character
and correction level. Both plans must declare a character set.
The aligned plan must agree on every character boundary, the
competitor at the end. The 13,976 cells here exclude the middle
dot and all cells without an aligned spelling. The [full-alphabet
comparison](NATIVE_CARRY.md) allows middle dots and gives
different results.

| Level | Prior area ceiling | New area ceiling | Pair at new ceiling | Six-version candidates |
|---|---:|---:|---:|---:|
| L | 31.97% | 31.15% | 31 → 25 | 6 |
| M | 31.15% | 30.36% | 32 → 26 | 5 |
| Q | 27.81% | 27.07% | 30 → 25 | 3 |
| H | 26.36% | 26.36% | 31 → 26 | 2 |

Among 3,120 proposals, the number passing the necessary tests
falls from 406 to **395**. Three six-version drops are excluded.
Both 30-L to 24-L and 31-M to 25-M miss by at least 21 bits, and
36-L to 30-L misses by at least 10. The table bounds relative grid
area savings before the quiet zone. A [stronger pair of charges](NATIVE_STRICT_GRID.md) later
rules out eight more six-version moves, including all remaining
possibilities at Q and H. Attainment of these ceilings and historical priority remain
open.

## What a shift costs

Use the [local rules](CORE_NATIVE_SHIFT.md) and [run
charges](NATIVE_COSTCUTS.md). A shift leaves a common boundary
and continues through the first complete return. The opener ” on
15 leaves ± queued. The last cell is 亥 on 26. If n counts
cells, r mode runs, e effective assignment runs, and jK and jH
assignment changes within runs of Kanji and Hanzi respectively,
the new bound is

    D = 91(n − r) + 258e + 301jK + 387jH ≥ 13,129.

This holds for shifts fitting within one symbol. Charge 258 for
the first cell. Each adjacent pair costs 91 for the same mode,
258 for a page change, and an additional 301 or 387 when both
occur. Write C(i,k) for **100 times** this adjacent cost at labels
i and k. The label encodes twice the effective ECI plus 1 for
Hanzi or 0 for Kanji. Set C to zero if either label is absent.

## Integer weights for the pending characters

Use the [live symbol projection](NATIVE_MINIMUM.md) in both
directions. Forward from ±, admit outputs and the new prefix
when the input and previous prefix are possible. Backward from
empty, admit the input and previous prefix when all the outputs
and the new prefix are possible. Keep the absent-character marker
in each direction. Delete rules with missing endpoints, repeating
to stability. Every actual shift survives by induction along its
prefixes and suffixes. From 167,358 local rules this leaves 128,358,
with 8,379 nonzero scalars and 365 prefix states including empty.

The [weight file](native_strict_weights.txt) starts with the scale
100, a correction of 1 per step and two row counts. The next 8,744
rows give a signed key and its value V. Positive keys name scalars,
negative keys name pending UTF-8 prefixes by their negated index,
and V(0) = 0. At prefix p and queue Q define

    Z = V(−p) + sum of V on Q.

The remaining 37 rows give label k and two boundary values L(k)
and H(k). For discovery, we sampled how often each scalar occurred
in small forward and reverse searches. A linear program favored
larger Z on common reverse queues and smaller Z on common forward
queues, subject to nonnegative forward increments. We scaled the
result down before rounding. Verification needs only integers.

The [driver](native_strict.py) checks min L = 0 and
H(k) = min over i of L(i) + C(i,k). Put H(empty) = 0. For a
prefix A ending at label i, count D(A) including the opener.
For a suffix B beginning at j, use only its internal adjacent
charges Dint(B). At the meeting residual define

    F(A) = 100 D(A) − Z − L(i) − 26,673 + length(A) − 1,
    G(B) = 100 Dint(B) + Z + H(j) + length(B).

Both searches start at zero. For F the initial queue value is
V(±) = −873 and L(31) = 0. For G the empty terminal has zero
queue and prefix weight. At a join the Z terms cancel and H(j)
is at most L(i) + C(i,j). Thus

    F(A) + G(B) ≤ 100 D − 26,673 + n − 1.

On a rule with label k, write z for the change of Z in forward
order. The untouched queue entries cancel. To get z, subtract
the incoming prefix and consumed character weights, then add the
outgoing prefix and emitted character weights. An empty-queue
continuation changes only the prefix. Grouping by k, take the
largest z and verify for every possible i and j

    C(i,k) + L(i) − L(k) + 1 − z ≥ 0,
    C(k,j) + H(k) − H(j) + 1 − z ≥ 0.

These are the increments when extending a prefix or prepending a
cell to a suffix. Include the empty suffix. Both minima are zero.

## Disjoint cuts

The [C++ checker](native_strict.cpp) keeps the full queue, prefix,
mode and page. It propagates the least adjusted cost in ascending
integer order, processing new equal-cost states before advancing.
The search uses the same [exact transitions](NATIVE_COSTCUTS.md#separating-the-two-searches)
as before. With a pending prefix on the forward side, it can
reject a state if no continuation can either close the prefix or
survive the next 13 steps. At the lookahead limit it keeps the
state. The queue buffer is checked on every expansion and safely
holds each successor. No path is rejected by a lead cutoff.

| Search | Exclusive limit | Labels | Largest retained lead |
|---|---:|---:|---:|
| Forward | 581,000 | 9,828,018 | 12 |
| Reverse | 707,000 | 9,570,695 | 13 |

No retained forward state is terminal. There are 12,912,782
distinct fingerprints of the residual just after a forward step
reaches or crosses 581,000. None occurs at a reverse label. A hash
collision could add an apparent intersection but cannot hide one.

If 100 D − 26,673 + n − 1 were below 1,288,000, consider the
first forward step outside the retained states. The preceding
minimum plus that step already reaches the forward limit, so
the true prefix does too and the crossing is recorded. The
remainder has G below 707,000. Every shorter suffix has at most
that G by the reverse inequality. The reverse search must then
reach the recorded residual, a contradiction.

Every cell needs at least 13 bits, so n ≤ 1,819 even at 40-L.
Consequently 100 D ≥ 1,288,000 + 26,673 − 1,818 = 1,312,855.
Rounding up gives the claimed 13,129.

## Capacity replay

Substitute the new bound into the [integer run count
test](NATIVE_RUN_GRID.md). A saving needs a shift. Opening and
closing pages cannot be shared with aligned stretches or another
shift. Joining mode runs only adds to the same-mode count and
possible splits. Thus the proof for complete inputs still applies.
The independent bound e + jK + jH ≥ 33 and the narrow-width
rebate remain unchanged. Use C++17 and the [pinned packages](CORE_ORDER.md#replay).

    PYTHONPATH=.deps:. python3 -B native_run_grid.py
    PYTHONPATH=.deps:. python3 -B native_strict.py

The [log](out/replay-native-strict.txt) gives all further
exclusions and the remaining six-version pairs.
