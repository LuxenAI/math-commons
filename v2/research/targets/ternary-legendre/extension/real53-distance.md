# Distance to a complementary real pair at length 53

Given a catalog of balanced integer-real words with an asymmetric 17-set, [the matcher](real53_distance.cpp) finds the least possible sum of the squared complex errors at all 52 nonzero lags. Both words range over the input, and the second word can be read at any nonzero multiplier modulo 53. The output includes the two digit masks, the multiplier and a histogram recomputed from their 53 positions. An error of zero gives a ternary Legendre pair.

The complete asymmetric real-word catalog attains a minimum of 288, both with and without equivalent word pairs. The [full result](real53-result.md#how-close-can-two-such-words-come) gives the attaining masks and residual counts.

## Replay

Run these commands in this directory with a C++17 compiler. Freeze a copy of the input files before running. The [coverage checker](real53-coverage.md) separately determines which portion of the search the files cover.

~~~sh
c++ -O3 -std=c++17 real53_distance.cpp -o /tmp/real53-distance
/tmp/real53-distance --selftest
/tmp/real53-distance /path/to/catalog/real-*.words
/tmp/real53-distance --distinct --positive /path/to/catalog/real-*.words
~~~

The default includes all relative rotations of a single word. The second catalog command requires two inequivalent words and a positive error. The two options can also be used independently. Equivalence allows a common affine permutation of the positions of a single word and a global permutation of its symbols. If no pair satisfies the requested conditions, the matcher exits with an error.

The input format is one decimal `word E F` per line, with digit 0 on the 17-mask $E$, digit 1 on the 18-mask $F$, and digit 2 elsewhere. The optional subfield annotation `phase CLASS Q MASK` is checked against the exact agreement counts. The reader verifies disjointness, sizes, zero centroid of $E$, its unique maximal dilation representative, and integer reality at the 26 lags up to sign. In particular it rejects reflection-symmetric $E$, malformed records and duplicate words up to exchange of the two larger colors. The label `supplied_catalog_only` applies to every run. A complete unrestricted input for this program covers only asymmetric 17-sets with individually real autocorrelations.

## Reduction to a finite distance problem

Let $M_x(s)$ count positions where $x_j=x_{j+s}$. Reality means the two nonzero digit differences occur equally often. Equivalently, writing $C_{EF}(s)=|E\cap(F+s)|$, it suffices that $C_{EF}(s)=C_{FE}(s)$ at all lags. To see this, in the $3\times3$ table of source and destination colors the row and column margins coincide. Therefore the three oriented cyclic differences of opposite off-diagonal cells are equal. The imaginary autocorrelation is zero exactly when their sum is zero.

For such a word $M_x(s)$ is odd and its ternary-root autocorrelation equals $(3M_x(s)-53)/2$. Define
\[
 d_i(x)=\frac{M_x(2^i)-17}{2},\qquad 0\le i<26 .
\]
The powers of 2 give all nonzero lags up to sign because 2 has order 52 and $2^{26}=-1$ modulo 53. The profile has sum zero since the 26 agreement counts sum to $\binom{17}{2}+2\binom{18}{2}=442$. Multiplying the indices of the second word by $2^k$ replaces its profile by $e_{i+k}$. With a target pair autocorrelation of $-2$, the error at that lag is $3(d_i+e_{i+k})$. Accounting for both signs gives the exact objective
\[
       18\min_{x,y,k}\;\sum_{i=0}^{25}(d_i(x)+d_{i+k}(y))^2 .
\]
A positive error is therefore a multiple of 36, since the sum of the residual components is zero.

The matcher groups profiles up to rotation, since every relative rotation is tried. Centering $E$ fixes its translation uniquely. An asymmetric $E$ has trivial dilation stabilizer: if it omits 0 the order divides both 17 and 52, and if it contains 0 the order divides both 16 and 52, whose nontrivial common divisors all force inversion. Hence after choosing the canonical dilation of $E$, only exchange of the two 18-masks remains. Two distinct input words can still share a profile orbit. The matcher keeps a second actual representative of any such orbit so `--distinct` includes this possibility.

## Exact pruning

The fixed integer weights $w_i$ in the program approximate $64\cos(2\pi 2^i/53)$ and define $(Td)_j=\sum_i w_{i+j}d_i$. The following computation with their *integer* values certifies the pruning. Let $g_j=\sum_i w_i w_{i+j}$, let $c$ be their upper median, and let $J$ be the all-ones matrix. The circulant $T^\mathsf{T}T-cJ$ has absolute row sum
\[
   L=\sum_j|g_j-c|=55{,}485 .
\]
For every sum-zero vector $r$ the $cJ$ term contributes zero, so $\|Tr\|^2\le L\|r\|^2$, by the norm bound for a symmetric matrix with bounded absolute row sums.

A physical pair supplies an upper bound $B$ for the component sum of squares. Let $a$ be the minimum coordinate of $Td$ over the entire catalog. Since rotating a profile also rotates its projected coordinates, any partner of $d$ has squared projected residual at least $\sum_j\max((Td)_j+a,0)^2$. Reaching $LB$ rules out a strict improvement. The search indexes the surviving projections in a median-split tree. At every node a coordinate box contains all projections below it. The sum of the squared distances from the rotated query $-Td$ to the 26 coordinate intervals is a lower bound on every squared projected distance there. Reaching $LB$ again rules out a strict improvement. Each surviving leaf uses the original integer profiles. The result is independent of the choice of weights, splitting axes and initial pairs as long as their corresponding bounds are computed as above.

The tree tests all 26 offsets, discarding one order of each unordered pair. Swapping the operands just negates the relative offset, which is also tested. A profile's largest projected coordinate is placed first to improve the bounds; the cyclic shifts of the profile and its projection have opposite signs in this convention. Every improving candidate is recovered using the original words across all 26 physical multipliers. In the final check the code uses the digit differences directly to evaluate $|C_x(s)+C_{y(uj)}(s)+2|^2$ at every $s$ and compares their sum to the optimized score.

## Controls and pilot

The built-in controls cover a minimum obtained by a self-dilation, a second minimum requiring two inequivalent words, and distinct homometric words in one profile orbit. They compare the optimized tree against exhaustive profile comparisons, including a tree with multiple leaves initialized with a deliberately loose bound. For catalogs of up to 2,048 profile orbits, `--brute-check` repeats every profile-pair and rotation. An independent digit-based implementation is also available as [real53_mates.py](real53_mates.py) with `--closest` for a small sample.

On a fixed pilot of 22,000 words (input SHA-256 `7a2364c8fa5024043eab71a50f9a02f78381a18e87965621d0d62da92563e533`), 21,999 profile orbits gave these exact minima **within that input**.

| Eligible words | Squared error | First masks $(E,F)$ | Second masks $(E,F)$ | Multiplier | Squared error and number of lags |
|---|---:|---|---|---:|---|
| All | 360 | $(140812156060566,2383202481079400)$ | same word | 30 | $0:24,\ 9:24,\ 36:4$ |
| Inequivalent | 504 | $(1134723388750615,2839834965098536)$ | $(3448425036390678,286425634018913)$ | 17 | $0:24,\ 9:22,\ 36:4,\ 81:2$ |

The bounded runs used about 0.7 and 1.8 user CPU seconds respectively. The 40-word Python cross-check independently found 1,728, and the 1,000-word exhaustive comparison recovered 720 with distinct words. These results provide upper bounds on the wider family. Any lower bound outside a pilot requires a separate complete search over the stated family.
