# Seventeen columns is the sharp upper bound

<!-- digest -->
In the [product model with arbitrary exceptional columns](mixed-analytic.md), **$q\le17$ for all coprime $p,q\ge2$**. The length-119 example attains the bound. We eliminate the two possible large weight patterns using symbol counts and shifts $(0,t)$. This does not classify the pairs at $q\le17$ or constrain words outside the model.
<!-- /digest -->

Use the notation and the [six weight patterns](mixed-analytic.md#2-opposite-positions-give-six-weight-patterns) of the mixed-shift argument. Suppose $q>17$. We have $19\le q\le41$ and $3\nmid pq$. Also $p\ge8$, since for $q>p+2$ we already know $q\le2p+3$. The inequality of [Section 3](mixed-analytic.md#3-a-dimension-bound-independent-of-the-rows) in its pattern-specific form reads

$$
 R=q-1\le\sqrt{(|r_1|^2+|r_2|^2)(2q-1)}-\min w_1-\min w_2.
$$

All patterns of squared norm at most 4 give $R\le2\sqrt{2q-1}+3$, impossible for $q\ge19$. The norm-eight pattern gives $R\le\sqrt{8(2q-1)}+2$, impossible for $q\ge22$. Each inequality fails at the stated endpoint and the right side grows more slowly thereafter.

## Necessary counts and the shift equation

For a triple of symbol counts $(a,b,c)$ of total $R$ set

$$
 E(a,b,c)=a^2+b^2+c^2-ab-bc-ca+1-R+3\min(a,b,c).
$$

This is the minimum of $|a+b\omega+c\omega^2+z|^2$ over cube roots $z$, by direct expansion. The two $E$ values must sum to less than $2q$ by the same horizontal-position average as above. The finite count checks below are reproduced by `python3 -IB column_counts.py` using [integer arithmetic](column_counts.py). They enumerate only count triples.

Define $U_i=\sum_x\alpha_i(x)\overline{\gamma_i(x)}$ and $T_i(a)=2\Re(\omega^a U_i)$. Thus $T_i(a)=3e_i(a)-p$ where $e_i(a)$ counts ratios $\alpha_i(x)/\gamma_i(x)=\omega^{-a}$. At any nonzero $t$,

$$
 p\big(C_{\beta_1}(t)+C_{\beta_2}(t)\big)
 +\sum_i\left(U_i\beta_i(-t)+\overline{U_i\beta_i(t)}\right)=-2. \tag{1}
$$

An equal opposite pair with label $a$ contributes $T_i(a)$ to the second sum. For an unequal pair missing label $a$, write $\beta_i(-t)=\omega^{a+\epsilon}$ and $\beta_i(t)=\omega^{a-\epsilon}$ with $\epsilon=\pm1$. Its contribution is $\omega^\epsilon T_i(a)$. All congruences below follow from (1) in $\mathbb Z[\omega]$ modulo the integer $p$. In particular both ordinary integer coefficients in the basis $1,\omega$ must agree modulo $p$.

## 1. The norm-sixteen pattern

Rotate the two $\beta_i$ independently, compensating in $\alpha_i$, to place the first component's weight 0 and the second component's weight $-2$ on symbol 1. Conjugate both words if needed so first-component weight 3 is on $\omega$. Let $N$ denote the $n$ positions with $\beta_2=1$. At these positions $\beta_1=\omega$. Elsewhere off zero, $\beta_2$ is $\omega$ or $\omega^2$ and is even, while $\beta_1$ equals 1 on an even set $D$ or takes opposite values $\omega,\omega^2$ on $u$ unequal opposite pairs.

The loop `first_shape` uses counts $(u,R-n-2u,u+n)$ and $(n,v,R-n-v)$, with $0\le n\le R$, $0\le 2u\le R-n$, $0\le v\le R-n$, requiring at most $R\bmod2$ odd entries in the second triple. After the $E$ check, all five numbers $n,u,v,R-n-v,|D|=R-n-2u$ are positive. The entire list with $n<3$ is

| $q$ | $(n,u,v)$ |
|---|---|
| 19 | $(2,u,8)$ for $u=4,5,6$ |
| 20 | $(2,5,v)$ for $7\le v\le10$ and $(2,6,v)$ for $v=8,9$ |

**Determining the exceptional ratios.** Choose a mixed pair with $\beta_1(t)=\omega$, $\beta_1(-t)=\omega^2$. The second correlation is real because $\beta_2$ is even. Taking imaginary parts of (1) gives

$$
 c:=T_1(0)/p=2\Im C_{\beta_1}(t)/\sqrt3\in\mathbb Z.
$$

For a sum of cube roots the right-hand integer is the difference of the two nonreal symbol counts, hence is congruent modulo 3 to the exponent of their product, including multiplicities. For this correlation the product over $y\ne0,-t$ telescopes to $\beta_1(t)/\beta_1(-t)=\omega^{-1}$. Consequently $c\equiv-1\pmod3$, and $-1\le c\le2$ gives $c=-1$ or 2.

Everywhere outside $N$ and zero the first component's contribution to the second sum in (1) is a cube root times $cp$. Both secondary symbols of $\beta_2$ occur there, so $T_2(1)\equiv T_2(2)\equiv-2\pmod p$. Thus $e_2(1)=e_2(2)=e$, since both counts solve $3e\equiv-2\pmod p$ and neither endpoint $0,p$ works. With $2e\le p$ and $p>4$ this gives $3e=p-2$. In particular $p\equiv2\pmod3$, $q\equiv1\pmod3$ and $U_2=2$. This already eliminates $q=20$.

On $N$ we now obtain $T_1(1)+4\equiv-2\pmod p$, so $e_1(1)=p-2$. This excludes $c=2$, which would require all ratios to be 1. Thus $c=-1$ and $e_1(0)=0$. It follows that $\gamma_1=\omega\alpha_1$ except on a two-element set $H$, where $\gamma_1=\omega^2\alpha_1$.

**The case $n\ge3$.** Write $a_1=\sum_x\alpha_1(x)$, $K=\sum_{x\in H}\alpha_1(x)$, and $S_1$ for the sum of the first whole word. We have

$$
 S_1=a_1(b_1+\omega)-i\sqrt3 K,\qquad
 b_1=|D|-u+n\omega.
$$

The [unit sum calculation](../beyond/rigidity.md#1-two-possible-aspect-ratios) gives $|S_1|=1$. Since $|b_1+\omega|\ge(n+1)\sqrt3/2\ge2\sqrt3$, we get $|a_1|\le(1+2\sqrt3)/(2\sqrt3)<\sqrt2$. Its norm is a positive integer, and reduction modulo $1-\omega$ gives $a_1\equiv p\equiv-1$. Hence $a_1=-\zeta$ for a cube root $\zeta$. But

$$
 \frac{2}{\sqrt3}\Im(S_1/\zeta)
 =-(n+1)-2\Re(K/\zeta)\le-(n+1)+2\le-2,
$$

impossible for a complex number of modulus one.

**The remaining prime $q=19$.** Let $E_0=\Re\beta_1=(3\mathbf1_D-\mathbf1_{t\ne0})/2$ and let $O$ be the odd part of $\Im\beta_1$. Then $O$ is nonzero because $u>0$. For equal opposite symbols the imaginary part of (1) gives $\Im C_{\beta_1}(t)=0$, and for unequal symbols it gives $\Im C_{\beta_1}(t)=cO(t)=-O(t)$. This holds at zero as well. Expanding the correlation, the even part of $\Im\beta_1$ cancels, so with ordinary cyclic convolution $*$ we have

$$
 -O=\Im C_{\beta_1}=-2E_0*O=-3\mathbf1_D*O-O.
$$

Thus $\mathbf1_D*O=0$. At prime length 19 the transform of $\mathbf1_D$ cannot vanish at a nontrivial frequency. Otherwise its polynomial of degree at most 18 would be a multiple of $1+z+\cdots+z^{18}$, by irreducibility of the prime cyclotomic polynomial, whereas $D$ is nonempty and omits zero. The transform of $O$ therefore vanishes off zero, and also at zero by oddness, a contradiction.

## 2. The norm-eight pattern

Here $q=19$ or 20. Rotate each component so its high weight 2 is on symbol 1. The other two weights are $-1$. Each equal opposite pair has exactly one high component at each position. If the opposite symbols differ, they differ in both components, each missing a low label. The signs $\epsilon$ must be opposite by the imaginary part of [the original representation](mixed-analytic.md#2-opposite-positions-give-six-weight-patterns). To justify using that representation after completing a basis, the two labels in any such pair already had weights $-1,-1$ before completion, as forced by the opposite-pair equations.

Each unequal opposite pair contains one high symbol in each component, so the two high counts sum to $R$. Exchanging components and sorting the low counts for reporting gives triples $(h,x,R-h-x)$ and $(R-h,y,h-y)$ with $2h\le R$, $2x\le R-h$, $2y\le h$. The complete list after the $E$ test in `second_shape` is

| $q$ | $(h,x,y)$ |
|---|---|
| 19 | $(9,3,4),(9,4,3),(9,4,4)$ |
| 20 | $(9,4,4),(9,5,4)$ |

In particular all low symbols occur at least three times, and the total numbers of low symbols in the components differ by at most one.

For a low label $a$ let $d_i(a)=T_i(a)-2$ modulo $p$, and put $t_i=d_i(1)+d_i(2)$. Then $T_i(0)\equiv-4-t_i$. Equation (1) has two consequences.

* If the pair is unequal and the missing labels are $a,b$, then $d_1(a)=d_2(b)=0$ modulo $p$. Indeed the contributions are $\omega T_1(a)+\omega^2T_2(b)$ or the reverse, and $-2=2\omega+2\omega^2$ forces both coefficients to be $+2$ modulo $p$.
* When a low label $a$ occurs in an equal pair in component $i$, the other component is high, so $d_i(a)=t_{3-i}$ modulo $p$.

These constraints force all $d_i(a)=0$. If there are no unequal pairs, $t_1=2t_2$ and $t_2=2t_1$, giving zero since $3\nmid p$. Otherwise each component has at least one low label with $d=0$ from a missing label. If one component has no low symbol at equal pairs, the other has at most one such occurrence since unequal pairs use one low per component. Then both low symbols in each component occur in unequal pairs, so both are also missing labels in some unequal pairs.

In the remaining case each component has a low occurrence at an equal pair. If $t_i\ne0$ then only one low label in that component can be a missing label. That label cannot occur in an unequal pair, because the other low label would then be missing. It occurs at an equal pair, giving $t_{3-i}=0$. Both low residues in component $3-i$ are consequently zero, as at least one is already zero. Its low occurrence at an equal pair gives $t_i=0$, a contradiction. This proves the assertion.

Thus $3e_i(a)\equiv2\pmod p$ for both low labels, with equal counts at most $p/2$. This forces $3e_i(a)=p+2$, so $p\equiv1\pmod3$, excluding $q=19$. Also $U_i=-2$ in both components. Their contributions in (1) now sum to $-2$ exactly, both at equal pairs ($-4+2$) and at unequal pairs ($2\omega+2\omega^2$). Therefore $C_{\beta_1}+C_{\beta_2}=0$ off zero. Summing over all shifts gives $|b_1|^2+|b_2|^2=2R=38$. The two count profiles at $q=20$ instead give 50 and 47, respectively. This final contradiction proves the bound. The [length-119 construction](../beyond/README.md) shows that equality is attained.

## 3. The two punctured factors at equality

At $q=17$ we have $p\equiv1\pmod3$ and $p\ge7$ by the same horizontal bound. The smaller four weight patterns still fail since $16>2\sqrt{33}+3$. For norm sixteen, the count test at $R=16$ still gives positive $n,u,v,16-n-v,|D|$. The derivation of $p\equiv2\pmod3$ from (1) excludes this pattern.

For norm eight the count triples $(h,x,y)$ returned by `second_shape(16)` are

* $(7,3,3),(7,4,2),(7,4,3)$,
* $(8,x,y)$ with $x,y\in\{2,3,4\}$ except $(x,y)=(2,2)$.

In each case the minimum low count in the component with more low positions strictly exceeds the difference in the numbers of low positions. Thus if one component has no low symbol at equal pairs, both low symbols in the other still occur at unequal pairs. The same residue proof applies and gives $U_i=-2$ and $|b_1|^2+|b_2|^2=32$. For high count $h_i$ the real part of $b_i$ is $(3h_i-16)/2$, and $h_1+h_2=16$. The real parts sum to 8, so equality in the sum-of-squares bound forces $b_1=b_2=4$. The two triples are both $(8,4,4)$.

**Exact factor check.** The functions `edge_pairs` and `check_edge` in [the replay](column_counts.py) complete this small search. Encode powers of $\omega$ by their exponents at the sixteen nonzero positions. Choose the first set of eight high positions lexicographically least under multiplication by units modulo 17, applying the same decimation to both factors. This preserves all equations and puts 1 in the first high set. Choose any four of its remaining eight positions for exponent 1 and the rest for exponent 2. At each opposite pair with first exponents $(a,b)$:

* If $a=b=0$, the second pair is $(1,1)$ or $(2,2)$. If $a=b\ne0$, it is $(0,0)$.
* If $a\ne b$, exactly one must be zero. Exactly one of the second pair $(u,v)$ is also zero. The opposite signs of the missing-label terms require $a-b+u-v\equiv0\pmod3$.

These choices force eight high positions also in the second factor. Retain four occurrences of exponent 1 there, and check the sum of correlations at shifts 1 through 8 in the integral basis $1,\omega$. Conjugate reversal supplies the other shifts.

There are exactly four survivors after fixing the first high set. With $H=\langle2\rangle$ modulo 17, the first factor is 1 on $H$ and alternates $\omega,\omega^2$ under doubling on $3H$. The second is 1 on $3H$ and alternates on $H$. Either starting orientation is possible on each cycle. Releasing the high set gives eight ordered pairs. Each factor has zero correlation at every nonzero shift, checked individually in the replay and also in [the doubling argument](product119.md#column-factors).

In particular $V$ has dimension four. Both factors are even. Their real parts are independent constants on the two cycles with value vectors $(1,-1/2)$ and $(-1/2,1)$. Their imaginary parts alternate on disjoint cycles and are independent of these constants. Hence the two factors and their conjugates are linearly independent over $\mathbb C$. In the mixed-shift equations all terms with $C_{\beta_i}(t)$ vanish for $t\ne0$. The remaining expansion of $-2$ in these four functions is unique and has the same coefficients as at $s=0$. Therefore for every horizontal shift $s$,

$$
 \sum_x\alpha_i(x)\overline{\gamma_i(x+s)}=-2\quad(i=1,2).
$$

This determines the punctured factors at the upper bound. The horizontal rows and exceptional columns still have to satisfy their own equations.
