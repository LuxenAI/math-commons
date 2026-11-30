# Real zeros and inertia of Bernoulli–Hilbert matrices

<!-- digest -->
The determinant of the degree-$d$ Bernoulli–Hilbert matrix has exactly $d+1$ distinct real zeros. Each has a one-dimensional kernel. Consecutive zeros are at least one unit apart and successive degrees interlace. At any parameter the zeros determine the positive and negative eigenvalue counts. Exact determinant signs at integers isolate all the real zeros, including those below the positivity threshold.
<!-- /digest -->

Write $H_d(m)=(B_{i+j+1}(m)/(i+j+1))_{0\le i,j\le d}$ and $n=d+1$. The known real threshold is the largest root of $\det H_d(m)$. Here we determine the number and spacing of all real roots. Eigenvalues and positive definiteness refer to real symmetric matrices. [Definition and source](../README.md) · [Earlier largest-root theorem](../real-threshold/README.md#moving-the-endpoint)

## Count the changes of sign

Set $v(t)=(1,t,\ldots,t^d)^T$. In the polynomial basis $(m-x)^i$, the quadratic form has matrix
$$G_d(m)=\int_0^m v(t)v(t)^T\,dt-H_d(1).$$
The change of basis has determinant $\pm1$ for every $m$, so $G_d(m)$ and $H_d(m)$ have the same inertia and determinant. For $a<b$ the difference $G_d(b)-G_d(a)$ is positive definite, because a nonzero polynomial cannot vanish throughout an interval. Thus each ordered eigenvalue of $G_d(m)$ is continuous and strictly increasing, by the minimum–maximum principle. For $M=d+1$, $H_d(M)$ is positive definite and $H_d(1-M)$ is negative definite by Bernoulli reflection. Each of the $n$ ordered eigenvalues therefore crosses zero once in $(-d,d+1)$. [Change of basis](../real-threshold/README.md#moving-the-endpoint) · [Positive endpoint](../shifted-sums/README.md)

These $n$ crossings must be distinct. For every real $a$, the Bernoulli difference formula gives
$$H_d(a+1)=H_d(a)+v(a)v(a)^T.$$
The positive index can increase by at most one over this step. Indeed a positive subspace for the updated form intersects $v(a)^\perp$ in codimension at most one, and on that intersection both forms agree. If any two crossings, counted with nullity, were less than a unit apart, one could put both strictly inside $(a,a+1)$, with its endpoints nonsingular. Strict eigenvalue monotonicity for $G_d$ would make the positive index increase by at least two there. This contradicts the rank-one bound for $H_d$. [Bernoulli difference formula](https://dlmf.nist.gov/24.4.E1)

Consequently the distinct crossing points $t_{d,1}<\cdots<t_{d,n}$ have gaps at least one. At any real $m$ their counts to the left, at $m$, and to the right are respectively the positive, zero, and negative indices of $H_d(m)$. A kernel at a crossing has dimension one. The algebraic multiplicity has a local formula. Fix a crossing $a$ and use a unit null vector of $G_d(a)$ as the first member of an orthonormal coefficient basis. Write $q(t)$ for its polynomial, let $\ell$ be its order of vanishing at $t=a$ (zero if $q(a)\ne0$), and write $q(a+u)=b u^\ell+O(u^{\ell+1})$ with $b\ne0$. In this fixed basis the top-left entry of $G_d(a+h)$ is
$$
\int_a^{a+h}q(t)^2\,dt=\frac{b^2}{2\ell+1}h^{2\ell+1}+O(h^{2\ell+2}).
$$
The cross entries are $O(h^{\ell+1})$ by the same integral formula. The complementary block is invertible at $a$ by nullity one and has bounded inverse near $a$. Its Schur-complement correction to the top-left entry is therefore $O(h^{2\ell+2})$. Multiplication by its nonzero determinant shows that $\det H_d$ has multiplicity exactly $2\ell+1$. When $d=0$ the empty complementary block contributes the factor one. In particular a crossing is simple precisely when $q(a)\ne0$. Whether every crossing meets this criterion remains open here.

## Reflection, interlacing and exact isolation

Bernoulli reflection gives $H_d(1-m)=-S H_d(m)S$ for $S=\operatorname{diag}((-1)^j)$. Hence $t_{d,j}+t_{d,n+1-j}=1$. In particular $1/2$ is a crossing exactly when $d$ is even. As $H_d(m)$ is a leading principal submatrix of $H_{d+1}(m)$, their positive indices differ by zero or one at each nonsingular parameter, with the larger matrix having the larger index. Apply the count above on either side of each crossing to obtain
$$t_{d+1,j}\le t_{d,j}\le t_{d+1,j+1}\qquad(1\le j\le d+1).$$

No integer parameter is singular. One can therefore isolate all the real zeros using just $\det H_d(k)$ at integers $-d\le k\le d+1$. Each sign change between neighbors isolates one zero in $(k,k+1)$ and every real zero occurs in one such interval. Continued bisection with exact rational determinant signs either hits it exactly or shrinks a certified enclosing interval. This gives the full inertia at any integer parameter. [Integer nonsingularity](../integer-minimum/nonsingularity.md)

For example, at $d=2$ the three crossing intervals are $(-2,-1),(0,1),(2,3)$. The middle zero is exactly $1/2$. Thus at $m=1$ there are two positive directions and one negative direction. The largest zero alone would report only failure of positive definiteness.

## Reproduce

The [exact root check](check_real_zeros.py) constructs the determinant directly from Bernoulli polynomials and isolates its real roots independently of the matrix argument. Run it from this directory with Python and SymPy 1.14. It checks degrees zero through five.
