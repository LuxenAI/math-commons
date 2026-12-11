# A biquadratic compatibility test for four-edit spectra

Among the 55 fully factored arithmetic survivors at length 53, nine fail to have a common biquadratic norm generator. At length 59 one of the 14 survivors fails the generator residue test, with sites $(0,2,4,11)$ and phases $0032$. These are ten additional **arithmetic** exclusions. Finite digit searches can cover the same templates. The [input factorizations and two initial quadratic projections](four-frontier-norm.md) are required.

## Three quadratic projections of one element

Put $K=\mathbb Q(\zeta_p,\omega)$, $H=4(p+1)/3-DD^\dagger$ and $V=(X+Y-2J)/(1-\omega)$. At primitive coordinates, $H=V\bar V$. Put $A=1+2\omega=\sqrt{-3}$ and orient $g=\sqrt{(-1)^{(p-1)/2}p}$ by the quadratic Gauss sum over $\zeta_p$. Let $K_0=\mathbb Q(A,g)$ and $\Gamma=N_{K/K_0}V$. Use these square roots for its second imaginary and its real quadratic subfields:

| $p$ | $B$ | $R$ | $c$ in $AB=cR$ |
|---:|---|---|---:|
| 53 | $Ag$ | $g$ | $-3$ |
| 59 | $g$ | $Ag$ | $1$ |

Write $d=B^2$, $D_0=R^2$, and $n=N_{K_0/\mathbb Q}(\Gamma)$. Denote the three relative norms of $\Gamma$ to $\mathbb Q(A),\mathbb Q(B),\mathbb Q(R)$ by $M,\beta,T$. Then $M$ and $\beta$ are precisely the previous quadratic projections and $T=N_{K^+/\mathbb Q(R)}H$. To compute $T=(u+vR)/2$ exactly, multiply $H(\zeta_p^j,\omega)$ over square $j$ and over nonsquare $j$ separately at rational split primes. These products give $T$ and $T'$ in that order because $g$ transforms by the quadratic character. Their sum gives $u$, and their difference divided by the oriented $R$ gives $v$. Each embedding of $H$ lies between zero and $4(p+1)/3$ for these lengths. CRT with signed bound $2(4(p+1)/3)^{(p-1)/2}$ determines both integers. The verifier also checks $u^2-D_0v^2=4n$.

Multiplying the three relative norms counts $\Gamma$ three times and each other conjugate once. Thus
$$
 \Gamma^2=M\beta T/n .
$$
Enumerate the actual Eisenstein integers $M=(m+fA)/2$ passing the previous residue and splitting-degree tests. Enumerate the oriented quadratic integers $\beta=(y+bB)/2$ as in the earlier verifier. For each pair the trace of the proposed square is
$$
 w=\operatorname{Tr}(\Gamma^2)=(myu+cD_0fbv)/(2n).
$$
For each of the four characters of the biquadratic Galois group take the signed sum of the conjugates of $\Gamma$. Its square has diagonal contribution $w$. Its cross terms come from the two conjugates of each of the three relative norms. Consequently the four numbers
$$
 w+2(m+y+u),\quad w+2(m-y-u),\quad
 w+2(-m+y-u),\quad w+2(-m-y+u)
$$
must be integer squares times $1,-3,d,D_0$, respectively. Indeed each signed sum is an algebraic integer in the one-dimensional rational line spanned by $1,A,B,R$, respectively. An integral trace-zero multiple of the square root of a square-free integer is an integer multiple of it.

For all possible signs of the four integer roots, their character decomposition recovers a candidate $4\Gamma=a+b_0A+eB+f_0R$. Test all three relative norms by exact multiplication. To check integrality use $1,\omega,\tau,\omega\tau$ for $\tau=(1+g)/2$. The two quadratic discriminants $-3$ and $g^2$ are coprime, and this product basis has odd discriminant. Any element whose denominator divides four in that basis is integral precisely when all four coefficients are integers. The sign enumeration keeps trace-zero candidates as well.

## The residues of the quartic generator

Since $K_0$ contains $\omega$, its defining norm is the product of $V(\zeta_p^j,\omega)$ over square $j$. Modulo two one has $V=D$. The reduction of $\tau$ is $1+\sum_{j\text{ square}}\zeta_p^j$, by the Gauss-sum formula over the integers. Compute both polynomials in $\mathbb F_4[Z]/\Phi_p$; equality is necessary. Modulo the prime above $p$, use $g=0$, $\tau=1/2$ and $\zeta_p=1$. If $u_X,u_Y$ are the deficient digits of the two words, then
$$
 \Gamma\equiv
 \left(\frac{-\omega^{u_X}-\omega^{u_Y}}{1-\omega}\right)^{(p-1)/2}\pmod{(g)}.
$$
The signs of the integral generator must pass both residues together. The [receipt](four-frontier-quartic.json) records, in order, the counts of Eisenstein candidates, oriented quadratic candidates, distinct integral quartic generators, and generators passing both residues for every fully factored survivor.

~~~sh
python3 -B four-frontier-quartic.py --controls --check
~~~

Python and python-flint are required. The controls independently multiply in the integral product basis for 192 elements over four conductors. The reconstruction recovers each input up to its unavoidable overall sign. Six genuine length-5 pairs also pass the entire calculation. The 46 surviving length-53 templates admit 66 candidate generators altogether; the 13 survivors at length 59 admit 25. A surviving generator supplies a necessary norm condition.
