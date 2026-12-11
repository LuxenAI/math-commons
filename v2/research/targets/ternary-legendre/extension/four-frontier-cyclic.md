# The field-norm equation for the unresolved four-edit templates

Let $N=N_{F/\mathbb Q}H$ in the [four-edit spectral norm problem](four-frontier-norm.md), with $F=\mathbb Q(\zeta_{3p})^+$, $K=\mathbb Q(\zeta_{3p})$ and $p\in\{53,59\}$. Let $C$ be the original composite cofactor of $N$ in the frozen four-edit census, after removal of the listed proven prime powers. The field equation $V\bar V=H$ has a solution in $K$ exactly when $N$ is represented by the Eisenstein norm. Some factors of $C$ have since been discovered. The simultaneous polynomial certificate below passed for every remaining template in the parallelogram checkpoint, 768 at length 53 and 1,186 at length 59. Its conclusions continue to hold for any subset obtained by further exclusions.

## A certificate valid at every prime of the cofactor

Write $F=\mathbb Q(t)$ for $t=\zeta_{3p}+\zeta_{3p}^{-1}$, $f$ for its minimal polynomial, and $H=h(t)$. Perform the polynomial Euclidean algorithm for $f,h$ over $\mathbb Z/C$. The checker requires a unit leading coefficient at every division and requires the final monic gcd to be linear. Reducing the same sequence modulo any prime $q\mid C$ then preserves every nonzero divisor's degree and the terminal zero, so the gcd over $\mathbb F_q$ is exactly linear. This simultaneous certificate needs no factorization of $C$.

Assume this test passes and $\gcd(C,3pN/C)=1$. The real polynomial $f$ is square-free mod $q$. Exactly one prime of $F$ above $q$ divides $H$, and it has residue degree one. Because $F/\mathbb Q$ is Galois, every prime of $F$ above $q$ has degree one. Its cyclotomic Frobenius class is trivial modulo sign, so
$$q\equiv 1\quad\text{or}\quad -1\pmod{3p}.$$
At the unique prime dividing $H$, the valuation equals $v_q(N)=v_q(C)$.

* For residue $+1$, each prime of the real field splits into two primes in $K$, so every local $H$ is a norm.
* For residue $-1$, $K/F$ is unramified quadratic there. Its norms have even valuation and every local unit is a norm. For the latter assertion, the norm of the residue field is onto. Each successive principal-unit correction lifts via the surjective residue-field trace. Thus the parity at the one prime dividing $H$ is the entire local obstruction above $q$.

Consequently **$H$ is a local norm at every prime above $C$ if and only if $C=a^2-ab+b^2$ for some integers $a,b$**. Indeed the residue-$-1$ primes here are exactly the prime divisors of $C$ inert in the Eisenstein ring. They must have even exponent. Every residue-$+1$ prime splits in that Euclidean ring and has an Eisenstein generator, proving the converse by multiplication. This criterion is stronger than checking only the congruence of $C$ modulo $3p$. Deciding the binary quadratic representation can still require substantial computation. A positive answer settles precisely this set of local places. The global generator residues, digit requirements, other primes and exact correlation equations remain separate.

## The field-norm equation

For every remaining template the following three conditions are equivalent:

1. There exists $V\in K^\times$ with $V\bar V=H$.
2. $C=a^2-ab+b^2$ for some integers $a,b$.
3. $N=N_{F/\mathbb Q}H$ is an Eisenstein integer norm.

The auxiliary integer $N/C$ has a verified factorization, with even exponent at every prime congruent to two modulo three. The Eisenstein prime criterion therefore identifies conditions 2 and 3. The equivalence with condition 1 needs the other places of $F$.

The relative extension $K/F$ is unramified at every finite place. Only 3 and $p$ can ramify in $K/\mathbb Q$. Inertia above 3 fixes the $p$th roots of unity, and inertia above $p$ fixes the cube roots. Complex conjugation acts nontrivially on both. Its order-two group therefore has trivial intersection with either inertia group. At any finite place away from $N$ the element $H$ is a unit, hence a local norm. At each real place all four terms in $D$ have absolute value one, so $H\ge4(p+1)/3-16>0$ is a norm from $\mathbb C$.

All primes $q$ of the verified factorization of $N/C$ are coprime to $3p$. For a fixed prime above $q$, the relative decomposition group is the intersection of $\langle q\bmod 3p\rangle$ with $\{1,-1\}$. If it is trivial then both local factors are copies of the base field and every element is a norm. In the other case let $d$ be the least positive integer with $q^d=-1\bmod 3p$. All real primes above $q$ then have degree $d$. If $\deg\gcd(f,h\bmod q)=d$, exactly one real prime divides $H$, and its valuation is $v_q(N)/d$. The replay verifies this gcd and even valuation for every inert known factor. Together with the criterion over $C$ above, this enumerates every possible local obstruction. Since $K/F$ is cyclic, the Hasse norm theorem gives a field solution as soon as the local conditions hold everywhere. [J. S. Milne, *Class Field Theory*, v4.02 (2013), VIII §3, Theorem 3.1, p. 230](https://www.math.mcgill.ca/darmon/courses/18-19/cft/refs/milne.pdf#page=238)

At checkpoint `ddc288e2`, no known prime was inert at length 53. At length 59 two templates had such a prime, both $q=353$ with rational valuation two. As a separate check, the replay evaluates $4(p+1)/3-D\bar D$ directly in $(\mathbb Z/353^3)[\omega]$ using all 58 nonzero $p$th-root indices with $p=59$. Holding the image of $\omega$ fixed gives exactly one representative of each conjugate pair of embeddings. For support `0.4.5.13`, phases `0204`, only index 36 vanishes modulo 353, with residue $240\cdot353^2$ modulo $353^3$. For `0.4.7.12`, phases `0315`, only index 5 vanishes modulo 353, with residue $95\cdot353^2$. Each single local valuation is two.

A field solution may have denominators and need not encode ternary digits. Two completely factored controls illustrate this distinction. At length 53, template `0.1.5.12 / 0203` has a field solution. At length 59, `0169 / 0143` does also. The exact [digit joins](four-frontier-join.md) exclude both. Conversely the rational norm for length 53, `0.1.10.13 / 0124`, has unitary divisor $191231214359\equiv2\pmod3$, which precludes a field solution.

## Ideal form without a factorization

If the common linear gcd is $t-r$ modulo $C$, the Euclidean operations give
$$
 \mathcal O_F/(C,H)\simeq(\mathbb Z/C)[t]/(f,h)\simeq\mathbb Z/C .
$$
In particular $(C,H)=(C,t-r)$ has ideal norm $C$. If a root $s$ of $s^2+s+1=0\bmod C$ is found, one integral ideal above it is $I=(C,t-r,\omega-s)$ in $K$. The cube-root polynomial is separable at all primes dividing $C$, and $\mathcal O_F[\omega]$ agrees locally with $\mathcal O_K$ there since its relative discriminant is $-3$. Thus $I\bar I=(C,t-r)\mathcal O_K$. For square-free $C$ this construction gives all local ideal assignments by varying $s$ when the local norm criterion passes. For nonsquare-free $C$, prime powers can also be distributed between the two places. This supplies a representation for a future ideal search if roots are known; it does not find square roots modulo an arbitrary composite.

## Replay

~~~sh
python3 -B four-frontier-cyclic.py --controls --p 53
python3 -B four-frontier-cyclic.py --p 53 --template 0.1.10.13 0032
~~~

The first command reconstructs the current unresolved list, recovers each original cofactor from the exact real-field resultant, checks the Euclidean divisions and verifies the complementary known-prime conditions. Omit `--p 53` to replay both lengths. The controls independently test the two nontrivial inert places and the positive and negative field examples above. The second prints the cofactor and its root for one specified original template, including one subsequently excluded by a digit search. The checker validates that a nonunit leading coefficient is detected on a synthetic composite control. An updated frontier can be rechecked after every new branch.

### Replaying the full parallelogram checkpoint

The default follows the current residual set. To repeat the historical calculation on all 768 and 1,186 original templates, run these commands from the repository root. The historical verifier checks the SHA-256 of the sorted support and phase labels before checking every field norm.

~~~sh
work=$(mktemp -d)
node=v2/research/targets/ternary-legendre/extension
git archive ddc288e288f04bf2b76160bdf2930225e9457804 "$node" | tar -xf - -C "$work"
for p in 53 59
do
  python3 -IB "$work/$node/four-frontier-coverage.py" --p "$p" --export "$work/p$p.json"
  python3 -B "$node/four-frontier-cyclic.py" --p "$p" --historical "$work/p$p.json"
done
~~~
