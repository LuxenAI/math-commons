# The largest declared L reduction is 54.26% at any reader lead

The [subsequent unrestricted proof](NATIVE_RECORDS.md) settles all four
area and version-drop records and strengthens the bounds below.

The smallest possible destination from **40-L is 26-L**.
Version 25-L misses the necessary price by 65 bits. Across every
starting version at L, a [39-L input](out/native-boundary/L-39.txt)
reaches **25-L**, saving 16,240 of 29,929 modules and 14 versions.
Both savings are optimal. No limit on the reader lead is needed.
The [wide proof](NATIVE_WIDE.md) adds optimal version drops of
12 at Q and 11 at H.

## Scope

Use QR Model 2 and the [declared native model](NATIVE_EXACT.md).
Each input fixes Unicode text, two C++ bytes per character, and
correction level. Each of the 13,977 eligible cells has an aligned
Kanji or Hanzi spelling. Both encodings require a character-set
declaration. In the baseline, the two pinned readers agree at
every character boundary. In the competitor, they must recover
the same text and the C++ reader must return the same bytes at
the end. We use zxing-cpp 2.3.0 Plain and @zxing/library 0.23.0
on Node 24.22.3. The images are synthetic and the [two Java
controls](out/replay-hanzi-readers.txt) replace · with ・.

X is the minimum aligned price at wide widths, used at versions
27–40. Y is the competing price at middle widths, used at versions
10–26. Prices count bits before the terminator and padding. A version
reduction under this contract implies

    5Y − 2X ≥ 6,365.

As in the [previous bound](NATIVE_CONTEXT.md), we may convert Byte
runs to native mode, coalesce compatible segments and use the
cheapest aliases at these widths. For a wide destination, reprice
at middle widths ignoring any count overflow to obtain a lower
bound. For versions 1–9 allow [three additional bits per possible
segment](NATIVE_WINDOWS.md). Count overflow does not affect true
fits at their own widths. The two native prices have the same
parity because all headers and ECI charges are even and every cell
contributes 13 payload bits.

At 40-L, X ≥ 22,497 because 39-L holds 22,496 bits. Hence
Y ≥ ceil((44,994 + 6,365)/5) = 10,272. At X = 22,497 parity
forces at least 10,273. At X ≥ 22,498 the inequality alone
forces at least **10,273**. Version 25-L holds
10,208. A [523-cell witness](out/native-cut/L-40-best.png)
fits 26-L at [10,475 bits](NATIVE_CUT.md). The unrestricted price lies
in the interval [10,273, 10,475].
At 39-L the same test gives 9,921, above 24-L by 529 bits.

The [checker](native_carry.py) enumerates all 3,120 smaller
destinations, starting each parity at its least possible X above
the preceding capacity. This removes 114 more proposals, leaving
789. At 39-M, X ≥ 16,817 implies 5Y ≥ 39,999. The first possible
Y is 8,000, but it requires an even X of at least 16,818. That
would give 5Y ≥ 40,001. This excludes 25-M by **one bit**.
The [width refinement](NATIVE_FAST.md) rules out eight more pairs
without changing these ceilings. The L result excludes all 481
pairs with larger relative savings.
Grid area omits the white quiet zone.

| Level | Attained saving | Ceiling | Largest possible drop, upper bound | Pairs still possible |
|---|---:|---:|---:|---:|
| L | 54.26% | 54.26% | 14 | 237 |
| M | 52.07% | 53.27% | 14 | 216 |
| Q | 48.74% | 50.13% | 13 | 182 |
| H | 44.40% | 47.79% | 12 | 154 |

## Remember a dot across ambiguous spellings

A shift starts at a common boundary when the readers first disagree
and ends on their first full return. It opens with ” on assignment
15, leaving ± in the queue. It ends with 亥 on 26. The [transition
enumeration](native_limit.py) derives these conditions from the
[decoding rules](CORE_NATIVE_SHIFT.md).

At a JS boundary write p for the unfinished UTF-8 prefix and Q for
the ordered queue of complete characters C++ has read ahead. Carry
one bit of memory for each reader. Initialize it to zero afresh
at the start of each shift. Update on a complete Unicode scalar c.

* For any of the 113 scalars with a Hanzi spelling valid on both
  29 and 30, leave the bit unchanged. This includes ”. Membership
  depends only on the scalar, even when it appears in another mode.
* Otherwise set it to one for · and zero for every other scalar.

A character with two page choices need not interrupt a forced
alternation between pages. Carrying the bit past those characters
keeps that information available to the proof. Let i and o be the
JS and C++ bits. Starting at i and reading Q gives o.

The [integer certificate](native_carry_weights.txt) gives two
coefficients a,b, 368 nonempty prefix prices P, 119 boundary
prices L(k,i,o) and two prices V(c,0), V(c,1) per scalar. P(0) = 0.
The file uses [the previous format](NATIVE_CONTEXT.md). A label k
contains the competing assignment and the aligned page, using 31
for undecided Hanzi. Apply the [join rule](NATIVE_WINDOWS.md#price-of-a-join).

Define D(p,Q,i) as P(p) plus the sum of V(c,bit) on Q using
the bit immediately before c. A transition consumes the queue head
and appends zero, one or two scalars. To find ΔD, change the prefix
price, subtract the head price at i and price the new tail from o.
All interior terms cancel. For 15 special rules an empty queue
produces and consumes the same scalar. Only the prefix price changes
in D, but both bits must still update on that scalar.

## Three exact rates for repeatable walks

For W = bY − aX and join rebate J in the same units, define the
following for prefix A ending with k and suffix B starting with s.

    F(A) = W(A) − D(p,Q,i) − L(k,i,o)
    H(s,i,o) = min over stored k with flags i,o of L(k,i,o) − J(k,s)
    G(B) = W(B) + D(p,Q,i) + H(s,i,o)

The true join is included, so F(A) + G(B) ≤ W(AB). The normalization
gives F = 0 just after the opener. The empty terminal suffix uses
s absent, zero join rebate, an empty queue and two zero flags.

For each of 167,895 rules and every applicable pair of old flags,
compute ΔD and the two new flags. Group by label and both flag
pairs and retain the largest ΔD. Checking all 329 groups takes
9,681 forward inequalities and 18,753 backward ones. In both
directions the minimum price increment is zero. These are integer
checks, including for the two additional [wide](native_carry_wide.txt)
and [middle](native_carry_middle.txt) certificates.

| X widths | Y widths | a | b | Minimum cycle Y/X | Matching cycle X, Y |
|---|---|---:|---:|---:|---:|
| Wide | Middle | 1,776 | 4,440 | 2/5 | 540, 216 |
| Wide | Wide | 1,903 | 4,671 | 11/27 | 540, 220 |
| Middle | Middle | 2,664 | 6,364 | 18/43 | 516, 216 |

A closed walk returns to the same prefix, queue, boundary label
and flags. Summing the forward inequalities cancels the potentials,
so bY ≥ aX on the walk. The [twelve-cell cycle](NATIVE_DOT.md)
returns to the queue ·←. Between successive turns the aligned
reading changes page twelve times and the competitor twice. The
same labels and flags recur after a turn. These rates are sharp for
repeatable walks with the stated widths, ignoring symbol length and
count overflow. The [remaining three width pairs](NATIVE_NARROW.md)
have matching cycles too. Only the first row is used for this grid proof.

## From a cycle rate to a finite-symbol bound

Project each rule onto sets of possible scalars and prefix states
as in the [strict proof](NATIVE_STRICT.md). Forward from ± and
backward from empty, retain the missing-scalar marker and iterate
to stability. Induction on real prefixes and suffixes keeps every
rule on a complete shift. This leaves 128,960 rules.

The [C++ search](native_carry.cpp) computes minimum F below
2,557,440 and minimum G below 3,094,680. The terminal G is −2,542, so
the reverse search stores distance from that initial value. Exact
integer buckets include zero-price edges. The open-addressed
table compares the entire queue, pending prefix, boundary label
and JS bit. In reverse, try each matching output suffix of length
zero through two, prepend the consumed scalar and try each preceding
JS bit consistent with its update. Recompute the C++ bit from
the prior queue. A special rule requires an empty remaining queue.

Two lookaheads reject dead ends. At a pending prefix the first
tries up to seven further steps, accepting as soon as the prefix
clears or depth runs out. While a prefix remains pending the
completed lead cannot change. The reverse check tries five prior
steps, accepting on reaching any possible opener, on running out
of depth or on reaching its storage limit. Both ignore prices and
may retain extra paths. Neither can discard a complete shift.
Stored queues have an asserted capacity of 127. Exceeding it fails
verification. No branch is pruned for exceeding a lead bound.

The [full replay](out/replay-native-carry.txt) visits 137,209,643
forward labels and 121,052,931 reverse labels. The largest stored
leads are 12 and 13. No retained prefix reaches the terminal.
For each forward edge reaching or exceeding the threshold, store
a fingerprint of the resulting prefix and queue. None of the
163,323,134 distinct fingerprints occurs in the reverse set. Dropping
boundary information and hashing can introduce extra matches.
Equal residuals necessarily have equal fingerprints, so an empty
intersection is conclusive even if collisions occur.

Suppose a complete shift had W below the sum of the thresholds.
Follow it to the first state absent from the forward table. Its
predecessor is retained and its minimum plus the edge cost reaches
the threshold, so the crossing was recorded. Its actual F is at
least 2,557,440. The join inequality forces the suffix G below
3,094,680. By monotonicity every shorter suffix is within that
threshold as well. The reverse search must therefore match the
crossing, a contradiction. Thus

    4,440Y − 1,776X ≥ 5,652,120 = 888 × 6,365.

A version saving requires at least one shift. The competing
assignments 15 and 26 at the two ends cannot merge with adjacent
aligned stretches or with each other. Aligned stretches have
nonnegative W. Pricing aligned pieces separately can only raise X.
Adding their bounds proves the inequality for the full symbol.

## Reproduce the proof

With the [pinned dependencies](CORE_ORDER.md#replay) and C++17 run

    PYTHONPATH=.deps:. python3 -B native_carry_audit.py
    PYTHONPATH=.deps:. python3 -B native_carry.py
    PYTHONPATH=.deps:. python3 -B native_cut.py

The [independent audit](native_carry_audit.py) recomputes
1,007,310 full queue changes and compares a Python heap search
with the compiled implementation at smaller thresholds. It checks
9,292 forward states, 9,403 crossings and 2,796 reverse states.
The full proof is the second command and needs several GB of RAM.
A linear program suggested the weights after splitting scalar
classes with unbalanced individual flows. With the rate fixed
at 2/5, a second program used observed symbol counts in smaller
searches. It favored decreasing the potential on frequent forward
queues and increasing it on frequent reverse queues. Those counts
only guided discovery. Replay uses no linear programming or
floating-point decisions. The [implementation controls](NATIVE_RESIDUE.md) test reproducibility. Historical
priority remains unverified.
