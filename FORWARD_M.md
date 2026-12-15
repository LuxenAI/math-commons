# A sharp 554-bit bound at version 10-M

Use the [two QR Model 2 grammars](README.md) and the
[forward Hanzi family](FORWARD_SWAP.md). Within each comparison
preserve the Unicode text, all raw payload bytes and correction level
M. Require the optimized base to need version 10. In the expanded
spelling use one declared UTF-8 Byte segment U, then one or more
declared Hanzi segments under 29 (G) or 30 (S), then one declared
single-byte page C in Byte mode. At least one S cell encodes U+00B7.
U and C can contain ASCII. Extra ASCII-only Byte, Numeric and
Alphanumeric segments are permitted at the outer ends.

**The minimum unpadded price is 554 bits.** This is a statement
across inputs in this family. Other mode arrangements are outside
the proof. Historical priority is unverified.

The [M example](v10_further.py) spells the text with two UTF-8
bytes for ط, one shared cell for ·, 17 ordinary Hanzi cells and
25 bytes on page 22. Its price is

    104 + 8(2+25) + 13·18 = 554.

The optimizer and [disjoint cuts](cuts.py) both give 1,459 and 1,727
bits at the two base widths. The [projection](PROJECTION.md) gives
554 for the expanded input. The two pinned readers verify the
10-M and 5-M symbols. Their sides are 57 and 37 modules.

## Reproduction

Run the following from the replay directory.

```sh
PYTHONPATH=.deps:. python3 -B forward_m.py
PYTHONPATH=.deps:. python3 -B forward_76.py
```

The [M checker](forward_m.py) specializes the [Q traversal](forward_swap.cpp)
in a temporary directory. It takes the definitions before the Q driver,
substitutes the two capacity parameters and raises the Hanzi array
length from 30 to 35. The [M driver](forward_m.cpp) checks these
constants and uses the same word tables, bounds and queue operations.
The second command supplies the single-run exclusion.

## Count limits

Write X and Z for the narrow and middle base optima. Set x = 1,457
and z = 1,728. These are one above capacity 9-M and capacity 10-M.
Hence X ≥ x, Z ≤ z, and Z−X ≤ 271.

Use the [alignment and count reductions](FORWARD_SWAP.md#count-reduction-and-declarations)
at an expanded ceiling of 553. Count non-ASCII words first,
including any aligned ends. With b U bytes on s U words, n Hanzi
cells and m words on C, put

    N = b+2n+m,    T = s+n+m,    E = N−T
    a = 553−headers−8(b+m)−13n.

All ASCII costs are included in a. Its nonzero use costs at least
eight bits and there can be at most ⌊3a/10⌋ ASCII scalars. The
checker verifies the count widths and the necessary inequality

    8N+24T+a [a ≥ 8] ≥ x.

A fully implicit base would satisfy both upper bounds

    X ≤ 8N+12T+E+20⌊3a/10⌋
    X ≤ 8N+24 min(T,2E+1)+a.

The table gives the maximum of the smaller right-hand side. Thus
each middle optimum declares. U must have a non-ASCII departure
in the first row. The other rows permit entirely ASCII U, still
charging at least one byte. With more than two Hanzi segments,
reserve one extra opening and allow any further alternating runs
at no additional opening cost. Adjacent equal types can merge.

| Order | Headers | Profiles | Largest b | Implicit maximum |
|---|---:|---:|---:|---:|
| U S G C | 104 | 2,224 | 24 | 1,195 |
| U G S C | 104 | 2,380 | 24 | 1,224 |
| Three or more Hanzi runs | 132 | 384 | 14 | 1,077 |

## Using the queue bounds

Apply the [two-price completion tests](FORWARD_SWAP.md#two-prices-on-the-active-part)
with these parameters. For U G S C the
[direct-exit caps](FORWARD_SWAP.md#when-ordinary-hanzi-comes-first)
also apply. Even before other tests the active C count cannot exceed
⌊(553−104−26)/8⌋ = 52, below the 87 words needed at loss two.
The joint count and entry-length table through 25 comes from the
same synchronized passes. Above 25 the checker uses the elementary
bounds of M and 2M−1 for an allowance M.

An active U begins with a listed departure. An unlisted UTF-8
identity could only rotate a complete preceding word. Indeed a
shorter queue would require a proper self-overlap of that word,
and a UTF-8 lead cannot be a continuation byte. A complete UTF-8
word inside the queue is already one of the listed emitted words.
By induction, no unlisted identity can occur here. The driver
therefore uses the listed transitions throughout.

For the single U S C order, the [three-segment theorem](FORWARD_76.md)
gives at least 555 bits. Its
[ASCII-only end extension](FORWARD_SWAP.md#the-one-run-order)
uses no level-specific property.

The high-U traversal in U G S C is partitioned to use less
working memory. Before reaching 17 active U bytes use the usual
dominance rule. At the first edge reaching at least 17, assign
the state to one of six parts by a deterministic function of the
pending bytes. Keep all its continuations in that part. The six
parts jointly contain every crossing. No statement depends on
the distribution of hashes. Equal states reached in different
parts can simply be explored twice.

## Rounding away the remaining alignments

The version 10-M crossing is narrow enough for the integrality
of the price of ASCII to matter. After the traversal, consider
each raw alignment with active counts b, s, n and m. Let d be
the completed narrow discount, f the recorded upper bound on the
middle credit, l the omitted non-ASCII bytes at the two ends and
g the number of ends with omitted non-ASCII words. Use g = 0 for
l = 0 and otherwise 1 ≤ g ≤ 2. Two such ends require at least
three bytes since an aligned high U word takes at least two.

With the applicable header count, put

    a = 553−headers−8(b+m+l)−13n
    P = 40n+32m+8b+24s−d+8l+24g
    W = (a+12 [b>2s or b=0]) [a≥8].

Require a ≥ 0. The [two width tests](FORWARD_SWAP.md#two-prices-on-the-active-part)
are necessary simultaneously.

    P+W ≥ 1,457
    8(s+n+m+g)+d−f ≤ 271.

Every remaining possibility has 0 < b = 2s and a < 24. Thus the
first active U base word has one byte. Its block uses Byte, as
does the UTF-8-only last active C base word. Aligned high pieces
also use Byte in the narrow copy. Hence all exterior ASCII can
be attached to the adjacent Byte runs at eight bits per scalar.

At prices under 24, no more than two ASCII scalars fit. A Numeric
segment with three digits already costs 24, and the same lower
bound holds for three letters in Alphanumeric or Byte mode.
One and two ASCII scalars cost at least eight and sixteen,
respectively, including any extra segment opening they require.
Adding across segments preserves these lower bounds. Therefore
X ≤ P+8⌊a/8⌋ on these remaining possibilities.

| Remaining a | P+W | Refined narrow upper bound |
|---:|---:|---:|
| 9 | 1,457 | 1,456 |
| 12 | 1,458 | 1,454 |
| 17 | 1,457 | 1,456 |
| 20 | 1,458 | 1,454 |

All four are below the necessary 1,457 bits. For example, the
9-bit row would need two extra ASCII scalars to cross the version
boundary, but it can afford only one.

## Recorded checks

The 554-bit positive traversal uses b = 2 and includes the M
example at n = 18, m = 25, d = 101 and f = 185. The width
calculation gives 8(1+18+25)+101−185 = 268, exactly 1,727−1,459.

Through 553, the U S G C traversal sends 1,090,225 C entries
to the circular parse. Of these, 122 survive. The exact single-byte
search visits 2,670 states and reports 35 raw alignments, all
on page 22. Eleven combinations of alignments and omitted ends
reach the rounding test. Six have a = 9, two a = 12, two a = 17
and one a = 20. The additional Hanzi run search sends nine entries
to the circular parse with no survivor.

The U G S C search sends 57,470 C entries, counted with any
duplicates between parts. None survives the circular parse.
Together these checks exclude every price through 553 in the
stated family. The 554-bit symbol attains the bound.
