PASS

## Target match

The reviewed file is `research/bernoulli-hankel/integer-minimum/formula.md`, SHA-256 `f52d2fc8a7dbde26199295ca65e740c70e8096d96d827e26f352167c1d6e3b91`. The question asks for the least integer parameter giving positive definiteness at each integer degree $d\ge0$. Each boxed expression depends only on $d$ and returns that integer. The manuscript also gives an exact rational algorithm that is easier to evaluate. These formulas grow in dimension with $d$.

## Claims checked

1. **Endpoint and nonsingularity.** For each order $k\le d+1$, the power-sum moment determinant at real length $N$ has degree $k^2$, positive Hilbert leading coefficient and a zero at each integer $j$ with $|j|<k$ of multiplicity at least $k-|j|$, by rank defect. These account for its entire degree and prove positivity for $N>d$. Averaging the grid functionals of lengths $d+1-u$ on translated squares over $0\le u<1$ gives the Bernoulli form and proves the strictly positive endpoint claimed in shifted-sums/README.md.

   I checked the 2-adic argument in nonsingularity.md. Von Staudt–Clausen gives the displayed valuation of $B_{2t}/(2t)$ for every $t\ge1$. For $s=1,2$ the greatest accessible power of two $P$ satisfies $n-1+s\le P\le2n-2+s$. The only possible matches divisible by $P$ form a forced suffix reflection. Removing it decreases every smaller power-of-two matching capacity by the same number of pairs, so induction simultaneously saturates all capacities, uniquely. Extending a cofactor's matching costs valuation at most $-2$, proving the inverse bound. In the exceptional row replacement, row and column multisets originally have equal zero-class counts at every modulus, so replacing any row by zero cannot improve any matching capacity sum. The even and odd block inverses then lie entrywise in $2\mathbb Z_{(2)}$, including the one-dimensional base case. Integral moment shifts at signed integers preserve the determinant valuation.

2. **Suffix and inertia.** With $A=H_d(n)\succ0$, $H_d(j)=A-V_jV_j^T$. The two block congruences preserve inertia and prove the stated equivalence and determinant formula. The empty suffix has determinant 1. Once $H_d(r)$ first becomes positive definite, it stays so at each larger integer. The preceding $H_d(r-1)$ is positive on the codimension-one kernel of its update and nonsingular, so it has exactly one negative eigenvalue. Its determinant is therefore negative. All later suffix determinants are positive. Every $m\le0$ already fails on the constant vector because its quadratic form is $m-1/2$.

3. **Characteristic polynomial.** Every fixed-order principal minor of $CD$ is the corresponding minor of $C$ times the indicated power of $B$. Among subsets of size $n-j$, $S_j$ uniquely maximizes the index sum. Its coefficient is a nonzero integer. Each rival minor has absolute value at most $M^n$ by restriction of the symmetric operator and multiplication of eigenvalues. Even when rival exponents coincide their total absolute weight is less than the leading weight, since $(2^n-1)M^n<B$. Empty and full subsets each supply a sole term. The highest negative coefficient index is exactly $r-1$.

4. **Scaled eigenvalue.** Every eigenvalue of a nonsingular principal block has modulus at least $M^{1-n}$, by the integer determinant and the upper norm bound. A unit negative eigenvector of the suffix at $r-1$, extended by zero and scaled by $D_b^{-1}$, gives $T\ge M^{1-n}b^{2(r-1)}$. Completing the square on the positive suffix at $r$ gives $T\le (M+M^{n+1})b^{2(r-1)}$, using the bounds on the off-diagonal compression and the inverse of the suffix. An empty positive block only needs the bound $M$. Since $1/b<M^{1-n}$ and $M+M^{n+1}<b$, half the base-$b$ logarithm of $T$ rounds uniquely to $r-1$. For $d=0$, $A=1/2$, $C=-1$, $T=1$ and both expressions give 1.

5. **Algorithm and affine exclusion.** Reverse symmetric elimination uses ratios of successive suffix determinants. It encounters all positive pivots until the transition, then a strictly negative one. Computing moments in the degree range, forming the evaluation matrix, solving against it, multiplying and eliminating take at most $O((d+1)^3)$ rational arithmetic operations. This count excludes integer bit complexity. For any affine floor or ceiling, an increment over 11 has one of the two consecutive values bounding $11\alpha$. The verified increments 8 and 10 are incompatible. This excludes every affine floor and ceiling, including nearest integer with a fixed half-open tie convention.

## Defects

D1 (minor, line 46). The four numerical values establishing the affine exclusion appear without a runnable invocation for those exact degrees. The independent check below supplies one and the cited outward-rounded functions reproduce all eight endpoint signs. No mathematical correction is required.

## Independent checks

I wrote `/private/tmp/bern-minimum-formula-review.py` (SHA-256 `570ae19d3572b9803c43c7217a5869815a7a49cb32816be1ee23523af38ceec4`). Run it with Python and python-flint. The local command was `/private/tmp/mdo-pr33-interval-venv/bin/python -I -B /private/tmp/bern-minimum-formula-review.py`. It constructs monomial moments by the ordinary Bernoulli polynomial expansion. For $d=0,\ldots,6$, it compares direct rational leading-determinant tests with the integer characteristic polynomial and proves both strict eigenvalue rounding inequalities by exact definiteness tests on shifted matrices. The thresholds are $1,2,3,3,4,5,6$.

Direct rational leading determinants at the four degrees gave the following results. All leading determinants are strictly positive at $r$. The last column is the order of the first strictly negative leading determinant at $r-1$.

| $d$ | $r$ | order |
|---:|---:|---:|
| 2 | 3 | 3 |
| 13 | 11 | 13 |
| 24 | 20 | 24 |
| 35 | 30 | 36 |

The cited centered-bound/pivots.py functions reproduced all eight endpoint signs, including the negative pivot at the same four orders. I ran its small_crosscheck routine, the shifted-sums/check.py verifier and integer-minimum/nonsingularity_check.py. The latter verified its small matching, inverse and determinant-valuation tests.

## Status boundary

This is a local mathematical review of the pinned manuscript and the two dependency proofs. It establishes the all-degree formulas and the stated exclusion. It establishes no simple asymptotic, no priority claim, no formalization, and no independent-owner acceptance. The four numerical witnesses are sufficient for the affine exclusion. Sample values at large degrees are outside its proof.
