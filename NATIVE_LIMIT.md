# The shortest version saving at completed lead at most two

[85-cell input](out/native-limit/M-85.txt) · [Aligned 15-M](out/native-limit/M-85-aligned.png) · [Shifted 14-M](out/native-limit/M-85-best.png)

With a declaration required on both sides, **85 cells or 170 raw bytes**
is the shortest input on which allowing a completed C++ lead of up to
two can reduce the QR version. For the example at M correction the two
prices are **2,927 and 2,911 bits**. The capacity of 14-M is 2,920 bits.
The grid shrinks from 77 × 77 to 73 × 73, saving **10.12%** before the
quiet zone. Both images pass the pinned readers with the same text
and the same raw bytes in C++.

## Scope and inequalities

Use the [mixed native contract](NATIVE_EXACT.md) with fixed text and bytes.
Compare an aligned declared plan with a declared plan in which, at each JS
cell boundary, the number of complete C++ scalars may exceed the number
of JS scalars by at most two. Use the [13,976 strict cells](NATIVE_PAIR.md)
plus the Hanzi cell for ·. These are all 13,977 shared native cells that
admit an aligned declared reading. The other twelve cannot occur in an
input with a finite aligned price.

A shift starts when the readers depart from a common boundary and ends
at their first subsequent common boundary with no residual prefix.
For a **single shift** let n be its number of cells. Let S be the
minimum aligned price minus the cost of the proposed shifted reading
at the same count widths. Both inequalities in each row hold.

| Versions | Bound on 5S | Bound on S | Maximum cycle mean in bits per cell |
|---|---:|---:|---:|
| 1–9 | 47n − 3,943 | 13n − 1,103 | 9.4 |
| 10–26 | 48n − 3,942 | 15n − 1,259 | 9.6 |
| 27–40 | 48n − 3,972 | 15n − 1,267 | 9.6 |

For a stream with multiple shifts sum the bounds over the shifted
intervals. The opener has ECI 15 and the closer 26. These differ from
each other and from all aligned pages 20, 29 and 30. Thus the shifted
intervals are charged independently. The aligned optimum on the whole
stream can only improve on concatenating separate aligned optima.
Aligned stretches cannot add a positive saving.

For n ≤ 84 the bound on S gives at most −11, 1 and −7
respectively. In the middle band both costs, after the mode reductions
below, have the same parity as 13n. Their difference is even, so no
strict improvement is possible. This argument applies at whichever
widths a proposed smaller version uses. At 85 cells the example saves
2, 16 and 8 bits at the respective widths, attaining all three bounds
on S. The [89-cell example](out/native-limit/M-89.txt)
attains equality in the bound on 5S in all three bands, with savings
of 48, 66 and 60 bits. The [exact DP](native_exact.py) also gives these
prices with unrestricted lead on both examples. The checker confirms
its winning plans have peak two.

Prices use the formal bit tariffs for each width band. Some of these
prices exceed the capacity in that band. The cycle means refer to
repeated walks with those tariffs, before imposing physical capacity.
No count field can overflow on a fitting input in its band, by the
13-bit payload lower bound and the [mode analysis](NATIVE_EXACT.md).

## Finite proof

The [local transition proof](CORE_NATIVE_SHIFT.md) fixes the JS cells
and permits a partial C++ scalar only on 26. The [checker](native_limit.py)
enumerates every reading on each allowed cell, then completes partial
UTF-8 scalars by matching the last one or two bytes of each possible
target character. A state stores a queue of up to two completed scalars
awaiting JS and an optional UTF-8 prefix. The unique opener leaves ±.
Each transition consumes the head of the queue and appends the new
C++ output. With the queue empty and a prefix pending, C++ must complete
exactly the current JS character. The empty state without a prefix
is terminal. A negative lead cannot return to zero.

The [reachability check](native_limit.cpp) enumerates 2,105,763 states
from the opener. The reverse search starts at the terminal and visits
only forward-reachable states. It tries zero or one unconsumed character
before the emitted suffix, then restores the consumed queue head or
applies the special empty-queue rule. Exactly 45,281 states survive.
The resulting graph has 131,089 labelled edges including the opener.

For a fixed sequence of ECI assignments, charge 13 bits per cell,
12 per change of assignment including the first, and the native header
for each new combination of mode and assignment. Adjacent matching
combinations merge. Byte on 20 cannot improve Kanji. Byte on 29 improves
Hanzi only for a singleton in the narrow band. Deduct one bit when
opening such a run and refund that deduction at its second cell.

Lift each queue state by the last shifted label, any singleton deduction,
and a vector for the aligned side. For the latter, store the cheapest
aligned cost for each last label and deduction, minus the cheapest
overall. Update by trying all aligned labels on the next cell and
subtracting the new minimum. This retains every option on the 113
Hanzi cells shared by 29 and 30. The subtracted minimum is precisely
the increment of the aligned optimum. Subtract the shifted increment
to obtain the edge gain g. The two 13-bit payloads cancel. Closing
the reachable graph gives 228,339 vertices at narrow widths and
132,506 at each other width.

For a claimed bound dS ≤ an − k the checker constructs an integer
potential h with initial value zero and terminal value −k. It verifies
on every edge from i to j that

    h(j) ≥ h(i) + d g − a.

Summing proves the claimed bound. Summing on a cycle proves its mean
gain is at most a/d. For the first bound in each row, repeatedly deleting
vertices with no incoming equality edge leaves a nonempty graph, hence
a cycle with exactly that mean. Every lifted state is reachable and
can finish, since the price labels do not restrict the underlying
queue transitions. Thus no smaller formal cycle mean can suffice.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay) and a C++17 compiler.

    PYTHONPATH=.deps:. python3 -B native_limit.py

The [log](out/replay-native-limit.txt) includes both minima on the two
inputs, image checks, graph counts and all six potential checks.
