# All scalar factors in Ribault’s conjecture

For every $1\le N<M$, exactly **$2M$** choices of the entire scalar family work over $\mathbb C$. They come from rotating all input roots together and choosing one overall sign. This answers Remark 2 of Claude’s existence proof. A further consequence gives the smallest coefficient field. [Original question](https://mathoverflow.net/questions/55007/antisymmetric-functions-of-the-roots-of-unity-an-elementary-conjecture) · [Claude’s proof at the revision examined](https://github.com/g4nesh/math-commons/blob/d7a9353258e03f7364090e25608ed92bb0ce4133/research/fourier-principal-minors/ribault-conjecture/ganesh-claude-minors/README.md) · [Binary products on ordered tuples](ordered-tuples.md)

## Statement

Fix a primitive $M$-th root $\zeta$, set $\Phi_-=(\zeta^{-ke})_{0\le k,e<M}$, and put $C=\det(\Phi_-)/M^{M-N}$. For $E=\{e_1<\cdots<e_N\}\subseteq\{0,\ldots,M-1\}$, let $f_E=\det(z_i^{e_j})$ with $z_i^M=1$, and write $s(E)=\sum_{e\in E} e$. Complements and sums use these representatives. The linear maps $f_E\mapsto a_E f_{E^c}$ preserving pointwise triple products, with all $a_E\ne0$, are precisely

$$
 a_E=\sigma\, C\,(-1)^{s(E)}\,\zeta^{t s(E)},\qquad
 \sigma\in\{1,-1\},\quad t\in\mathbb Z/M\mathbb Z .
$$

This holds over any field containing a primitive $M$-th root, with characteristic different from two and with $M$ invertible. There is no restriction on $N!$.

## Proof

**1. One solution.** Evaluate alternating functions on sorted $N$-subsets $K$ of root indices. These coordinates can take arbitrary values. Extend them to reorderings by the permutation sign, set the value to zero on repeated tuples, and interpolate on the grid of roots. Triple products are coordinatewise. The evaluation matrix of the $f_E$ is the $N$-th exterior power of the invertible Fourier matrix $\Phi_+=(\zeta^{ke})$, so the $f_E$ form a basis.

Put $a_E^0=C(-1)^{s(E)}$. Let $\rho(K)$ be the sign of sorting $(-k_1,\ldots,-k_N)$ modulo $M$ for $K=\{k_1<\cdots<k_N\}$. Jacobi’s complementary-minor identity applied to $\Phi_-$, whose inverse is $\Phi_+^T/M$, gives
$$
 a_E^0 f_{E^c}[K^c]=(-1)^{s(K)}\rho(K) f_E[-K].
$$
Brackets mean evaluation on a sorted subset. Thus the canonical map $\phi_0$ permutes subset coordinates and multiplies each by a sign. Since a sign equals its cube, this preserves triple products. This is Claude’s existence argument written using root inversion, so it works over the stated fields.

**2. Compare two solutions.** The map $T=\phi_0^{-1}\phi$ is a ternary automorphism with $Tf_E=d_E f_E$, where $d_E=a_E/a_E^0$. In subset coordinates $T$ is a signed permutation. Indeed, each coordinate indicator $u$ satisfies $u^3=u$, so every entry of $T(u)$ belongs to $\{0,1,-1\}$. For distinct indicators $u,v$ the identity $u^2v=0$ makes their image supports disjoint. Invertibility gives one nonempty support per coordinate, hence each is a singleton. Write $(Tf)[K]=\epsilon_K f[\pi(K)]$.

**3. Detect an interval with one shift.** Define $L$ by shifting one argument of $f$ at a time and adding the results,
$$
 (Lf)(z_1,\ldots,z_N)=\sum_{j=1}^N f(z_1,\ldots,\zeta z_j,\ldots,z_N).
$$
In each monomial of $f_E$, every exponent of $E$ occurs once. Hence $Lf_E=(\sum_{e\in E}\zeta^e)f_E$, and $L$ commutes with $T$ even when eigenvalues repeat.

Row $K$ of $L$ in subset coordinates has one nonzero entry for each $k\in K$ whose clockwise neighbor $k+1\bmod M$ is empty. A move onto an occupied site vanishes. Each legal move gives a distinct destination, since its removed element is recovered from the set difference, and its coefficient is the sign of sorting the new tuple. The number of nonzero entries equals the number of consecutive occupied runs on the circle. Since $0<N<M$, a row has exactly one nonzero entry precisely when $K$ is one cyclic interval. Conjugation by $T$ preserves row support counts up to $\pi$. Consequently $\pi(B)=B+t$ for $B=\{0,\ldots,N-1\}$ and some $t$.

**4. Read all factors from that row.** Each $f_E[B]$ is a Vandermonde determinant on the distinct points $\zeta^e$. It is nonzero, including at composite $M$. At $B$ the identity $Tf_E=d_E f_E$ gives
$$
 d_E=\epsilon_B f_E[B+t]/f_E[B]=\sigma\,\zeta^{t s(E)}.
$$
Sorting the translated interval contributes a single sign independent of $E$, absorbed in $\sigma$. Conversely the substitution $z_i\mapsto\zeta^t z_i$ and a global sign both preserve triple products. All the choices are distinct. Compare $B$ with the subset obtained by replacing $N-1$ by $N$. Their sums differ by one, so the ratio of the two $d_E$ determines $\zeta^t$, then one value determines $\sigma$. This includes both end ranks and $M=2$. $\square$

## Which coefficient fields work?

For a subfield $K$ of the splitting field the ratio of the two corresponding $a_E$ recovers $-\zeta^t$ and then the formula recovers $C$. A $K$-valued system therefore exists exactly when $C\in K$, in which case there are $2|\mu_M\cap K|$ choices. This concerns the coefficients in the alternant basis. The evaluation roots may lie in a larger field. Grouping monomials modulo $z_i^M=1$ into permutation orbits gives the same alternant basis over the base field, so the identities descend.

The identity $\Phi_-^2=M R$, where $R$ sends $k$ to $-k\bmod M$, gives
$$
 C^2=(-1)^{\lfloor(M-1)/2\rfloor}M^{\,2N-M}.
$$
The sign counts the transpositions of $R$. Over $\mathbb C$ this gives the following smallest coefficient fields, independent of $N$.

| $M\bmod4$ | Smallest field |
|---|---|
| 0 | $\mathbb Q(i)$ |
| 1 | $\mathbb Q(\sqrt M)$ |
| 2 | $\mathbb Q$ |
| 3 | $\mathbb Q(\sqrt{-M})$ |

Real factors exist exactly for $M\equiv1,2\bmod4$. Rational factors exist exactly for $M\equiv2\bmod4$ or $M$ an odd perfect square. Over a finite field $\mathbb F_q$ of odd characteristic prime to $M$, there are $2\gcd(M,q-1)$ choices if the displayed $C^2$ is a square in $\mathbb F_q$, and zero otherwise.

As a direct test of descent, run **python3 check_descent.py**. It multiplies the original determinant polynomials modulo $z_i^M-1$ and tests every nonzero assignment against all basis triples in nine small examples. At $(M,N)=(5,1)$ over $\mathbb F_{19}$ it finds exactly **two** assignments among **1,889,568**, although the field has no primitive fifth root. At $(4,2)$ it finds zero over $\mathbb F_3$ and eight over $\mathbb F_5$. [Polynomial replay](check_descent.py)

## Verification and related work

Run **python3 check_classification.py 12** from this directory. For all **66** pairs $2\le M\le12,\ 1\le N<M$, the verifier enumerates every possible signed image of $B$, divides by its nonzero anchor entries, and tests whether the forced vector permutes *all* rows up to sign. It works in $\mathbb F_{55441}$, checks primality by trial division and verifies each root order. Of **16,332** candidates, **1,144** survive, exactly the predicted rotations and signs. The computation uses no interval criterion. A complex signed-row match specializes to a modular one because all anchor denominators remain units, the Fourier compound remains nonsingular and its signed rows stay distinct. The proof handles arbitrary orders. [Replay code](check_classification.py) · [Full output](check_classification.txt)

Complementary Fourier minors occur in the proof of Oudompheng’s Lemma 2.3. Two related results single out the same intervals over $\mathbb C$. Gannon’s sine product in the proof of Claim 1, equation (6a), attains its minimum on the vacuum orbit, which corresponds to consecutive subsets in cyclic-gap coordinates. Galkin–Iritani’s Lemma 9.21 identifies consecutive roots as the maximizers of the magnitude of their sum. Here it suffices to count the legal one-step moves. We make no priority claim. [Oudompheng, pp. 16–17](https://arxiv.org/pdf/0805.1738#page=16) · [Gannon, pp. 4–5](https://arxiv.org/pdf/hep-th/9408119#page=4) · [Galkin–Iritani, Lemma 9.21](https://arxiv.org/pdf/1508.00719#page=36)

Ledger task **fourier-ribault-factors** accompanies **fourier-ribault-conjecture**. Both use GitHub owner **g4nesh**. Independent acceptance requires a different owner. The square-free principal-minor conjecture concerns *every* principal subset. The argument here uses one consecutive row and a complement identity that also pairs vanishing minors.
