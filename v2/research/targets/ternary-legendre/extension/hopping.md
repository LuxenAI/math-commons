# Minimum peak Hamming autocorrelation of a ternary frequency-hopping sequence

<!-- digest -->
For cyclic words on three symbols, the exact minimum peak Hamming autocorrelation is known here at every odd prime $p\equiv2\bmod3$ through 59. In increasing order of period the minima are **1, 3, 6, 8, 10, 14, 16, 18 and 20**. The proof combines averaging, [constant-agreement classifications](hopping-split.md) and explicit words. The table also gives exact minima at 62, 89, 98, 134 and 197. All lower bounds allow arbitrary symbol frequencies. At [period 125](hopping125.md) the minimum is 42 or 43.
<!-- /digest -->

## Why the averaging bound can be too small

For a cyclic word $w$ of length $n$, let $M(s)$ count positions where $w_i=w_{i+s}$. If $n=3h-1$ and the three symbol counts are $k_0,k_1,k_2$, then
$$
 \sum_{s=1}^{n-1}M(s)=\sum_j k_j(k_j-1)\ge(n-1)(h-1).
$$
Equality requires counts $(h-1,h,h)$ up to permutation. Moving one position from the largest to the smallest class strictly decreases the sum whenever their sizes differ by at least two. This includes words using fewer than three symbols. A peak at most $h-1$ therefore forces this exact composition and $M(s)=h-1$ at every nonzero shift.

Suppose $9\mid n+1$ and some $d$ satisfies $3^d=-1\bmod n$. Normalize the deficient digit to zero and form $f(Z)=\sum_i w_i Z^i$ over $\mathbb F_3$. A nonzero difference of two digits has square one. Expanding these squares and using the required composition gives the [identity](../length38/README.md#the-modular-constraint)
$$
 f(Z)f(Z^{-1})=h(1+J),\qquad J=1+Z+\cdots+Z^{n-1}
$$
in the cyclic ring. Since $3\mid h$, the product vanishes. At every $n$th root $z$ in characteristic three it equals $f(z)^{1+3^d}$, so $f(z)=0$. There are $n$ distinct roots because $3\nmid n$. This contradicts the nonzero digit list. The minimum peak is consequently at least $h$.

In particular the obstruction applies to every prime $p\equiv17\pmod{36}$. Such a prime is $5\bmod12$, so 3 is a quadratic nonresidue and $3^{(p-1)/2}=-1\bmod p$. This gives infinitely many periods by Dirichlet's theorem. It is a lower bound at every such prime. An upper bound at a listed period comes from its witness.

## Exact witnesses

Except for 59, which has its own replay, the [plain Python replay](hopping.py) constructs each sequence, checks its symbol counts, checks the indicated power of 3 and counts agreements directly at **every** nonzero shift. Each entry $a\times b$ in the table means that $b$ shifts have $a$ agreements.

| Period | Exponent $d$ | Minimum peak | Shift histogram of one witness |
|---:|---:|---:|---|
| 5 | averaging | 1 | $1\times4$ |
| 11 | averaging | 3 | $3\times10$ |
| 17 | 8 | 6 | $2\times2,5\times8,6\times6$ |
| 23 | census | 8 | $3\times2,7\times12,8\times8$ |
| 29 | census | 10 | $10\times28$ |
| 41 | census | 14 | $12\times14,13\times12,14\times14$ |
| 47 | census | 16 | $12\times4,13\times2,14\times4,15\times16,16\times20$ |
| 53 | 26 | 18 | $15\times6,16\times8,17\times18,18\times20$ |
| 59 | [separate replay](affine59-search.md) | 20 | [witness and all shifts](affine59-search.md#attainment-and-replay) |
| 62 | 15 | 21 | $17\times2,18\times2,19\times18,20\times11,21\times28$ |
| 89 | 44 | 30 | $29\times22,30\times66$ |
| 98 | 21 | 33 | $30\times1,31\times18,32\times54,33\times24$ |
| 134 | 11 | 45 | $26\times1,41\times18,43\times6,44\times30,45\times78$ |
| 197 | 98 | 66 | $64\times70,65\times28,66\times98$ |

At 23 and 47 the [split-factor census](hopping-split.md) rules out a word with constant agreement 7 or 15, respectively. At 29 and 41 a word attaining the averaging bound would have to be constant at 9 or 13, respectively. The [full searches](hopping-constant.md) exclude both. At 29 the optimum 10 is attainable with a constant-agreement word of unbalanced composition. At 53 a witness is `21220022001011112202111100210122011201010020210221202`. At 89 set position zero to digit zero. On the eight cosets of $\langle2\rangle$ modulo 89 with least representatives $1,3,5,9,11,13,19,33$, use digits $1,0,0,2,2,2,1,1$, respectively. The counts are $(23,33,33)$. The compositions of the length-98 and length-197 witnesses are also allowed to be unbalanced. A search supplied the lists. The upper-bound proof consists solely of their exact cyclic comparisons. The [constant-agreement classification](hopping-constant.md) gives the different possibilities when every nonzero shift must have the same count.

Run `python3 -IB hopping.py`. In frequency-hopping terminology these parameters sit one above the classical Lempel–Greenberger lower bound, a usage often called *near-optimal with respect to that bound*. Here the separate impossibility proof shows that the actual minimum is attained. [Original bound](https://doi.org/10.1109/TIT.1974.1055169) · [Example of the terminology](https://www.aimsciences.org/article/doi/10.3934/amc.2019024). The [resolvable-design interpretation](hopping-designs.md) identifies the known balanced class at 11. This calculation does not establish publication priority or the existence of a complementary pair.
