# A uniform bound from mixed shifts

<!-- digest -->
In the [product model with arbitrary exceptional columns](product119.md#allowing-an-arbitrary-exceptional-column), **$q\le41$ for every $p$**. For $q\ge6$, a linear equation on pairs of opposite column positions reduces the two sets of three symbol weights to six possibilities. The finite check below uses only four-variable systems, independent of the dimensions. This bound concerns the model, leaving unrestricted ternary Legendre pairs outside its scope.
<!-- /digest -->

Let $p,q\ge2$ be coprime. Write $M_i(x,y)=\alpha_i(x)\beta_i(y)$ off $y=0$ and $M_i(x,0)=\gamma_i(x)$ for $i=1,2$. All symbols are cube roots of unity except for the auxiliary $\beta_i(0)=0$. Assume the combined correlations at all nonzero shifts equal $-2$. Use $C_X(s)=\sum_x X(x)\overline{X(x+s)}$, $\omega=e^{2\pi i/3}$, $R=q-1$ and $b_i=\sum_y\beta_i(y)$. As in [the original reduction](../beyond/rigidity.md#1-two-possible-aspect-ratios), $pq\equiv-1\pmod3$. We can assume $q\ge6$ throughout.

## 1. The constant function belongs to a four-column span

On $t\ne0$ let $V$ be the complex span of the four functions

$$
  \beta_1(t),\quad \overline{\beta_1(-t)},\quad
  \beta_2(t),\quad \overline{\beta_2(-t)}.
$$

Write $F_i(s)=C_{\alpha_i}(s)$. For every $s$,

$$
 2+F_1(s) C_{\beta_1}(-t)+F_2(s) C_{\beta_2}(-t)\in V
 \quad\text{as a function of }t\ne0. \tag{1}
$$

Indeed, expand the pair equation at $(s,-t)$. The terms for $y=t$ and $y=0$ in each word are scalar multiples of $\beta_i(t)$ and $\overline{\beta_i(-t)}$, respectively. The remaining terms give the products in (1).

First suppose $1$ is outside the span of $F_1,F_2$ on **all** horizontal shifts, including zero. A linear combination of the rows in (1) annihilates both $F_i$ and preserves the constant. Thus $1\in V$. In particular this argument suffices when $q>p+2$. There $F_1+F_2=-1$ off zero by [the horizontal identities](product119.md#allowing-an-arbitrary-exceptional-column), and neither summand can be constant off zero by [the row argument](../beyond/rigidity.md#2-each-punctured-factor-has-zero-sidelobes). A combination constant off zero must therefore have equal coefficients and cannot give 1 also at zero.

### Handling all other aspect ratios

Suppose instead $1$ belongs to the horizontal span. Neither row can be constant. Otherwise for $s\ne0$ we would have $\Re(F_1+F_2)\ge p/2$, whereas

$$
 R(F_1(s)+F_2(s))+C_{\gamma_1}(s)+C_{\gamma_2}(s)=-2, \tag{2}
$$

and the last two terms have combined real part at least $-p$. Thus $F_1,F_2$ are independent, since proportionality would force both equal and constant. Subtracting the relation at $s=0$ and summing over $s$ gives

$$
 p-F_2=\frac mn(p-F_1),\qquad
 1=\lambda_1 F_1+\lambda_2 F_2,\qquad
 (\lambda_1,\lambda_2)=\frac{(m,-n)}{p(m-n)}.
$$

Here $m,n$ are coprime positive integers, since $\sum_s(p-F_i(s))=p^2-|\sum_x\alpha_i(x)|^2>0$. They are unequal because the combination must take value 1 at zero.

The $F_i$ cannot both be constant off zero. Such constants would be distinct real Eisenstein integers, each congruent to $p$ modulo 3 and at least $-1$ by the sum formula and $3\nmid p$. Their sum would be positive, but the off-zero average of each $C_{\gamma_i}$ is at least $-1$ by the same argument, contradicting (2). To see the congruence even for variable $F_i$, let $u,v$ count the $\omega,\omega^2$ terms at any shift. Their product is 1 by telescoping, so $u\equiv v\pmod3$, and
$p-F_i=u(1-\omega)+v(1-\omega^2)\in3\mathbb Z[\omega]$.

Choose two nonzero shifts where $F_1$ differs. The differences of the two $F_i$ are $3n h,3m h$ for a nonzero Eisenstein integer $h$, by coprimality. Each of the $2p$ terms in the exceptional correlations changes by at most $\sqrt3$. Subtracting (2) therefore gives

$$9R\le3(m+n)R\le2p\sqrt3. \tag{3}$$

If $1\notin V$, choose $r=\dim V$ independent columns from its four generators. Appending 1 gives a nonzero square minor $\delta$ of order $r+1$. Independence of the $F_i$ in (1) implies $C_{\beta_i}(-t)+2\lambda_i\in V$. Replace the last column of the minor by the values of $C_{\beta_i}(-t)$. Its determinant is $-2\lambda_i\delta$, an Eisenstein integer. Bézout's identity for $m,n$ gives $p\mid 2\delta$ in $\mathbb Z[\omega]$.

Subtract the first row of the original minor from each other row. Every difference is divisible by $1-\omega$, so $(1-\omega)^r\mid\delta$. This factor is coprime to $p$. Hadamard's inequality and the minimum modulus 1 of a nonzero Eisenstein integer now give

$$
 p\le \frac{2|\delta|}{3^{r/2}}\le
 \frac{2(r+1)^{(r+1)/2}}{3^{r/2}}\le\frac{2\cdot5^{5/2}}9<13
 \qquad(1\le r\le4).
$$

This contradicts (3) for $R\ge5$. We have proved $1\in V$ in every case.

## 2. Opposite positions give six weight patterns

Average a representation of 1 in $V$ with its conjugate reversal. For some complex $r_i$ and every $t\ne0$,

$$
 \sum_i \left(r_i\beta_i(t)+\overline{r_i\beta_i(-t)}\right)=2. \tag{4}
$$

Put $w_i(a)=\Re(r_i\omega^a)$ for $a=0,1,2$. Each triple has sum zero. Conversely every real zero-sum triple occurs uniquely, with $|r_i|^2=\tfrac23\sum_a w_i(a)^2$.

In component $i$ call the opposite symbols equal if they agree, with label $a$ the common exponent. Otherwise take $a$ to be the missing exponent. In the unequal case their sum is $-\omega^a$ and their difference is $\pm i\sqrt3\,\omega^a$. Taking real and imaginary parts of (4) imposes the following equations for each opposite pair, including self-opposite positions.

| Components with unequal opposite symbols | Required weights at the two labels |
|---|---|
| Neither | $w_1(a)+w_2(b)=1$ |
| Only component $i$ | $w_i=0$ and $w_{3-i}=1$ |
| Both | $w_1(a)=w_2(b)=-1$ |

In the last row a signed sum of the two weights vanishes, while their ordinary sum is $-2$, forcing equality. Every displayed constraint ensures that the real parts at the two positions sum to 2. Thus any solution of the constraints gives

$$
 R=\sum_i\Re(r_i b_i). \tag{5}
$$

There are four free real coordinates. Select independent equations from the constraints until they span the given system. If necessary extend to rank four with equations of the first type, which span all four coordinates by taking differences. This preserves consistency since each added row is independent. The resulting solution still satisfies every original constraint. Thus it suffices to enumerate four-row bases among nine equations of the first type and eighteen single-weight assignments. Retain a single-weight assignment only if a matching weight from the same table row is present in the other triple. This test is necessary for the selected equations, and may admit extra solutions harmless to the bound.

Up to permuting each triple and exchanging the components, the resulting list is

| First triple | Second triple | $|r_1|^2+|r_2|^2$ |
|---|---|---|
| $(-3,0,3)$ | $(-2,1,1)$ | $16$ |
| $(-1,-1,2)$ | $(-1,-1,2)$ | $8$ |
| $(-2,1,1)$ | $(0,0,0)$ | $4$ |
| $(-3/2,0,3/2)$ | $(-1/2,-1/2,1)$ | $4$ |
| $(-1,0,1)$ | $(-1,0,1)$ | $8/3$ |
| $(-1,1/2,1/2)$ | $(-1,1/2,1/2)$ | $2$ |

For the first pattern the second component is even. If $n$ positions carry its weight $-2$, each coincides with first-component weight 3. The other positions have first-component weight 0 or occur in opposite pairs with weights $-3,3$. Thus the symbol counts in weight order are $(u,R-n-2u,u+n)$ and $(n,v,R-n-v)$ for some nonnegative integers $u,v$. At most $R\bmod2$ of the second triple's counts can be odd.

### Exact replay of the table

Run `python3 -IB column_counts.py` in this directory. The function `weight_patterns` in [the replay](column_counts.py) uses integer determinants and rational arithmetic. The last coordinate of each equation stores its right-hand side. The second part of the replay checks the counts for [the sharper upper bound](short-columns.md).

## 3. A dimension bound independent of the rows

Sum the correlation equations over shifts $(0,t)$, including zero. The result is

$$
 \sum_{x,i}|b_i+\gamma_i(x)/\alpha_i(x)|^2=2pq-2(q-1).
$$

At some horizontal position $x$ the inner sum is strictly below $2q$. Set $z_i=\gamma_i(x)/\alpha_i(x)$. The sum is an integer, hence at most $2q-1$. By (5), Cauchy–Schwarz and the table,

$$
 q-1=\sum_i\Re\big(r_i(b_i+z_i)\big)-\sum_i\Re(r_i z_i)
 \le4\sqrt{2q-1}+5.
$$

Indeed the sum of the two minimum weights is at least $-5$ in every row. At $q=43$ the right side is $4\sqrt{85}+5<42$, and thereafter grows more slowly than the left side. Thus $q\le42$, and $3\nmid q$ gives **$q\le41$**. In the regime $q>p+2$ this further gives $p\le37$ since $p\equiv1\pmod3$.
