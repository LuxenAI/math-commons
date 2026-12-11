# A projection test for every row count at seventeen columns

<!-- digest -->
In the [product model](short-columns.md#3-the-two-punctured-factors-at-equality), a second row count at 17 columns would have to **exceed 80 quadrillion**. Both coprime factors of the row count would each need at least two different prime divisors. The proof combines a general compression argument with a [finite integer replay](projection.py). This says nothing about pairs that lack the factorization.
<!-- /digest -->

## Setup

Use [the row-sum and character restrictions](saturation.md). The row count is
$p=u(8u+1)=kd$, where $k=|u|$, $d=8k+e$, $e=\mathrm{sign}(u)$, and $u\equiv-1\pmod{24}$. The known example has $u=-1$. Otherwise $k\ge23$, $p\equiv7\pmod{24}$, and $p$ is coprime to 6 and 17. Put $L=2(17p+1)$. The four horizontal transforms obey
$$
 X_iY_i=0,\qquad 16(X_1+X_2)+Y_1+Y_2=L
$$
at all nonprincipal characters. Here $X_i=|\widehat\alpha_i|^2$ for the ordinary row factors, $Y_i=|\widehat\gamma_i|^2$ for the exceptional columns. Their sums have absolute values $2k,d$, respectively.

Write $S=s^a$ and $R=r^b$ for **full** prime powers in $k,d$, respectively. On orders $s^j$, only the two exceptional columns are active. On orders $r^h$, only the two ordinary rows are active. At every mixed order $s^j r^h$ with $j,h\ge1$, one ordinary row and the opposite exceptional column are active.

### One choice for every mixed block

For fixed $S,R$ the assignment cannot change with either exponent. For example if the two exceptional columns vanished at different levels of $r$ with $s^j$ fixed, reduce both equations modulo a prime over $r$. All $r$-power roots become 1, so both transforms at order $s^j$ vanish there. Their powers sum to $L\equiv2\pmod r$, impossible. Interchange $s,r$ and use the two ordinary rows to fix the other exponent.

For each $S$, put $R$ into factor $D_i$ if $\gamma_i$ vanishes throughout the mixed block. Thus $D_1D_2=d$. For each $R$ put $S$ into factor $K_i$ if $\alpha_i$ vanishes on the block, so $K_1K_2=k$. The two choices are opposite. The factors in either split are coprime.

Fold $\gamma_i$ to length $S$ by summing symbols in each residue class. Every coefficient is divisible in $E=\mathbb Z[\omega]$ by $D_i$. Indeed, at a nonprincipal $S$-th root $z$, for each assigned $R$ the polynomial $\gamma_i(zT)$ vanishes at every nonidentity $R$-th root of unity. It is divisible by the monic $1+T+\cdots+T^{R-1}$ over the algebraic integers. Setting $T=1$ gives divisibility by $R$. At the principal character the sum has absolute value $d$ and is a signed integer. Fourier inversion, $\gcd(S,D_i)=1$ and $E$ being the ring of integers of its field give the coefficient claim. The identical proof for $\alpha_i$ at length $R$ gives divisibility by $K_i$.

No folded coefficient vanishes. Each is a sum of $p/S$ or $p/R$ cube roots and the number of terms is coprime to three. The coefficients after division by the indicated factor are all congruent to one another modulo $1-\omega$.

## Infinite exclusions

If $D_i=d$, Parseval and the preceding divisibility give
$$
  S^2 \le 1+(S-1)L/d^2 < 1+4.3(S-1),
$$
impossible for $S\ge5$. Here the principal transform after division has absolute value one and every divided coefficient has squared modulus at least one. Thus **every split of $d$ is nontrivial**.

If $K_i=k$ then similarly
$$
 R^2\le 4+(R-1)L/(16k^2)<4+18(R-1),
$$
so $R\le17$. If $k$ were a prime power this would hold for every $R$. Since $2,3,17$ are excluded, $d$ would divide $5\cdot7\cdot11\cdot13$. Checking its divisors against $d=8k\pm1$ and $kd\equiv7\pmod{24}$ gives only $(k,d)=(1,7)$. This check is in `control()`. Thus **each of $k,d$ has at least two distinct prime divisors** for any further solution. The [two-by-two argument](composite.md) goes one step further.

## A common variance bound

Both types of fold have the following data. The entries $U,V$ are the divisors for the first and second components, respectively. The absolute value of the first **divided** sum is $A$. The original squared magnitudes at nonprincipal frequencies of the fold are $P_1,P_2$.

| Fold length $n$ | $(U,V)$ | $A$ | $(P_1,P_2)$ | $B=(P_1+P_2)/3$ |
|---|---|---|---|---|
| $S$ | $(D_1,D_2)$ | $V$ | $(Y_1,Y_2)$ | $L/3$ |
| $R$ | $(K_1,K_2)$ | $2V$ | $(X_1,X_2)$ | $L/48$ |

Both values of $B$ are integers. Let $C_i(h)$ be the periodic autocorrelation of the divided fold, with Fourier convention giving power at the corresponding frequency. Define
$$H_i(h)=(C_i(h)-C_i(0))/3.$$
This lies in $E$. Indeed write every entry as $a+(1-\omega)b_j$ with a fixed $a$. Only the product terms with factor $|1-\omega|^2=3$ vary with the shift. Thus $H_i(0)=0$ and off the principal frequency its transform is $P_i/(3U_i^2)$, where $U_1=U,U_2=V$. It follows that
$$ U^2 H_1(h)+V^2 H_2(h)=-B\quad(h\ne0). $$
The left side vanishes at zero and has transform $B$ at every nonprincipal frequency, proving the identity by inversion.

Let $c$ be the least nonnegative residue of $B/U^2$ modulo $V^2$, or zero when $V=1$. Put $t_0=0$ and $t_h=(H_1(h)+c)/V^2$ for $h\ne0$. These coefficients lie in $E$ and $t_{-h}=\overline{t_h}$. Their sum $M$ is an ordinary integer. Summing $H_1$ and using $\sum_h C_1(h)=A^2$ gives
$$ 3V^2 M\equiv A^2-3c\pmod n. \tag{1} $$
The nonprincipal transform values $T_j$ of $t$ are real and satisfy
$$
 T_j=\frac{P_1(j)/(3U^2)-c}{V^2}\in [a,b],
 \qquad a=-c/V^2,\qquad b=a+B/(UV)^2.
$$
Their mean is $\mu=-M/N$ with $N=n-1$ since $t_0=0$. Set $z=M\bmod N$ in $[0,N-1]$. Then
$$
 \frac{z(N-z)}N
 \le \sum_{h\ne0}|t_h-M/N|^2
 =\frac{1}{n}\sum_{j\ne0}(T_j-\mu)^2
 \le \frac Nn(b-\mu)(\mu-a). \tag{2}
$$

For the first inequality subtract $\lfloor M/N\rfloor$ from each of the $N$ coefficients and use $|w|^2\ge\Re w$ for $w\in E$. The new sum is $z$. The equality is Parseval after subtracting the off-zero mean, and the last inequality follows by summing $(b-T_j)(T_j-a)\ge0$.

### Consequences

* At $S$, the interval width is $L/(3d^2)<1.45$, so the right side of (2) is less than $1.45^2/4<0.53$. A nonzero $z$ gives at least $(N-1)/N\ge3/4$. Thus $M/N$ is an integer and every off-zero coefficient equals it, since any nonzero squared deviation is at least one. All nonprincipal powers in each component are therefore constant across **all** levels of $S$. Write them as $3U^2 x$, $3V^2 y$ with positive integers $x,y$. By (1) and the same argument for the other component,
$$ U^2 x+V^2 y=L/3,\qquad 3x\equiv V^2\pmod S,\qquad 3y\equiv U^2\pmod S. $$
Parseval separately gives $S^2\le V^2+3(S-1)x$ and its exchanged version. There are at most two choices for $x$ in its residue class modulo $V^2$.
* At $R$ we first sum the two Parseval bounds, obtaining $16R^2(U^2+V^2)\le128k^2+(R-1)L$. For each remaining split we try every integer $M$ satisfying (1) and $-Nb\le M\le-Na$, and check (2) by cross multiplication. The width $L/(48k^2)<6$ leaves at most six candidates.
* If $2^j\equiv-1\pmod{3S}$ for an odd $j$, a nonzero rational power on order $S$ has even 2-adic valuation. Indeed in the ring of integers of $\mathbb Q(\zeta_{3S})$, reduction modulo two is reduced since $3S$ is odd and the cyclotomic polynomial divides a separable polynomial modulo two. Conjugation acts there by raising to $2^j$. Thus if $w\bar w$ is even then $w^{1+2^j}=0$ modulo two, forcing $2\mid w$. Divide by two and repeat. The replay uses the odd part of $S-1$ as a sufficient test and makes no exclusion if that exponent fails.

## Finite replay

Run `python3 -IB projection.py --limit 100000000` from this directory. The [checker](projection.py) enumerates $u\equiv-1\pmod{24}$ with $1<|u|\le10^8$, tests each nontrivial unordered split of $d$ at every $S$, then tests every consistent choice of orientation up to exchanging the two words together. An assignment at $S,R$ fixes the *opposite* absent component in the other direction. Swapping both columns of any single $R$ test gives the same necessity, so the code takes the first product in that test from the second row. All comparisons use integers.

| First rejection | Signed parameters |
|---|---:|
| Not coprime to 17 | 980,392 |
| $k$ a prime power | 1,351,150 |
| $d$ a prime power | 1,009,079 |
| No valid exceptional-column split at some $S$ | 4,992,666 |
| No orientation passes the row moment test | 44 |
| Remaining parity obstruction | 1 |

The [second checker](projection_check.py) sieves the signed progression in segments, solves for the other variable starting from its largest value, keeps both orientations and checks the opposite ordinary row with rational arithmetic. Run `python3 -IB projection_check.py --limit 100000000`. Both implementations reproduced these counts and the same [45 late parameters](projection-receipt.json). Both are local implementations under the same owner. The general arguments still need independent review.

Of the 8,333,332 inputs, only $u=-1{,}613{,}473$ passes the first five stages. Here $k=23\cdot29\cdot41\cdot59$ and $d=12{,}907{,}783$. At $S=59$ the only possible split and powers up to exchange have $(U,V,x,y)=(19,679357,323984437454,258)$. Both powers are 2 modulo 4, impossible since $2^{29}\equiv-1\pmod{177}$.

Thus any new row count has $k>10^8$, hence $p\ge(10^8+1)(8(10^8+1)-1)>8\cdot10^{16}$. The argument is confined to the stated two-factor layout. It gives no upper bound on $p$.
