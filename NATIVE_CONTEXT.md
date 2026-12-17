# Version 25-L is optimal from 39-L at unrestricted lead

Across all 13,977 aligned native cells, a 39-L baseline requires
at least **9,453 bits** at middle widths after any version reduction.
Version 24-L holds 9,392. A [505-cell example](NATIVE_BOUNDARY.md)
reaches 25-L, so this is the smallest possible destination from
39-L, even when the readers can get arbitrarily far apart.

For 40-L this argument gives **9,797 bits**, 405 above 24-L.
The [subsequent proof](NATIVE_CARRY.md) carries information past
ambiguous spellings, raising that floor to 10,229 and settling
26-L as optimal. It also sharpens the floor from 39-L to 9,877.

## Domain and result

Use the [pinned native contract](NATIVE_EXACT.md). An input
specifies a sequence of eligible Kanji and Hanzi characters,
including ·, with two raw bytes per character. Both readings
must declare character sets, fit one QR Model 2 symbol and keep
the Unicode text, raw C++ bytes and correction level fixed.
The baseline agrees at every character boundary. Only the final
agreement is required of the competing reading.

Let X be the minimum aligned unpadded price at wide widths and
Y the competing unpadded price at middle widths. For wide symbols,
allow the reprice to ignore any overflow in the smaller count field.
This only lowers the competing price. A version reduction implies

    1,000 Y − 391 X ≥ 1,000,000.

As in the [earlier proof](NATIVE_QUEUE_BOUND.md), convert Byte
segments to native ones at these widths, coalesce adjacent compatible
segments and use the cheapest assignment aliases. These operations
cannot increase either minimum. The two reduced prices have the
same parity as the number of cells. In particular, an aligned
version v requires X ≥ capacity(v − 1) + 1. A competing version
u ≥ 10 requires Y ≤ capacity(u). For u ≤ 9 use the [three-bit
allowance](NATIVE_WINDOWS.md) per possible segment.

The [checker](native_context.py) tries each of the 3,120 version
reductions across four correction levels. For each parity it tests
the least compatible X and rounds Y up to that same parity. This
excludes 149 more pairs than the previous proof and leaves 903.
These grid ceilings exclude the quiet zone. Only the 39-L
destination above is asserted sharp for unrestricted lead.

| Level | Attained grid saving | Grid ceiling | Drop ceiling | Pair at grid ceiling |
|---|---:|---:|---:|---:|
| L | 54.26% | 56.36% | 15 | 37 → 23 |
| M | 52.07% | 56.31% | 15 | 40 → 25 |
| Q | 48.74% | 54.26% | 14 | 39 → 25 |
| H | 44.40% | 51.08% | 13 | 39 → 26 |

## Remember the preceding character

The distinction that helps is whether a scalar follows a middle dot.
A long alternating stretch can force frequent declaration changes
in the aligned reading. Charging each scalar independently lets the
same scalar in a long uninterrupted run cancel that cost too easily.

Follow one shift, from the first disagreement to the first complete
return to alignment. At a JS boundary let p be the unfinished UTF-8
prefix and Q the ordered queue of complete characters ahead in C++.
Let i and o indicate whether the last complete JS and C++ characters
respectively were ·. If Q is nonempty, o is the dot flag of its
last character. Otherwise o = i.

The [integer weights](native_context_weights.txt) assign a prefix value
P(p), a pair of values V(c,0), V(c,1) per character, and a boundary
value L(k,i,o). A boundary label k consists of the shifted assignment
and the aligned label 20, 29, 30 or 31. The last indicates undecided
Hanzi. See the [join formula](NATIVE_WINDOWS.md#price-of-a-join).
The first line gives 391 and 1000. Lines marked p use a prefix
index and its value. Lines marked l use the two labels, both flags
and the value. Lines marked v start with both values followed by
the Unicode code points sharing them.

Starting with flag i, walk through Q in order. For each c add
V(c,flag), then replace the flag by the dot flag of c. Add P(p)
to obtain D(p,Q,i). On consuming c and emitting t, the change ΔD
is the prefix difference minus V(c,i) plus the cost of walking
through t starting at o. All retained interior pairs cancel.
This also works when one character is consumed and none is emitted.
The 15 [empty-queue continuations](native_limit.py) consume and emit
the same non-dot, so their character terms cancel and both flags
become zero. The verifier checks the correspondence explicitly.

## A two-ended integer proof

Use scale S = 100,000 and W = S(1000Y − 391X). Write J for the
scaled join rebate, so joining pieces subtracts J from the sum of
their weights. For a prefix A ending with label k, and a suffix B
starting with label s, use

    F(A) = W(A) − D(p,Q,i) − L(k,i,o)
    H(s,i,o) = min over compatible k of L(k,i,o) − J(k,s)
    G(B) = W(B) + D(p,Q,i) + H(s,i,o).

Compatibility here means a stored label with the two boundary flags.
Taking the minimum includes every real join. Thus F(A) + G(B) is
at most W of the complete shift. The unique opener ” on 15 leaves
± in the queue with both flags zero and F = 0. The empty terminal
suffix has no join rebate. The last continuation produces 亥, so
both terminal flags are zero. Initial G may be negative.

The verifier generates all 167,895 rules. Group by cell label,
old flags and new flags, retaining the largest ΔD. For each group,
test all possible label extensions in both directions. Both adjusted
increments subtract ΔD. The forward term includes L before minus L
after. The reverse term includes H before minus H after, as the
suffix grows to the left. Over 314 groups, 7,129 forward checks
and 17,898 reverse checks, both minima are **25,791** scaled units.
The [independent audit](native_context_audit.py) directly recomputes D
on full queues in 1,007,310 forward and 671,550 reverse applications.
See its [log](out/replay-native-context-audit.txt).

In reverse, strip each matching output suffix and restore the consumed
head. The current JS flag must equal that head's dot flag. Try both
preceding JS flags. Reconstruct the C++ flag from the prior queue.
For the empty-queue rule require an empty remaining queue.

Propagate minimum F below 462,000S and minimum G below 538,000S.
Keys retain the entire queue, prefix, boundary label and JS flag.
Check every relaxation by re-expansion. The [log](out/replay-native-context.txt)
gives 3,365,446 forward labels, 2,167,064 reverse labels and
5,529,285 distinct crossing residuals. The searches reach leads
14 and 12 respectively. No lead cutoff is used.

No retained prefix reaches the terminal. Every forward step from
a minimum crossing its threshold records the new prefix identifier
and queue. No recorded pair occurs in the reverse table. If a cheaper
complete shift existed, follow it until its first forward state
outside the retained table. The preceding minimum plus this step
still reaches the threshold, so that residual was recorded. The
actual prefix has spent at least 462,000S. Its suffix and every
shorter suffix have G below 538,000S by the join bound and
monotonicity, forcing a reverse match. This contradiction proves
the inequality for each shift.

A version saving requires a shift. The opening and closing assignments
15 and 26 cannot share a declaration with the neighboring aligned
stretches or each other. Each aligned stretch has nonnegative weight.
Concatenating independent aligned plans gives an upper bound on X,
which preserves the lower bound on W. The inequality follows for
the full symbol.

## Discovery and replay

For discovery, maximize a trial slope in the forward inequalities
using a linear program. Start with the [four-lead classes](native_three.py)
and split out individual characters and prefixes where a dual solution
balances an aggregate class but fails to balance its members. This
suggested a slope just above 0.391. Round down to 391/1000, scale the
weights to integers and normalize the opener. Replay relies only on
integer inequalities, with no LP dependency. Historical priority
and optimality of the coefficients are unverified.

With the [pinned setup](CORE_ORDER.md#replay), run

    PYTHONPATH=.deps:. python3 -B native_context.py
    PYTHONPATH=.deps:. python3 -B native_context_audit.py
    PYTHONPATH=.deps:. python3 -B native_boundary.py
