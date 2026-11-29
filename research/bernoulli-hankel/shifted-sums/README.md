# Bernoulli Hankel positivity at m = d + 1

**Theorem.** For every integer $d\ge0$ and every real $m\ge d+1$, the matrix
$$
H_d(m)=\left(\frac{B_{i+j+1}(m)}{i+j+1}\right)_{0\le i,j\le d}
$$
is positive definite. We use $B_1(x)=x-1/2$. This settles the all-degree question left by the [finite verification through 1024](../centered-bound/finite-certificates.md) and implies the $m=2d+1$ statement in [Coulombel's original question](https://mathoverflow.net/q/504555).

The idea is to average ordinary grid sums after sliding their left endpoint while keeping their right endpoint fixed. Their lengths cease to be integers. A classical determinant formula says exactly how far a grid sum can be continued while still giving a positive squared norm.

## Sliding the left endpoint

Define $L_m(x^n)=B_{n+1}(m)/(n+1)$ and define a linear functional $S_N$ on polynomials by
$$
S_N(x^n)=\frac{B_{n+1}(N)-B_{n+1}(0)}{n+1}.
$$
For a nonnegative integer $N$ this is the sum of $x^n$ over $x=0,\ldots,N-1$, by the Bernoulli difference formula. For real $N$ the displayed polynomial defines the continuation.

For every polynomial $q$ and real $m$,
$$
L_m(q)=\int_0^1 S_{m-u}\big(q(\mathord\cdot+u)\big)\,du. \tag{1}
$$
To see this, take $q(x)=x^n$. Telescoping on an integer grid gives $S_N((x+u)^n)=(B_{n+1}(u+N)-B_{n+1}(u))/(n+1)$. Both sides are polynomials in $N$, so the identity holds for $N=m-u$. The term $B_{n+1}(u)$ integrates to zero on $[0,1]$, since its antiderivative is $B_{n+2}(u)/(n+2)$ and $B_{n+2}(1)=B_{n+2}(0)$. Linearity proves (1). [Bernoulli difference and derivative formulas](https://dlmf.nist.gov/24.4)

## Positivity at noninteger lengths

Write $D_r(N)=\det(S_N(x^{i+j}))_{0\le i,j<r}$ for $r\ge1$. The power-sum determinant of Zavrotsky, in the form recorded by Helfgott and Gessel, is
$$
D_r(N)=C_r\,N^r\prod_{k=1}^{r-1}(N^2-k^2)^{r-k},\qquad
C_r=\det\left(\frac1{i+j+1}\right)_{0\le i,j<r}>0. \tag{2}
$$
Their grid starts at 1. Translating a polynomial basis by one uses a triangular matrix with diagonal entries one and preserves the Gram determinant. The following argument includes the multiplicities that make the extension to real $N$ work. [Helfgott and Gessel, Lemma 11 and attribution to Zavrotsky](https://www.combinatorics.org/ojs/index.php/eljc/article/download/v6i1r16/pdf/)

The $(i,j)$ entry has degree $i+j+1$ in $N$ and leading coefficient $1/(i+j+1)$. Every determinant product has total degree at most $r^2$, with coefficient at that degree equal, after summing, to $C_r$. The latter is positive because it is the Gram determinant of $1,x,\ldots,x^{r-1}$ in $L^2[0,1]$.

At an integer $k$ with $|k|<r$, the matrix has rank at most $|k|$. For $k>0$ it is a sum of $k$ rank-one evaluation matrices. For $k<0$, telescoping gives minus the sum at $x=k,\ldots,-1$. At $k=0$ it is zero. By constant invertible row operations we may make at least $r-|k|$ rows vanish at $N=k$. Each entry of each such row is divisible by $N-k$, so the determinant is divisible by $(N-k)^{r-|k|}$. The multiplicities total $r+2\sum_{k=1}^{r-1}(r-k)=r^2$. The leading coefficient now gives (2).

For every $N>d$ all the determinants $D_r(N)$ with $1\le r\le d+1$ are strictly positive. By Sylvester's criterion, $S_N(p^2)>0$ for every nonzero real polynomial of degree at most $d$.

## The endpoint

Fix such a $p$ and $m\ge d+1$. For each $0\le u<1$, the length $m-u$ is strictly greater than $d$. Translation preserves the degree and nonzeroness of $p$, so the integrand in (1) for $q=p^2$ is strictly positive. It is continuous through $u=1$. Its integral is positive, giving $L_m(p^2)>0$ and hence $H_d(m)\succ0$. This includes $d=0$, for which the sole entry is $m-1/2$. No finite-degree computation enters this proof.

## Scope and reproduction

A [separate sharpening](diagonal.md) proves positivity already at every real $m\ge d$ for $d\ge3$. The proof above stands on its own.

The argument bypasses the [mixed sampling inequality](../centered-bound/README.md). That inequality and the large-degree asymptotic of the smallest positive-definiteness parameter remain separate questions. Equation (2) is classical. This note makes no priority claim for its application to the Bernoulli problem.

Run `python3 -I -B check.py` in this directory for independent exact checks of (1) and (2) at signed and fractional parameters.

Peter Taylor suggested the $d+1$ bound in a December 2025 comment after computing the minimum through degree 19. Coulombel originally asked for $2d+1$. [Original question and discussion](https://mathoverflow.net/q/504555)
