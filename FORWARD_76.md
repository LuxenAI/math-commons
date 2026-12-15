# UTF-8, shared Hanzi and a single-byte page with optional ASCII

Use the [paired QR Model 2 rules](README.md) and fix the text, complete
payload bytes and correction level. Suppose the base requires version 10.
The expanded plan has three nonempty declared segments in this
physical order.

1. F is Byte on ECI 26, UTF-8.
2. S uses shared Hanzi on ECI 30 and contains U+00B7.
3. C is Byte on one declared single-byte page.

F and C may contain ASCII. Any number of Numeric or Alphanumeric
segments may precede F or follow C. The three declared groups each
occupy one uninterrupted segment. A neutral segment between F and S
or between S and C cannot match the common bytes, as proved below.

The following lower bounds apply with no assumed lead at any cut.
These are necessary conditions for this class. Attainment and historical
priority are open.

| Level | Expanded bits excluded through | Lower bound | Smallest version allowed by this bound |
|---|---:|---:|---:|
| L | 658 | 659 | 5 |
| M | 554 | 555 | 5 |
| Q | 498 | 499 | 6 |
| H | 396 | 397 | 6 |

At Q, version 5 has 496 data bits. This order cannot fit. The
[opposite order](UTF8_76.md) also fails on text without ASCII.
Adding ordinary Hanzi before the shared cells in
[another order](HANZI_SWAP.md) permits a verified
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

Every ASCII scalar has the same single low byte in both spellings.
The first departure must be in F and leaves only high bytes pending.
Until alignment, each subsequent non-ASCII expanded word consists of
high bytes. Its base word is consumed from the pending bytes plus
that expanded word. The first ASCII scalar in this interval would
have to start with a high byte, which is impossible. Thus ASCII in
F precedes the positive lead and ASCII in C follows alignment. Both
groups have non-ASCII words. In particular the same two queue
languages and the same high-byte transition catalogue suffice.

The [two-mark bound](PAIR_L.md) preserves A1 A4 in q or leaves A4
first after the A1 is consumed. It permits only pages 7, 21, 22 and
23 and requires at least two units of non-native excess in S and C
combined. The checker uses the verified local inequalities of
[pair_l.py](pair_l.py).

## Charging the widths

Count only non-ASCII words in m (C scalars), h (S cells), b (F
bytes) and s (F scalars). Write a for the ASCII count in Byte mode.
Let Q be the total narrow price of the optional neutral segments at
the two ends, including headers and data. N and T count the bytes
and scalars after omitting all ASCII. E is the total base excess.

    Y = 76 + 8(m+b+a) + 13h + Q    2s ≤ b ≤ 4s
    N = m + 2h + b                 T = m + h + s
    E = N − T

Write x for one bit above version 9 capacity and z for version 10
capacity. All profiles satisfy N < 128, and even with ASCII there
are fewer than 256 bytes because each ASCII scalar costs at least
10/3 bits. Thus the copies below respect count limits. Charge a base
word its length minus one, less one if its bytes are eligible for
either native mode. Write d for this nonnegative charge, also summed
over sets of words. At most one declared Byte opening per non-ASCII
scalar suffices for a narrow copy. Attach Byte ASCII to neighboring
runs and copy the neutral ends. Thus

    G = 8N + 24T                 x ≤ G + 8a + Q.

If Q = 0, an undeclared base plan can keep its guesses and boundaries
at narrow cost at most 8(N+a)+12(T+a)+E ≤ 5(Y−76)/2 < x.
This follows from [the opposite order](UTF8_76.md) with a 20-bit
allowance per ASCII scalar, also enough for either neutral mode in
the base. The chosen plan therefore declares an assignment. For
a ≤ 4 the [rounded bound](REPRICE.md) applies since adjacent neutral
segments could merge and none has five characters. For larger a
use [the direct bound](BRIDGE.md). Put V = 8N + 15E − 4x + 3z.

    15d ≤ V + 8a − 4((G+8a−x) mod 3)     if a ≤ 4
    15d ≤ V + 13a                         otherwise.

## Repricing neutral text at the ends

When Q > 0, a different inequality works for any number of neutral
segments at both ends, including an implicit middle optimum.

    15d ≤ V + 13a + Q.

Here the coefficient of Q follows by comparing two narrow copies.
Take the chosen middle-optimal base plan of cost Z and trim the same
leading and trailing scalars as the expanded neutral ends. Their
bytes are aligned. Keep every surviving segment with its remaining
characters. If a declaration opening a removed Byte segment supplies
the first surviving assigned group, carry that declaration to its
first surviving assigned segment. There is at most one declaration
per retained opening.

Let Pₘ be the retained middle price, and Pₙ the price of its direct
narrow copy, converting explicit one-cell Hanzi to Byte under the
same page. Let Bₘ and Bₙ be the respective charges removed, so
Z = Pₘ+Bₘ. Use the same declaration accounting in each copy.
Whole removed segments have middle cost at least their narrow cost.
For a partially trimmed segment the header stays, and the difference
of the data costs is independent of the count width, including the
rounding of Numeric and Alphanumeric groups. No native word is
trimmed. Thus Bₘ ≥ Bₙ. The full direct narrow copy costs at most
Pₙ+Bₙ. Reattaching the expanded neutral ends costs at most Pₙ+Q.

The guesses in the latter copy require a check. On the four possible
C pages all 70 terminal choices use a UTF-8-only base word. Hence
an entirely implicit base can have only the UTF-8 Byte assignment.
Reattaching neutral ends preserves complete UTF-8 units. It cannot
expose U+FEFF at a new Byte opening since the new first character
would already begin the expanded UTF-8 segment. In a plan with any
declaration, only the initial implicit Latin-1 prefix can use a guess.
A Latin-1 word matching the first byte of its own UTF-8 encoding
must be C3 for Ã, leaving 83 pending. No further clean Latin-1 word
can consume 83. Each unmarked segment remaining after trimming thus
contains only ASCII or a string of ASCII followed by C3. Both are
valid Latin-1 guesses under [the pinned rule](guess.py).

With X the narrow base optimum, the two copies give
X ≤ Pₙ+min(Bₙ,Q). Since Bₘ ≥ Bₙ,

    4X − 3Z ≤ 4Pₙ − 3Pₘ + Q.

The [direct segment calculation](BRIDGE.md) bounds the retained
term by 8N + 15(E−d) + 13a. Rearranging gives the claimed inequality.
For given m,h,b,s let q be the bit ceiling less 76+8(m+b)+13h.
Every nonempty neutral end costs at least 18 bits, so 8a+Q ≤ q
and 13a+Q ≤ q+5 floor((q−18)/8). The checker uses this last upper
bound without needing the lengths or contents of the neutral ends.

## Reserving four-byte identities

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

The verifier enumerates the following additional profiles, after
applying the nine-word minimum, the copy bounds and the d floor.

| Level | ASCII in Byte, no neutral ends | Nonempty neutral ends, Byte ASCII allowed |
|---|---:|---:|
| L | 3,544 | 1,422 |
| M | 8,593 | 3,026 |
| Q | 62,126 | 12,921 |
| H | 17,872 | 3,816 |

At each e the P ceilings from both additions are bounded by the
original combined no-ASCII table. The same comparison holds for
every (h,e,t) allowance in the last search. The original derivation
graphs therefore cover these extra profiles unchanged.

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
