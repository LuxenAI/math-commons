# Global norm obstructions for four changed positions

The ten-million-bound [local norm sieve](four-progressions.md) leaves 2,308 balanced templates at length 53 and 3,006 at length 59. The tests below exclude a further **909 at 53 and 1,185 at 59**. They use every affine support geometry. The resulting arithmetic-only remainder is 1,399 templates at 53 and 1,821 at 59; some of these are separately excluded by finite digit searches. An arithmetic survivor is not an example of a Legendre pair.

| Disposition, in order of assignment | 53 | 59 |
|---|---:|---:|
| Earlier local sieve | 1,905 | 2,258 |
| Unitary divisor of the real norm | 465 | 610 |
| Eisenstein residues | 313 | 526 |
| Residue degrees and a shared-color norm bound | 93 | 3 |
| No quadratic norm representation | 24 | 16 |
| No quadratic generator with the required residues | 0 | 11 |
| Incompatible orientations of the two projections | 14 | 19 |
| Complete factorization and a surviving allocation | 55 | 14 |
| Remaining composite cofactor | 1,344 | 1,807 |
| All balanced support-and-change templates | 4,213 | 5,264 |

The [receipt](four-frontier-norm.json) records the divisor or exact prime factorization for each exclusion, the full factorization for every complete survivor, and all known prime divisors and their exact valuations for each remaining composite. The CRT reconstruction makes it unnecessary to store the full norm in every row. The 24-bit and 35-bit FLINT smooth-factor searches that discovered the certificates can be skipped in the [replay](four-frontier-norm.py).

## Norms and local residues

Use the sites $s_i$, sixth-root edits $D=(X-Y)/(1-\omega)$, and $h=(p+1)/3$ of the [four-edit template specification](four-progressions.md). At a primitive $p$th root put $K=\mathbb Q(\zeta_p,\omega)$ and $H=4h-DD^\dagger$. The integral element $V=(X+Y-2J)/(1-\omega)$ satisfies $V\bar V=H$ at that root. Write
$$n=N_{K^+/\mathbb Q}(H)=N_{K/\mathbb Q}(V),\qquad M=N_{K/\mathbb Q(\omega)}(V).$$
The discovery calculation takes an integer resultant in the maximal real field. The verifier independently takes products in split prime fields and performs CRT reconstruction. Since $0<H\le4h$ at every archimedean embedding for $p=53,59$, the interval $0<n\le(4h)^{p-1}$ certifies the reconstruction.

For $q\nmid3p$ the residue degree of $q$ in $K$ is its multiplicative order modulo $3p$, so that order must divide $v_q(n)$. In particular any unitary divisor $u\mid n$ with $\gcd(u,3p)=\gcd(u,n/u)=1$ must equal 1 modulo $3p$. A displayed divisor with a different residue proves the exclusion directly, whether or not the divisor is prime.

The Eisenstein integer $M$ has norm $n$. For each fully factored $n$, enumerate its possible Eisenstein generators up to the six units, accounting for split, inert and ramified primes and their full multiplicities. Three necessary residue conditions are inherited from the [three-change norm projection](three-changes53.md). Modulo 2, $M=\operatorname{Res}(\Phi_p,D)$ in $\mathbb F_4$. Modulo $p$, its value is $(( -\omega^u-\omega^v)/(1-\omega))^{p-1}$ for one of the deficient digit pairs $(u,v)$ permitted by the template. Modulo $1-\omega$, its value is the product over $j$ modulo sign of $H(\zeta_p^j)$ with $\omega=1$ in characteristic three. All three congruences must hold for the same generator.

## Relative residue degrees and the common color

If $q\equiv1\bmod3$ and $q\ne p$, its two Eisenstein prime exponent allocations in $M$ must each be multiples of $\operatorname{ord}_p(q)$, the extension residue degree over either Eisenstein prime. This reduces the generator choices even when $v_q(n)$ is large.

There is an additional bound when every edit exchanges the same two letters. Rotate the third letter to 1 and call its common indicator polynomial $E$. Its cardinality $e$ is $h-1$ or $h$. At the primitive root $X+Y=3E+(1+2\omega)W$ with integer-coefficient sign polynomial $W$. The four coefficients of $D$ differ only by signs and a constant root of unity. Therefore $H\in L^+$ for $L=\mathbb Q(\zeta_p)$ and $n=N_{L^+/\mathbb Q}(H)^2$.

* Suppose $q\equiv1\bmod3p$ and $v_q(n)=2$. Exactly one pair $j,-j$ in $L$ is a zero of $H$ modulo $q$, and its real valuation is one. In $K$ there are two cube-root choices at each member of this pair. The partner under complex conjugation has the inverse cube root and the opposite $j$. If the valuation of $M$ is one at each Eisenstein prime, $V$ must vanish for **both** cube-root choices at the same $j$. The two linear equations for $X+Y$ give $E=0$ there, so $q\mid N_{L/\mathbb Q}E$.
* Suppose $q\notin\{2,3,p\}$ is inert in the Eisenstein field and $f=\operatorname{ord}_p(q)$ is odd. A prime of $L$ above $q$ stays inert in $K/L$: its residue field has $q^f\equiv-1\bmod3$ elements. The automorphism fixing $L$ and interchanging the cube roots preserves this prime of $K$. If $V$ vanishes to order $a$ there, so does the conjugate under that automorphism. Adding the two equations for $X+Y$ gives $6E$, with 6 invertible at $q$. Thus $E$ vanishes to at least order $a$ in $L$. The $K$ residue degrees are $2f$, twice the $L$ residue degrees, so $q^{v_q(n)/2}\mid N_{L/\mathbb Q}E$.

The indicator has nonzero value at $\zeta_p$ since its weight is strictly between 0 and $p$. Parseval and the arithmetic-geometric mean give
$$
 |N_{L/\mathbb Q} E|\le
 \left(\frac{e(p-e)}{p-1}\right)^{(p-1)/2}
 \le\left(\frac{h(p-h)}{p-1}\right)^{(p-1)/2}.
$$
For each modular Eisenstein generator, the replay retains the smallest product of distinct forced prime powers across choices giving that generator. A product above the exact integer floor of the bound excludes every such allocation.

## A second quadratic projection

Let $F=\mathbb Q(\sqrt d)$ with $d=-159$ at 53 and $d=-59$ at 59. Both are quadratic subfields of $K$. Write $\beta=N_{K/F}V=A+B\tau$, where $\tau=(1+\sqrt d)/2$. Then $N_{F/\mathbb Q}\beta=n$. The verifier enumerates all possible contents $c$ with $c^2\mid n$. For $m=n/c^2$ a primitive representation of $m$ by the principal form is equivalent to a principal form $[m,b,(b^2-d)/(4m)]$ with $b^2=d\bmod4m$. To see this, extend the primitive representing vector to a determinant-one integer basis; conversely the first vector of any such basis represents $m$. The replay lifts all square roots at prime powers, includes every 2-adic branch, and reduces the positive forms. It follows the coordinate changes of the representing vector, multiplies its coordinates by $c$, and checks the norm of every returned generator. Including its negatives and conjugates accounts for all units, as $d<-4$.

The following residue properties apply to the same $\beta$.

* At the ramified $p$-prime of $F$, its conjugate product has $(p-1)/2$ copies each of $V(1)$ and $\bar V(1)$ modulo $1-\zeta_p$. This follows directly from the index-two subgroup fixing $F$. The norm of $V(1)$ at this residue is $1/3$ or $4/3$. Thus $2A+B\equiv2(3/p)\bmod p$.
* At 53 the subgroup fixing $F$ uses each nonzero $p$-th-root multiplier once and chooses its cube-root action by the quadratic character. Both cube-root choices reduce to 1 at 3. Hence $\beta$ and $M$ have the same residue in $\mathbb F_3$ at their ramified primes, giving $2A+B\equiv2(M\bmod(1-\omega))\bmod3$.
* At 59 the subgroup uses each square $p$-multiplier with both cube-root actions. At the two primes over 3 the resulting residues are squares in $\mathbb F_3$: the product over square multipliers is already Frobenius invariant since 3 is square modulo 59. Here $\tau$ reduces to 0 or 1, so both $A$ and $A+B$ modulo 3 belong to $\{0,1\}$.
* At 59 the prime 2 is inert in $F$. In characteristic two compute the product over all square multipliers of $D(\zeta^k,\omega)D(\zeta^k,\omega^2)$. Whether this element of $\mathbb F_4$ lies in $\mathbb F_2$ is invariant under either choice of primitive root, and it is equivalent to $B$ being even. Polynomial arithmetic modulo $\Phi_{59}$ tests this without selecting an orientation for the quadratic period.

## Coupling completely split primes

The two quadratic generators arise from **one** $V$. Let $q\equiv1\bmod3p$ have $v_q(n)=e$. Choose a generator $a+b\omega$ of Eisenstein norm $q$. Take $o\equiv-a/b\bmod q$ and a primitive $p$th root $z$; lift both to order prime to $q$ modulo $q^{e+1}$. The $j$th factor of the real norm on this Eisenstein side is $H(z^j,o)$. Sum its valuations for square and nonsquare $j$ separately, obtaining $r,s$ with $r+s=e$.

The quadratic Gauss sum $g=\sum_j(j/p)z^j$ selects a consistent root $d_0$ of the quadratic discriminant at the same place. Use $d_0=(1+2o)g$ at 53 and $d_0=g$ at 59. The code checks $d_0^2=d\pmod{q^{e+1}}$. Evaluating the same algebraic Gauss sum at $z^j$ multiplies it by $(j/p)$. Complex conjugation switches both the Eisenstein prime and the quadratic prime, the latter because $F$ is imaginary.

Write $u$ for the total valuation placed on $V$ among the square $j$ at $o$, and $v$ for the nonsquare total. Their partners under complex conjugation carry the complementary valuations of $H$. Then the exponent on the chosen Eisenstein prime of $M$ is $u+v$. The exponent on the chosen quadratic prime of $\beta$ is $u+s-v$. Thus the possible pairs have $0\le u\le r$, $0\le v\le s$. For each candidate $\beta$, the valuation of $2A+B(1+d_0)$ fixes the second exponent. The first projection is tested again with the resulting restrictions at **every** completely split prime. Failure for all $\beta$ rules out the template.

## Verification

The verifier needs Python and python-flint. It proves every prime used for a generator or as a listed partial factor, compares the claimed factor products with an independent exact CRT norm, and checks that every listed leftover cofactor is composite. The optional baseline executable checks disjointness and exhaustiveness over every support-and-change orbit.

~~~sh
c++ -O3 -std=c++17 four-progressions.cpp -o /tmp/four-progressions
python3 -B four-frontier-norm.py --controls --sieve-binary /tmp/four-progressions
~~~

The controls recover every quadratic generator for all positive norms below 700 in four imaginary quadratic fields and compare with direct integer enumeration. Six actual length-5 pairs pass the projections. Sixteen synthetic split-prime controls use an explicit integral polynomial with one prescribed simple zero and check both the valid orientation and its excluded opposite. No conclusion about existence is drawn from a surviving allocation.
