# Four residue classes for a mate at 59

<!-- digest -->
If one word has ordinary reflection symmetry at length 59, every prime divisor of its proposed mate's real spectral norm must be $1$ or $-1$ modulo 59. Each prime $-1$ modulo 177 must occur to even order, even at each real prime separately. Grouping the four permitted prime classes gives exact rejection tests on partially factored norms. Passing these tests does not construct a mate.
<!-- /digest -->

## The whole norm has real residue degree one

Center the reflected word $X$ at zero and normalize the counts of both words to $(19,20,20)$. Put $K=\mathbb Q(\zeta)$ for a primitive 59th root and $K^+=\mathbb Q(\zeta+\zeta^{-1})$. For nonzero shifts $s$ let $m_s$ count the equal-symbol matches of $X$ and put $d_s=(m_s-19)/2$. The two directed nonzero digit differences occur equally often by reflection, so $m_s$ is odd. We have $d_s=d_{-s}$ and $\sum_{s\ne0}d_s=0$ by counting ordered pairs within the three classes.

At nonzero frequencies the combined power is 120. At frequency one the required power of the proposed mate $Y$, divided by three, is
$$
 Q=20-\sum_{s=1}^{58}d_s\zeta^s=40-Q_X,
 \qquad Q_X=A^2+AB+B^2,
$$
where $A,B$ are the centered transforms of the first two digit classes of $X$. Indeed the autocorrelation of $X$ at shift $s\ne0$ is $(3m_s-59)/2=-1+3d_s$. For an actual mate all conjugates of $Q$ in $K^+$ are positive by the [common phase calculation](order29.md#common-ideal-valuations). Their mean is 20 by the zero sum of the $d_s$. Thus
$$
 0<N=\operatorname{Norm}_{K^+/\mathbb Q}(Q)\le20^{29},
 \qquad N\equiv20^{29}\equiv1\pmod{59}.
$$
The congruence follows by reducing every factor of the norm at $1-\zeta$.

Suppose a rational prime $q\mid N$ is neither $1$ nor $-1$ modulo 59. We already excluded 59. The order of $q$ modulo 59 up to sign is 29, since that quotient group has prime order 29. Hence $q^{29}\mid N$, giving $q\le20$. In a residue field above $q$ where $Q$ vanishes, the image $z$ of $\zeta$ has order 59. By Frobenius and inversion the polynomial $20-\sum d_s T^s$ vanishes at **every** nontrivial 59th root. It is therefore a scalar multiple of $1+T+\cdots+T^{58}$ modulo $q$, including the zero multiple. Each $-d_s$ is $20$ modulo $q$. Their sum gives $q\mid 58\cdot20$, leaving only 2 or 5.

At either prime $Q_X=40-Q$ vanishes too. Since $A,B$ are real they reduce into $\mathbb F_{q^{29}}$. This field contains no nontrivial cube root of unity because $q\equiv2\pmod3$ and 29 is odd. Thus $A^2+AB+B^2=0$ forces $A=B=0$, also in characteristic two. The same Frobenius and inversion argument applies to each centered class indicator. Its coefficients would all agree modulo $q$, impossible for a nonconstant binary list. This proves the assertion for all factors of $N$, including those outside the common ideal.

## Local allocation of exponents

Use the [common ideal](order29.md#common-ideal-valuations) $D=(E,F,G)$ of the three digit transforms of $Y$. Write $M$ for its absolute norm, $R$ for the reduced denominator norm of the common phase, and $L=N/M$. At a prime of $K^+$ over $q\mid N$, let $e$ be the valuation of $Q$. All these primes have degree one and are unramified in $K$.

* For $q\equiv1\pmod{59}$ the two primes above it in $K$ have valuations $a,b$ on $D$. Their contribution to the exponent in $M$ is $a+b$ and to the exponent in $R$ is $|a-b|$, since the phase ideal is $D/\bar D$.
* For $q\equiv-1\pmod{59}$ there is one prime above it, fixed by conjugation and of absolute degree two. If its valuation on $D$ is $a$, the contributions are $2a$ and zero.

By the valuation lemma, $e$ is at least the contribution to $M$, with equality whenever $q\equiv2\pmod3$. In particular
$$
 N=R H^2 L,\quad H\in\mathbb Z_{>0},\qquad
 R\equiv1\pmod{59},\qquad N/R\equiv1\pmod{177}.
$$
Indeed $M/R$ is a square prime by prime, all primes in $L$ are $1$ modulo three, and $3\nmid N$. The following restrictions apply **at each real prime**. The entries in the last two columns denote contributions to exponents.

| $q\bmod177$ | $q\bmod59$ | $q\bmod3$ | In $R$ | In $L$ |
|---:|---:|---:|---|---|
| 1 | 1 | 1 | at most $e$ | at most $e$ |
| 119 | 1 | 2 | same parity as $e$, at most $e$ | zero |
| 58 | $-1$ | 1 | zero | same parity as $e$, at most $e$ |
| 176 | $-1$ | 2 | zero | zero, and $e$ must be even |

In all rows the sum of the two assigned exponents is at most $e$ and has the same parity as $e$. In particular an odd **rational** valuation at $q\equiv-1\pmod{177}$ suffices to reject a profile. An even rational valuation can still conceal two odd local valuations.

## Partial factor tests

The [two-reflection search](README.md#exhausting-the-ordinary-reflections) leaves only nonsymmetric mates. Use $R\ge R_0=147001$ from the [phase lattice](height-lattice.md) and $L\ge L_0=646016307$ from the [height argument](height.md#bounds). Any proved stronger bounds can replace these constants.

Strip the full powers of any known primes from $N$. Write $N=abcdC$, grouping the stripped parts by residues $1,119,58,176$ modulo 177, respectively. Each part can be extracted without individual factorization. For a product $P$ of distinct primes in one class, repeatedly divide the current integer by its gcd with $P$ until that gcd is one. The product of the removed gcds is exactly the desired part.

Reject if $d$ is not a square, $abC<R_0$, $acC<L_0$, or $abcC<R_0L_0$. Indeed $R\mid abC$, $L\mid acC$ and $RL\mid abcC$ because $d$ must lie in $H^2$.

If $C=1$, apply the same tests with no leftover. If $C$ is a **certified prime**, the following additional rejections avoid factoring the stripped parts.

| $C\bmod177$ | Reject when |
|---:|---|
| 1 | both $ab<R_0$ and $ac<L_0$, since the single copy of $C$ cannot serve both |
| 119 | $ac<L_0$, since $C$ must go into $R$ |
| 58 | $ab<R_0$, since $C$ must go into $L$ |
| 176 | always, by the odd valuation |
| any other | always, by the degree restriction |

A probable-prime test can direct work to a primality prover. It cannot justify any of the prime-only rejections on its own. If $C$ remains composite, a bound requiring a factor of $C$ in both $R$ and $L$ need not give a contradiction. The two factors could be different.

## A bounded factor search for either sign

The optional [Lucas helper](lucas59.cpp) exploits both residue classes with a single choice of trace. Take $p=-29/15$ and let $w$ be a root of $T^2-pT+1$ modulo an odd prime $q\mid N$. The discriminant is $-59/225$. By quadratic reciprocity
$$
 \left(\frac{-59}{q}\right)=\left(\frac{q}{59}\right).
$$
At $q\equiv1\pmod{59}$ the roots lie in $\mathbb F_q^*$, so $w^{q-1}=1$. At $q\equiv-1\pmod{59}$ they are interchanged by Frobenius, so $w^{q+1}=1$. In either case the indicated group order is divisible by 59. The order of $w$ itself need not be.

Write $V_k(p)=w^k+w^{-k}$. These traces are defined by $V_0=2$, $V_1=p$, $V_{k+1}=pV_k-V_{k-1}$ and can be evaluated modulo a composite input $n$ without choosing roots. For each stage take $m=59\operatorname{lcm}(1,\ldots,B_1)$. If the order divides $m$, then $q\mid V_m(p)-2$. If it divides $m\ell$ for a further prime $B_1<\ell\le B_2$, write $\ell=420j\pm i$ with $0\le i\le210$. Then
$$
 V_{420j}(V_m(p))=V_i(V_m(p))\pmod q.
$$
The helper takes a gcd with $n$ after multiplying these differences. A gcd equal to $n$ can conceal multiple successful factors. The three bounded attempts use $(B_1,B_2)=(500,30000),(2500,160000),(8000,620000)$.

Compile with `c++ -O3 -std=c++17 lucas59.cpp -o /tmp/lucas59`. Each decimal input line $1\le n\le20^{29}$ returns $n,d,n/d$. A miss returns $d=1$ and conveys no primality information. Only an exact proper divisor is accepted as a split. Every output piece still requires full factorization and primality checks before it can support a complete factor record.
