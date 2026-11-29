# A real positivity threshold for the Bernoulli Hankel matrices

Let $B_n(x)$ be the Bernoulli polynomials with $B_1(x)=x-1/2$, and put
$H_d(m)=(B_{i+j+1}(m)/(i+j+1))_{i,j=0}^d$. The argument below sharpens the upper
bound $2d+1$ for [Coulombel's question](https://mathoverflow.net/q/504555).

**Theorem.** For every $d\ge0$ and every real $m\ge M_d=2d+1-\lfloor d/10\rfloor=1+\lceil19d/10\rceil$, the matrix $H_d(m)$ is positive definite. Its real positive-definiteness interval is exactly $(\tau_d,\infty)$, where $\tau_d$ is the largest real root of $\det H_d(m)$. For $d\ge1$,
$$
(d+1)/2<\tau_d<M_d,
$$
and $\tau_0=1/2$. The bound $m=d+1$ remains open in arbitrary degree.

The proof uses the junction identity, pair weights and Legendre evaluation bounds of [the original proof, §§1–5](https://github.com/g4nesh/math-commons/blob/57e646f633ef9f308d7bdcd2f5b6b6a87e3447ec/research/bernoulli-hankel/README.md). All degree ranges below have analytic estimates. The previously published [exact finite output for $d\le88$](https://github.com/g4nesh/math-commons/blob/57e646f633ef9f308d7bdcd2f5b6b6a87e3447ec/research/bernoulli-hankel/verify.txt) gives a separate check in that range.

## Moving the endpoint

Let $L_m(x^n)=B_{n+1}(m)/(n+1)$ and $v(x)=(1,x,\ldots,x^d)^T$.
As formal power series,
$$
 L_m(e^{z(m-x)})=\frac{e^{mz}}z-\frac{e^z}{e^z-1}.
$$
Thus $L_m((m-x)^n)=(m^{n+1}-B_{n+1}(1))/(n+1)$. In the basis $(m-x)^j$ the matrix becomes
$$
 G_d(m)=\int_0^m v(t)v(t)^T\,dt-H_d(1).
$$
The change of basis has determinant $\pm1$, hence preserves inertia and determinant. For real $b>a$, $G_d(b)-G_d(a)$ is positive definite because every nonzero polynomial has positive squared integral on $[a,b]$. The smallest eigenvalue of $G_d(m)$ is therefore continuous and strictly increasing. Once $H_d(M_d)\succ0$ is proved below, Bernoulli reflection gives $H_d(1-M_d)=-S H_d(M_d) S\prec0$, $S_{jj}=(-1)^j$. The smallest eigenvalue crosses zero exactly once. Its crossing is a determinant root, and every larger parameter is positive definite. This identifies the largest real root without requiring its simplicity.

For the lower bound put $h=(d+1)/2$ and $p(x)=\prod_{j=0}^{d-1}(x-(1-h+j))$. These roots are symmetric about zero, so $p(-x)=(-1)^d p(x)$. Shifting $L_{1-h}$ forward $d$ times adds evaluations on these roots. Reflection gives $L_{1-h}(p^2)=-L_h(p^2)$, hence $L_h(p^2)=0$.

For $d=2k\ge2$, shift $L_{1/2}$ forward $k$ steps. The positive half-integer sample nodes are roots of $p$. For each fixed polynomial $q$, the midpoint identity in §1 of the original proof extends from integer parameters to every real parameter. Indeed $L_m(q)$ and $\int_0^{m-1/2}q(x)\,dx$ are polynomials in $m$, and $R_{m-1/2}(q)$ is a polynomial in $m$ after expanding $q(m-1/2+it)$ and integrating its finitely many powers of $t$ against the exponentially decaying weight. The identity on infinitely many integers gives the polynomial identity. At $m=1/2$ it yields
$$
 L_h(xp)=L_{1/2}(xp)=-2\int_0^\infty\frac{t p(it)}{e^{2\pi t}+1}\,dt\ne0
$$
because $p(it)=(-1)^k\prod_{j=1}^k(t^2+(j-1/2)^2)$. For $d=2k+1$, shift $L_0$ forward $k+1$ steps through roots $0,\dots,k$. The coefficient of $x^{2j+1}$ in $p=x\prod_{l=1}^k(x^2-l^2)$ has sign $(-1)^{k-j}$, while $L_0(x^{2j+1})=B_{2j+2}/(2j+2)$ has sign $(-1)^j$. Thus $L_h(p)=L_0(p)\ne0$. In both cases $p$ has zero quadratic form and a nonzero pairing with a polynomial of degree at most $d$, which gives a negative direction. Strict monotonicity and continuity give $\tau_d>h$.

## Shifted junctions

Write $M=M_d$, $x_i=i-1/2$, and choose
$$
 K=1\quad(1\le d\le88),\qquad K=\lfloor\sqrt d/60\rfloor+2\quad(d\ge89),
 \qquad A=M-d+1/2-K.
$$
Put $c=447/500$. Then $A\ge cd$. For $K=1$, $A\ge0.9d+1/2$.
For $89\le d<3600$, $K=2$ and $A\ge0.9d-1/2\ge cd$.
For $d\ge3600$, $A\ge0.9d-1/2-\sqrt d/60$, where $1/(2d)+1/(60\sqrt d)\le1/2400$.

Use the original Theorem F's $K$ junctions with $k_0=M-d-k$, $0\le k<K$.
At junction $a=k_0-1/2$, the identity for $q=p^2$ is
$$
 L_M(q)=\int_0^a q(x)\,dx+\sum_{j=k_0}^{M-1}q(j)
        +\sum_{i=1}^d g_i\{q(k_0+i-1)-q(k_0-i)\}.
$$
Every discrete evaluation node in the original averaging proof is translated by $-\lfloor d/10\rfloor$, including the endpoints of each unit-weight sample sum. The pair weights $g_i$ are independent of the junction. Hence the averaged coefficients and their signs are exactly those in Theorem F after the translation. The averaged integral is at least $\int_0^A p^2$, since $A$ is the smallest $a$. It suffices that
$$
 T=\sum_{2\le i\le d,\ i\ {\rm even}}|g_i|\Lambda_A(A-x_i)<K,
 \qquad \Lambda_A(y)=\sup_{0\ne p\in\mathcal P_d}\frac{p(y)^2}{\int_0^A p^2}.
$$
Partition $T=T_{\rm in}+T_{\rm out}$ at $x_i=A$, including equality in the first sum.

## Interior nodes

Let $h_d=\sum_{j=1}^d1/j$ and $\sigma_s=\sum_{j\ge1}(2j-1/2)^{-s}$. The original §5(a) estimate uses only the value of $A$, the half-integer nodes $x_i$ and $|g_i|\le1/(\pi^3 x_i^2)$. It gives
$$
 T_{\rm in}\le
 \frac{\sqrt2\,\sigma_{5/2}(2d+h_d)}{\pi^4\sqrt A}
 +\frac{8(2d+h_d)}{\pi^4 A^2}
 +\frac{\sigma_2}{\pi^3 A}+\frac{(d+1)^2}{\pi^3 A^3}.
$$
Using $A\ge cd$, $\pi>3.14$, $\sqrt2<1.415$, $\sqrt c>0.945$, $\sigma_{5/2}<0.441$ and $\sigma_2<0.636$ yields
$$
 T_{\rm in}<0.021\sqrt d+0.52/d  \quad(d\ge1),\qquad
 T_{\rm in}<0.0141\sqrt d+0.01 \quad(d\ge89).
$$
For the first bound use $h_d/d\le1$ and $(1+1/d)^2\le4$.
For the second, $h_d/d$ decreases and $h_{89}<6$, giving $h_d/d<6/89$; the last three terms have sum less than $0.283/d$. Upper bounds for the two $\sigma_s$ follow by summing the first 50 terms and integrating the decreasing tail from 50 to infinity.

## Exterior nodes

For $x_i>A$, put $r=i/d$ and $s=\sqrt{1-c}$. Lemma 2(iii) of the original proof gives
$$
 |g_i|\le\frac{1}{\pi^3x_i^2}
     (1+r)\frac{\binom{2d}{d-i}}{\binom{2d}{d}}.
$$
For any $u>0$, the binomial theorem gives
$\binom{2d}{d-i}\le4^d\cosh(u/2)^{2d}e^{-ui}$
by retaining that term of $(e^{u/2}+e^{-u/2})^{2d}$.
Also $\binom{2d}{d}\ge4^d/(2\sqrt d)$ for $d\ge1$; induction uses
$(2d+1)^2>4d(d+1)$.

Set $t=x_i-A>0$. The Legendre expansion of $\Lambda_A$ and Laplace's integral as in the original Lemma 4 give, for every $t>0$,
$$
 \Lambda_A(-t)\le\frac{(d+1)^2}{A}
     \exp\{4d\,\operatorname{arsinh}\sqrt{t/A}\}.
$$
Indeed $2\operatorname{arsinh}\sqrt{t/A}=\operatorname{arcosh}(1+2t/A)$.
Since $x_i\le rd$ and $A\ge cd$, the exponent divided by $d$ is at most
$h(r)=4\operatorname{arcosh}\sqrt{r/c}$. For $r>c$,
$h'(r)=2/\sqrt{r(r-c)}$ is decreasing. Its tangent at $r=1$ therefore gives
$h(r)\le4\operatorname{artanh}s+u(r-1)$ with $u=2/s$.
Combining the last bounds cancels the term $ur$ and leaves the common factor
$$
 e^{dh(r)}\cosh(u/2)^{2d}e^{-ui}
 \le \left(\frac{1+s}{1-s}\frac{1+e^{-2/s}}2\right)^{2d}
 < \beta^{2d},\qquad \beta=987/1000.
$$
Here $s<163/500$, $u>6$, and $e^6>400$ by the first fourteen terms of its series. Thus the base is less than $(663/337)(401/800)<\beta$.
There are at most $d$ nodes and $x_i>A$, giving
$$
 T_{\rm out}\le
 \frac{4(1+1/d)^2}{\pi^3 c^3}\sqrt d\,\beta^{2d}.
$$
Since $\beta^{-2}>1+1/40$, Bernoulli's inequality and AM–GM give
$\sqrt d\,\beta^{2d}\le\sqrt d/(1+d/40)\le\sqrt{10}$.

For $1\le d\le9$, $A=d+1/2$ and there are no exterior nodes. Hence $T<0.021\cdot3+0.52<1$. For $10\le d\le88$, the prefactor of $\sqrt d\,\beta^{2d}$ is less than $0.22$. Then $T<0.021\cdot10+0.52/10+0.22\sqrt{10}<1$. For $d\ge89$ the prefactor is less than $0.19$, whence
$$
 T<0.0141\sqrt d+0.01+0.19\sqrt{10}<\sqrt d/60+1<K.
$$
This proves positivity at $M_d$ in every positive degree. At $d=0$ the single entry is $m-1/2$, as claimed.

## Reproduction

Run the [exact rational checker](verify.py) with `python3 verify.py` in this note's directory to verify the rational estimates, the integral-tail upper bounds, and sampled polynomial identities in exact arithmetic. The all-degree implications follow from the inequalities above.
