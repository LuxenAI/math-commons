# A coefficient lattice bound for the common phase

<!-- digest -->
The denominator bound in [the height argument](height.md#bounds) improves to $R\ge48{,}001$ for $p=53$ and $R\ge147{,}001$ for $p=59$. The bounds on $N/M$ there continue to apply. The improvement uses only the phase. Near the previous cutoffs, a purely imaginary element has tightly restricted denominators and its coefficients satisfy simultaneous parity and cubic congruences.
<!-- /digest -->

## Statement and reduction

Assume the hypotheses of the [height theorem](height.md#bounds). The reduced denominator norm $R$ of the common phase satisfies

| $p$ | Lower bound for $R$ and hence for $M$ |
|---:|---:|
| 53 | 48,001 |
| 59 | 147,001 |

Use the [minimal phase construction](height.md#the-reduced-phase-denominator) with $K=\mathbb Q(\zeta_p)$, $m=(p-1)/2$ and $\pi=1-\zeta_p$. In particular $S\le R$ is the minimum denominator norm of a nontorsion $x\in K$ with $x\bar x=1$ and $x\equiv1\pmod{\pi^3}$. For a minimizer put $\mu=x^5/\sigma_5(x)$, where $\sigma_5(\zeta_p)=\zeta_p^5$. The preceding argument gives an integral ideal $J$ with
$$
 J(\mu)=\bar J,\qquad \operatorname{Norm}(J)=S^6,\qquad
 A=(\mu-1)/5,\quad J(A)\subseteq(\pi)^3.
$$
Here $\mu\bar\mu=1$ and $\mu\ne1$. We also use the conclusion $\operatorname{Norm}(J(\beta))\ge S$ for $\beta=(2\mu+3)/5$.

Suppose $S\le B$, where $B=48000$ or $147000$ respectively. We derive a contradiction.

## The jump in the ideal norm

The ideal $J(A)$ is invariant under conjugation because $\bar A=-A/\mu$. Its valuation at $(\pi)$ is odd. In fact $J$ is a unit there by the definition of $J$ and the congruence for $x$. If $v_\pi(A)=e$, then $\bar A/A\equiv(-1)^e\pmod{\pi}$ since conjugation fixes the residue field and $\bar\pi/\pi\equiv-1$. But $\bar A/A=-1/\mu\equiv-1$.

Thus $J(A)/(\pi)^3$ is an integral invariant ideal with even valuation at $(\pi)$. Unless it is the unit ideal, its norm is at least $(p-1)^2$. Here are all cases.

* An extra contribution at $(\pi)$ is at least $p^2$.
* At a prime over a rational prime $q\ne p$ let $f$ be the order of $q$ modulo $p$. For odd $f$ the conjugate prime is distinct. Any contribution and its conjugate have combined norm at least $q^{2f}$, where $q^f\equiv1\pmod p$ and $q^f>1$.
* For even $f$ the prime is fixed by conjugation. Its norm $q^f$ is the square of $q^{f/2}\equiv-1\pmod p$, so it is at least $(p-1)^2$. This also covers $f=2$.

Since $|A|\le2/5$ at every embedding,
$$
 \operatorname{Norm}(J(A))\le B^6(4/25)^m < p^3(p-1)^2.
$$
The strict comparison is checked below. Hence $J(A)=(\pi)^3$.

## An imaginary element with prescribed residues

Set
$$
 z=5\frac{\mu+1}{\mu-1}=5+2/A,\qquad \bar z=-z.
$$
Now $(1/A)=J/(\pi)^3$, so $v_\pi(z)=-3$ and $z$ is integral away from $(\pi)$. Also $z\equiv1$ modulo 2 locally at all primes over 2. Since $(p)=(\pi)^{p-1}$ we can write
$$
 pz=\sum_{j=0}^{p-1} a_j\zeta_p^j,\qquad a_j\in\mathbb Z,\quad a_0=0.
$$
The only rational relation among these $p$ powers is the all-ones relation, so this normalization is unique and $a_{-j}=-a_j$. Modulo 2 the same relation generates the kernel of evaluation in $\mathcal O_K/(2)$ because $\mathcal O_K=\mathbb Z[X]/(\Phi_p)$. Thus $pz\equiv1$ makes every $a_j$ with $j\ne0$ odd.

Modulo $p$, the coefficients have the form
$$
 a_j\equiv c j^3+d j,\qquad c\ne0.
$$
Indeed the polynomial of the $a_j$ is divisible by $(X-1)^{p-4}$ but not $(X-1)^{p-3}$ over $\mathbb F_p$ since $v_\pi(pz)=p-4$ and $\Phi_p(X)\equiv(X-1)^{p-1}\pmod p$. The coefficient lists divisible by $(X-1)^{p-4}$ form a four-dimensional space. They include every polynomial list in $j$ of degree at most three, since each coefficient in the expansion at $X=1$ of order $i<p-4$ sums a polynomial in $j$ of degree at most $i+3<p-1$ over the field. The same argument for degree at most two gives divisibility by $(X-1)^{p-3}$. Antisymmetry removes the even terms.

Decimating the indices allows us to take $c=2$, since cubing permutes $\mathbb F_p^*$ for both primes. This permutes the frequencies. The resulting possibilities modulo $2p$ are
$$
 a_0=0,\qquad a_j\equiv 2(j^3+bj)-p\pmod{2p}\quad(j\ne0),\qquad b\in\mathbb F_p.
$$

## Two trace inequalities

Let $x_i=|\sigma_i(z)|^2$ for $1\le i\le m$, where $\sigma_i(\zeta_p)=\zeta_p^i$. The principal Fourier coefficient of the list $a$ is zero by antisymmetry. Parseval, grouping conjugate pairs, gives
$$
 \sum_i x_i=\frac{1}{2p}\sum_j a_j^2,\qquad
 \sum_i |1-\zeta_p^{ih}|^2 x_i=\frac{1}{2p}\sum_j (a_{j+h}-a_j)^2.
$$
Replace each integer on the right inside a square by a least absolute residue modulo $2p$. Minimizing the first resulting sum over $b$ gives a lower bound $T_0$. For the second use
$$
 w(i)=\frac1{64}\sum_{j=1}^7(8-j)|1-\zeta_p^{ij}|^2
 =1-\frac1{64}\left|\sum_{j=0}^7\zeta_p^{ij}\right|^2.
$$
Thus $0\le w(i)\le1$. For $i=1$, the inequality $|1-e^{it}|\le |t|$ and $\pi_{\rm circ}^2<10$ for the circle constant give $w(1)\le210/p^2$ using $\sum_{j=1}^7(8-j)j^2=336$. Minimize the corresponding weighted difference bound over $b$ and every nonzero step $a$ to obtain $W_0\le\sum_i w(ai)x_i$. For any index $i_*$ attaining the largest value $X$, take $a i_*\equiv1\pmod p$. This proves
$$
 \sum_i x_i\ge T_0,\qquad
 \sum_{i\ne i_*}x_i\ge W_0-210X/p^2.
$$

| $p$ | $T_0$ | $W_0$ |
|---:|---:|---:|
| 53 | 282 | $5359/32$ |
| 59 | 391 | $1699/8$ |

## Converting traces to products

Write $y_i=1+x_i$. Then $24+y_i=4/|\sigma_i(A)|^2$ and $y_i/(24+y_i)=|\sigma_i(\beta)|^2$. From the two ideal norms,
$$
 \prod_i(24+y_i)=4^m S^6/p^3,\qquad \prod_i y_i\ge4^m S/p^3.
$$
Multiply all $y_i$ by $(B/S)^{1/m}\ge1$, retaining the notation $y_i$. With $C=4^m B/p^3$, $P=CB^5$, $k=m-1$, $U=T_0+m$, $V=W_0+k$ and $Y=\max_i y_i$ we now have
$$
 y_i\ge1,\quad\prod_i y_i\ge C,\quad\prod_i(24+y_i)\le P,\quad
 \sum_i y_i\ge U,\quad \sum_{i\ne i_*} y_i\ge V-210(Y-1)/p^2.
$$
Indeed each shifted factor grows by at most the scaling factor. The remaining sum increases and the last right-hand side decreases.

The replay covers integer intervals $l\le Y\le h=l+1$ using $U/m\le Y\le P/25^k$. Two elementary inequalities suffice.

1. If the $m$ nonnegative entries have sum at least $U$ and are at most $h$, set $q=\lfloor U/h\rfloor$. For $q<m$, their shifted product is at least $(24+h)^q(24+U-qh)24^{m-q-1}$. Reduce to sum $U$, then move mass from a smaller to a larger entry until one is zero or the other reaches $h$. This decreases the product. Here $h>U/m$ by the starting index, so $q<m$ throughout.
2. For $k$ positive entries of sum at least $t>0$ and product at least $G>0$, take any $0\le v\le t/k$ with $v^{k-1}(t-(k-1)v)\le G$. Their shifted product is at least
$$
 (24+v)^{k-1}(24+t-(k-1)v).
$$

To prove the second inequality, if $G\ge(t/k)^k$ apply arithmetic-geometric mean to the product expansion, giving at least $(24+G^{1/k})^k$. Otherwise minimize the shifted product. A minimum exists since a bound on this product bounds the entries above and the product constraint then bounds them away from zero. The product constraint is tight, since spreading two entries at fixed sum decreases their product and shifted product. The sum is tight too, since two unequal entries can be made closer at fixed product to decrease their sum and shifted product. Equal entries at product $G$ would have sum below $t$.

At this minimum any three entries are roots of a monic cubic with prescribed sum and product for that triple. Decreasing its linear coefficient by a small positive amount decreases the shifted product of the triple. Three distinct positive roots would stay positive and real, which is impossible at a minimum. A triple $a,b,b$ with $0<a<b$ also allows this perturbation, since $(X-a)(X-b)^2-\epsilon X$ has signs $-,+,-,+$ at zero, the midpoint of $a,b$, at $b$, and at sufficiently large $X$ for small $\epsilon>0$. Thus all but one entry have the same smaller value $v_*$ and the last is $t-(k-1)v_*$. Both the product and shifted product of this list are increasing in $v_*$ up to $t/k$, by differentiation. Hence $v\le v_*$ proves the inequality.

Apply the second inequality to the $k$ remaining entries, taking $G=C/h$ and $t=\max(U-h,V-210(h-1)/p^2)$. The replay also uses the simpler arithmetic-geometric mean bound $(24+d)^k$ whenever $G\ge d^k$ for $d=2$ or $3$.

## Exact replay

Run this block with Python 3.8+ and assertions enabled. Its bisection only supplies a permissible rational $v$, so the precision affects whether a comparison succeeds, never the validity of a successful comparison.

```python
from fractions import Fraction as F

for p,B in [(53,48000),(59,147000)]:
    m = (p-1)//2
    k = m-1
    C = F(4**m * B, p**3)
    P = C*B**5
    assert P < 25**m*(p-1)**2
    T = W = None
    for b in range(p):
        v = [0]+[(2*(j**3+b*j)-p)%(2*p) for j in range(1,p)]
        def cost(a):
            return sum(((x+p)%(2*p)-p)**2 for x in a)
        T=cost(v) if T is None else min(T,cost(v))
        D=[0]+[cost((v[(j+h)%p]-v[j] for j in range(p))) for h in range(1,p)]
        for a in range(1,p):
            w=sum((8-j)*D[(j*a)%p] for j in range(1,8))
            W=w if W is None else min(W,w)
    U=F(T,2*p)+m
    V=F(W,2*p*64)+k
    for l in range(int(U//m), int(P//25**k)+1):
        h=l+1
        if (24+l)*26**k>P and C/h>=2**k:
            continue
        q=int(U//h)
        assert q<m
        if (24+h)**q*(24+U-q*h)*24**(m-q-1)>P:
            continue
        t=max(U-h,V-F(210*(h-1),p*p))
        G=C/h
        # lower bound via the sum and product
        if t<=3*k and G>=3**k:
            assert (24+l)*27**k>P
            continue
        assert t>0
        lo,hi=F(0), t/k
        for _ in range(22):
            x=(lo+hi)/2
            if x**(k-1)*(t-(k-1)*x)<=G:
                lo=x
            else:
                hi=x
        assert (24+l)*(24+lo)**(k-1)*(24+t-(k-1)*lo)>P
    print(p,B+1,U-m,V-k)
```
