# Reflected deficient masks for the six remaining weight-13 quotient classes

If a period-53 ternary Legendre pair realizes a minimum-weight nonmonomial
quotient, **each deficient color class has trivial affine stabilizer**.
Consequently, a pair with either deficient class reflected would need a
quotient of weight at least 15.

The [minimum-weight census](binary-unitary-53-census.md) at period 53 gives
seven supports up to translation, dilation and phase. Each has a representative
with all occupied coefficients one. The [quartic support](binary-unitary-reflected53.md)
already has a complete reflected-mask receipt. This search covers the other six.

Translate and phase-rotate the output and dilate both rows to normalize the
quotient to a selected support $S$. With its binary indicator also called $S$,
write the two row polynomials as $Y=SX$ over the four-element field. Since
$S(1)=1$, the deficient letters agree. A common translation centers the
17-site input deficient mask $A$. Reflection invariance then makes $A$ the
origin together with eight antipodal pairs. For a physical output its
deficient mask is the binary cyclic convolution $B=SA$.
Retain $|B|=17$ and apply the [square-moment test](ternary-lift.md#centered-moments-of-the-deficient-masks)
by independently centering $A,B$ for that test only. The completion below
keeps both in the quotient's coordinates.

Each of these six supports has trivial dilation stabilizer. All
$\binom{26}{8}=1,562,275$ centered input masks must be considered for each
support. The right-weight and moment-passing counts are

| Support mask | Output weight 17 | Moment passes | Dimension 20 | Dimension 21 |
|---:|---:|---:|---:|---:|
| 738835574146 | 22,618 | 11,621 | 11,621 | 0 |
| 8976818252114 | 22,268 | 11,336 | 11,336 | 0 |
| 81536280954894 | 22,311 | 11,239 | 11,239 | 0 |
| 97001837431075 | 22,281 | 11,271 | 11,271 | 0 |
| 140808433329410 | 22,690 | 11,589 | 11,588 | 1 |
| 175925667430658 | 22,293 | 11,490 | 11,489 | 1 |

For each surviving $A$, choose the second color mask $F$ on its 36
remaining sites. Requiring $G=SF$ to vanish on $B$ gives the binary
kernel dimensions in the last columns. The third colors are the respective
complements. Enumerate every kernel point, impose $|F|=|G|=18$ and compare
the combined directed differences with $(34,36,36)$ at nonzero lags.

The [solver](binary-unitary-six-reflected53.cpp) uses the same completed
kernel and integer-lag implementation as the quartic case, replacing
the syndrome columns and the set of admissible dilations. All 68,546
inventory rows, including their kernel ranks, agreed with a separate
enumeration that divided the 26 antipodal pairs into two groups of 13.
For each support a direct join of two 18-site input powersets matched all
55 completion counters on one case, including the two dimension-21 cases.
Unitarity gives
$\langle B,SF\rangle=\langle A,F\rangle=0$ for every admissible input,
so the 17 output constraints have rank at most 16. In the two exceptional
dimension-21 cases, a proper input submask of $A$ also maps wholly inside
$B$. For support 140808433329410 the submask 10304 maps to 721901694554145.
For support 175925667430658 the submask 67650720 maps to 2396969708290058.
Each supplies a second independent constraint dependence.

## Reproduction

From this extension directory, use a persistent work directory $R$.

~~~sh
mkdir -p "$R"
c++ -O3 -march=native -std=c++17 -Wall -Wextra -pedantic binary-unitary-six-reflected53.cpp -o "$R/solve"
python3 -IB binary-unitary-six-reflected53.py "$R/solve" controls
python3 -IB binary-unitary-six-reflected53.py "$R/solve" run "$R/journals" --output "$R/results.json.gz"
python3 -IB binary-unitary-six-reflected53.py "$R/solve" verify "$R/results.json.gz"
~~~

For a bounded run, omit the output argument and supply a positive
limit. A single worker takes one mask from each support in turn, writes
a checksummed journal record after each mask, and skips verified cases
when resumed with the same source and binary. The first exact witness
stops the queue and is written as two ternary words after a direct
integer check at all 52 lags. The [complete receipt](binary-unitary-six-reflected53-results.json.gz) has SHA-256
~~~
1ceab5cbc1bd9021b5b8c0e65651397574d353dc469f2633c278bfd7050fa565
~~~
Verify its scope, source pins and counters with
~~~sh
python3 -IB binary-unitary-six-reflected53.py "$R/solve" verify binary-unitary-six-reflected53-results.json.gz
~~~

## Completed search

The search exhausted the majority-color assignments for all 68,546 masks.
There were 71,877,787,648 physical assignments, 9,492,734,490
first-row-balanced assignments and 5,014,833,298 assignments balanced
in both rows. The exact integer checks gave these surviving counts.

| Through lag | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Assignments | 411,288,444 | 34,081,460 | 2,835,182 | 236,566 | 19,774 | 1,684 | 132 | 8 | 2 | 0 |

The final two assignments have support 738835574146 and
$A=916529043103921$. A direct join of the two physical half-subsets
recovered their majority color masks. Literal digit loops gave tenth-lag
triples $(32,34,40)$ and $(32,40,34)$, in place of $(34,36,36)$.
The control checks these two assignments at their first ten lags.

## Consequences for both rows

Swapping the rows inverts the quotient. For a binary unitary representative
this gives its reversed support, a dilation of the same support by $-1$.
Thus the six completed searches and the earlier quartic search cover a
reflected deficient class in either row.

Every affine symmetry of a 17-set modulo 53 fixes its centroid, since
17 is invertible modulo 53. About this center the stabilizer acts by
dilations in the cyclic group of order 52. On nonzero sites its action
is free. Its order therefore divides 17 if the center is outside the
set, or 16 if it is inside. In the first case its order is 1. In the
second case it divides $\gcd(16,52)=4$. Either nontrivial possibility
contains the multiplier $-1$, a reflection about the center. The search
rules out this reflection, proving the stated trivial-stabilizer result.

For an arbitrary putative pair, a monomial quotient would make the rows
affine copies, already [excluded at 53](affine53-words.md). Every binary
or four-element Hermitian unit has odd weight, since each nonzero
coefficient contributes 1 to the constant coefficient of $UU^\dagger$.
The [smaller-weight exclusions](binary-unitary-audit.md) leave weight 13
as the minimum nonmonomial weight. Excluding all seven weight-13
supports therefore gives the claimed lower bound of 15 when either
deficient class is reflected. Existence of an unrestricted pair remains open.
