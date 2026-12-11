# Three Hamming changes in a ternary Legendre pair

A ternary Legendre pair of prime length 53 or 59 whose two words differ at exactly three positions must use all three letters among the changed positions. Most of the ways those letters can change are excluded too. The calculations concern an alignment in which the pair equations hold. In particular the words can be translated or phase-rotated independently before applying the test.

The tests in this note, together with the cited reciprocal theorem, leave **11 of 86** balanced templates at 53 and **22 of 96** at 59. Exactly one of these is a directed three-letter cycle at each length, $(5,2,4)$ at 53 and $(9,2,4)$ at 59. The others interchange a pair of letters in opposite directions and use a different pair for the third change. The [additional norm certificates](three-norm-supplement.md) reduce these two counts further. The [complete digit search](three-mixed.md) excludes every remaining template at both lengths. A [direct 53 replay](three-direct.md) also covers all templates, including those excluded by norms.

| Length | Balanced templates | Local norm exclusions | Additional two-letter exclusions | Additional reciprocal exclusion | Additional projected norm exclusions | Remaining here |
|---:|---:|---:|---:|---:|---:|---:|
| 53 | 86 | 59 | 10 | 1 | 5 | 11 |
| 59 | 96 | 54 | 15 | 1 | 4 | 22 |

Three local-norm survivors have reciprocal differences over the four-element field at each length, $(2,0,3),(2,2,4),(2,3,0)$. The two-letter exclusions include the first and third. The remaining one is impossible by the [reflection theorem](two-changes.md), which excludes every reciprocal difference at 53 and those with weight below 14 at 59. To detect this symmetry, the binary difference at the three sites has colors $e+2$ modulo three. A center $c$ must permute the sites by $j\mapsto c-j$ and make the sum of the two colors constant.

## Templates for the three changes

Put $h=(p+1)/3$, let $\omega$ be a primitive cube root, and encode a word as $X(Z)=\sum_j\omega^{x_j} Z^j$ in the cyclic group ring. Write $T^\dagger(Z)=\bar T(Z^{-1})$. A ternary Legendre pair has constant combined autocorrelation $-2$ at nonzero lags. Summing the correlations gives $|X(1)|^2+|Y(1)|^2=2$. Each term is a nonzero Eisenstein norm since $p\equiv2\bmod3$. Each is therefore 1, giving letter counts $(h-1,h,h)$ up to permutation independently for each word.

Set $D=(X-Y)/(1-\omega)$ and $\kappa=-\omega$. At a changed position $D_j=\kappa^e$ encodes exactly one ordered change. If $e$ is even it has digits $(e,e+1)\bmod3$ in $(X,Y)$, and if $e$ is odd they occur in reverse order. Relabeling both alphabets by a phase and optionally swapping the two words multiplies $D$ by an arbitrary sixth root of unity. Conjugating both words sends $D$ to a unit multiple of $\bar D$. These operations preserve complementarity. Common affine changes of index are also allowed. Choose any ordered pair of the three sites as $0,1$, write the third as $t$, and multiply all coefficients by the inverse of the first one. The template is the lexicographic minimum $(t,a,b)$ over the six orderings and the two choices of coefficient conjugation, with $D=1+\kappa^a Z+\kappa^b Z^t$ in this representative.

The finite balance test tries each deficient letter of $X$. Subtract its three changed digits from the required counts, require all entries nonnegative, and check that the same unchanged counts complete $Y$. This gives 86 templates at 53 and 96 at 59. It permits the two deficient letters to differ. A template identifies changes and their locations; the common letters outside those positions are still unknown.

## A local norm certificate

Let $U=X+Y$. At every primitive $p$th root, the pair equations give
$$
 UU^\dagger=4(p+1)-3DD^\dagger.
$$
Choose a certified prime $q\equiv-1\pmod{3p}$ and work in $R=(\mathbb Z/q^2)[\omega]$. Reduction modulo $q$ is a field since $q\equiv2\bmod3$. Lift a primitive $p$th root from that field to $z\in R$ by raising a representative to the $q^2$th power. This kills the kernel of reduction on units, which has exponent $q$, and preserves the primitive root modulo $q$. The checker also directly verifies $z^p=1$, $z\not\equiv1\bmod q$ and $z\bar z=1$. The geometric sum vanishes because $z-1$ is a unit.

At $Z=z^j$ with $1\le j<p$ the dagger therefore specializes to conjugation in $R$. Define $H=4(p+1)/3-DD^\dagger$. If $H=0\bmod q$, then $U\bar U=0\bmod q$ forces $U=0\bmod q$ in the field. This forces $H=0\bmod q^2$. Each witness in the replay gives a contrary nonzero residue $H\bmod q^2$ at an explicit $j$, independently certifying that its entire template is impossible.

Writing $T(j,e)=\operatorname{Tr}(z^j\kappa^e)$, the required product is
$$
 DD^\dagger=3+T(j,a)+T(tj,b)+T((t-1)j,b-a).
$$
There are 59 certified exclusions at 53 and 54 at 59. The supplied list consists of witness primes, with primality proved by trial division or recursive Pocklington certificates. The proof requires no complete factorization of a cyclotomic integer. A template lacking such a witness has only passed this particular test.

## Eliminating all changes that involve only two letters

Write $J=1+\cdots+Z^{p-1}$ and $T^*=T(Z^{-1})$ for integer masks. The templates under consideration have $a,b\in\{0,3\}$. Rotate the unused letter to digit 0. The two changed digits are now 1 and 2, interchanged between the words. Let $S$ be the binary mask of the three changed positions. Define the signed mask $\delta$ on $S$ to be $+1$ where $X$ has digit 1 and $-1$ where it has digit 2. Because the number of changes is odd and the counts differ by at most one for each letter, the two involved letters exchange deficient status. Thus $\delta(1)=\pm1$. The common digit-0 set $E$ has size $h$. Let $C=J-E-S$, and $F\subseteq C$ be the positions where both words have digit 2. Define $W=C-2F$. The numbers of common 1 and 2 digits are equal because their two-word counts each equal $2h-1$ and each contributes three occurrences on $S$. In particular $|F|=(p-h-3)/2$.

The words are $(3E-J+i\sqrt3(W\pm\delta))/2$. Adding their autocorrelations gives the two integer polynomial identities
$$
 WE^*=EW^*,\qquad
 3EE^*+WW^*+\delta\delta^*=4h+(h-1)J.
$$
For the second equation, $(3E-J)(3E-J)^*=9EE^*+(p-6h)J$ and the target autocorrelation polynomial is $2(p+1)-2J$. In the first equation the terms involving $J$ cancel.

Reducing the first equation modulo two gives $ES^*=SE^*$. The order of 2 modulo $p$ is $p-1$ at 5, 11, 53 and 59 (successive modular powers suffice to verify this), so $\Phi_p$ is irreducible over $\mathbb F_2$. The three-term $S$ is nonzero at 1 and cannot be a multiple of $\Phi_p$ in degree $<p$. Division by $S$ therefore gives a binary symmetric cyclic polynomial $T=E/S$ with $T^*=T$. Since $h$ is even and $S(1)=1$, the central coefficient $T_0=T(1)$ is zero. Every relevant $E$ occurs exactly once in the scan of the $(p-1)/2$ independent bits of $T$. The code uses Gray order, changing $E$ by $S(Z^j+Z^{-j})$ whenever the $j$th symmetric bit is toggled.

For each $E$ of weight $h$ disjoint from $S$, the first equation and the second modulo four give affine binary equations in the unknown mask $F\subseteq C$. At nonzero lag $j$ they read
$$
 [FE^*-EF^*]_j=[ES^*-SE^*]_j/2\pmod2,
$$
$$
 [FC^*+CF^*]_j=
 [3EE^*+CC^*+\delta\delta^*-(h-1)J]_j/2\pmod2 .
$$
An odd numerator is immediately inconsistent. Reversing $j$ yields the same equations modulo two. The solver includes the parity of $|F|$, uses binary Gaussian elimination, enumerates any free variables, checks the exact weight, and checks all nonzero ordered lags in the original alphabet. Each valid pair has combined digit-difference counts $(2h-2,2h,2h)$ at every nonzero lag.

## Norms to two imaginary quadratic fields

Put $K=\mathbb Q(\omega,\zeta_p)$ and write $K^+$ for its maximal real subfield. At $Z=\zeta_p$ the integral polynomial $V=(X+Y-2J)/(1-\omega)$ satisfies $V\bar V=H$. Hence $M=N_{K/\mathbb Q(\omega)}V$ has Eisenstein norm $N=N_{K^+/\mathbb Q}H$, by the two factorizations of the absolute norm of $V$. The same $M$ must meet two residue conditions.

* Modulo 2, $V\equiv D$, so $M\bmod2=\operatorname{Res}(\Phi_p,D)\in\mathbb F_4$.
* Every conjugate $V(\zeta_p^j)$ reduces to $V(1)$ modulo $(1-\zeta_p)$. Its residue field is $\mathbb F_{p^2}$ since $p\equiv2\bmod3$, and the contraction to $\mathbb Z[\omega]$ is $(p)$. With deficient digits $u,v$, each word sums to minus its deficient phase, so
$$
 M\bmod p=\left(\frac{-\omega^u-\omega^v}{1-\omega}\right)^{p-1}.
$$
The checker tries every allowed pair of deficient digits.

Modulo $\lambda=1-\omega$ the coefficient conjugation is trivial. Pairing $j$ with $-j$ in the defining product of $M$ shows that $M\bmod\lambda$ equals the product over $j$ modulo sign of $4(p+1)/3-D(\zeta^j)D(\zeta^{-j})$ in characteristic three, setting $\omega=1$. The positive controls include this additional reduction. All eight exclusions below already follow from 2 and $p$.

The checker computes $N$ by an integer resultant. For a primitive $3p$th root $w$, set $\zeta_p=w^3$ and $\omega=w^p$. Writing $u=w+w^{-1}$, the trace polynomials satisfy $T_0=2,T_1=u,T_{j+1}=uT_j-T_{j-1}$. Dividing $\Phi_{3p}(w)$ by its central power of $w$ expresses the minimal polynomial of $u$ in this basis. Taking its resultant with the trace expression for $H$ gives $N$. The characteristic-three product uses the same construction at order $p$.

For four mixed templates at each length, the certificate supplies explicit Eisenstein integers $a+b\omega$. The replay checks that each $a^2-ab+b^2$ is a proved rational prime using FLINT, that the generators split those primes, and that the product of the primes equals $N$. Unique factorization in the norm-Euclidean Eisenstein ring leaves six units times the products choosing each generator or its conjugate. No resulting $M$ has both residues. The length-53 keys are $(3,1,4),(6,3,2),(7,1,4),(8,1,4)$. The length-59 keys are $(7,1,4),(19,3,2),(25,2,3),(25,3,2)$.

For $(5,3,1)$ at 53, use $L=\mathbb Q(\sqrt{-159})\subset K$: the quadratic subfield of $\mathbb Q(\zeta_{53})$ contains $\sqrt{53}$, and $\mathbb Q(\omega)$ contains $\sqrt{-3}$. Then $N_{K/L}V$ would also have absolute norm $N$. The replay proves $N=65827\cdot(N/65827)$ is a product of distinct primes coprime to $159$. If the principal binary form of discriminant $-159$ represented $N$, the representation would be primitive by square-freeness. Extend the two coprime coordinates to a determinant-one basis to obtain an equivalent form $[N,b,c]$ with $b^2\equiv-159\bmod4N$. The two square roots at each prime give four CRT choices, each with exactly one odd representative modulo $2N$. Reducing the resulting forms gives $[6,3,7],[4,-1,10],[4,1,10],[6,-3,7]$. The reduced principal form is $[1,1,40]$. This rules out the template.

## Verification and scope

From the directory containing this note:

~~~sh
python3 -IB three-changes53.py --selftest --witnesses
# The projected-norm replay additionally needs python-flint.
python3 -IB three-changes53.py --projected-norm
c++ -O3 -std=c++17 -Wall -Wextra -pedantic three-changes53.cpp -o /tmp/three-changes
python3 -IB three-changes53.py --shared-controls /tmp/three-changes
python3 -IB three-changes53.py --shared-sweep /tmp/three-changes
~~~

The first control independently assigns every unchanged digit at lengths 5 and 11. It finds three realizable templates at 5 and none at 11. One length-5 example is the ordered pair `02120`, `11020`. The compiled-solver control compares every pair record for all $t$ and all three two-letter sign choices against direct base-three enumeration at both lengths. It also checks that two disjoint unequal intervals reproduce the counts and the pair records from the complete interval. The certificate output gives the surviving keys. Any search on only part of a Gray interval is explicitly labeled partial.

For each genuine length-5 template, the projected-norm control computes the multiplication determinant of $V$ in the four-element power basis over $\mathbb Z[\omega]$. It checks the determinant against the exact real norm and the residues at 2, $p$ and $1-\omega$.

## Complete two-letter sweep receipts

Each interval starts at Gray index 0 and stops at $2^{(p-1)/2}$, exclusively. “Supports” counts the masks $E$ of the required weight disjoint from all three changes. “Assignments” counts solutions of the affine binary equations before exact weight and ordered-lag verification. All final hit counts are zero. The two lengths had 26 and 29 two-letter templates before the local norm test, which excluded 16 and 14 respectively.

| Length | $t$ | $a$ | $b$ | Masks | Supports | Consistent supports | Assignments |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 53 | 2 | 0 | 3 | 67,108,864 | 2,042,975 | 0 | 0 |
| 53 | 2 | 3 | 0 | 67,108,864 | 2,042,975 | 0 | 0 |
| 53 | 5 | 0 | 3 | 67,108,864 | 554,245 | 0 | 0 |
| 53 | 5 | 3 | 3 | 67,108,864 | 554,245 | 0 | 0 |
| 53 | 6 | 0 | 3 | 67,108,864 | 531,073 | 0 | 0 |
| 53 | 6 | 3 | 0 | 67,108,864 | 531,073 | 0 | 0 |
| 53 | 7 | 3 | 0 | 67,108,864 | 531,073 | 0 | 0 |
| 53 | 7 | 3 | 3 | 67,108,864 | 531,073 | 0 | 0 |
| 53 | 8 | 3 | 0 | 67,108,864 | 528,549 | 0 | 0 |
| 53 | 11 | 3 | 3 | 67,108,864 | 528,549 | 0 | 0 |
| 59 | 2 | 0 | 3 | 536,870,912 | 13,123,110 | 0 | 0 |
| 59 | 2 | 3 | 0 | 536,870,912 | 13,123,110 | 0 | 0 |
| 59 | 3 | 3 | 0 | 536,870,912 | 3,045,995 | 0 | 0 |
| 59 | 3 | 3 | 3 | 536,870,912 | 3,045,995 | 0 | 0 |
| 59 | 4 | 3 | 0 | 536,870,912 | 2,875,748 | 0 | 0 |
| 59 | 5 | 0 | 3 | 536,870,912 | 3,045,995 | 0 | 0 |
| 59 | 5 | 3 | 0 | 536,870,912 | 3,045,995 | 0 | 0 |
| 59 | 7 | 0 | 3 | 536,870,912 | 2,894,037 | 1 | 256 |
| 59 | 7 | 3 | 0 | 536,870,912 | 2,894,037 | 0 | 0 |
| 59 | 7 | 3 | 3 | 536,870,912 | 2,894,037 | 0 | 0 |
| 59 | 9 | 3 | 0 | 536,870,912 | 2,894,037 | 0 | 0 |
| 59 | 19 | 0 | 3 | 536,870,912 | 2,883,669 | 0 | 0 |
| 59 | 19 | 3 | 0 | 536,870,912 | 2,883,669 | 0 | 0 |
| 59 | 25 | 3 | 0 | 536,870,912 | 2,875,748 | 0 | 0 |
| 59 | 25 | 3 | 3 | 536,870,912 | 2,875,748 | 0 | 0 |

At 53 the complete intervals covered 671,088,640 masks and 8,375,830 admissible supports, with 0 consistent supports and 0 modular assignments.

At 59 the complete intervals covered 8,053,063,680 masks and 64,400,930 admissible supports, with 1 consistent supports and 256 modular assignments.

The single consistent length-59 support is the binary mask $289392238194478344$ for the shared digit 0, with bit $j$ representing position $j$. The Python control independently forms the equations using indexed integer sums at all 58 lags, then row-reduces them on the 36 available sites. Their rank is 28. Among the 256 solutions, 10 have weight 12, 118 have weight 16, 118 have weight 20, and 10 have weight 24. The required weight is 18, so every solution fails before testing its original autocorrelation.
