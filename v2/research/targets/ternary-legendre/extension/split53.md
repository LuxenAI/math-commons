# Testing one ordinary reflection against an arbitrary partner at 53

<!-- digest -->
Start with a word symmetric about some position. Its partner would have real autocorrelation, but need not have any prescribed symmetry. We turn the candidate partner's spectrum into possible divisors of one common phase. An exact character test removes incompatible divisors. A binary search then recovers all possible digit classes for each retained phase. The [replay](replay53.md) records the coverage of each stage.
<!-- /digest -->

## 1. One phase for three sets

Normalize the symmetric word $X$ to counts $(17,18,18)$ and center it as in the [reflection search](README.md#exhausting-the-ordinary-reflections). The other word $Y$ has the same composition after a symbol rotation. Its autocorrelation is real by the pair equation. If $Y$ were reflection-symmetric as well, the [two-word search](README.md#comparing-complete-profiles) would have detected such a pair. Hence its [common phase](prime.md#a-common-phase-for-the-three-digit-classes) $r=E/\bar E=F/\bar F=G/\bar G$ must be nontorsion.

Use $D=(E,F,G)$, $M=\mathrm{Norm}(D)$ and $R$ the norm of the reduced denominator of $r$ in $K=\mathbb Q(\zeta_{53})$. We have $(r)=D/\bar D$. At $s_i=2^i\bmod53$, $0\le i<26$, write $d_i=(M_X(s_i)-17)/2$, where $M_X(s)$ counts matches. The [required spectrum and norm](prime.md#exact-replay-at-53) are
$$
 Q=18-\sum_i d_i(\zeta^{s_i}+\zeta^{-s_i}),\qquad
 N=\mathrm{Norm}_{K^+/\mathbb Q}(Q).
$$
The following facts are necessary.

* $R\mid M\mid N$ by the [ideal valuation lemma](order29.md#common-ideal-valuations).
* $R\ge2{,}965{,}351$ by the [exact norm-one minimum](sharp53.md), and $N/M\ge79{,}220{,}757$ by [the spectral quotient bound](height.md#the-spectral-quotient).
* Every prime in the divisor of $r$ is over a split prime $q\equiv1\pmod{53}$. The prime over 53 and all even-degree primes are fixed by conjugation. [Degree 13](order13.md) is impossible for the 17-element class.

## 2. What the rational norm forces

For $q\ne53$ put $f=\operatorname{ord}_{53}(q)$, $h=f/\gcd(f,2)$. A prime of $K$ over $q$ has norm $q^f$ and a prime in $K^+$ has norm $q^h$. In particular $v_q(M)$ is a multiple of $f$. At $q\equiv2\pmod3$ with odd $h$, the valuation lemma forces $v_q(M)=v_q(N)$. Reject if the forced exponent is incompatible with $f$ or requires a degree-13 prime. Write $M_0$ for the product of these forced prime powers. The ramified prime is absent by $N\equiv-1\pmod{53}$.

For a preliminary list of possible split primes, use the weaker $N/M\ge2^{26}+1$ and $R\ge22{,}802$, both strict relaxations of the bounds in Section 1. The [sieve](ideals53.py) rejects $M_0$ above that relaxed upper bound. A split prime can enter the phase only if it divides $N$ and either already divides $M_0$ or fits in $M$ with $M_0$. The product of the eligible split powers of $N$ must reach the relaxed lower bound. This stage fixes a reusable prime list. All subsequent tests use the stronger bounds.

## 3. Localizing the split primes

For each eligible split prime $q$ let $e=v_q(N)$. Use the root $a_q$ in the [character test](character53.md). Its lift modulo $q^e$ is $a_q^{q^{e-1}}$, which reduces to $a_q$ and still has order 53 by the binomial theorem. Evaluate $Q$ at its powers for indices $j$ modulo sign. Truncated valuations through precision $e$ give the exact exponents $e_j$ in $K^+$ since they are nonnegative and sum to $e$. Once the sum reaches $e$, every later valuation must be zero. This shortcut uses only implications for a feasible norm.

Let $u,v$ denote the exponents in $D$ at the conjugate pair $P_{q,j},P_{q,-j}$. Then $u+v\le e_j$ because $Q\in D\bar D$. Equality holds if $q\equiv2\pmod3$ by the local valuation lemma. The exponent $t_{q,j}=u-v$ at $P_{q,j}$ in $(r)$ must therefore be in
$$
 [-e_j,e_j]\cap\mathbb Z,
 \qquad t_{q,j}\equiv e_j\pmod2\quad\text{if }q\equiv2\pmod3.
$$
Take the product of these lists, keeping each conjugate pair just once at $1\le j\le26$. Ignore the all-zero vector. Reversing $Y$ negates every exponent and preserves its real autocorrelation, so the first nonzero entry may be positive. Now
$$
 R=\prod_{q,j}q^{|t_{q,j}|},\qquad
 M\ \ge\ M_0\prod_{q\nmid M_0,j} q^{|t_{q,j}|}.
$$
Reject vectors failing either bound of Section 1. The [finite character test](character53.md#the-test) must hold for the remaining entries. Its auxiliary prime is absent from the entire preliminary list, which the replay checks. Any missing generator or unverified prime stops the replay.

## 4. Recovering the phase without assuming a principal ideal

For each retained pattern, [phase.py](phase.py) seeks an integer $h=\prod_q q^{\max_j |t_{q,j}|}$ and an integer vector $b$ of length 53. It requires $\sum b_i=h$, cyclic autocorrelation $h^2$ at zero and 0 elsewhere, and precisely the prescribed split valuations of $b(\zeta)/h$. The last check uses Hensel lifts at all 52 indices for each $q\mid h$, to one digit beyond the largest required valuation. Since $b(\zeta)\overline{b(\zeta)}=h^2$, no other prime can occur. Lattice reduction only proposes the vector. A miss leaves the pattern unresolved.

A found vector is enough to cover every phase for that pattern. The quotient of the true phase and $b(\zeta)/h$ has zero valuation everywhere and modulus one under all embeddings. It is therefore $\pm\zeta^a$. Both phases reduce to 1 at $1-\zeta$, since $E(1)=17$ and $\sum b_i=h$ is prime to 53. This removes the sign. Translating $Y$ by $k$ multiplies its phase by $\zeta^{2k}$. As 2 is invertible modulo 53, some translation realizes the certified phase exactly.

## 5. Binary indicators and the final profile

For a class indicator $v$ of weight $w=17$ or $18$, the equation $h v(\zeta)=b(\zeta)\overline{v(\zeta)}$ is equivalent to
$$
 h v_i=\sum_{j=0}^{52} b_{i+j}v_j\quad(i\bmod53).
$$
Indeed the difference of the coefficient lists is constant by the cyclotomic relation and has sum zero. The matrix $B=(b_{i+j})$ is symmetric, $B^2=h^2 I$ by the cyclic correlations, and $\mathrm{tr}(B)=h$ since doubling permutes the indices. Thus its $+h$ eigenspace has dimension 27, and $\sum v_i=w$ removes one dimension because the all-ones vector is in that eigenspace.

The [binary search](binary.py), driven by [binary53.py](binary53.py), uses exact elimination and verifies a parametrization by 26 free entries and $w$ directly in the original equations. The free coordinates are independent, so the dimension calculation proves coverage. Split the 26 bits into groups of 13. At each pivot the two partial sums and the affine constant must add to zero or the common denominator. Intersect the admissible right-hand lists for each left assignment using bit masks. Reassemble all survivors and check their weights.

Finally choose a 17-set and a disjoint 18-set. The complement is another 18-set satisfying the same equations. The two 18-sets can be ordered by mask since interchanging their symbols preserves the required real correlation. At every $s_i$ the required number of matches is $17-2d_i$. Check each complete partition against these values. Any success must then pass a direct count of all three differences at all 52 nonzero shifts. The replay distinguishes a missing certificate, an unresolved candidate and an exact exclusion.
