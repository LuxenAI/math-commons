# Can a second row count reach 17 columns?

<!-- digest -->
The only known example here has seven rows. Another row count would have to exceed $8\cdot10^{16}$ and contain at least five distinct prime divisors. The all-size question remains open. This page records the dependencies of the local proofs and computations.
<!-- /digest -->

## The exact question

Let $p$ be coprime to 17. Factor each word of a ternary Legendre pair on $\mathbb Z_p\times\mathbb Z_{17}$ as $\alpha_i(x)\beta_i(y)$ away from one arbitrary column $\gamma_i(x)$. The exceptional column may differ between the two words. Does this force $p=7$? The [known 119-symbol construction](../beyond/README.md) attains equality with constant exceptional columns. A general ternary pair need not have this shape.

## Start from the result you need

| Question | Result and evidence |
|---|---|
| Why 17? | [Mixed shifts](mixed-analytic.md) give six possible weight systems. [Opposite positions and counts](short-columns.md) bound the number of columns by 17 and fix the eight ordered punctured factors at equality. |
| Which row counts need testing? | [Character supports](saturation.md) give $p=kd$, $k=\lvert u\rvert$, $d=\lvert 8u+1\rvert$ and $u\equiv-1\pmod{24}$. At each nonprincipal frequency the ordinary row and exceptional column of the same word have disjoint support. |
| How large is the first possible exception? | [Prime-power projections](projection.md) eliminate all $1<k\le10^8$. Two implementations agree on the [counts and 45 last candidates](projection-receipt.json). The last candidate to fail has an odd 2-adic valuation where the power must have even valuation. |
| How many distinct primes? | Each of $k,d$ has at least two by [Parseval](projection.md#infinite-exclusions). The [case of two in each](composite.md) fails by incompatible constant slices. |
| What if $k$ has only two? | Its smaller full prime power must be at least 37 by a [residue join and square test](cofactor.md), with no upper limit on the other power. |
| What if $d$ has only two? | Writing $d=UV$ with $U>V$ the full prime powers, [mixed character powers](alternate.md) give $k<3.3V^2$ and $U<26.4V+1$. |
| What restricts a large prime power of $d$? | [Sparse Fourier analysis](sparse.md) leaves seven residues for the moment congruence at every full prime power above 8,000. This refinement is independent of the finite check. |

The [tiling reduction](tilings.md) gives exact symbol overlaps and rules out using ordinary or normalized weak tilings directly.

## Review and continuation

For a fast check, run `python3 -IB projection.py` and `python3 -IB cofactor.py 5 7` here. The full finite results require the [large projection commands](projection.md#finite-replay) and `python3 -IB cofactor.py`. Each can fail on changed counts. The derivations require mathematical review. These local replays do not clear the separate harness independence requirement on the two original word pairs.

One next question is whether the congruences on the two prime powers of $d$ can be satisfied together with the powers forced on mixed character orders. A separate route would bound the smaller factor of $k$ in the two-prime case. The finite exclusion by itself gives no upper bound.
