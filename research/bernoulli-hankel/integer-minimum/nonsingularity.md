# No integer parameter is singular

For every integer $m$ and degree $d\ge0$,
$$
v_2(\det H_d(m))=v_2(\det H_d(0))<\infty.
$$
In particular no integer equals the real positive-definiteness threshold. Here $v_2(a/b)$ is the exponent of two in a nonzero rational, extended by $v_2(0)=+\infty$. Write $R=\{q\in\mathbb Q:v_2(q)\ge0\}$.

The Bernoulli difference identity gives $H_d(m)-H_d(0)$ integer entries, also for negative $m$ by summing backwards. We will prove that $H_d(0)$ is invertible and every entry of $H_d(0)^{-1}$ lies in $2R$. It follows that $\det(I+H_d(0)^{-1}(H_d(m)-H_d(0)))\equiv1\pmod{2R}$, giving the assertion.

## A matching calculation

Set $b_t=B_{2t}/(2t)$ for $t\ge1$. The von Staudt–Clausen theorem gives $v_2(b_t)=-2-v_2(t)$: the denominator term involving the prime 2 is $1/2$, and all other terms are in $R$. [DLMF 24.10.1](https://dlmf.nist.gov/24.10.E1)

For $s=1,2$ let $X_s=(b_{i+j+s})_{0\le i,j<n}$. In its determinant the valuation of the term of a permutation $\sigma$ is $-2n-\sum_i v_2(i+\sigma(i)+s)$. There is exactly one maximizing permutation for the sum. For each $q=2^e$, $e\ge1$, the number of pairs divisible by $q$ has the upper bound
$$
U_q=\sum_{a\bmod q}\min(\#\{i:i\equiv a\},\#\{j:-j-s\equiv a\}).
$$
A permutation simultaneously attaining all these bounds is constructed as follows. For $n>0$ let $P$ be the largest power of two at most $2n-2+s$. Pair the entire suffix of indices $P-s-n+1\le i<n$ with $j=P-s-i$. This is indeed a suffix mapped bijectively onto itself because $n-1+s\le P\le2n-2+s$ for the indicated two choices of $s$. For $s=1,n=1$ the last singleton pairs with itself and completes the construction. Otherwise $P\ge2$ and all possible matches divisible by $P$ are precisely these pairs. For each $q\mid P$ each removed pair deletes one row and one matching column in the same residue class and decreases $U_q$ by one. For $q>P$ there are no matches. Recurse on the common prefix with the same $s$. This attains all the upper bounds. Since $\sum v_2$ is the sum of the match counts for $q=2,4,\ldots$, any maximizer must attain them all. At $q=P$ its pairs are forced, and induction gives uniqueness.

Thus $\det X_s$ has the valuation of that unique term. Each matching for a cofactor can be extended to a full permutation by an entry of valuation at most $-2$. The valuation of every cofactor is therefore at least $v_2(\det X_s)+2$, including when several terms cancel. Hence $X_s^{-1}$ has entries in $4R$.

We also need one rectangular case. Use row indices $i=1,\ldots,n$ and column indices $j=0,\ldots,n-1$ with entries $b_{i+j+1}$, so the matrix is $X_2$. Replace one row by $i=0$. For a fixed modulus $q$, matching compares the multisets $1,\ldots,n$ and $-1,\ldots,-n$ modulo $q$. They have the same number of zero residues. If the removed row was already zero modulo $q$, the capacity $U_q$ is unchanged. Otherwise adding one zero row cannot increase the zero-class capacity, and removing the old row cannot increase another capacity. Thus all capacities after replacement are at most the original ones. The preceding maximization shows that the replaced determinant has valuation at least $v_2(\det X_2)$. Writing $z=(b_1,\ldots,b_n)$, Cramer's rule gives $zX_2^{-1}\in R^{1\times n}$.

## The Bernoulli moment matrix

Its constant moment is $-1/2$, its moment of degree $2t-1$ is $b_t$, and all its positive even-degree moments are zero. If $d=2n-1$, place the even powers before the odd powers. The resulting matrix is
$$
\begin{pmatrix}A&X_1\\X_1^T&0\end{pmatrix},
\qquad A=-e_0e_0^T/2.
$$
It is invertible, with inverse diagonal blocks $0,-X_1^{-1}A X_1^{-T}$ and off-diagonal blocks $X_1^{-T},X_1^{-1}$. The inverse belongs to $2R$ entrywise.

For $d=2n$, $n\ge1$, order the powers as $0$, the positive even powers, then the odd powers. The lower-right block is $K=\left(\begin{smallmatrix}0&X_2\\X_2^T&0\end{smallmatrix}\right)$ and the remaining off-diagonal row is $v=(0,z)$. Here $K^{-1}$ has entries in $4R$, $vK^{-1}=(zX_2^{-1},0)$ has entries in $R$, and $vK^{-1}v^T=0$. The Schur complement of $K$ is $-1/2$. Its inverse $-2$, the integral row $vK^{-1}$ and the block inverse formula give the claimed $2R$ bound for the full inverse. At $d=0$ its inverse equals $-2$ directly.

## Consequence for integer signs

The update $H_d(m+1)=H_d(m)+v(m)v(m)^T$, with $v(m)=(1,m,\ldots,m^d)^T$, preserves or decreases the number of negative eigenvalues by exactly one or zero. In the step entering the positive-definite region, the preceding matrix is nonsingular and therefore has exactly one negative eigenvalue, so its determinant is negative. All later determinants are positive. For $d\ge1$, $H_d(0)$ has a negative constant moment and $H_d(d+1)$ is positive definite, whence
$$
m_*(d)=1+\max\{k\in\{0,\ldots,d\}:\det H_d(k)<0\}.
$$
The same formula holds at $d=0$. A positive determinant at an earlier integer can still coexist with an even number of negative eigenvalues.
