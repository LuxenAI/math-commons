# Common digit-class ideals at length 59

<!-- digest -->
No ternary word of composition $(19,20,20)$ has a common digit-class prime of residue degree 29. Consequently any nonsymmetric word at 59 with real autocorrelation needs a common prime above some $\ell\equiv1\pmod{59}$. Such a word exists even under the spectral ceiling for a Legendre pair. We give an example and exclude every possible mate for it by a separate norm test. Unrestricted existence at 59 remains open here.
<!-- /digest -->

## Common ideal valuations

Let $p$ be an odd prime other than three. Let a ternary word $Y$ use all three symbols and have real periodic autocorrelation. This holds for both words in a Legendre pair as soon as either has real autocorrelation, since the combined correlation is real. Neither word is assumed symmetric.

Use $K=\mathbb Q(\zeta_p)$ and its maximal real subfield $K^+$. Let $E,F,G$ be the respective sums of $\zeta_p^j$ over the three digit classes. In the [common phase calculation](prime.md#a-common-phase-for-the-three-digit-classes), only reality of the autocorrelation of $Y$ is needed. Thus $E+F+G=0$, all three sums are nonzero, and
$$
 E\bar F=\bar E F,\qquad
 Q=|\widehat Y(1)|^2/3=E\bar E+F\bar F+E\bar F\in\mathcal O_{K^+}.
$$
Write $D=(E,F,G)=(E,F)$ in $\mathcal O_K$, $M=\operatorname{Norm}_{K/\mathbb Q}(D)$ for its positive ideal norm and $N=\operatorname{Norm}_{K^+/\mathbb Q}(Q)$. The conjugates of $Q$ are positive since $F/E$ is real and $Q=E\bar E(1+F/E+(F/E)^2)$.

**Lemma.** $M\mid N$. For a rational prime $\ell\equiv2\pmod3$ let $h$ be its residue degree in $K^+$. If $h$ is odd then $v_\ell(M)=v_\ell(N)$. If $h$ is even then both valuations are even. For $\ell\ne p$, $h$ is the order of $\ell$ modulo $p$ up to sign. At $\ell=p$ it is one.

Indeed $(Q)\subseteq D\bar D$ in $K$. Taking norms gives $M^2\mid N^2$. For each prime $\mathfrak P$ of $K$ above $\ell$, choose $A$ from $E,F$ with the smaller $\mathfrak P$-valuation and let $B$ be the other. Then $t=B/A\in K^+$ is integral at the prime below $\mathfrak P$. As $\bar B/\bar A=t$, the same choice realizes the minimum for $\bar D$ at $\mathfrak P$. Consequently
$$
 v_{\mathfrak P}(Q)=v_{\mathfrak P}(D)+v_{\mathfrak P}(\bar D)+v_{\mathfrak P}(1+t+t^2).
$$
If $h$ is odd, the residue field $\mathbb F_{\ell^h}$ contains no nontrivial cube root of unity. The last valuation vanishes. Taking norms at all primes above $\ell$ yields the asserted equality, including at the ramified prime when applicable. If $h$ is even, the residue degrees in both fields are multiples of $h$, which proves the other assertion.

In particular $N/M$ has even valuation at every prime $2\bmod3$. At $p=59$ every $h$ divides 29, so the entire part of $N$ supported on such primes must divide $M$ with the same multiplicity. For a word symmetric after translation, $N$ itself has even valuations at these primes. Indeed translate to make $E,F$ real. Then $Q=E^2+EF+F^2$ is a norm from $K^+(\omega)$ to $K^+$, so $N$ is a norm from $\mathbb Q(\omega)$ to $\mathbb Q$ by transitivity. Here $\omega$ is a primitive cube root. The primes $2\bmod3$ are inert in that quadratic field.

## Excluding order 29 without a symmetry hypothesis

Take **any** partition of the 59 positions into sets of sizes 19, 20 and 20. Suppose a prime over $\ell$ with $\operatorname{ord}_{59}(\ell)=29$ divides the three transforms. In its residue field $\zeta_{59}$ becomes a primitive root $z$ of order 59. For any class indicator polynomial $A$, $A(z)=0$ implies $A(z^j)=0$ for every $j$ in the subgroup $H=\langle\ell\rangle$ by Frobenius. This is the group of nonzero squares modulo 59. As $-1\notin H$, the sets $H,-H$ partition the nonzero frequencies.

Thus $A(X)A(X^{-1})$ in $\mathbb F_\ell[X]/(X^{59}-1)$ has zero transform at every nonprincipal frequency. Its coefficients are constant, equal to $a=|A|$ modulo $\ell$ by the zero shift. Their sum is $a^2$, so $\ell\mid a(59-a)$. The two sizes give $\ell\mid\gcd(19\cdot40,20\cdot39)=20$. The prime 2 has order 58 since $2^{29}\equiv-1\pmod{59}$ and $2\ne-1$. Only 5 remains, and $5^{29}\equiv1\pmod{59}$.

In the special case of a symmetric mate, there is an immediate contradiction. At a prime over 5 the energy of the proposed word vanishes, so the mate's energy also vanishes by the combined value 120. Center the mate to make its two indicator transforms $A,B$ real. Then $A^2+AB+B^2=0$ in $\mathbb F_{5^{29}}$ forces $A=B=0$. Their vanishing propagates to $H$ by Frobenius and to $-H$ by reflection. The indicators would be constant modulo 5.

### The binary calculation for arbitrary words

Let $f$ be a class indicator of weight 20. Over $\mathbb F_5$ its principal transform also vanishes. Its spectrum is therefore supported on $-H$. Let $\chi$ be the quadratic character modulo 59, with $\chi(0)=0$, acting by cyclic convolution. Its eigenvalues at nonzero frequencies are $\chi(j)\widehat\chi(1)$ by change of variable, and
$$\chi*\chi=J-59\delta_0,$$
where $J$ is the all-ones vector. Indeed $\chi(-1)=-1$ and its autocorrelation is $-1$ off zero, since $x\mapsto x/(x+s)$ maps the allowed arguments bijectively onto the field with 1 omitted for $s\ne0$. Thus $\widehat\chi(1)^2=-59=1$ in characteristic five. All frequencies supporting $f$ have the same eigenvalue, so $\chi*f=\pm f$. Decimation by a nonsquare interchanges the signs without changing the weight.

Run `python3 -IB order29.py` in this directory. The [exact check](order29.py) reduces $\chi*f=f$ modulo five. The first 30 coordinates are pivots and the last 29 are free. To test all $2^{29}$ binary assignments, split the free coordinates into 15 and 14. Each half determines a contribution to every pivot. For a left contribution $a$, retain the right assignments giving $-a$ or $1-a$ at that pivot. Intersect these 30 sets as bit masks. This enumerates every binary solution without a weight restriction. The only outputs are zero and the 59 translates of the indicator of $H\cup\{0\}$, all of weight 30. Thus no weight-20 class is possible.

This proves the order-29 exclusion. For a nonsymmetric word with real autocorrelation the [common ideal argument](prime.md#what-a-nonsymmetric-mate-forces) gives a conjugate pair of primes at which $D$ has unequal valuations. Their residue degree must be odd, so only degree one remains.

## A quadratic form test for degree one

More generally, if $p\equiv3\pmod4$, the ideal norm of a real-autocorrelation word satisfies
$$4M=x^2+p y^2\qquad (x,y\in\mathbb Z).$$

The quadratic subfield $K_0=\mathbb Q(\sqrt{-p})$ lies in $K$, as seen by squaring the quadratic Gauss sum using the convolution identity above with $59$ replaced by $p$. Put $I=\operatorname{Norm}_{K/K_0}(D)$. Since $D=(E/\bar E)\bar D$, the fractional ideal $I/\bar I$ is principal. A generator $\tau$ has absolute value one. Write $\tau=\beta/\bar\beta$ by taking $\beta=1+\tau$ unless $\tau=-1$, when $\beta=\sqrt{-p}$ works. Then $I/(\beta)$ is invariant under conjugation. Every such fractional ideal in $K_0$ is principal. Split primes occur in conjugate pairs with equal exponents, inert primes are rational principal ideals, and the only ramified prime is $(\sqrt{-p})$. Thus $I$ has an integral generator $(x+y\sqrt{-p})/2$. Its norm is $M$.

For example, at 59 this excludes $M=709,1889,2243$ by testing $0\le y\le\sqrt{4M/59}$. The condition is on the **whole norm**. It does not prohibit one of these numbers as a factor of a larger norm.

## Why magnitude alone does not finish degree one

Take the symmetric exponent word
```text
00111122221112220000222111000000001112220000222111222211110
```
Multiply each indicator polynomial by $1-z+z^3$ modulo $z^{59}-1$. The three lists are still binary and partition the positions with sizes $19,20,20$. The resulting word
```text
11100121121222110220200122011000001002110220200122211212210
```
has no reflection and has real autocorrelation. Indeed multiplying all three transforms by the same factor preserves the common phase relation. The replay also counts differences at every shift and tests all possible reflection centers.

The absolute norm of $1-\zeta_{59}+\zeta_{59}^3$ is the prime $16{,}049{,}063\equiv1\pmod{59}$. It divides $M$, while the gcd of the three indicator norms is the same prime and is divisible by $M$. Thus $M=16{,}049{,}063$. This example meets even the spectral ceiling. For $d_s=(M_Y(s)-19)/2$, where $M_Y(s)$ counts matches, the nonprincipal power at frequency $k$ is
$$60+3\sum_{s=1}^{29}d_s\,2\cos(2\pi ks/59).$$
The [certified cosine intervals](README.md#an-exact-spectral-bound) give an upper bound $59{,}418/512<120$ at every such frequency.

**Nevertheless the word has no Legendre mate.** Any mate would have real autocorrelation. Its required $Q$ is $20-\sum_{s=1}^{58}d_s\zeta_{59}^s$, of real-field norm
$$N=1889\cdot7747679281\cdot504734585293452338641.$$
The last two primes are $-1$ modulo 59. Their prime ideals in $K$ have degree two, so their exponents in $M$ must be even. Since $M\mid N$ they are absent. But $1889\equiv2\pmod3$ must divide $M$ by the valuation lemma. This forces $M=1889$, excluded by the quadratic form test.

For each integer coefficient list used here, the replay computes the determinant of its circulant by fraction-free elimination. Dividing by the sum of the list removes the principal eigenvalue and gives the field norm in $K$. For $Q\in K^+$ this is $N^2$. The larger primes are certified by complete factorizations of $n-1$. For each prime divisor $q$ of $n-1$ a witness satisfies $a^{n-1}=1\bmod n$ and $\gcd(a^{(n-1)/q}-1,n)=1$. Hence every prime divisor of $n$ is 1 modulo $n-1$, proving primality. Small factors are verified by trial division.

The argument excludes one example as a possible component. It does not exclude all degree-one common ideals in Legendre pairs.
