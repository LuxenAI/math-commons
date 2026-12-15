# Long price envelope, conditional arithmetic

For the proved result using a different argument see [LONG_PRICES.md](LONG_PRICES.md).
This file records an earlier approach.

Run `python3 -B envelope.py` from this directory. Python's standard library
and `mappings.py` suffice. Assertions must be enabled. The script checks a
reduction and explicit finite sublemmas. The outstanding inputs at the end
are hypotheses. This is **not a universal lower bound or a priority claim**.

## Proposed statement

Fix clean Unicode scalars, their entire concatenated payload byte string
and one correction level. The scalar boundaries in the two byte strings
may differ. Use the reversible units and guessed-page restrictions of
`mappings.py` and `optimize.py`. Use ordinary Model 2 segments with no
FNC1, structured append, normalization, or reader-dependent fallback.
Require a spelling in both grammars. Compare unpadded data costs

* X is the minimum base cost at versions 27–40 count widths.
* Y is the minimum expanded cost at versions 10–26 count widths.

These are fixed-width prices. A symbol claim also needs the appropriate
capacity check, all earlier width bands, and reader replay. Counts can be
relaxed at the specified widths. A segment at first count overflow already
exceeds the capacity of its band.

The proposed lower bound for integer `8713 ≤ x ≤ 23624` and `X ≥ x` is

    Y ≥ 8 ceil((x+16)/40) + 139.

The candidate equality family is `cases.cycle(k)` at
`k = ceil((x+16)/40)`, with target `X = 40k−16` and `Y = 8k+139`.
The arithmetic below addresses only the lower direction. It checks 14,912
thresholds in 373 price steps. The original reductions starting at 9113
and 9353 check 14,512 thresholds in 363 steps and 14,272 in 357 steps.

## Budget

Suppose a cheaper example exists. Put `N = floor((x+15)/40)`.
Then `X ≥ max(cut,40N−15)`, `Y ≤ 8N+146`, and `F = 5Y−X ≤ 745`.
Use one minimizing expanded spelling. Count its scalars outside Numeric
and Alphanumeric segments as n. Of these, h are Kanji or Hanzi cells.
Let t count excess Byte bytes over one per Byte scalar. Thus `E=h+t`
is also the total excess over one byte per scalar in either concatenation.
Write B for the number of Byte intervals, J for declarations plus Byte,
Kanji and Hanzi headers, and Z for the entire price of the other l
intervals. Then `Z ≥ 20l`.

A compact spelling of the prescribed bytes can be charged one explicit
Byte interval per scalar outside those l intervals. Opening costs at most
32 and each byte costs 8. The other intervals can be copied for at most
2 extra bits each. In a Byte interval, call a position good if its
expanded and compact units are the same single byte. Re-encode each run of
good positions in that interval's page. Each good adjacency saves 32.
Let u count these adjacencies and b the other Byte positions. There are
at most `b+B` good runs. With the copying conditions listed below,

    Y = 8n + 5h + 8t + J + Z
    X ≤ 40n + 8E + Z + 2l − 32u
    F ≥ 5J + 17h + 32t + 4Z − 2l + 32u
    n ≤ h + 2b + B + u.

A residual budget R after mandatory charges pays for `8u + Z + 2l`
in the resulting upper bound on X by at most `floor(R/3)`.
Indeed `24u ≤ 32u` and `3(Z+2l) ≤ 4Z−2l`. If `R < 32`, both u
and l vanish. If `R < 78`, l vanishes. A count a of changed
singleton-to-singleton pairs gives `b ≤ E+t+a`, hence

    X ≤ 168E + 80a + 40B + floor(R/3).

With no Byte intervals, `48h+Z+2l ≤ 3F` suffices. If all units copy,
paying even a fresh declaration and the wider header on each ordinary
segment gives `X ≤ 2Y`. For `a=0` the coarse bound with `E ≤ 43, B ≤ 7`
already excludes the full range.

## Reconstructed finite checks

**Implicit assignment only.** A noncopyable Hanzi interval costs at
least 90 in F from its header. With B positive, use
`R = 745−90−100B−17h−32t`. For Latin-1, `LATIN` is an integer weight
on bytes. For every changed Latin-1 unit pair (compact x, expanded y)
the script verifies `w(x)−w(y) ≥ 2`, with w additive. On every Kanji or
plain Hanzi pair the difference is at least −3. The concatenated strings
are equal, so `2b ≤ 3h`. All relevant scalars are covered by the
reversible alternatives in `alphabet()`. Non-BMP scalars only have UTF-8.
The installed tables give 136 Latin-1 and 45,648 CJK inequalities.

For UTF-8, singletons are ASCII and forced, so `b ≤ t`. For Shift JIS
the script checks that all 63 alternative kana spellings cost at least
three bytes, so `b ≤ t+floor(E/2)`. The three resulting X ceilings are
5,419, 1,600 and 2,859 bits respectively.

**Singleton pages.** For each page, mark changed singleton rules whose
two bytes are both cyclic vertices of its singleton substitution graph.
There are 26 marked rules on five pages. For every other changed rule
the script constructs and checks byte weights by repeatedly lowering
violated upper bounds. They satisfy

    0 ≤ w ≤ 15,  w(A1)+w(A4) ≤ 10,
    sum over x of (1+w) ≥ 1 + sum over y of (1+w).

Each leading byte of a shared Hanzi cell weighs at most 14. These are
finite checks on all 19 pages. If expanded bytes lead the compact
string by a queue q, reading a compact x and expanded y requires
`q+y = x+q'`. Each unmarked change decreases `sum_q(1+w)` by at least
one and identity leaves it unchanged. Consequently, absent marked rules,
a queue of length p containing the middle dot cell A1 A4 pays for at
most `16p−20` changes. Reversal of both strings preserves the sum.
At p=8, with at least `min(4,h)` complete shared cells including the
dot, the other complete leads save one more each. The result is
`109−min(4,h)`. A queue with p≤6 pays for at most 96 changes even
without the dot.

The stronger replay also verifies that **every shared cell together
weighs at most 23**. For p=8 with a retained dot and r additional
complete shared cells, the score therefore drops to `108−7r`. These
extra constraints were found by solving for low integral weights once.
The script checks them directly without an optimization package.

**Ordinary Hanzi followed by shared Hanzi.** In each orientation start
at zero lag and enumerate all strictly positive residual suffixes with
one or more ordinary Hanzi cells H and one or more shared cells G.
Keep all compact choices. Dot means U+00B7 in G. From equal length
K or Shift JIS cannot start a positive suffix. A G-only start cannot
reach dot. For H followed by G and total length at most 16, the first
dotted residual appears at length 14. Lengths 14, 15 and 16 allow at
most 6, 7 and 8 pending bytes respectively. Each residual still contains
the dot bytes. There are 17 distinct residuals in the forward direction
and zero in reverse. The script explores the entire subsequent singleton
page graph from those seeds, including identity steps and remembering
whether a marked rule has fired. No marked path reaches the empty queue.
This proves the score bound for this particular suffix shape.

One additional replay inserts a single two-byte ECI 29 Byte unit
anywhere in the H run, including its endpoints, before the terminal G
run. For h≤8 no strictly positive suffix of this form reaches dot in
either direction. This handles HV with h=8, t=1, j=0 and R=17 once
the shape is established. No ASCII can coexist with this V unit at
that budget.

## Three explicit assignments

Let G denote ECI 30 shared Hanzi, S a singleton page, H an ordinary
Hanzi interval, K a Kanji interval, and V a multibyte-capable Byte
interval with surplus. H together with V on the same page is denoted
HV. With G and S required, the third group contributes H, HV or V.
Three declarations cost 36. Adding the 18-bit G header, the 20-bit S
header and the remaining 18, 38 or 20 bits gives the respective charges
`base = 460,560,470` in F. Count additional Byte intervals by j. The
tested residual budget and scalar bound before the u adjacencies are

    R = 745 − base − 17h − 32t − 100j
    B = 1 + [t>0] + j
    nbase = h + 2(score+t+j) + B − skip.

Use score 108, lowered to 99 for E≤7 or plain H with h≤15. In V with
t≤7 apply the additional ceiling `109−min(4,h)`. These are upper
bounds on bad singleton-page positions under the structural hypotheses.
In V with j=0, at least one active surplus unit cannot be interleaved
with good ASCII positions. At p≥8, at least `max(1,8−h)` such surplus
bytes must be active, since G gains at most one per cell. A suffix with
active surplus d contributes at most d positions, leaving the preceding
part at most `2(t−d)+1+u`. Thus skip is at least d. A smaller p with
actual score ≤99 also pays for this skip by the spare allowance when
the programmed score exceeds 99. Otherwise take skip one. Whenever
`j=0, t>0, R<32`, a single ASCII scalar alongside a multibyte unit
would allow a 32-bit join. Thus V contributes at most t positions,
saving `t+1` relative to `2t+1`.

Of 130 budget rows, every row reaching either cut has R<78. For each
remaining N, the integer test uses

    nmax = floor((8N+146−base/5−20j−5h−8t)/8)
    X ≤ 40 nmax + 8E − 32 max(0, nmax−nbase).

The right side increases with n, including beyond nbase. This is
stronger than independently checking the bit and scalar limits.
For example V with h=12, t=1, j=0 has R=39, score 105, skip 1 and
nbase=225. At N=228 the scalar limit is 226. The forced join bounds X
by 9,112, one bit below the proposed cut. The 9353 and 9113 runs need
3 and 17 final integer checks respectively. No direct V-to-G exclusion
for t≤4 is used in this arithmetic.

For the 8713 extension set `r=min(4,h)−1` in V with t≤7 and use
`min(score,max(99,108−7r))`. This leaves the short-queue fallback of
99 intact. Exclude the HV row just replayed. The 129 budget rows
then need 94 final integer checks, all of which pass.

## Four explicit assignments

Here G and S contribute 86 to J including all four declarations.
Test every unordered pair of remaining types H,K,S,V. A viable
H-containing layout costs at least 641 in F and a V-only source of lag
at least 666. The grammar reduction allows at most one extra Byte or
one ASCII interval. For the latter, Z can only cover Numeric lengths
1–3 or Alphanumeric lengths 1–2. Bound its compact charge by
`A=min(8 length, Z+2)`, adjoining ASCII to a neighboring compact Byte
interval if cheaper. Let `d=n−N`. The integer tests are

    5J + 17h + 32t + 5Z − A ≤ 745
    40d + 8E + A ≥ −15
    8d + J + 5h + 8t + Z ≤ 146.

The maximum allowed number of 32-bit joins is
`floor((40d+8E+A+15)/32)`. There are 55 price rows, all with E≤7.
The only extra intervals surviving are a single digit or single
Alphanumeric character in KH at h=3,t=0, zero joins.

For two consumers use the structural input `a ≤ 92`. Even the
relaxation `5J ≥ 590, E ≤ 9, B ≤ 3` gives

    X ≤ 168E + 80·92 + 120 + floor((745−590−17E)/3) ≤ 8992.

The verified row ceiling E≤7 further reduces 8,992 to **8,668**.

For one consumer, H cannot supply the required dot suffix in seven
cells. Requiring V and a join leaves the following terminal keys.

| Pair | h | t | Max joins | Assumed ceiling on a |
| --- | ---: | ---: | ---: | ---: |
| KV | 2 | 1 | 2 | 15E |
| KV | 2 | 2 | 1 | 15E |
| KV | 3 | 1 | 1 | 15E |
| HV | 2 | 1 | 1 | 15E |
| VV | 2 | 1 | 1 | 30E+8 |
| SV | 2 | 1 | 1 | 30E+8 |

The coarse X bound gives at most 8,712 with these inputs.

## Outstanding structural inputs

The script proves the numerical implications above. To remove the
conditional qualifier, the following still need proofs or replay against
the same mapping snapshot.

1. Establish the copying and join charges for every allowed boundary,
   including U+FEFF at UTF-8 starts, guessed intervals and ASCII
   attachments. Establish that a noncopyable explicit spelling must
   use the dot in G, needs a group on each side, and has a positive
   residual through that dot in one orientation. Five groups would
   already cost at least `167+4·147>745`. Exclude repeated G or other
   exceptional layouts among the remaining groups.
2. Prove exhaustiveness of the three-group shapes, including implicit
   prefixes, extra intervals and mixed H/V groups. In particular justify
   the bound `b ≤ score+t+j` and the active V suffix savings, including
   any intervening ASCII and changed kana positions.
3. For the remaining V and HV queues exclude accepting marked paths
   or bound their total changes directly. Establish the p and retained
   dot conditions used for score 99 and 108, and for the strengthened
   V score at t≤7. The H replays cover a positive H-to-G suffix
   followed by a single singleton page and one special HV case.
4. Establish the four-group classification and omitted-interval argument.
   In two-consumer layouts derive `a ≤ 92`, including extra ASCII.
   In single-consumer layouts justify the necessary V join and replay
   the marked-rule exclusions for the six terminal keys. The earlier
   proposed exceptional order was page 6 then 22 with at most eight
   positions on the first page. The table explicitly assumes the
   resulting ceilings.
5. For an equality theorem, verify the matching construction at every
   claimed k with exact lower and upper prices. Reader and physical
   symbol checks are separate obligations.

The unusual component of this reconstruction is the finite collection
of byte weights, queue checks and integer width constraints. The
underlying potential and counting methods are standard. No literature
priority has been established.
