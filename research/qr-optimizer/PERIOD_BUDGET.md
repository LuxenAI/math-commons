# How far can a QR grid shrink within 27 bits of P?

**46.22% is the largest possible reduction in grid area** within the
class below. It takes a 45×45 H grid down to 33×33. Among all pairs
reaching this reduction the smaller QR needs **at least 273 bits**.
The [strict QR](out/period-budget/7-H-strict.png) costs 485 bits and the
[expanded QR](out/period-budget/7-H-expanded.png) meets 273 exactly.

Compare the [two Model 2 grammars](README.md) for identical Unicode
text, raw payload and correction level. Both symbols must fit. At the
expanded symbol's count widths choose a minimum-bit expanded plan that
contains an incompatible Hanzi cell. Let t ≥ 1 count extra Byte bytes,
summing word length minus one over Byte-mode scalars. All choices of t
participate in the optimization. Let X be the least strict price at
those same widths, Y the expanded price, and P(t) the [sharp periodic
lower bound](PERIOD.md). Require Y ≤ P(t)+27. Prices precede termination
and padding. Minimum versions are computed separately in each grammar.
The strict version may have wider counts.

## Twelve sharp area bounds

Each row gives the greatest grid reduction at that correction level
and expanded count width. Among the inputs attaining the reduction,
the Y shown is the **least possible**. The strict price in the table
is for the constructed example. Grids exclude quiet zones.

| Expanded width | Level | t | Bits | Versions | Saving |
|---|---|---:|---:|---:|---:|
| 1–9 | L | 5 | 445 → 254 | 4 → 2 | 42.61% |
| 1–9 | M | 2 | 389 → 222 | 4 → 2 | 42.61% |
| 1–9 | Q | 26 | 717 → 481 | 8 → 5 | 42.98% |
| 1–9 | H | 7 | 485 → 273 | 7 → 4 | 46.22% |
| 10–26 | L | 296 | 3703 → 3387 | 15 → 13 | 19.70% |
| 10–26 | M | 140 | 2039 → 1723 | 12 → 10 | 23.10% |
| 10–26 | Q | 86 | 1463 → 1147 | 12 → 10 | 23.10% |
| 10–26 | H | 68 | 1271 → 955 | 13 → 10 | 31.76% |
| 27–40 | L | 1052 | 11769 → 11453 | 28 → 27 | 6.11% |
| 27–40 | M | 797 | 9049 → 8733 | 28 → 27 | 6.11% |
| 27–40 | Q | 557 | 6489 → 6173 | 28 → 27 | 6.11% |
| 27–40 | H | 446 | 5305 → 4989 | 29 → 27 | 11.67% |

These are conditional results for a restricted class of plans.
The [unrestricted area table](VERSIONS.md) permits larger reductions.
The examples are synthetic, and no historical priority is claimed.

## A sharp lower bound indexed by the saving

For a budget d from 0 to 27, let G(t,d) be the largest X−Y possible
with Y ≤ P(t)+d, at a fixed width. The following formula uses
bit prices, so discard any physical overflows. For a requested
saving g the first d with G(t,d) ≥ g is a lower bound on Y−P(t).
If there is no such d, at least 28 extra bits are required.

Take (A,H,D) equal to (50,24,167), (72,32,218) or (70,32,220)
in increasing width order. Brackets denote 0 or 1. Put

    U = A + H ([t > 1] + [t ≥ 5 and t mod 3 = 2])
    V = H (5 + [t > 4] + [t ≥ 8 and t mod 3 = 2]) − 4.

Take the largest entry in the last column that satisfies both
conditions. Only the maximum at each budget is asserted attainable.

| Minimum d | Condition | Candidate |
|---:|---|---:|
| 8j, j = 0,1,2,3 | all | U + jH |
| 11 | t ≥ 4 | V |
| 19 | t ≥ 4 | V + 2H |
| 24 | t mod 3 = 2 | D + H [t > 2] |
| 27 | t ≥ 4 | V + 3H |

In particular, a saving above 212 at narrow widths or 284 at
wider widths forces **at least 27 bits over P**. With that allowance
the new maxima are **236 and 316 bits**, attained at t = 8,11,14,…
The jump at t=2 is different. A saving of 167 narrow bits already
requires P(2)+24 = 222 bits, exactly enough for the M example.

## The finite proof

Use the [inverse search](PERIOD_STRICT.md) before filtering by
strict price. The narrow run through 33 extra bits contains every
needed contact. Run the wider searches through 27, scoring both
orientations. The [implicit test](PERIOD.md) through 701 and the
[first ASCII rotation check](PERIOD_EARLY.md) apply. The latter
rejects no potentially affordable rotation in these runs because
none can be reached. Each contact describes a retained interval
around the marked dot. Let k and y be its extra Byte count and
expanded price and write δ = y−P(k).

| Width | Score cap | Reverse | Cross 13 | Cross 16 | Cross 20 | Aligned |
|---|---:|---:|---:|---:|---:|---:|
| 1–9 | 629 | 26 | 1350 | 88 | 21 | 1583 |
| 10–26 | 689 | 1 | 380 | 24 | 7 | 677 |
| 27–40 | 695 | 1 | 380 | 24 | 7 | 677 |

Counts include only δ ≤ 27. Reverse contacts start with a deficit
on 26 with δ ≥ 19. UTF-8 has maximal word length, so no preceding
UTF-8 data can establish it. At most eight extra bits remain,
insufficient to change group. Forward contacts enter aligned with
strict D8 on 24 against expanded D8B7 on 26.

Pages 13 and 16 cannot regain alignment using singletons. Only
the narrow δ=3 crossings on 13 can pay for another group. They
leave 98 pending and can spend only the 24-bit opening plus the
minimum residue cost. No singleton or native word fits. All 145
multibyte continuations starting 98 are two-byte Shift JIS words.
Two would exceed the allowance even after changing residue. One
would have to end in a strict singleton spelling of the same scalar.
The table has none.

On 20 the pending byte is BD. At δ ≥ 19 no mode change fits.
Only the singleton ｽ starts BD. Its strict spelling BD leaves
the same deficit. Its other spelling EF BD BD would force the
next expanded word to start EF, impossible in this Shift JIS
table. Hence every feasible interval ends aligned.

## Reconstructing a strict spelling

Price the displayed strict words by [whole segments](kanji_cut.py)
at x. The last strict word requires 26. The expanded interval ends
in Byte on a singleton page or 29. Every expanded exterior can be
copied into the strict grammar. In particular, an additional shared
Hanzi run would need its own opening and body, beyond the allowance.
The contacts have no byte order mark. Preserve every declaration
outside the interval that is needed again, merging equal adjacent
Byte runs. Only two boundaries can cost extra.

* At entry a preceding high UTF-8 word in the same group may require
  an extra opening of H. This needs t > k. A different assignment
  can switch directly to the strict opening on 24. Leading ASCII
  alone can use that page as well.
* At exit allow one more H if a high suffix word needs the old final
  assignment. Denote that possibility by v=1. ASCII alone may stay
  with the final strict Byte run. A singleton page must spend eight
  data bits to need this opening. On 29 a high Byte word needs an
  extra byte, so v=1 requires t > k. A native Hanzi run needs at
  least 16+13 bits and cannot use the remaining budget.

All other exterior costs can be copied or reduced. This argument also
allows external neutral segments and an initial implicit Latin-1 run.
Put T(i) = 3P(i)−32i and R(j) = [0,16,8][j mod 3]. The
[residue inequality](PERIOD_GAP.md) gives the following tests.

    d ≥ δ + (T(k)+R(t−k)−T(t))/3 + 8v [last page ≠ 29]
    X−Y ≤ x−y + H ([t > k] + v)

The upper estimate comes from a specific feasible strict spelling.
Treating both boundaries as expensive can only increase that estimate.
For each triple (k,δ,ends on 29), retain the largest x−y. This leaves
57 triples at narrow widths and 45 at each other width. The replay
takes the maximum over these triples for every d and t=1,…,14.
It equals the displayed G. Every k is at most 11. For t > 11 all
k are strictly smaller and both calculations repeat every three.
This is a finite check of the bound for every t.

## Constructions

The [replay](period_budget.py) checks the winning choices for every
t through 15, including all 223 distinct optima by both word
factorization and an independent optimizer. The constructions for
excess 0, 8, 11, 16 and 19 come from the [equality](PERIOD_FIT.md),
[one-byte](PERIOD_TIER.md), [spectrum](PERIOD_SPECTRUM.md) and
[19-bit](PERIOD_NINETEEN.md) examples. Excess 24 is needed only at
t=1,2,3 and at narrow t=5. Explicit text and hex are in `witness`.
For excess 27 append Cyrillic В and C2 to the 19-bit example.
This extends its last expanded run by eight bits and forces another
opening in the strict spelling.

For t ≥ 6 the winning constructions repeat every three with an
additional forced U+1F600 at the front, costing both sides 32 bits.
The next forced UTF-8 prefix word shares the opening. The finite
checks include the cases where the prefix first becomes nonempty.
Thus the upper bounds are attained at all counts in the price model.

## From bit prices to physical grids

For each expanded version v and its capacity C, loop over all
t with P(t) ≤ C. Put d = min(27,C−P(t)). Then

    B = max over t of P(t) + d + G(t,d)

bounds the price of the constructed strict spelling at these widths.
Take the first version from v upward with capacity for B. If that
passes the current count group, the following two estimates bound
the cost after widening. As usual a count overflow at a given width
already exceeds every symbol capacity in that width.

For narrow to middle, a Byte header grows by eight bits and other
data headers by two. If the old price is x and the increase is h,
**19h ≤ 5x + 52**. Indeed a Byte segment has price at least 20,
leaving a shortfall of at most 19·8−5·20 = 52. Every such segment
after the first has a preceding declaration costing 12 or a distinct
non-Byte segment costing at least 18, with surplus at least
5·18−19·2 = 52. The explicit construction permits adjacent Byte
runs on the same assignment to merge. No guessing is required for
declared data or its Latin-1 prefix. This leaves just the first
possible shortfall. From middle to wide only non-Byte headers grow,
by two bits on segments costing at least 20, giving 11x/10.
These bounds always reach a version in the next group. At version
40 use the hypothesis that a strict symbol exists.

Compare the resulting grid ratios by integer cross multiplication.
For each row of the table exactly one expanded version can attain
the stated area saving. The two-reader examples attain all twelve.
To check the least Y for that ratio, repeat the bound B at one bit
below the candidate price. The strict symbol then fits one version
earlier in every row except for one arithmetic possibility at 4-L.

There the only remaining case is Y=253, t=5, X≥441. The replay
checks that every interval with the required saving of 188 has
δ=19 and k=4 or 5. At most four excess bits remain. Only exterior
Byte bodies fit, so Y−P(t) must equal 19 modulo eight. The value 23
is impossible. This proves 254 is sharp in the first row as well.

## Replay

After the [project setup](README.md) use `python3 period_budget.py`
for the saved contacts and [replay log](out/replay-period-budget.txt).
For a fresh enumeration run `python3 period_strict.py` followed by
`python3 period_budget.py --rebuild`. The contact files and all 24
PNGs are included in the archive. The JavaScript and C++ readers
check the text and correction level, and C++ also returns the
required bytes. No camera or other decoder is assumed.
