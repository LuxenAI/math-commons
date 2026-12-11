# Two asymmetric words with real autocorrelations at length 53

<!-- digest -->
Suppose both words in a length-53 ternary Legendre pair have real periodic autocorrelation and neither has a reflection center. For each word the denominator norm $R$ of its common phase must exceed $317{,}292{,}557$. The [single-prime replay](singles53.md) completes the composite calculation below. The two phases are multiplicatively independent modulo roots of unity and their denominator norms agree modulo 3. Even without assuming reality, an affine relation between the two words forces both autocorrelations to be real, the multiplier to be $\pm23$ and both denominator norms to be 1 modulo 3.
<!-- /digest -->

## Joint ideal restrictions

Use $K=\mathbb Q(\zeta)$ for $\zeta=\zeta_{53}$ and $K^+$ for its real subfield. Normalize both words to counts $(17,18,18)$. For each word write $E,F,G$ for the digit-class sums at $\zeta$ and use the [common phase](prime.md#a-common-phase-for-the-three-digit-classes) and [valuation lemma](order29.md#common-ideal-valuations)
$$
 r=E/\bar E=F/\bar F=G/\bar G,\quad
 Q=|E|^2+E\bar F+|F|^2,\quad D=(E,F,G),\quad (r)=D/\bar D.
$$
Write $M=\mathrm{Norm}(D)$, $R$ for the norm of the reduced denominator ideal of $r$ and $N=\mathrm{Norm}_{K^+/\mathbb Q}(Q)$. Index these objects by the words $X,Y$. Their spectral equation is $Q_X+Q_Y=36$.

**Disjoint support.** Neither 2 nor 3 divides either $D$, since both have order 52 modulo 53 and a proper nonempty binary indicator cannot be a multiple of $\Phi_{53}$ modulo either prime. The ideals $D_X\bar D_X$ and $D_Y\bar D_Y$ are therefore coprime, since any common prime ideal would divide both energies and hence 36. This concerns prime ideals, not necessarily distinct rational primes. In particular the two phases have disjoint divisors. Each has a nonempty divisor since otherwise it would be a root of unity, forcing a reflection. Valuations now show that $r_X^a r_Y^b$ is a root of unity only for $a=b=0$. Its denominator norm is $R_X^{|a|}R_Y^{|b|}$.

**The same sign modulo 3.** In characteristic three, $Q\equiv(E-F)(\bar E-\bar F)$ by the common phase identity. This is nonzero since $\Phi_{53}$ is irreducible modulo three and the difference of the two indicators is nonconstant. Thus $3\nmid N$. By the valuation lemma $N/M$ has even valuation at primes $2\bmod3$, so $N/M\equiv1\pmod3$. Also $M/R$ is the norm of $\gcd(D,\bar D)$ and is a square. Indeed paired primes have equal exponents in this gcd, fixed unramified primes have even residue degree, and the ramified prime is absent since $E(1)=17$. Therefore
$$
 R_X\equiv N_X\equiv N_Y\equiv R_Y\ne0\pmod3,
$$
where the middle equality uses $Q_X\equiv-Q_Y$ modulo 3 and the even degree 26 of $K^+$.

## Decimations

Here we can **derive** reality. Assume only that we have a pair and that one word comes from the other by an affine change of positions of slope $u$ and a symbol permutation. If the order of $u$ modulo sign were odd, the [match-count argument](../length38/README.md#from-an-affine-partner-to-a-single-constraint) would force constant agreement 17 at every nonzero shift. This is impossible by [the characteristic-three obstruction](../length38/README.md#an-infinite-exclusion), since $3\mid18$ and $3^{26}\equiv-1\pmod{53}$.

Let $m$ be the order modulo sign, now even. Then $u^m=-1\bmod53$. Indeed if $u^m=1$ then $u^{m/2}$ would already be a square root of 1, contrary to minimality. Every ternary symbol permutation is a rotation, possibly followed by complex conjugation. For the autocorrelation $C$ of the first word, the pair equation reads
$$
 C(s)+\tau(C(us))=-2\quad(s\ne0),
$$
where $\tau$ is either identity or conjugation. Applying this equation twice gives $C(u^2s)=C(s)$. Iteration through $m/2$ steps gives $C(s)=C(-s)=\overline{C(s)}$. The second autocorrelation is real as well. The [single-reflection result](replay53.md) therefore puts both words under the hypotheses of this note.

Conjugation can now be ignored. Thus $Q_Y=\sigma_u Q_X$ for the multiplier or its inverse, where $\sigma_u(\zeta)=\zeta^u$. In particular $D'=Q_X-18$ changes sign under $\sigma_u$.

The even order $m$ divides 26. At order 26, write
$$
 D'=\sum_{i=0}^{25}d_i(\zeta^{2^i}+\zeta^{-2^i}),\qquad
 d_i=\frac{M_X(2^i)-17}{2}
$$
with $M_X(s)$ the number of matches at lag $s$. Reality gives equal counts of the two unequal differences, so $d_i$ is integral. The displayed expansion follows by Fourier transformation. The 26 basis elements are independent by the cyclotomic relation. Since $u$ generates the units modulo sign, the coefficients in its cyclic order alternate $c,-c$. Thus $D'$ is $c$ times the quadratic Gauss sum, whose square is 53. To see the latter, the quadratic character sums to zero, has correlation $-1$ off zero by the bijection $x\mapsto x/(x+s)$ on the allowed arguments, and is even. Hence its transform is real of squared modulus 53. Positivity of both energies gives $|c|\le2$. The required norm is
$$
 N_X=(324-53c^2)^{13}.
$$
The only possible prime factors are $2,3,7,271$. Their orders modulo 53 are $52,52,26,26$ respectively, so all their primes in $K$ are fixed by conjugation. As $R_X\mid N_X$, the phase could only be torsion.

It follows that $u$ has order two modulo sign, hence $u=\pm23$ and $u^2=-1\bmod53$. In this case $d_{i+13}=-d_i$. A further necessary condition is
$$
 N_X=N_Y=324a^2-53b^2\quad(a,b\in\mathbb Z),\qquad
 R_X\equiv R_Y\equiv1\pmod3.
$$
Indeed put $L=\mathbb Q(\sqrt{53})\subset K^+$ and $T=\mathrm{Norm}_{K^+/L}(Q_X)$. The involution $\sigma_u$ of $K^+$ acts nontrivially on $L$ since its class modulo sign has order two and the subgroup fixing $L$ has odd order 13. Thus the conjugate of $T$ in $L$ is the relative norm of $36-Q_X$, congruent to $-T$ modulo 36 since the relative degree is odd. The trace of $T$ is divisible by 36, so $T=18a+b\sqrt{53}$ with integral $a,b$ by the quadratic integer basis. Taking its norm gives the formula. Since $3\nmid N_X$ and $-53\equiv1\pmod3$, reduction gives the congruence. The [prime-divisor argument](affine53-norm.md) restricts the spectral norm, and the [even-norm search](affine53-even.md) rules out its even case. The [complete direct word search](affine53-words.md) excludes the odd case as well, so no affine-copy pair exists at 53.

## A bounded exclusion without reflection assumptions on the mate search

**Claim.** For two nonsymmetric real-autocorrelation words forming a pair, neither phase can have the minimum denominator norm $A=2{,}965{,}351$ or a composite denominator norm at most $B=107A=317{,}292{,}557$.

The [field minimum](sharp53.md) rules out smaller norms. The new check uses the same [half-system certificate](sharp53.txt.gz) for the entire composite range. It does not require the full single-reflection sieve or the degree-13 subset enumeration.

1. For $R\le B$, every prime in the phase divisor must be over a split prime. The only alternative to splitting is residue degree 13, since all even degrees and the ramified prime are conjugation-stable. But $5^{13}>B$ and neither 2 nor 3 has order 13. The least split prime is 107. Every factor of a composite $R\le B$ is therefore at most $A$ and at most four prime occurrences are possible.
2. Record each numerator prime as $(q,j)$ in the [character test convention](character53.md#the-test), repeating occurrences according to multiplicity. Opposite indices at the same $q$ would already have canceled. Sort by $q$ and then by $j$. Normalize the first index to 1 by common Galois conjugation, which can be performed on both words simultaneously. Some repeated smallest primes still give several choices of normalization. After testing the character sum, take the smallest sorted representative among all these choices. The recursion extends a prefix of product $n$ by $(q,j)$ in order, and recurses further only if $nq^2\le B$ because the next prime is at least $q$.
3. Check all 4,110 split-prime vectors through $A$ and their order against trial division. The sole single-prime zero of the character through $A$ is $A$. For composites the recursion tests 402,704 two-entry lists, 172,901 three-entry lists and 22,151 four-entry lists. Exactly 64 composite orbits remain after the character test and normalization. No claim is made that every remaining divisor necessarily occurs.
4. For each retained support use [the phase and binary recovery](split53.md#4-recovering-the-phase-without-assuming-a-principal-ideal). Every proposed phase is checked by cyclic correlations and exact local valuations. A failed search stops the replay. The normalized phase covers the whole support by translation since both the actual and recovered phases reduce to 1 at $1-\zeta$. Enumerate the weight-17 indicator and both weight-18 indicators modulo interchanging the latter. Their common phase implies real autocorrelation since the mixed products of their transforms are real at every frequency.
5. For each partition calculate $d_i$ as above and require $18+\sum_i d_i(\zeta^{k2^i}+\zeta^{-k2^i})\le36$ at all 26 frequencies. With $c_{k,i}$ the [certified rounded values](README.md#an-exact-spectral-bound) of $256(\zeta^{k2^i}+\zeta^{-k2^i})$, reject only when $2\sum_i d_i c_{k,i}-\sum_i |d_i|>2\cdot18\cdot256$ at some $k$.

The 65 supports give **30,390 partitions**, of which 23 pass the interval test. For the required mate compute the norm of $Q_Y=18-\sum_i d_i(\zeta^{2^i}+\zeta^{-2^i})$ as an exact multiplication determinant on $e_j=\zeta^j+\zeta^{-j}$, $1\le j\le26$. The rule is $e_s e_j=e_{s+j}+e_{s-j}$ with $e_0=-2\sum_{j=1}^{26}e_j$. All 23 norms are positive, squarefree and supported on primes $\pm1$ modulo 53. The replay checks these properties, each product and primality of every factor.

| Reason no asymmetric mate is possible | Partitions |
|---|---:|
| Prime $q\equiv-1\pmod{53}$ and $2\pmod3$ to odd exponent | 12 |
| No split prime, so the mate would have a reflection | 3 |
| Split character equation fails for every possible phase | 8 |

The first rejection follows from the [local valuation lemma](order29.md#common-ideal-valuations), since $q$ has degree two in $K$ and degree one in $K^+$. In the last row each split prime of the required norm has a unique index modulo sign where $Q_Y$ vanishes, determined by direct evaluation. Its signed exponent in the phase is $-1,0,1$, with zero excluded at primes $2\bmod3$ by the same valuation lemma. The all-zero vector would mean reflection. Up to simultaneously reversing signs, 26 nonzero possibilities in total require the character test. The replay generates and verifies every needed Jacobi vector, and all 26 sums are nonzero modulo 4,889.

## Replay and scope

Run `python3 -B real_pair.py` with Python 3.12 and python-flint 0.9.0. The [script](real_pair.py) needs the existing `sharp53.txt.gz` in this directory. Lattice reduction only proposes certificates.

For a separate collection of prime supports call `screen([[(q, 1)] for q in primes])`. Each support is a nonempty list of numerator prime occurrences, with the root convention of [character53.md](character53.md). The caller supplies the support coverage. For repeated factors it uses the full [local valuation test](split53.md). Missing certificates stop the check. The default calculation here covers composites through $B$ and the minimum prime, while the [single-prime replay](singles53.md) treats the higher primes through $B$.
