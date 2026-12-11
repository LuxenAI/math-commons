# The exact connection to multiple tilings

<!-- digest -->
Each symbol class of an ordinary row and each symbol class of its own exceptional column have the same overlap at every relative affine position. This gives nine constant-multiplicity tilings per component. For a second row count, **none of the six classes per component can have a normalized nonnegative weak complement**, even with arbitrary real weights. Thus a direct appeal to the usual tiling theorems cannot force the remaining mixed zeros.
<!-- /digest -->

Assume the [17-column equations](saturation.md) with $p=kd$, $k\ge23$, $d=8k+e$, $e=\pm1$. Let $A$ be one color class of $\alpha_i$ and $G$ any color class of $\gamma_i$ for the **same** index $i$. The row and exceptional sums are $2ek$ and $-ed$. Counting the three symbols gives
$$
 |A|\in\{k(d+4e)/3,k(d-2e)/3\},\qquad
 |G|\in\{d(k-2e)/3,d(k+e)/3\}.
$$

## Constant overlap under every relative decimation

For every unit $b$ modulo $p$ and every $t$,
$$
 |A\cap(bG+t)|=|A|\,|G|/p .
$$
Indeed at any nonprincipal character the transform of one of the two words vanishes. It then vanishes at **all** characters of the same order since $3\nmid p$. At any such character one may also conjugate the symbols while fixing the character, by the Chinese remainder theorem. Each indicator transform vanishes too, by the identity $3\mathbf1_{X=\zeta}=1+\bar\zeta X+\zeta\bar X$ for cube roots. The indicator transforms thus have disjoint nonprincipal support even after decimation. Fourier inversion gives the constant. All nine choices work simultaneously. In particular, sampling a uniform position gives independent letters across the two words of this component, after any relative affine reindexing.

This is a **multiple** tiling. The number of representations of $t$ as $a-bg$ is precisely the constant above, which is greater than one. The usual exact tiling problem asks for a unique representation, as in [Łaba and Londner](https://arxiv.org/abs/2106.14044). Results about exact tilings alone do not supply further vanishing orders here.

## Even a normalized weak complement is impossible

Use the normalization of [Kiss, Marshall, Matolcsi and Somlai, equation (1.2)](https://arxiv.org/pdf/2611.13593#page=2). For a translate $H$ of a color class, a nonnegative weak complement would be a real function $f\ge0$ with $f(0)=1$ and $\mathbf1_H*f=\mathbf1$.

Here is a useful general obstruction. Suppose $r\mid p$ is prime and $r\nmid |H|$. At each nonidentity character of order $r$ the indicator of $H$ has nonzero transform. Otherwise the counts in the $r$ residue classes would all coincide by the minimal polynomial $1+X+\cdots+X^{r-1}$. The convolution would therefore force the transform of $f$ to vanish on every such character. Its sums in all $r$ residue classes would equal $p/(r|H|)$, since $\sum f=p/|H|$. The zero class already contains weight one, so $r|H|\le p$ is necessary.

For $H$ from the ordinary row take any prime $r\mid d$. Its size is prime to $r$ by the displayed counts and $\gcd(k,d)=1$. For an exceptional class take a prime $r\mid k$ instead. In either case $r\ge5$ and $|H|>p/5$, a contradiction. The same argument for a constant coverage level $m$ and $f(0)=1$ gives $m\ge r|H|/p$ for every eligible $r$.

The [positive-definite weak tiling problem](https://arxiv.org/abs/2411.03854) imposes further conditions on weak complements. The elementary obstruction here already applies without those conditions. Dividing a multiple tiling by its multiplicity would lose the value one at the origin.
