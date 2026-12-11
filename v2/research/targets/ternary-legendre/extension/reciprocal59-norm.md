# A characteristic-zero check on reciprocal differences at length 59

The shortest [reciprocal difference over the four-element field](two-changes.md#precisely-how-the-obstruction-can-fail-at-59) has 14 nonzero entries and one orbit. Two necessary conditions in characteristic zero exclude **366 of 576** ways to assign signs up to the symmetries below. A separate [completion modulo eight](reciprocal59-completion.md) excludes the whole orbit. These calculations have different inputs after the common mask is fixed. The partial norm test also works as a filter on other sparse differences.

## Which signs are possible?

On the 14 changed positions let $m_j$ be the missing cube root, and set $m_j=0$ elsewhere. Use the representative with $m^\dagger=m$ given in the difference census. There are 4, 5 and 5 positions with nonzero values $1,\omega,\omega^2$ respectively. Write $\delta_j=\epsilon_j m_j$ for $\epsilon_j=\pm1$. Then $X-Y=(\omega-\omega^2)\delta$. Both row sums are negatives of cube roots. It follows that $\delta(1)$ is either zero or a unit. Reduction modulo two gives $\delta(1)=m(1)=-1\equiv1$. The only possible units are therefore $1$ and $-1$. Exchanging the rows fixes $\delta(1)=1$.

If the signed count of the $\omega^2$ sites is $a$, the signed counts at $1,\omega$ are $a+1,a$. Summing the three binomial factors for $a=-5,-3,-1,1,3$ gives exactly 1,126 sign assignments. Simultaneous conjugate reversal and row exchange sends $\delta$ to $\delta^\dagger$ and preserves its sum. Exactly 26 assignments are fixed by this involution, leaving 576 classes. The checker forms these classes explicitly.

## Two filters on each class

Set $K=\mathbb Q(\zeta_{177})$, let $F$ be its maximal real subfield and evaluate at a primitive 59th root. If a pair exists then
$$
    h=80-\delta\bar\delta=\alpha\bar\alpha,\qquad
    \alpha=\frac{X+Y}{\omega-\omega^2}.
$$
Indeed the power sum of the two rows is 120 at every nonprincipal frequency, and $|X+Y|^2+|X-Y|^2=2(|X|^2+|Y|^2)$. The numerator of $\alpha$ is divisible by $1-\omega$ at the primitive root, since each row reduces to the all-ones polynomial there. The denominator is a unit times $1-\omega$.

1. Every real conjugate of $h$ is nonnegative. The checker evaluates the 58 conjugates using $\omega$ fixed and all powers of the 59th root. It rounds the 177th-root cosines using rational intervals. There are $\binom{14}{2}=91$ rounded terms with coefficient $\pm2$, so the error at scale $2^{24}$ is at most 91 integer units. Every comparison is strictly outside that uncertainty interval.
2. If $n=N_{F/\mathbb Q}(h)$, the displayed identity forces $n=N_{K/\mathbb Q}(\alpha)$. For every rational prime $r\nmid177$, the residue degree in $K$ is the order of $r$ modulo 177. Consequently this order divides $v_r(n)$. When $n$ is coprime to 177, every positive divisor $u$ satisfying $\gcd(u,n/u)=1$ must be $1\bmod177$. Such a divisor takes the full multiplicity at each prime it contains. A [recorded divisor](reciprocal59-norm-divisors.json) violating this residue excludes the signs. Certifying that divisor requires just division, a gcd and a remainder. No primality or full factorization of the recorded divisor is needed.

| Outcome in that order | Sign classes | Assignments with $\delta(1)=1$ |
|---|---:|---:|
| Negative real conjugate | 78 | 142 |
| Impossible divisor of a positive norm | 288 | 573 |
| Undecided by these two filters | 210 | 411 |

The [standard-library checker](reciprocal59-norm.py) evaluates the signed field norm modulo 13 distinct 31-bit primes splitting in $K$. It proves the primes by trial division and checks the orders of the chosen roots. The absolute norm is at most $116^{58}$ because $0\le|\delta|^2\le196$ at every frequency. The product of the moduli exceeds twice this bound, so Chinese remaindering recovers the signed integer uniquely.

An independent resultant calculation reproduced the absolute values of all 576 norms. To repeat it, form $h=U(Z)+\omega V(Z)$ in the Eisenstein cyclic ring and reduce the polynomial $U^2-UV+V^2$ modulo $Z^{59}-1$. Its resultant against $\Phi_{59}$ is $n^2$. Of the 576 signed norms, 71 are negative. A positive signed norm alone does not determine the signs of its individual real conjugates.

Run `python3 -IB reciprocal59-norm.py` from this directory. Add `--dump FILE` to save the signed integers. Mask bits increase from the least significant bit in ascending order of the 14 positions modulo 59. A set bit negates the root there. The 210 unresolved classes are resolved by the separate completion test, with no implication for unrestricted period-59 pairs.
