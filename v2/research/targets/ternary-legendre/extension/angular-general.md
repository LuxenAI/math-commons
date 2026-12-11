# Quadratic norms for a single real-autocorrelation word

<!-- digest -->
For every prime $p=5\bmod12$, a ternary word of length $p$ with real periodic autocorrelation satisfies a quadratic norm identity. For $p=53$ it applies to the full ratio $N/R$ of its spectral norm to its phase denominator norm. In a length-53 Legendre pair with real autocorrelations, each word has an agreement count different from 17 at **at least four of the 26 displacements counted up to sign**. Both statements allow the two words to be unrelated by affine maps. [Exact replay](angular-general.py)
<!-- /digest -->

## The statement for a single word

Let $p=5\bmod12$ be prime. Assume all three symbols occur and that one word has real periodic autocorrelation. In $K=\mathbb Q(\zeta_p)$ write $E,F,G$ for the three digit indicator sums and $K^+$ for the real subfield. Put $D=(E,F,G)$, $M=\operatorname{Norm}D$, and
$$
 Q=E\bar E+E\bar F+F\bar F,\quad N=\operatorname{Norm}_{K^+/\mathbb Q}(Q).
$$
Let $R$ be the norm of the reduced denominator ideal of $r=E/\bar E$. Then the prime-to-3 part $n$ of $N/R$ satisfies
$$
              n=x^2+xy+\frac{3p+1}{4}y^2 \qquad(x,y\in\mathbb Z).
$$
At 53, the order of 3 modulo 53 is 52. The indicator difference $E-F$ is nonzero modulo the irreducible $\Phi_{53}$ over $\mathbb F_3$ because its coefficient list takes all three residues. Since $Q\equiv(E-F)(\bar E-\bar F)\bmod3$, the entire $N/R$ is represented by $x^2+xy+40y^2$.

The common-phase identity gives $t=F/E\in K^+$, $Q=E\bar E(1+t+t^2)$, and $(r)=D/\bar D$. In particular $R\mid M\mid N$. The sole prime above $p$ is absent from $D$ since $E(1)$ is a proper nonempty class size. The energy $Q$ is also a unit there because $a^2+ab+b^2\ne0\bmod p$ for the nonzero class sizes $a,b$, as $p=2\bmod3$. Away from $p$, the real residue degree $f$ at $q$ is the order of $q$ modulo $p$ up to sign. We have
$$
               v_q(M/R)\in 2f\mathbb Z .
$$
Indeed $M/R$ is the norm of $\gcd(D,\bar D)$. Conjugate pairs of primes carry equal exponents there, and conjugation-stable primes in $K$ have degree $2f$. Also $v_q(N/M)$ is even whenever $q=2\bmod3$. For odd $f$ it is zero, since $1+t'+t'^2$ is a unit for an integral choice of $t'=t$ or $1/t$. For even $f$ it is a multiple of $f$. Therefore $n=1\bmod3$. [Common phases](prime.md#a-common-phase-for-the-three-digit-classes) · [Local norm lemma](order29.md#common-ideal-valuations)

## Keeping the residue degrees in the projection

Let $H=K^+(\omega)$ with $\omega$ a primitive cube root of unity. As $p=1\bmod4$, $K^+$ contains $\sqrt p$, and $H$ contains $k=\mathbb Q(\sqrt{-3p})$. Consider $z=(1-\omega t)/(1-\omega^2t)\in H$. At a real place $v$ over $q\ne3,p$, put $e_v=v(Q)$ and let $w_v$ be the valuation of $D\bar D$ in $K$ above $v$. If $H/K^+$ splits there, the valuations of $z$ above $v$ are $\pm(e_v-w_v)$. After dividing by the digit transform of smaller valuation, the two integral cubic factors are coprime at $v$ and their product has valuation $e_v-w_v$. If $H/K^+$ is inert, the valuation of $z$ is zero by conjugation. The same applies at the unique place of $H$ over each real place at the ramified prime 3. [Local factor proof](angular53.md#a-second-norm-one-element)

For $q\ne3,p$ write $a_q=v_q(n)$. Let $\chi_p$ be the quadratic character at $p$. The Frobenius at $q$ acts on $\sqrt p$ by $\chi_p(q)$, and on $\sqrt{-3}$ by $+1$ for $q=1\bmod3$ or $-1$ for $q=2\bmod3$. Consequently $q$ splits in $k$ precisely when these signs agree. When $\chi_p(q)=-1$ the order $f$ in the real field is even, since its Frobenius already acts nontrivially on $\sqrt p$.

* If $q$ is inert in $k$ then $a_q$ is even. This follows either from $q=2\bmod3$ and the norm lemma, or from $\chi_p(q)=-1$ and even $f$. The valuation of $\operatorname{Norm}_{H/k}z$ at the prime over $q$ is zero since complex conjugation fixes it.
* If $q$ splits in $k$ then $H/K^+$ splits at each $v$. Indeed if $q=2\bmod3$ then $\chi_p(q)=-1$ and the even $f$ puts the cube roots in the residue field. Normalizing the orientations at the two primes over $q$, the projected valuations are $s_q,-s_q$, a signed sum of $f(e_v-w_v)$. Since $v_q(N/M)=\sum_{v\mid q}f(e_v-w_v)$, the degree constraints imply
$$
             s_q\in\{-a_q,-a_q+2f,\ldots,a_q\}.
$$
At $p=53$ and $q=2$, irreducibility of $\Phi_{53}$ makes $D$ a unit. There is one real place of degree 26, giving exactly the possible values $\pm a_2$, including when $v_2(N)>26$.

Form an integral ideal $J$ of $k$. For a split $q$ assign exponents $(a_q\pm s_q)/2$ to the two primes, and for inert $q$ use $(q^{a_q/2})$. Then $\operatorname{Norm}J=n$ and $J/\bar J$ is the principal ideal of $\operatorname{Norm}_{H/k}z$. Contributions at 3 cancel under conjugation and $p$ is absent. Thus $[J]^2=1$ in the class group.

Any such class is either principal or the class of the ramified prime $P_3$. To see this, write $J/\bar J=(c)$ with $c\bar c=1$, as the norm of the ideal is one and $k$ is imaginary quadratic. Choose $b$ with $b/\bar b=c$; take $b=1+c$ for $c\ne-1$ and $b=\sqrt{-3p}$ otherwise. The ideal $J/(b)$ is conjugation-stable. Split and inert pairs give rational principal factors. The two ramified primes satisfy $P_3P_p=(\sqrt{-3p})$ and $P_3^2=(3)$. Hence the two stated classes exhaust the possibilities. If $[J]=[P_3]$, then $JP_3$ is principal of norm $3n$. Its generator would give $A^2+3pB^2=12n$, with $3\mid A$. Dividing by three and reducing modulo three gives $pB^2=n\bmod3$, impossible since $p\equiv2\bmod3$ and $n\equiv1\bmod3$. Thus $J$ is principal and the ring of integers of $k$ gives the claimed norm form.

For $p=59$, $[K^+:\mathbb Q]=29$ and $H$ has only the quadratic subfield $\mathbb Q(\sqrt{-3})$. The quadratic projection of this angular ratio there gives the usual Eisenstein norm condition on the prime exponents. The existing class-group test on $\mathbb Q(\sqrt{-59})$ instead measures the **digit phase**. [Length-59 character calculation](characters59.md#two-fast-projections)

## Concrete controls at several primes

Each positive control below is a real word symmetric about zero, so $R=1$. In the table, the size-$(p-2)/3$ class consists of zero and both signs of the indicated positive positions. The other indicated class uses both signs. All remaining positions have the third digit. The replay computes the norm by an exact multiplication determinant.

| $p$ | First positive positions | Second positive positions | $N$ | $(A,B)$ with $4n=A^2+3pB^2$ |
|---:|---|---|---:|---|
| 17 | $1,2$ | $3,4,6$ | $2^4\cdot919$ | $(196,20)$ |
| 29 | $1,2,3,4$ | $5,6,10,12,13$ | $17^2\cdot32009041$ | $(91442,18144)$ |
| 41 | $1,\ldots,6$ | $7,8,9,10,11,12,14$ | $3^4\cdot496610287$ | $(42355,1251)$ |

The individual residue degrees can give more than the norm identity. For instance, at 53 the residual values $n=5^{26}$ and $n=7^{13}$ are each impossible. The only signed exponent at the split quadratic prime would be $\pm26$ or $\pm13$, respectively. Neither choice annihilates twice the prime's class in $\operatorname{Cl}(-159)$. The replay verifies the degree and reduced form. In particular $5^{26}$ is itself a rational square and passes the unconstrained norm-form test.

## A non-affine exclusion at 53

Suppose $X,Y$ form a length-53 ternary Legendre pair with real autocorrelations. Counts normalize to $(17,18,18)$. Write $M(s)$ for the number of positions where $X$ agrees with its shift by $s$, and write
$$
                  d_i=(M(2^i)-17)/2 \quad(0\le i<26).
$$
Both unequal symbol differences occur equally often by reality, so these are integers. The pair condition gives the opposite deviation for $Y$. The total agreement count gives $\sum_i d_i=0$ and nonnegativity for both words gives $|d_i|\le8$. Their energies are $18\pm\sum_i d_i(\zeta^{2^i}+\zeta^{-2^i})$. Each is strictly between zero and 36 at all nonprincipal frequencies. [Fourier formula](prime.md#exact-replay-at-53)

**Result.** At least four $d_i$ are nonzero and $\sum_i d_i^2\ge6$. If the squared sum is six, precisely six lag classes have unit deviations, with three positive and three negative.

The zero profile has $3\mid N$ and one nonzero entry cannot sum to zero. For two nonzero entries, a common decimation and a swap of the two words let us put $-a$ at slot zero and $+a$ at one of the distances $1,\ldots,13$, with $1\le a\le8$. For three, choose the sign so that there is one negative entry and rotate it to zero. The positive entries $a,b$ occupy two slots $1\le i<j<26$, in ordered values with $a+b\le8$. For four unit entries, choose two positive and two negative slots and retain one representative under cyclic rotation and overall negation. These are the remaining possibility for squared sum four.

The two columns of phases are tested independently. A failed column excludes the pair. The spectral interval uses the [certified cosine grid](affine53_norm.py) at all 26 frequencies. The ordinary phase requirements use the [absence of reflections](replay53.md), [degree-13 exclusion](order13.md), [denominator bound](singles53.md), [spectral quotient](quotient.md) and $N\equiv R\bmod3$ from the single-word valuations. The replay factors both required norms as needed and verifies prime factors and products. For $q=2\bmod3$ of odd real residue degree all its powers in $N$ are forced into $M$. At $q=1\bmod53$ try every signed valuation allowed by its local multiplicity. For each resulting phase, first use the general quadratic class constraint just proved. When the norm is odd and all primes are $\pm1\bmod53$, the [two angular characters](angular53_kummer.md) apply to this individual energy. Their proof requires its real digit ratio and this prime support, both checked here. For other factorizations this step retains the candidate.

| Nonzero lag classes and magnitudes | Initial orbits | Spectral interval | Both ordinary phase lists nonempty | Both pass the quadratic test | Both survive the two angular characters where applicable | After ordinary phase character |
|---|---:|---:|---:|---:|---:|---:|
| Two, any magnitudes | 104 | 53 | 0 | 0 | 0 | **0** |
| Three, any magnitudes | 8,400 | 2,555 | 93 | 14 | 3 | **0** |
| Four, each of magnitude one | 1,734 | 1,734 | 75 | 11 | 0 | **0** |

The three profiles left in the middle row all have $d_0=-4$ and two entries equal to 2. The positive slots are $(5,23)$, $(6,18)$ and $(22,24)$. Their norms are even. On the side having fewer candidate divisors, the nonzero residues of the [ordinary phase character modulo 4,889](character53.md) are respectively $(3934,4176)$, $(2905)$ and $(2441,4864)$. This excludes every listed profile. Run `python3 -B angular-general.py` with Python 3.12 and python-flint 0.9.0 in this directory. Larger deviations across four or more lag classes remain outside the exclusion.
