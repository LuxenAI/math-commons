# Recognizing all the untested prime obstructions from one integer

Let $N=N_{F/\mathbb Q}H$ in the [four-edit spectral norm problem](four-frontier-norm.md), with $F=\mathbb Q(\zeta_{3p})^+$, $K=\mathbb Q(\zeta_{3p})$ and $p\in\{53,59\}$. Let $C$ be the original composite cofactor of $N$ in the frozen four-edit census, after removal of the listed proven prime powers. The remaining question here concerns local norms at the primes dividing $C$. Some factors of $C$ have since been discovered. The simultaneous polynomial certificate below passed for every remaining template in the parallelogram checkpoint, 768 at length 53 and 1,186 at length 59. Its conclusions continue to hold for any subset obtained by further exclusions.

## A certificate valid at every prime of the cofactor

Write $F=\mathbb Q(t)$ for $t=\zeta_{3p}+\zeta_{3p}^{-1}$, $f$ for its minimal polynomial, and $H=h(t)$. Perform the polynomial Euclidean algorithm for $f,h$ over $\mathbb Z/C$. The checker requires a unit leading coefficient at every division and requires the final monic gcd to be linear. Reducing the same sequence modulo any prime $q\mid C$ then preserves every nonzero divisor's degree and the terminal zero, so the gcd over $\mathbb F_q$ is exactly linear. This simultaneous certificate needs no factorization of $C$.

Assume this test passes and $\gcd(C,3pN/C)=1$. The real polynomial $f$ is square-free mod $q$. Exactly one prime of $F$ above $q$ divides $H$, and it has residue degree one. Because $F/\mathbb Q$ is Galois, every prime of $F$ above $q$ has degree one. Its cyclotomic Frobenius class is trivial modulo sign, so
$$q\equiv 1\quad\text{or}\quad -1\pmod{3p}.$$
At the unique prime dividing $H$, the valuation equals $v_q(N)=v_q(C)$.

* For residue $+1$, each prime of the real field splits into two primes in $K$, so every local $H$ is a norm.
* For residue $-1$, $K/F$ is unramified quadratic there. Its norms have even valuation and every local unit is a norm. For the latter assertion, the norm of the residue field is onto. Each successive principal-unit correction lifts via the surjective residue-field trace. Thus the parity at the one prime dividing $H$ is the entire local obstruction above $q$.

Consequently **$H$ is a local norm at every prime above $C$ if and only if $C=a^2-ab+b^2$ for some integers $a,b$**. Indeed the residue-$-1$ primes here are exactly the prime divisors of $C$ inert in the Eisenstein ring. They must have even exponent. Every residue-$+1$ prime splits in that Euclidean ring and has an Eisenstein generator, proving the converse by multiplication. This criterion is stronger than checking only the congruence of $C$ modulo $3p$. Deciding the binary quadratic representation can still require substantial computation. A positive answer settles precisely this set of local places. The global generator residues, digit requirements, other primes and exact correlation equations remain separate.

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

The first command reconstructs the current unresolved list, recovers each original cofactor from the exact real-field resultant and checks the Euclidean divisions. The second prints the cofactor and its root for one live template. The checker validates that a nonunit leading coefficient is detected on a synthetic composite control. An updated frontier can be rechecked after every new branch.
