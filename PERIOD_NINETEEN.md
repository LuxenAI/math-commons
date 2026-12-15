# The first larger saving is attainable at exactly P + 19

Use the [same two QR Model 2 grammars](README.md), Unicode text,
concatenated payload bytes and correction setting. Fix a count width.
Require a strict spelling. Write X and Y for the strict and expanded
minimum bit counts before termination and padding. Select an expanded
optimum with an incompatible Hanzi cell. Its t ≥ 1 counts Byte-mode
bytes beyond one per Byte-mode scalar. The optimization itself is free
to choose t. Write P(t) for the [sharp lower bound on Y](PERIOD.md).

**At Y = P(t) + 19 the largest possible X − Y is given below.**
The statement concerns the bit prices at fixed widths. A physical
comparison requires each price to fit its respective version.

| t | 1–9 | 10–26 | 27–40 |
|---|---:|---:|---:|
| 1 | 47 | 5 | 3 |
| 2, 3 | 71 | 37 | 35 |
| 4 | 164 | 220 | 220 |
| 8, 11, 14, … | 212 | 284 | 284 |
| Other t ≥ 5 | 188 | 252 | 252 |

Together with the [previous ceilings](PERIOD_SPECTRUM.md) this gives
a sharp lower bound of **19 bits over P** to save more than 164 at
narrow widths or 220 at either wider width. This is an extremum for
a specified class of payloads. It makes no historical priority claim.

## Proof of the upper bounds

Use the [complete interval enumeration](PERIOD_STRICT.md). Take
the expanded contacts before any pruning on strict cost. Define
T(i) = 3P(i) − 32i and R(j) = [0,16,8][j mod 3]. The
[residue bound](PERIOD_GAP.md) gives T(k)+R(t−k) ≥ T(t). Hence
an interval retaining k extra Byte bytes, with expanded price y
and excess δ = y−P(k), must have δ ≤ 19. The three score ceilings
used for the saved searches cover max T + 57 in each width.
The implicit check through 701 and the [first rotation
test](PERIOD_EARLY.md) also cover this range.

| Width | Reverse | Crossings | Wrong residue | Aligned δ=3 | δ=11 | δ=19 |
|---|---:|---:|---:|---:|---:|---:|
| 1–9 | 3 | 411 | 48 | 1 | 43 | 246 |
| Each wider group | 0 | 112 | 38 | 0 | 31 | 88 |

The reverse entries start with a deficit at assignment 26 at δ=19.
No preceding UTF-8 word can establish that deficit, since UTF-8
has maximal length for its scalar. Another opening is unaffordable.
The forward intervals enter aligned at D8 against D8B7, with the
strict word requiring 24 and the expanded word on 26. Crossings
on 13 or 16 cannot regain alignment with singletons. The seven
crossings on 20 have δ=19 and would need to start with BD, which
can only begin a singleton. That costs eight bits more.

No extra declaration plus data opening fits. Even a leading
undeclared Latin-1 segment needs at least 20 bits. The only possible
neutral segment is a lone narrow Numeric or Alphanumeric character.
It must be exterior to the interval. Encoding it in the adjacent
Byte run at eight bits would be cheaper. Thus the exterior is Byte
data, and 19−δ must be divisible by eight. This gives the last
three columns above. All final pages are singleton pages or 29.

Two δ=19 paths at each wider width end in Byte on 29 with k=3.
Any additional two-byte word would require at least eight bits
more by the residue bound at k+1. No singleton fits. The last two
words E8E4 BAA5 can be encoded together in native Hanzi on 29,
saving eight or six bits. This replacement keeps the initial 26
and hence works with any allowed prefix. These paths cannot be optimal.

For each remaining row, let x be the least strict price of its
displayed words, obtained by [pricing all whole segments](kanji_cut.py).
Write u and v for the indicators of a non-ASCII prefix and suffix,
respectively. Let H be 24, 32 or 32 bits. Copy the two exteriors
unchanged onto the strict core. Alignment gives the same raw bytes.
At most one new opening is needed at each high boundary. ASCII can
attach to Byte on either side. There is no retained byte order mark.
This gives a feasible strict cost and the inequality

    X − Y ≤ x − y + H(u+v).

A high singleton suffix requires at least 24 additional score points.
On 29 allow multibyte words instead. Retain only flags satisfying

    3y − 32k + R(t−k) + 24v [last page ≠ 29] ≤ T(t) + 57.

A high prefix requires t > k, as does a high suffix on 29. Without
either source of extra bytes t must equal k. The replay checks the
inequality against the claimed maximum for k through 11. Every k
is at most 8, so this covers equality and every positive difference
modulo three. Both the bound and the claimed value repeat thereafter.

## Sharpness

For t = 1 use `ط·ĦĊ”ŔРЏ` with D8B7A1A4A1C594C0D08F at narrow
width, and `ط·”Ī‘Ρџ` with D8B7A1A4A1CEA1D19F otherwise.
Prepend U+07FF for t=2 or U+2603 for t=3, with its UTF-8 bytes.

For t ≥ 4 take the [large-gap construction](period_joint.py).
Replace the final scalar and byte by `В»` and C2 BB. The resulting
prefix is a run of U+1F600 followed in one residue by U+2603.
For t=6,7,8 and onward adding three to t prepends one U+1F600.
In both grammars each such scalar forces four UTF-8 bytes at the
start. The forced opening is shared with the next UTF-8 word.
Thus both prices increase by exactly 32 bits. The replay checks
all factorizations through t=17 in each width and also checks the
small physical examples by an independent price projection.

## Rendered checks

| t | Correction | X → Y | Version | Grid area saved |
|---:|---|---:|---:|---:|
| 8 | H | 493 → 281 | 7 → 4 | 46.22% |
| 5 | Q | 437 → 249 | 5 → 3 | 38.57% |
| 68 | H | 1231 → 947 | 12 → 10 | 23.10% |
| 92 | Q | 1487 → 1203 | 12 → 10 | 23.10% |
| 1061 | L | 11825 → 11541 | 28 → 27 | 6.11% |

The first pair encodes `😀ط··‘Є‘РяР’ВВ»` with raw hex
`f09f9880d8b7c2b7a1a4e28098d08491d0ffd092c2c2bb`.
The [strict](out/period-nineteen/8-H-strict.png) and
[expanded](out/period-nineteen/8-H-expanded.png) grids differ by
936 modules, excluding quiet zones. Both readers check text and
correction, and the reader exposing raw bytes also checks those.

Run `python3 period_strict.py` to regenerate the contacts, then
`python3 period_nineteen.py` for the [checks and images](out/replay-period-nineteen.txt).
The archive includes the saved contacts for a short replay.
