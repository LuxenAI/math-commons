# Positive integer interpolation excludes the two-prime case

<!-- digest -->
For a further [17-column product](alternate.md) with exactly two distinct prime divisors of $d$, we prove **$W/(A^2V^2)>6.85$**. In particular $B/V>1.099$ and $(B/A)(U/V)>9.67$. The proof fills in missing character axes with integers, allowing nonconstant powers in the interior. This eliminates Case 2 of the quadratic bound and forces the base prime of $V$ to be 1 modulo 4. The final argument excludes every remaining ratio by a negative Pell equation. Thus **any further solution at seventeen columns requires at least three distinct primes in $d$**.
<!-- /digest -->

## What the interpolation must provide

Retain [the notation and Pell obstruction](quadratic.md). Write $k=AB$, $A<B$, $d=UV$, $U>V$, $p=kd$ and $W=(17p+1)/24$. All four factors are pairwise coprime and coprime to 6, and $V>5504$. Choose $P\in\{A,B\}$ and $D\in\{U,V\}$, and set $Q=k/P$, $E=d/D$. For each full prime power $S$ of $P$, use characters $(\tau,\eta)$ of $C_S\times C_D$ represented by roots of unity. On the mixed grid $\tau\ne1$, $\eta\ne1$, the active ordinary transform $F$ and exceptional transform $G$ give algebraic integers

$$
 x=|F|^2/(3Q^2),\qquad y=|G|^2/(48E^2),
 \qquad Q^2x+E^2y=W.
$$

This is the [mixed divisibility calculation](quadratic.md#a-sufficient-condition-for-constant-powers), which uses no width bound for integrality. The same word transforms on the axes satisfy $F(\tau,1)=0$ for $\tau\ne1$ and $G(1,\eta)=0$ for $\eta\ne1$.

We show that if $w=W/(Q^2E^2)\le6.85$ then there are **positive integers** $a,b$ such that
$$
 W=Q^2Da+E^2Pb. \tag{1}
$$
The actual powers need not be constant. If $W/(A^2V^2)\le6.85$ this works in all four blocks. The [four-congruence argument](quadratic.md#four-compatible-congruences) and [Pell contradiction](quadratic.md#two-incompatible-pell-equations) require only (1) for all four choices, proving the stated exclusion. As $W/k^2<5.667$ and $W/(A^2V^2)=(17+1/p)(B/A)(U/V)/24$, the ratio bounds follow.

## 1. An integral matrix for the mixed values

Let $c$ be the least nonnegative residue of $W/Q^2$ modulo $E^2$, and $c'=(W-Q^2c)/E^2$. On the mixed grid,
$$
 H=\frac{x-c}{E^2}=\frac{c'-y}{Q^2}
 \in I=[-c/E^2,\ w-c/E^2].
$$
These values are real algebraic integers by Bézout, since $x-c$ is divisible by $E^2$. Use the convention $H(\tau,\eta)=\sum_{i,j} h_{ij}\tau^i\eta^j$ with $i\bmod S$, $j\bmod D$. We can realize the mixed values by coefficients $h_{ij}\in\mathcal E=\mathbb Z[\omega]$, $\omega=e^{2\pi i/3}$, satisfying $h_{-i,-j}=\overline{h_{ij}}$.

Indeed the polynomial for $(|F|^2-3Q^2c)/(3Q^2 E^2)$ has coefficients in $\mathcal E$ divided by $3Q^2 E^2$, coprime to $SD$. Here $|F|^2$ is represented using the product of the word polynomial with its conjugate reversal, folding positions to the two coordinates. Replace these coefficients $u_{ij}$ by
$$
 h_{ij}=u_{ij}-u_{i0}-u_{0j}+u_{00}.
$$
This preserves the mixed values and the symmetry. By Fourier inversion $SD h_{ij}$ is an algebraic integer, because both character axes cancel in taking this double difference. Coprimality removes the denominator, and $\mathcal E$ is the ring of integers of $\mathbb Q(\omega)$.

Every integral representative of the mixed values satisfies the following congruences in the ring of algebraic integers:
$$
 \begin{aligned}
 c+E^2 H(\tau,1)&\equiv0\pmod D &&(\tau\ne1),\\
 c'-Q^2 H(1,\eta)&\equiv0\pmod S &&(\eta\ne1).
 \end{aligned} \tag{2}
$$
For the first, the integral polynomial $3Q^2(c+E^2H)-|F|^2$ vanishes on the mixed grid. At fixed $\tau\ne1$, summing over the $D$ characters leaves just the value at 1, divisible by $D$ by orthogonality. Use the axis zero of $F$ and cancel the factor $3Q^2$. For the other congruence use $48E^2(c'-Q^2H)-|G|^2$ and the axis zero of $G$.

## 2. Sparse columns of zero sum

Let $h_j$ denote column $j$ of coefficients. The sums of $h_j$ over $i$ for $j\ne0$ are all congruent modulo $S$ by the second congruence of (2). Indeed take an inverse Fourier difference at two nonzero column indices, where the constant $c'$ cancels after summation and $D$ is invertible modulo $S$. Thus for $j\ne0$ we can subtract one fixed nonzero-index column and then subtract a constant vector from each difference to make its sum zero, retaining coefficients in $\mathcal E$. Denote these vectors by $v_j$. Their pairwise differences are unchanged by the reference choice.

Put $N=D-1$ and let $\bar v$ denote the average of these $N$ vectors. With squared norm the sum of squared entry moduli, Parseval gives
$$
 \frac{S}{S-1}\sum_{j\ne0}\|v_j-\bar v\|^2\le \frac{w^2}4\le11.731. \tag{3}
$$
For clarity, at fixed $\tau\ne1$ let $f_j(\tau)$ be the transform of $v_j$ over its $S$ positions. These values differ from the corresponding transforms of $h_j$ by the same constant for every $j\ne0$. The sum of squared deviations of $f_j(\tau)$ over $j\ne0$ equals $1/D$ times the sum of squared deviations of $H(\tau,\eta)$ over $\eta\ne1$. This follows by removing the mean on the nonzero indices, setting the zero index to zero, and using Parseval. Since the latter values lie in an interval of width $w$, their average squared deviation is at most $w^2/4$. Average over $\tau\ne1$ and use that all $v_j$ have sum zero to obtain (3).

Two distinct vectors have squared distance at least 2, since their difference is a nonzero integral vector of sum zero. If a most frequent vector occurs $N-m$ times, summing pairwise squared distances and dividing by $N$ gives
$$
 \sum_{j\ne0}\|v_j-\bar v\|^2\ge
 \frac{N^2-\sum_\nu n_\nu^2}{N}\ge m,
$$
where $n_\nu$ are the multiplicities. Thus $m\le11$. Subtract the most frequent vector from every $v_j$. This majority is unique and conjugate reversal fixes it relative to the other vectors, so the new vectors satisfy $v_{-j}(i)=\overline{v_j(-i)}$. More explicitly, conjugate reversal on the original vectors acts by the indicated reflection plus a common translation from the reference column. Subtracting the unique majority cancels that translation.

Write $J=\sum_{j\ne0}\|v_j\|^2$ for the new vectors. Cauchy–Schwarz on the $m$ nonzero vectors yields
$$
 (1-m/N)J\le\sum_{j\ne0}\|v_j-\bar v\|^2\le11.731.
$$
As $N\ge5504$, $J<12$. It is an even integer by the symmetry and oddness of $D$, so $J\le10$. There are at most four nonzero columns, since each costs at least 2 and they occur in pairs. These operations still represent the mixed grid by integral coefficients if the common reference column is subtracted also from column zero. The other subtractions are constant down individual columns and disappear at nonprincipal $\tau$.

## 3. One integer for the two missing axes

For the resulting representative and $\tau\ne1$, write $n(\tau)=H(\tau,1)$. Its absolute value is less than 17. Indeed, if $\mu_\tau$ is the average of the mixed values at that $\tau$, then
$$
 n(\tau)=\mu_\tau+\frac D{D-1}\sum_{j\ne0} f_j(\tau).
$$
Here the $f_j$ use the new vectors. We have $|\mu_\tau|\le6.85$ and $\sum_{j\ne0}|f_j(\tau)|\le J$ since every nonzero Eisenstein entry has modulus at least 1. The same bounds hold under every embedding.

All these values, even for different $S$ in the same group $P$, are congruent modulo $D$ by (2). Their differences divided by $D$ are algebraic integers with every conjugate of modulus below $34/D<1$, hence zero by the integral norm. The same comparison applies to each Galois conjugate, since the first congruence in (2) has rational integer coefficients. Thus there is a single rational integer $n$.

Replace column zero by $n\mathbf1_{i=0}-\sum_{j\ne0}v_j$. This agrees at all $\tau\ne1$ with the previous column-zero transform because $H(\tau,1)=n$, so all mixed values remain correct. Every nonzero-index column has sum zero. Consequently $H(1,\eta)=H(\tau,1)=n$ everywhere on both axes. Applying (2) for every $S$ gives
$$
 D\mid x_*:=c+E^2n,\qquad P\mid y_*:=c'-Q^2n.
$$
They satisfy $Q^2x_*+E^2y_*=W$. Neither is zero as $24W=17p+1$ is coprime to $p$ and $E,Q$ are nontrivial divisors of $p$.

## 4. Positivity

Suppose one of $x_*,y_*$ is negative. Then $n$ lies strictly outside $I$. Choose the sign of $Z=\pm(H-n)$ so that $Z$ is strictly positive everywhere on the mixed grid. It is zero on both axes. Its coefficients are Hermitian, integral, and have zero sums along every row and column. The nonzero-index columns are $\pm v_j$.

We can use any full prime power $S$ of $P$ here since the integer $n$ is shared by the whole group. Choose $S>5$. Indeed $B>\sqrt k>10^4$. Also $A\ge V/3>5$ in Case 1 of [the quadratic bound](alternate.md#a-quadratic-bound-when-d-has-two-prime-divisors), while in Case 2 we have $d<28A^2$ and $d\ge8k-1$, so again $A>5$. A product of distinct full prime powers coprime to 6 can exceed 5 only if some full prime power exceeds 5. This permits a base of 5 with exponent at least two.

**Two pairs of nonzero columns, $J=10$.** The two pairs cost 4 and 6, respectively. Each column thus contains two or three units: a single entry of norm 3 cannot have sum zero, and norm 2 is impossible. Let $g$ be the coefficient of $Z$ at $(0,0)$, equivalently its full-grid mean. It is a positive integer at most 4 by the zero sum of row zero. Write $J_0$ for the squared norm of column zero excluding the origin. Then $J_0\ge g$ by the triangle inequality and integrality, and $J_0\ge2$ by conjugate symmetry.

Put $\lambda=SD/((S-1)(D-1))\in[1,1.251]$. The axes vanish, so the mean on the mixed grid is $\lambda g$. By Parseval the mixed-grid variance is
$$
 \lambda\big(10+J_0-(\lambda-1)g^2\big)
 \ge\lambda\big(10+\max(2,g)-(\lambda-1)g^2\big)\ge12.
$$
The last inequality follows by checking $g=1,2,3,4$ at $\lambda=1$ and $1.251$, since the quadratic is concave. This exceeds $w^2/4$.

**Two pairs of nonzero columns, $J=8$.** Each column consists of two opposite units. In the two representative columns the absolute transforms at $\tau$ have the form $|1-\tau^a|$ and $|1-\tau^b|$ with $a,b$ nonzero modulo $S$. Together $a,b$ generate $C_S$. Otherwise some $\tau\ne1$ annihilates both, forcing $Z(\tau,\eta)=Z(\tau,1)=0$ for all $\eta$.

We claim that some nonprincipal $\tau$ satisfies
$$
 |1-\tau^a|^2+|1-\tau^b|^2\ge6.
$$
If $a=\pm b$, take $\tau^a$ closest to $-1$ and use $S\ge7$. Otherwise take the simple graph on $C_S$ joining vertices whose difference is $\pm a$ or $\pm b$. Its adjacency eigenvalues are $2\Re(\tau^a+\tau^b)$, so we need one at most $-2$. If the four neighbors of 0 have no edges among them, the vector taking value $-2$ at 0, 1 on these neighbors and 0 elsewhere has Rayleigh quotient $-2$. If there is an edge, then $a=\pm2b$ or $b=\pm2a$, since $3\nmid S$. Renaming gives $a=\pm2b$ with $b$ a generator. Choose $\tau^b$ with argument in $[\pi/2,2\pi/3]$. Such a root exists for $S=7,11$ directly and for $S\ge12$ by the grid spacing. These exhaust $S>5$ coprime to 6. For $x=\Re(\tau^b)\in[-1/2,0]$ the eigenvalue $4x^2+2x-2$ is at most $-2$. This proves the claim, avoiding the order-five graph where it can fail.

For this fixed $\tau$, the variance over all $D$ characters in the second coordinate is at least 12 by Parseval. The omitted value at $\eta=1$ differs from the mean by at most 8, the sum of the four absolute column transforms. Removing it leaves variance at least
$$
 \frac D{D-1}\left(12-\frac{64}{D-1}\right)>11.98,
$$
again impossible since $w^2/4\le11.731$.

**One pair of nonzero columns.** Write the pair indices as $j,-j$. The index $j$ is coprime to $D$, since otherwise some $\eta\ne1$ has $\eta^j=1$, forcing $Z(\tau,\eta)=Z(\tau,1)=0$. At fixed nonprincipal $\tau$, the mixed values therefore consist of a constant plus $2\Re(f_j(\tau)\eta^j)$ up to sign. The available phases are the $D$-th roots except 1. Some are within $2\pi/D$ of each desired extremum. Hence the width is at least $4|f_j(\tau)|\cos(2\pi/D)$.

If $\|v_j\|^2\ge3$, some such $\tau$ has $|f_j(\tau)|\ge\sqrt3$ by Parseval and the zero sum. Otherwise $v_j$ consists of two opposite units, so the absolute transform is $|1-\tau^h|$ for a nonzero index difference $h$. As $\tau$ varies, $\tau^h$ ranges over a group of odd order at least 5, so some absolute value is at least $2\cos(\pi/10)>\sqrt3$. In either case the width exceeds $6.85$.

With no nonzero columns, $H$ equals $n$ identically. This also contradicts the supposition. We conclude that both interpolated powers are positive, proving (1).

## 5. Consequences for the two assignment groups

The preceding proof forces $W/(A^2V^2)>6.85$. To check the numerical implications explicitly,
$$
 \frac BV>\sqrt{6.85/5.667}>1.099,\qquad
 \frac BA\frac UV>\frac{24\cdot6.85}{17+10^{-8}}>9.67.
$$

In Case 2, where $A<V/3$, the [refined bound](alternate.md#a-restriction-for-a-smaller-prime-congruent-to-three-modulo-four) gives $d<26A^2$ for $e=-1$ and $2d<26.002 A^2$ for $e=1$. That part of the proof only uses $A<V/3$, independent of the residue of the base prime of $V$. Hence
$$
 \frac BA=\frac{d-e}{8A^2}<3.251,\qquad
 \frac UV=\frac d{V^2}<26/9,
$$
since $A>5$ and in fact $A^2>d/28>(8\cdot10^8-1)/28$. Their product is less than $3.251\cdot26/9<9.4$, a contradiction.

In Case 1, $A\ge V/3$ and $B/V>1.099$ imply $U/V=8AB/V^2+e/V^2>8\cdot1.099/3-1/5504^2>26/9$. The [same ratio restriction](alternate.md#a-restriction-for-a-smaller-prime-congruent-to-three-modulo-four) therefore rules out a base prime of $V$ congruent to 3 modulo 4.

## 6. Reducing the sign and obtaining a square

Suppose $d=UV$ has exactly two distinct primes, with $U>V$ their full powers. Use $p=kd$, $d=8k+e$, $e=\pm1$, $k=AB$ with $A<B$ the two assignment groups from [the quadratic bound](alternate.md#a-quadratic-bound-when-d-has-two-prime-divisors). These four factors are pairwise coprime, odd and prime to 3. We have $k\equiv-e\pmod{24}$, $V>5504$ and $k<3.3V^2$. Put
$$
 w=U/V,\qquad \tau=k/V^2=(w-e/V^2)/8,\qquad
 L=34p+2,\qquad W=L/48.
$$

By Section 5 only Case 1 remains, with $w>26/9$. In particular $0.36<\tau<3.3$. The two mixed-block equations from that case give positive integers $a,a',b,c$ with
$$
 W=B^2Va+U^2Ab=A^2Va'+U^2Bc.
$$
The integer $j=(V^2-24(Ab+Bc))/k$ satisfies $j\equiv-e\pmod{24}$ and $-3.3/\tau<j<1/\tau$. Hence $j=-e$. Thus
$$
 V^2+ek=24(Ab+Bc),\qquad V\mid Ab-Bc. \tag{4}
$$
The divisibility follows by subtracting the mixed-block equations. Adding them after multiplication by 24 and reducing modulo $V$ gives $2\equiv ekU^2\pmod V$, so $U^2\equiv-16\pmod V$ by $8k\equiv-e\pmod V$.

Set $t=(Ab-Bc)/V$. By (4),
$$
 48Ab=V(V+24t)+ek,\qquad 48Bc=V(V-24t)+ek,
$$
so the numbers $m_1=(V+24t)/A$ and $m_2=(V-24t)/B$ are integers. Their product satisfies
$$
 m_1m_2=\frac{V^2-(24t)^2}{k}\equiv-e\pmod{24}.
$$
Since $|24t|<(1+e\tau)V$ by positivity in (4), we obtain
$$
 -2e-\tau<m_1m_2\le 1/\tau.
$$
Only $m_1m_2=-e$ fits these bounds and the residue. Consequently
$$
 (24t)^2=V^2+ek,\qquad
 2b=tm_1,\qquad 2c=-tm_2.
$$
Indeed substitute the square identity into the equations for $48Ab,48Bc$. Positivity forces $m_1,m_2$ to have opposite signs, so **$e=1$**. Write $z=24|t|$. We have
$$
 z^2=V^2+k,\qquad d=8k+1. \tag{5}
$$

## 7. The exceptional powers use a single value

As in [the collective bound](alternate.md#a-collective-bound-for-each-split), each full prime power $S$ of $k$ gives positive integers $x,y$ with
$$
 3U^2x+3V^2y=L,\qquad S\mid \Delta:=3x-V^2.
$$
The possible $\Delta$ lie in $(-V^2,3.3V^2)$ in one class modulo $3V^2$. Also $\Delta\equiv-1\pmod3$. Since $U^2 \Delta\equiv L\equiv2\pmod V$ and $kU^2\equiv2\pmod V$, we can write $\Delta=k+Vh$ with $3\mid h$.

Suppose two values occur, and choose $\Delta$ to be the smaller one. They are $\Delta,\Delta+3V^2$, so $-1<\Delta/V^2<0.3$. Each $S$ divides one of them. Coprimality yields $k\mid h(h+3V)$, so $n=h(h+3V)/k$ is an integer multiple of 9. Set $r=-h/V=\tau-\Delta/V^2$. Then $0<r<\tau+1$, and
$$
 n=r(r-3)/\tau\ge-9/(4\tau)>-9.
$$
If $r\le3$ we have $n\le0$. If $r>3$ then $n<(\tau+1)(\tau-2)/\tau<3.3$. Hence $n=0$, so $h=0$ or $h=-3V$. One of $\Delta,\Delta+3V^2$ then equals $k$ and the other equals $k\pm3V^2$. The latter is coprime to $k$, so no full prime power $S$ of $k$ can use it, contradicting the assumption that both values occur.

There is therefore just one value $\Delta$, necessarily divisible by $k$. Now $k\mid h$ while $|h|<6.6V<k$ by the bounds on $\tau,V$. Thus $h=0$. In particular
$$
 3x=V^2+k,\qquad 3y=U^2+m k
$$
for some integer $m$. The second relation follows by reducing the energy identity modulo $k$, using $d^2\equiv1\pmod k$.

## 8. The Pell obstruction

Substitution gives $L=2d^2+k(U^2+mV^2)$, or
$$
 U^2+mV^2=18d-16.
$$
As $k\equiv-1\pmod{24}$, $3y=U^2+mk$ implies $m\equiv1\pmod3$. Also $d\equiv9\pmod{16}$ so $U^2\equiv V^2\pmod{16}$, both 1 or both 9. The displayed equation gives $m\equiv1\pmod{16}$, hence $m\equiv1\pmod{48}$. Since $26/9<w<26.401$,
$$
 -223<m=18w-w^2-16/V^2\le81.
$$
The possibilities are $-191,-143,-95,-47,1,49$. Completing the square yields
$$
 X^2-N V^2=-1,\qquad X=(U-9V)/4,\qquad
 N=(81-m)/16\in\{17,14,11,8,5,2\}.
$$
Here $X$ is integral since $16\mid(U-9V)^2$. Coefficients $14,11,8$ fail modulo $7,11,4$ respectively. Also
$$
 8k=UV-1=(X+2V)^2+(5-N)V^2.
$$
For $N=5$ this makes $8k$ a square, impossible since $k$ is odd. For $N=2$ it gives a square congruent to 5 modulo 8. We are left with $X^2-17V^2=-1$. Then $X>0$, since a negative $X$ would give $U=4X+9V<V$ for $V>1$.

Every positive solution of this last Pell equation has $X\equiv4\pmod8$, $V\equiv1\pmod8$. To verify this, for $V\ge9$ multiply $X+V\sqrt{17}$ by $33-8\sqrt{17}$, of norm 1. The new solution has
$$
 X'=33X-136V>0,\qquad 0<V'=33V-8X<V.
$$
The first inequality follows from $17V^2>1089$ by squaring, and the others from $4<X/V<33/8$. The transformation preserves both residues modulo 8. Checking $1\le V\le8$ leaves only $(X,V)=(4,1)$.

Finally, (5) gives
$$
 8z^2=8V^2+UV-1=X(X+4V).
$$
Set $X=4h$ with $h$ odd. Then $z^2=2h(h+V)$ and $\gcd(h,h+V)=1$ by the Pell equation. The positive odd factor $h$ must be a square, so $h\equiv1\pmod8$. Since $V\equiv1\pmod8$ as well, this gives $z^2\equiv4\pmod8$, contradicting $24\mid z$.

This excludes exactly two distinct prime divisors of $d$. The [prime-power case](projection.md#infinite-exclusions) was already excluded for any further solution.
