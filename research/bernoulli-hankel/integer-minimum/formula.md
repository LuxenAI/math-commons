# Two formulas for the first positive integer parameter

For an integer degree $d\ge0$, let $n=d+1$. Write $v_j=(1,j,\ldots,j^d)^T$, including $v_0=(1,0,\ldots,0)^T$. Let $H_d(t)_{ik}=B_{i+k+1}(t)/(i+k+1)$ for $0\le i,k\le d$, where $B_1(0)=-1/2$. Form these matrices using only the input $d$:
$$
A=H_d(n),\qquad V=[v_0\ \cdots\ v_{n-1}],\qquad C=q(I-V^TA^{-1}V).
$$
Here $q$ is the positive least common denominator of the entries of $I-V^TA^{-1}V$. Thus $C$ is a symmetric integer matrix. Set $M=\max(2,\max_i\sum_j|C_{ij}|)$. All principal submatrices have operator norm at most $M$.

## The suffix criterion

The [shifted-sums theorem](../shifted-sums/README.md) gives $A\succ0$. The Bernoulli difference identity gives $H_d(j+1)-H_d(j)=v_jv_j^T$. For $0\le j\le n$ let $S_j=\{j,\ldots,n-1\}$ and let $V_j$ comprise those columns of $V$. Taking the two Schur complements of the symmetric block matrix with diagonal blocks $A,I$ and off-diagonal block $V_j$ gives
$$
H_d(j)\succ0\iff C[S_j]\succ0,\qquad
\det C[S_j]=q^{n-j}\frac{\det H_d(j)}{\det A}.
$$
The determinant of the empty matrix is one. By [integer nonsingularity](nonsingularity.md), all these determinants are nonzero, including at $j=0$. There is a first positive definite integer $r$ in $[1,n]$, since $H_d(0)_{00}=-1/2$, and all subsequent integer matrices are positive definite by the rank-one update. The matrix $H_d(r-1)$ has one negative eigenvalue: it fails positivity, is nonsingular, and is positive on the subspace orthogonal to $v_{r-1}$ by the update. Hence $r-1$ is the largest $j$ with a negative suffix determinant. A positive determinant at an earlier index need not imply positive definiteness. This also proves all smaller signed integers fail.

## One formula using integers and a polynomial

Put $B=1+(2M)^n$, $D=\operatorname{diag}(1,B,\ldots,B^{n-1})$, and write
$$ P_d(x)=\det(xI+C D)=\sum_{j=0}^n a_j x^j. $$
Then the exact minimum is
$$
\boxed{\displaystyle m_*(d)=1+\deg\left(\sum_{j=0}^n\frac{|a_j|-a_j}{2}\,x^j\right).}
$$
Indeed, the principal minor expansion gives
$$
a_j=\sum_{|S|=n-j}\det C[S]\,B^{\sum_{i\in S}i}.
$$
Among subsets of fixed cardinality the suffix $S_j$ has the uniquely largest exponent $s$. Its multiplier is a nonzero integer, of absolute value at least one. All other terms together have magnitude at most $(2^n-1)M^n B^{s-1}<B^s$, using the operator norm bound on each determinant. For a singleton sum there are no competing terms. Thus $a_j$ has the sign of the suffix determinant. The polynomial in the box retains exactly the negative coefficients with their signs reversed. Its degree is $r-1$, and it is nonzero even when $d=0$. This is a finite arithmetic expression in $d$. The large integers encode the suffix signs and grow quickly.

## One formula using a single eigenvalue

Let $b=4M^{n+1}$, $D_b=\operatorname{diag}(1,b,\ldots,b^{n-1})$, and $T=-\lambda_{\min}(D_b C D_b)$. Then $T>0$ and
$$
\boxed{\displaystyle m_*(d)=1+\left\lfloor \frac12+\frac{\log T}{2\log b}\right\rfloor .}
$$
To prove this, every nonsingular principal submatrix of $C$ has all its eigenvalues of magnitude at least $M^{1-n}$, since their product is a nonzero integer and all have magnitude at most $M$. Take a unit negative eigenvector $x$ of $C[S_{r-1}]$ and extend it by zeros. The Rayleigh quotient at $D_b^{-1}x$ shows $T\ge M^{1-n} b^{2(r-1)}$, since $\|D_b^{-1}x\|^2\le b^{-2(r-1)}$.

For the reverse bound, partition $C$ at $r$ into blocks $F,G;G^T,J$, with $J=C[S_r]\succ0$. Completing the square bounds its quadratic form from below by the form $F-GJ^{-1}G^T$ on the first $r$ coordinates. This Schur complement has norm at most $M+M^{n+1}$, since $\|J^{-1}\|\le M^{n-1}$ and each other block has norm at most $M$. If $r=n$, the bound holds directly with norm at most $M$. On the first $r$ coordinates the scaling $D_b$ has norm $b^{r-1}$. Hence $T\le(M+M^{n+1})b^{2(r-1)}$. Both bounds lie strictly between $b^{2(r-1)-1}$ and $b^{2(r-1)+1}$ at their respective outside ends. Taking logarithms proves the rounding formula.

## Practical exact evaluation

Both formulas magnify the suffix signs. The same proof gives a smaller calculation. Start at the bottom right of the unscaled matrix $C$ and perform symmetric Gaussian elimination in reverse index order. The pivot at $j$ is $\det C[S_j]/\det C[S_{j+1}]$ by the Schur complement identity. All pivots down through $r$ are positive, and the pivot at $r-1$ is negative. Return its index plus one. Nonsingularity precludes a zero pivot. Forming the matrix and factoring it costs $O((d+1)^3)$ rational arithmetic operations, excluding bit costs. For large samples the [outward-rounded verifier](../centered-bound/pivots.py) offers a different certificate at two adjacent integer parameters.

A single affine rounding law cannot produce all the answers. Across the two degree intervals $[2,13]$ and $[24,35]$, each of length 11, the respective threshold increases are $11-3=8$ and $30-20=10$. Differences of a fixed floor $\lfloor\alpha d+\beta\rfloor$ over any integer step $h$ can take only the two consecutive values $\lfloor h\alpha\rfloor,\lceil h\alpha\rceil$. The same holds for ceilings. This rules out every constant-slope, constant-offset floor or ceiling and leaves open more general laws.
