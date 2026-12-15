# Three segments starting with UTF-8

Use the [paired QR Model 2 rules](README.md) and fix the text, complete
payload bytes and correction level. Suppose the base requires version 10.
The text has no ASCII. The entire expanded plan has three nonempty
segments in this physical order.

1. F is Byte on ECI 26, UTF-8.
2. S uses shared Hanzi on ECI 30 and contains U+00B7.
3. C is Byte on one declared single-byte page.

The following lower bounds apply with no assumed lead at any cut.
These are necessary conditions for this class. Attainment and historical
priority are open.

| Level | Expanded bits excluded through | Lower bound | Smallest version allowed by this bound |
|---|---:|---:|---:|
| L | 658 | 659 | 5 |
| M | 554 | 555 | 5 |
| Q | 498 | 499 | 6 |
| H | 396 | 397 | 6 |

At Q, version 5 has 496 data bits. This order cannot fit, and the
[opposite order](UTF8_76.md) also fails. Adding ordinary Hanzi before
the shared cells in [another order](HANZI_SWAP.md) permits a verified
460-bit example at Q. The [554-bit M example](v10_further.py) uses
ordinary Hanzi after the shared dot.

Run `PYTHONPATH=.deps:. python3 -B forward_76.py` from this directory.
The [Python checker](forward_76.py) regenerates the tables, checks the
capacity thresholds and builds the weighted derivation graphs.
It compiles [the enumerator](forward_76.cpp) with g++ and C++20.
All intermediate files use a temporary directory.

## Locating the pending bytes

Use any middle-optimal base plan. Let the lead count expanded bytes
minus base bytes consumed at a scalar cut. F cannot decrease the lead
because UTF-8 gives each scalar at least as many bytes as its base
spelling. In S the lead changes by at most one. Enumerating all S
words gives three useful facts.

* A longer base word neither begins nor ends with its corresponding
  expanded word. Thus S cannot cross from alignment to a negative
  lead or reach alignment from a positive lead.
* At alignment, the only strict departures in S use base A1 with
  expanded A1 AE or A1 B1. Neither pending byte permits another S
  step. Neither word is the marked dot.
* The dot cannot be aligned.

Consequently the lead is positive throughout S. In C it decreases
by the base word length minus one. It must reach zero by the end.
Let q be the pending expanded suffix at entry to C, and e its length.
The total base excess in C is exactly e. Any C words after alignment
are one-byte identities. Ignore those words in the search.

The [two-mark bound](PAIR_L.md) preserves A1 A4 in q or leaves A4
first after the A1 is consumed. It permits only pages 7, 21, 22 and
23 and requires at least two units of non-native excess in S and C
combined. The checker uses the verified local inequalities of
[pair_l.py](pair_l.py).

## Charging the widths

Write m for C scalars, h for S cells, b for F bytes and s for F
scalars. At the narrow expanded price Y, let N count total bytes,
T count all scalars and E count base excess.

    Y = 76 + 8(m+b) + 13h          2s ≤ b ≤ 4s
    N = m + 2h + b                 T = m + h + s
    E = N − T

Write x for one bit above version 9 capacity and z for version 10
capacity. All profiles satisfy N < 128, so count limits are harmless.
An undeclared base plan can keep its guesses and boundaries at narrow
cost at most 8N+12T+E ≤ 5(Y−76)/2 < x, as in
[the opposite order](UTF8_76.md). The chosen plan therefore declares
an assignment. Charge a base word its length minus one, less one if
its bytes are eligible for either native mode. Write d for this
nonnegative charge, also summed over sets of words. A narrow Byte
copy and [rounded repricing](REPRICE.md) give

    x ≤ G = 8N+24T
    15d ≤ 8N + 15E − 4x + 3z − 4((G−x) mod 3).

The number of four-byte F scalars is at least max(0,b−3s). Each
has only its UTF-8 identity. In the expanded F string every F0–F4
byte is a four-byte lead. All of those leads already occur in the
base F string, a prefix of expanded F. In order, they must occur at
the same positions and the four-byte identities match in full. Thus
these words occur before the positive lead starts. No pending active
UTF-8 suffix can include even part of one. Reserve R = 3 max(0,b−3s)
from both E and the d ceiling. Let D be the remaining d allowance,
also bounded above by E−R.

## Two languages for q

For **e ≤ 2h**, q lies wholly within S. Allow an optional single
trail, any number of S words, the intact mark, then more S words.
Also allow A4 first followed by any S words.

For **e > 2h**, q consists of a nonempty UTF-8 suffix p followed
by all S cells, including the intact mark. The suffix can start
inside a word. Allow one or two initial continuations followed by
whole two- or three-byte words, or just whole words. Relax the E0
and ED restrictions.

The base bytes of S, written a, satisfy a p = the pending suffix at
the end of F. Put t = |a|−h. Each S base spelling compatible with
such a suffix contains a continuation byte, checked from the catalogue.
Hence a contains at least h continuations and at most t leads. There
are at most two continuations initially and after each lead. This gives

    t ≥ floor((h−1)/2)          e+t ≤ E−R.

Apply [synchronized passes](ROUND_PRICE.md) to both languages. All
profiles have m ≤ 54. Up to that count, the unweighted minima are

| C page | Contained | Overflow |
|---|---:|---:|
| 7 | None | 13 |
| 21 | None | 40 |
| 22 | 9 | 9 |
| 23 | None | 40 |

## An additive price using the lead

Let n count the C words up to alignment, including the terminal.
Charge the active C words

    W = n + 2d_C
    P = 2W − e.

A single rule with base word length k costs 2+4d−(k−1) in P.
This is always positive, even for a two-byte native word. The terminal
has length two and every length-three word consumes two d, so

    e ≤ min(E−R, 2m−1, m+floor(D/2))
    W ≤ m + 2 min(e,D).

Maximize 2W−e at each possible e using the appropriate minimum m and
language. In the contained case the largest P is 102. For overflow it
is 85 on 7 and 22, and 83 on 21 and 23. At a completed string recover
W exactly as (P+e)/2. Subtracting e allows a tighter common cutoff
when the large W allowances require long queues.

The pass matrices store minimum P by depth, byte and state pair.
To retain nonminimal derivations, give each child the largest possible
budget after reserving its siblings' minima. Propagate the maximum
budget requested for each subproblem. On the return pass retain every
production within that budget. During enumeration enforce each
caller's actual combined price. The one jump between two copies of
the automaton splits a string into untouched and replaced parts.
Their lengths add under concatenation. Rotate the replaced part to
the front to recover q.

The C++ code enumerates large subgraphs with their left and right
contexts already fixed. At an identical node and pair of contexts,
including the split lengths, only the cheapest arrival is necessary.
All cached keys use full equality. A cache eviction loses a pruning
opportunity. There is no enumeration cutoff.

## Closing S and F backward

Reverse the bytes and the word order. From a reversed pending string
r and reversed base and expanded words a and y, find the next pending
string v using r a = y v. In F, a complete next y is determined by
the first lead. Include every base choice and the identity, even
allowing additional structurally valid UTF identities. For an incomplete
word the checker indexes every possible exact overlap. A proper overlap
with an identity cannot match the final lead. The queue never grows
during F. At the same queue retain the largest remaining d budget.

For overflow, q specifies the S cells for each possible h. Enumerate
all their base spellings. Require

    W + 2d_S + 2d_active_F ≤ m + 2D

using the maximum right-hand side at fixed (h,e,t). Pages 21 and 23
have no weighted derivation. Pages 7 and 22 have no aligned exit in F.

For the contained case, the checker retains 199,658 distinct queues.
After reversing any S step the remaining string must begin with zero
or more complete reversed S cells followed by a reversed UTF suffix
or an optional single S trail. The search permits any number of S
steps and ignores their charge. Once the dot has been seen, try F
at every compatible suffix, granting 128 d, more than the entire
payload length. A failed search has exhausted its reachable states,
so a cycle cannot add a solution. No queue reaches alignment.

## Positive controls

The checker verifies the original-order words for three short prefixes
and tests the resulting reverse searches. These controls exercise the
boundary languages before imposing the version 10 width constraints.

| F text | S text | Base words in order | Pending after F | Pending after S |
|---|---|---|---|---|
| ط | ·” | D8 B7 A1 | B7 | A4 A1 B1 |
| ط·Â | · | D8 B7 C2 B7 | B7 C3 82 | C3 82 A1 A4 |
| ط·Â·Â | · | D8 B7 C2 B7 C382 C2B7 | C2 B7 C3 82 | C3 82 A1 A4 |

The contained C enumeration also checks that A4 A1 A1 A1 B1 appears
at minimum W = 28. That is a local price on C alone.
