# Positivity at the integer diagonal

For an integer $d\ge0$, the matrix $H_d(d)$ is positive definite exactly when $d\ge3$. Consequently $H_d(m)$ is positive definite for every real $m\ge d$ when $d\ge3$.

The [shifted-sum identity and determinant formula](README.md) give a short proof. Two rational checks in degrees three and four cover all the small cases needed for the induction. The [checker](diagonal_check.py) reproduces the arithmetic.

## The two highest degrees

Write $S_N$ for polynomial continuation of the sum over $0,\ldots,N-1$ and take $N=d-u$ for $0<u<1$. For each $k\le d$, let $P_{k,N}$ be the monic polynomial of degree $k$ orthogonal to lower degrees under $S_N$. These polynomials exist because all leading moment matrices of sizes at most $d$ are positive definite for $N>d-1$. Taking successive determinant ratios in the linked formula gives their squared norms
$$
h_k(N)=\frac{(k!)^4}{(2k)!(2k+1)!}\prod_{j=-k}^{k}(N-j).
$$
For the constant, write $C_r=\det(1/(i+j+1))_{0\le i,j<r}$ with $C_0=1$. Cauchy's determinant formula gives $C_r=\prod_{j=1}^{r-1}(j!)^2/\prod_{i,j=0}^{r-1}(i+j+1)$. Hence $C_{k+1}/C_k=(k!)^2/[(2k+1)\prod_{j=0}^{k-1}(k+j+1)^2]=(k!)^4/[(2k)!(2k+1)!]$. The norms through $k=d-1$ are positive. Direct division gives
$$
\frac{h_d(d-u)}{h_{d-1}(d-u)}
=-\frac{d^2u(2d-u)}{4(4d^2-1)}.
$$

The identity $S_N(f(N-1-x))=S_N(f(x))$ holds for positive integer $N$ by reversing the order of summation. Both sides are polynomial in $N$, so it holds for real $N$. By monicity and uniqueness, $P_{d,N}(N-1-x)=(-1)^dP_{d,N}(x)$. Comparing the two highest powers gives the coefficient $-d(N-1)/2$ at $x^{d-1}$.

Let $p(x)=cx^d+bx^{d-1}+\cdots$ with $c\ne0$. In the basis $P_{k,N}$ the coefficients of $p(x+u)$ at degrees $d$ and $d-1$ are $c$ and $b+dc(d-1+u)/2$, respectively. The latter has the form $dc(u-v)/2$ for some real $v$ independent of $u$. Set
$$
w_d(u)=\frac{h_{d-1}(d-u)}{h_{d-1}(d)}
       =\prod_{j=1}^{2d-1}(1-u/j),
\quad M_d=\int_0^1uw_d(u)\,du,
\quad V_d=\min_v\int_0^1(u-v)^2 w_d(u)\,du .
$$
All the lower-degree contributions are nonnegative. The shifted-sum identity for $L_d(p^2)$ and the two highest norms therefore give strict positivity as soon as
$$
 V_d>\frac{1}{4d^2-1}\int_0^1 u(2d-u)w_d(u)\,du. \tag{1}
$$
If $\deg p<d$, every term uses a positive norm on $0<u<1$, so the conclusion already holds for every nonzero such $p$.

## An induction from degree four

For $0\le u<1$,
$$
\frac{2d-1}{2d+1}
\le \frac{w_{d+1}(u)}{w_d(u)}
=\left(1-\frac{u}{2d}\right)\left(1-\frac{u}{2d+1}\right)\le1.
$$
The lower bound holds for every choice of $v$ in the definition of $V_{d+1}$, and the upper bound gives $M_{d+1}\le M_d$. Hence $(2d-1)V_d/M_d$ is nondecreasing. Direct integration at $d=4$ gives
$$
\frac{V_4}{M_4}=\frac{6078022543}{37483093410}>\frac17.
$$
Thus $V_d/M_d>1/(2d-1)>2d/(4d^2-1)$ for every $d\ge4$, proving (1).

At $d=3$ put $I_j=\int_0^1u^jw_3(u)\,du$. Expansion of the five linear factors gives $(I_0,I_1,I_2)=(95/288,863/10080,731/20160)$. Since the minimizing shift is $I_1/I_0$, the margin in (1), divided by $I_0$, equals
$$
\frac{I_2}{I_0}-\left(\frac{I_1}{I_0}\right)^2
  -\frac{6I_1-I_2}{35I_0}=\frac{13331}{11055625}>0.
$$
The determinants at $d=0,1,2$ are $-1/2$, $-1/144$ and $-1/9600$, respectively.

For the extension to real $m$, use the basis $(m-x)^j$. The Bernoulli generating function gives $L_m(e^{z(m-x)})=e^{mz}/z-e^z/(e^z-1)$ as a formal power series. Comparing coefficients gives $L_m((m-x)^n)=(m^{n+1}-B_{n+1}(1))/(n+1)$. Thus in this basis the Gram matrix is $G_d(m)=\int_0^m v(t)v(t)^T\,dt-H_d(1)$, where $v(t)=(1,t,\ldots,t^d)^T$. The basis change is invertible at each $m$. For $m\ge d$, $G_d(m)-G_d(d)=\int_d^m v(t)v(t)^T\,dt$ is positive semidefinite. Since $G_d(d)$ is positive definite for $d\ge3$, the same holds for $H_d(m)$. [Reflected-basis identity](../real-threshold/README.md#moving-the-endpoint)
