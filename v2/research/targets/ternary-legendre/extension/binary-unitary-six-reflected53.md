# Reflected deficient masks for the six remaining weight-13 quotient classes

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
The full budget is 71,877,787,648 physical assignments.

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
integer check at all 52 lags. The initial pilot completed 120 masks
and resumed them successfully. Full production was in progress at this
checkpoint.
