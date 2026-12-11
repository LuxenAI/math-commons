# A seven-residue test for large prime-power projections

<!-- digest -->
At seventeen columns, take the ordinary-row projection to any full prime power $R=r^a\mid d$ with $R>8000$. The [projection congruence](projection.md#a-common-variance-bound) has a representative $M\bmod R$ in **$\{-1,0,1,2,3,4,5\}$**. Except for one explicit cosine pattern the negative representative is impossible. The proof uses no enumeration of spectra and allows small prime bases.
<!-- /digest -->

## Statement and notation

Use the $n=R$ row of the [projection test](projection.md#a-common-variance-bound), writing $U=K_1$, $V=K_2$, $UV=k$, $B=L/48$, and $c$ for the least nonnegative residue of $B/U^2$ modulo $V^2$ (zero for $V=1$). The Hermitian Eisenstein coefficients $t_h$, indexed modulo $R$, have $t_0=0$, sum $M$, and real transform values $T_j$ on nonprincipal frequencies in the interval

$$
 I=[-c/V^2,\ W-c/V^2],\qquad W=\frac{B}{k^2}
 =\frac{17}3+\frac{17\operatorname{sign}(u)}{24k}+\frac1{24k^2}.
$$

Assume $W<5.667$, as guaranteed for every remaining candidate by the [finite bound](projection.md#finite-replay) $k>10^8$. Only $k\ge 2126$ is needed for this numerical inequality. We will prove that for $R>8000$ there exists $m\in\{-1,0,1,2,3,4,5\}$ with

$$
 M\equiv m\pmod R,\qquad R\mid (4-3m)V^2-3c.
$$

The second condition is exactly congruence (1) of the projection test. If $m=-1$, then $R\le2\pi V$ and the nonprincipal transform is $1-2\cos(2\pi jh/R)$ with $h$ coprime to $R$.

## At most three conjugate pairs of deviations

Put $N=R-1$ and choose the nearest integer $b$ to $M/N$. Write $h_0=0$, $h_x=t_x-b$ off zero, $\delta=\sum_x h_x=M-Nb$ and $D=\sum_x|h_x|^2$. Thus $|\delta|\le N/2$, $D$ is an even integer by conjugate symmetry, and $|\delta|\le D$ since nonzero Eisenstein integers have modulus at least one. By the variance bound,

$$
 |\delta|(1-|\delta|/N)\le D-\delta^2/N < W^2/4<8.03.
$$

Since $N\ge8000$, this gives $|\delta|\le8$ and then $D\le8$. To have four nonzero conjugate pairs all eight coefficients would have to be units. We exclude that case.

Write $H_j=\sum_x h_x e^{2\pi i jx/R}$, so $H_0=\delta$, and $H_j=T_j+b$ for $j\ne0$. In the proposed four-pair case, their full mean is zero and their full mean square is 8. If $z$ is the midpoint of $I+b$, averaging $(H_j-z)^2$ over the nonprincipal indices gives

$$
 \frac{8R-\delta^2}{N}+\frac{2z\delta}{N}+z^2<8.03.
$$

This implies $|z|<0.2$, since $z^2-16|z|/N<0.03+56/N$. The variance of $(H_j-z)^2$ over **all** indices is at most

$$
 8.03(8+z^2)+\frac{8.2^4}{R}-(8+z^2)^2<1.
$$

Here we used $(H_j-z)^4\le8.03(H_j-z)^2$ for $j\ne0$, handling the omitted index separately.

On the other hand the nonconstant Fourier coefficients of $H_j^2$ are the cyclic convolution $h*h$ off zero. At every $2x$ with $h_x$ a unit this convolution is congruent to $h_x^2$ modulo 2, since cross terms pair and doubling is invertible. These eight distinct nonzero coefficients each have modulus at least 1. By Parseval and the reverse triangle inequality, the variance just bounded is therefore at least

$$
 (\sqrt8-2|z|\sqrt8)^2>1,
$$

a contradiction. There are at most three nonzero conjugate pairs.

## Two elementary trigonometric estimates

For a real trigonometric polynomial $F(\theta)=\sum_{j=-m}^m a_j e^{ij\theta}$ of degree $m\ge1$, write $A=\max F-\min F$ for its width.

1. **Sampling.** We have $\|F''\|_\infty\le m^2 A/2$. To see the derivative bound $\|G'\|_\infty\le m\|G\|_\infty$ for any real polynomial of degree at most $m$, suppose it fails at a point. Choose a sinusoid of frequency $m$ with amplitude just above $\|G\|_\infty$, matching the value of $G$ at that point and with derivative of the same sign but smaller magnitude. The difference alternates sign at the $2m$ successive extrema of the sinusoid. In the interval containing the chosen point, the crossing has the opposite orientation to the one required by the endpoint signs, forcing two additional zeros. A nonzero polynomial of degree $m$ has at most $2m$ zeros on the circle, by multiplying by $e^{im\theta}$. Apply the derivative bound first to $F$ minus its midrange, then to $F'$. If values on the $R$-point grid, possibly with one sample omitted, lie in an interval of width $W$, each extremum is within $2\pi/R$ of a retained point. Taylor's inequality at the two extrema gives
   $$
   W\ge A(1-2\pi^2m^2/R^2).
   $$
   In particular $m<R/20$ and $W<5.667$ give $A<6$.
2. **Two grids.** We have $A\ge4|a_m|$, and for every $0<n<m$,
   $$
   A\ge4|a_m|+2|a_n|.
   $$
   Translate the angle to make $a_m$ positive real. At the $m$ angles $2\pi j/m$, the average of $F$ is $a_0+2|a_m|$. At the shifted angles $(2j+1)\pi/m$, it is $a_0-2|a_m|$. This gives the first bound. On the first grid the nonnegative function $\max F-F$ has a Fourier coefficient of magnitude $|a_n+a_{n-m}|$ at $n$, no larger than its mean. On the second grid $F-\min F$ gives $|a_n-a_{n-m}|$ after ignoring a unit phase. Adding gives the second bound by the triangle inequality.

## Dilating without assuming an invertible multiplier

Suppose some nonzero $h_x$ has index of additive order greater than 8000 in $\mathbb Z_R$. Pick one representative $x_i$ from each conjugate pair. Put the points $(jx_i/R\bmod1)_i$ for $0\le j\le8000$ in the unit cube of dimension at most three. Partition each coordinate into 20 equal intervals. Two points share a box, so their positive index difference $a\le8000$ gives every $a x_i$ a signed residue of absolute value less than $R/20$. At least one is nonzero by the order hypothesis.

The multiplier $a$ need not be a unit. For each $c_0\in\mathbb Z_R$ define

$$
 F_{c_0}(\theta)=\sum_{x:h_x\ne0} h_x e^{2\pi i c_0 x/R} e^{i [a x]\theta},
$$

where brackets denote signed residue. On the $R$-point grid this samples $H_{c_0+aj}$. When more than one grid point maps to zero, omitting just one point would not suffice. Instead take **all** $c_0$ with the following convention. If the image contains zero, the grid values cycle with period $R/g$, $g=\gcd(a,R)$, and all exponents are multiples of $g$. After dividing exponents by $g$, sample the resulting polynomial on the $(R/g)$-point grid, omitting its single point mapping to zero. The ratio of degree to grid size remains below $1/20$ and the continuous range is unchanged. Thus all $F_{c_0}$ have width less than 6. Their values belong to the same interval $I+b$ up to the two extremum errors in the sampling estimate.

Let $m$ be the largest positive signed residue present. Its coefficient as a function of $c_0$ is

$$
 A_m(c_0)=\sum_{x:[ax]=m} h_x e^{2\pi i c_0x/R}.
$$

It always has modulus less than $3/2$ by the two-grid bound, even if it cancels for some $c_0$. Its mean squared modulus is $\sum_{[ax]=m}|h_x|^2$ by orthogonality. This integer is at most 2. It cannot be 2: there is no Eisenstein integer of norm 2, and for two units the relative phase runs over a rotation of a regular polygon of order at least 5 since $R$ is coprime to 6. Their sum then has modulus at least $2\cos(\pi/10)>3/2$ somewhere. Thus exactly one unit contributes at $m$.

For every $c_0$, the leading coefficient now has modulus 1. Each grouped coefficient at $0<n<m$ must have modulus strictly below 1 by the two-grid bound. Its mean squared modulus is a nonnegative integer, so it vanishes identically. Only constant terms and the top conjugate pair can remain.

The grouped constant $A_0(c_0)$ is real with mean zero. If nonzero somewhere its mean square is at least 2, since its contributing indices come in pairs. Thus its range is at least $2\sqrt2$ by the variance bound. But $F_{c_0}$ is a cosine of amplitude 2 about this constant. The sampling estimate bounds each extremum error by at most $4\pi^2/20^2<0.1$, using its width 4. Consequently the common interval $I+b$ would have width at least $2\sqrt2+4-0.2>5.667$. This excludes all constant contributions. We have proved that there is just one conjugate pair of unit deviations whenever any deviation index has order greater than 8000.

## Reading the residue

If every deviation index has order at most 8000, their orders divide the largest one because $R$ is a prime power. Take that largest order as a nonprincipal frequency $j<R$, using $j=1$ for no deviations. Then $T_j=\delta-b$ is an integer in $I\subset(-1,5.667]$, hence lies in $\{0,1,2,3,4,5\}$.

Otherwise write the single pair as $h_x=\eta$, $h_{-x}=\bar\eta$ with $\eta$ a unit. The nonprincipal samples of $T_j$ are those of a cosine of amplitude 2 about the integer $-b$ on a grid of size greater than 8000, missing at most one point. Each extremum error is less than $0.1$, so $-b\in\{1,2,3\}$. Then $\delta=2\Re\eta\in\{-2,-1,1,2\}$ gives $\delta-b\in\{-1,0,1,2,3,4,5\}$. The value $-1$ requires $-b=1$ and $\eta=-1$. If $x$ had order below $R$, the minimum $-1$ would occur at a nonprincipal frequency, impossible. Hence $x$ is a unit modulo $R$ and the least nonprincipal value is $1-2\cos(2\pi/R)$. Comparing with $-c/V^2$ gives
$$
 1/V^2\le1-c/V^2\le2(1-\cos(2\pi/R))\le4\pi^2/R^2.
$$

In all cases $M=Nb+\delta\equiv\delta-b\pmod R$, as claimed.

The exceptional residue also imposes a bound independent of the particular split. Indeed, let $h=V^2-c\ge1$ when $m=-1$. The congruence gives $R\mid4V^2+3h$. Multiply by $16U^2$ and use $R\mid8UV\pm1$ to obtain $R\mid1+48U^2h$. Since this is a positive multiple of $R$ and $h\le4\pi^2V^2/R^2$, we have

$$
 R^3\le R^2+192\pi^2 k^2.
$$

In particular $m=-1$ is impossible for $R>13 k^{2/3}$, since $R>8000$ and $13^3(1-1/8000)>192\pi^2$.
