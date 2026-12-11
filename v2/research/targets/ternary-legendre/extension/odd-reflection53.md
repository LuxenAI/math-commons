# Three and four split pairs in a period-53 two-odd-lag word

<!-- digest -->
In a period-53 ternary Legendre pair with exactly two undirected odd winding lags, reflection about the center of a symmetric color would split at least five opposed pairs between the other colors. A symmetric 17-site color requires at least six. The mate has no assumed symmetry. The three- and four-split cases below yield 120 individual signed profiles within the spectral ceiling. An integer norm, a resultant congruence and a cyclotomic ideal character exclude them all. The earlier [two-odd-lag proof](odd-two53.md) covers at most two splits. The unrestricted two-odd-lag case remains open.
<!-- /digest -->

A split pair consists of positions $j,-j$ occupied by different colors after the reflected color $A$ has been centered at zero. Write $w=|A|$, let $B$ be an 18-site nonanchor color, and let $C$ be the remaining color. In the binary cyclic ring the split mask is $R=B+\bar B$, with exactly $2r$ sites for $r$ splits. Under the two-odd-lag hypothesis the [binary winding equation](odd-two53.md#one-reflected-color-and-few-split-pairs) becomes
$$A R=\delta_{1t}=Z+Z^{-1}+Z^t+Z^{-t}.$$
The shape $\{1,t\}$ runs over the 13 dilation orbits of unordered undirected lag pairs. For each shape we use all $\binom{26}{r}$ possible split sets. At 53 the primitive binary factor is irreducible. Every nonempty proper split mask has a nonzero primitive value, so $R+J$ is a unit, where $J$ is the all-ones polynomial. Then $(R+J)^{-1}\delta_{1t}$ is the unique even-augmentation anchor lift. Adding $J$ gives its odd lift. Keep the correct weight and disjointness. Normalizing the two-lag shape consumes the unit dilation; the anchor is never independently reduced modulo dilations.

Choose one side of each split pair for $B$, and allocate $(18-r-(r\bmod2))/2$ full opposed pairs to $B$ from the $26-\lfloor w/2\rfloor-r$ still free. Site zero belongs to $B$ exactly when $r$ is odd. Thus no odd $r$ is possible for a 17-site anchor. Reflection preserves the anchor and all unsplit colors and flips every split orientation. We keep the orientation selecting the positive representative at the first split pair. A word and its reflection have the same existence status against arbitrary mates and the same signed-profile orbit under dilation.

## Spectral filter with separated choices

At a nonprincipal character put $a=A(z^k)\in\mathbb R$, $b=B(z^k)$ and $z=e^{2\pi i/53}$. Up to relabeling the colors, the necessary bound at $k$ and $-k$ is $|b-\omega a|,|b-\omega^2a|\le6$, where $\omega=e^{2\pi i/3}$. Equivalently,
$$P^2+(|Q|+\sqrt3|a|)^2\le144,\qquad P=2\operatorname{Re}b+a,\quad Q=2\operatorname{Im}b.$$
Since the three class transforms sum to zero, $P$ equals the real part of $B(z^k)-C(z^k)$. Each unsplit pair contributes $+2\cos(2\pi kj/53)$ or its negative, and site zero contributes its color sign unless occupied by $A$. Each split pair contributes zero. Conversely $Q$ depends only on the split orientations, as a sum of signed terms $2\sin(2\pi kj/53)$. For each of the 26 frequencies the allowable interval for $P$ can therefore be precomputed for every split orientation. This avoids repeated full Fourier transforms.

The [C++ filter](odd-reflection53.cpp) uses the [certified integer grid](odd-two53.md#arithmetic-checks-and-small-periods) with $S=2^{24}$. The error of each grid root is at most $9\cdot53$ integer units. If $m=26-\lfloor w/2\rfloor-r$ is the number of free unsplit pairs, the two component errors combined in Euclidean length are bounded by $H=9\cdot53(2m+2r+2w)$. The terms bound the approximation of $P$, $Q$ and $\operatorname{Im}((\omega-\omega^2)a)$ respectively. The screen uses $(12S+H)^2$ as its squared radius. Every computed integer square root is corrected and certified by multiplication before use. The [independent verifier](odd-reflection53.py) reconstructs each returned word's digits and winding support and decides the actual spectral ceiling by rational interval refinement.

| Anchor size | Splits | Anchor/signature assignments | Balanced completions before reflection | Orientation representatives returned by the filter | Exact signed profile orbits within the ceiling |
| --- | ---: | ---: | ---: | ---: | ---: |
| 18 | 3 | 771 | 21,168,576 | 28 | 28 |
| 17 | 4 | 1,896 | 104,113,152 | 108 | 51 |
| 18 | 4 | 2,821 | 77,453,376 | 58 | 41 |

The last filter row included one extra signed profile outside the exact ceiling. Profiles contain agreement counts and **signed** windings at every nonzero lag. The comparison permits all common unit dilations. Global color conjugation negates the winding and already acts on profiles as reversing all lags.

## Obstructions for arbitrary mates

Write $E,F$ for the 17- and 18-site masks of a recovered word in deficit-first color order. Let $\alpha_k=36-|F(z^k)-\omega E(z^k)|^2$, and $N=\prod_{k=1}^{52}\alpha_k$. The [integer determinant and resultant congruence](odd-two53.md#a-resultant-obstruction-for-any-word) imply that a mate would give an Eisenstein integer $T$ satisfying $T\bar T=N$ and $T\equiv -1\pmod{53}$. All 120 positive integers $N$ are recomputed exactly. For 102, the [evidence file](odd-reflection53.json) supplies a coprime divisor $g\equiv2\pmod3$ contradicting the norm. For 15 others, prime factorizations and explicit Eisenstein generators exhaust the representations and none has the required residue. Pocklington certificates and trial division verify all required rational primes.

For the last three profiles, a norm-one phase in the smaller field $K=\mathbb Q(z)$ would be forced even though the candidate word can have complex autocorrelation. If $E',F'$ are a putative mate, put $V=F'(z)-\omega E'(z)$ and let $\rho$ fix $z$ and conjugate $\omega$. Then
$$W=V\rho(V)=F'(z)^2+F'(z)E'(z)+E'(z)^2\in\mathbb Z[z],\qquad N_{K/\mathbb Q}(W)=N.$$
For complex conjugation denoted by a bar, $W\bar W=\beta(z)$ is known from the original word: multiply the cyclic expression $\alpha=36-|F-\omega E|^2$ by its coefficient conjugate. If $\alpha=a+b\omega$ this gives $\beta=a^2-ab+b^2$ in the integer cyclic ring.

Every split rational prime $q\equiv1\pmod{53}$ in these three factorizations occurs to exponent one. For the canonical primitive root $z_q$ modulo $q$, exactly one $j\in\{1,\ldots,26\}$ has $\beta(z_q^j)=0$. Consequently the norm-one element $W/\bar W$ has valuations $+1,-1$ in some order on that pair of conjugate primes and zero elsewhere over $q$. The only other rational factor encountered is $211\equiv-1\pmod{53}$ with exponent two. Inversion fixes each prime over 211, so its valuations in the quotient vanish. All possible divisors of the quotient are accounted for, since $W$ is integral and has absolute norm $N$.

The [finite character condition](character53.md) requires a signed sum of the corresponding weights to vanish modulo 4,889. The replay authenticates the seven half-system generators by their 53 integer coefficients: zero sum, squared length $2q$, exact cyclic correlations, and zeros on all 26 specified finite-field roots. It derives the weights by the published finite character. No possible choice of signs works.

| Deficient mask $E$ | Second mask $F$ | Weights modulo 4,889 |
| ---: | ---: | --- |
| 2256771748481029 | 4603724987249634 | 2401, 1934, 1202 |
| 4881910020048547 | 1308969186646344 | 1723 |
| 6782566193628163 | 1935177731539416 | 728, 2800, 4666 |

For the last profile, the possible signed residues are $1138,1584,1849,2295,2594,3040,3305,3751$. This argument needs no prescribed winding support or symmetry for the *mate*.

| Anchor, splits | Coprime factor | Eisenstein residue | Finite character |
| --- | ---: | ---: | ---: |
| 18, 3 | 25 | 3 | 0 |
| 17, 4 | 42 | 7 | 2 |
| 18, 4 | 35 | 5 | 1 |

## Two further necessary norm identities

For other candidate spectra, the resultant gives additional restrictions. Split $T$ into $T_+,T_-$ according to the quadratic residues and nonresidues modulo 53. They lie in $\mathbb Q(\sqrt{53},\omega)$, interchanged by the Galois action on $\sqrt{53}$. Since $-1$ is a quadratic residue, complex conjugation preserves each set of frequency indices. Thus $U=T_+\overline{T_-}$ is fixed by the simultaneous conjugation of $\sqrt{53}$ and $\sqrt{-3}$, so $U\in\mathcal O_{\mathbb Q(\sqrt{-159})}$ and $U\bar U=N$. Whenever $N$ is odd this implies $N=x^2+159y^2$ with $x\equiv-1\pmod{53}$. Indeed an odd/odd half-integral representation gives $4N\equiv0\pmod8$, which contradicts odd $N$. Reducing the product at $z=1$ then fixes $x$: both half products reduce to $((1+2\omega)/3)^{26}$, a rational scalar modulo 53 whose square is $-1$.

At the prime $1-\omega$, reduce $X=F-\omega E$ and a mate $Y=F'-\omega E'$ at a primitive 53rd root. Both are nonzero in $\mathbb F_{3^{52}}$, since 3 has order 52 and their reduced coefficients are nonconstant. The relative norm of $Y/X$ to $\mathbb F_{3^{26}}$ is $-1$, by reducing $Y\bar Y=36-X\bar X$. The norm of $-1$ from $\mathbb F_{3^{26}}$ to $\mathbb F_3$ is $+1$, so the mate's resultant and the input word's resultant agree modulo $1-\omega$. These two supplementary identities are independent of the three exclusion counts above.

## Replay

Use a C++17 compiler and the Python standard library. The checked [28 kB certificate](odd-reflection53.json) contains the integer witnesses. No factoring engine or lattice reducer is needed for replay. The optional previous executable compares the exact signed PSD profile sets on every one- and two-split input with the separately implemented direct filter. The [earlier verifier](odd-two53.py) also contains exhaustive controls at periods 5, 11 and 17, including the genuine period-11 pair with two odd lag positions.

```sh
c++ -std=c++17 -O3 -Wall -Wextra odd-two53.cpp -o /tmp/odd-two53
c++ -std=c++17 -O3 -Wall -Wextra odd-reflection53.cpp -o /tmp/odd-reflection53
python3 -IB odd-reflection53.py /tmp/odd-reflection53 --previous /tmp/odd-two53
```
