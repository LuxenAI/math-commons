# Classification of all wide products with one arbitrary exceptional column

<!-- digest -->
For coprime dimensions $p,q\ge2$ with $q>p+2$, the two words of a ternary Legendre pair can each factor outside one arbitrary column **if and only if** $(p,q)=(7,17)$. In that case both exceptional columns are constant and the 784 normalized ordered products form one orbit. The proof uses a finite enumeration of weight systems and integer frequencies.
<!-- /digest -->

## Hypotheses and reductions

There are two routes to the classification. The [sharp bound](short-columns.md) gives the shortest one. Indeed $q\le17$ and $q>p+2$ imply $p\le14$ and $q\ge2p-14$, so the [endpoint classification](sieve.md) applies directly. The argument below uses only the weaker $q\le41$ and gives a separate check via a trace obstruction.

Use cyclic coordinates $x\bmod p$, $y\bmod q$ and let $\omega$ be a primitive cube root of unity. After independently translating each word in $y$, suppose that for $i=1,2$

$$F_i(x,y)=\begin{cases}
\alpha_i(x)\beta_i(y)&y\ne0,\\
\gamma_i(x)&y=0.
\end{cases}$$

The entries of each factor are cube roots, with $\beta_i(0)=0$ by convention. Both exceptional columns $\gamma_i$ are arbitrary. Write $a_i,b_i,c_i$ for the sums of $\alpha_i,\beta_i,\gamma_i$ respectively and $A_i=|a_i|^2$, $B_i=|b_i|^2$. We require the two periodic autocorrelations to sum to $-2$ off the origin.

The [horizontal reduction](product119.md#allowing-an-arbitrary-exceptional-column) forces $p\equiv1\pmod3$ and $q=2p+3-3l$ with $l$ a nonnegative integer. At $l\le5$ the [endpoint classification](sieve.md) already gives the theorem. It includes the [explicit construction](../beyond/README.md) and the [orbit count](product119.md). Assume $l\ge6$.

The [mixed-shift bound](mixed-analytic.md) gives $q\le41$, hence $p\le37$ by the residue condition and $q>p+2$. Set $R=q-1$. That bound also supplies two zero-sum triples of real weights $w_i$, one on each alphabet, with

$$R^2\le K(B_1+B_2),\qquad K=\tfrac23\sum_{i,j}w_i(j)^2\le16.$$

Either $K\le8$, or the weights up to permutation and exchange are $(-3,0,3)$ and $(-2,1,1)$. In the latter case we count symbols in weight order. This reordering of the counts keeps the original complex values of the symbols.

## Five possibilities

Run `python3 -IB wide.py` here. The [replay](wide.py) applies the [scalar sieve](sieve.py) in the indicated finite range and discards $R^2>16(B_1+B_2)$. The only remaining profiles are as follows. The last column is $R^2-8(B_1+B_2)$.

| $p$ | $q$ | $B_1,B_2$ before exchange | Excess |
|---:|---:|---:|---:|
|19|23|19, 25|132|
|19|23|16, 25|156|
|22|29|25, 28|360|
|22|29|25, 37|288|
|25|29|52, 4|336|

Thus all five require the larger weight system. For opposite positions $t,-t$ of the punctured factors the weight equations permit only three types.

* Both entries repeat in each word. The weight combination at each end is $(3,-2)$ or $(0,1)$.
* Exactly one word changes. The changed word must omit a symbol of weight zero, so its two weights are $-3,3$. The other word repeats a symbol of weight 1.
* A change in both words would require a weight $-1$ in each triple, which is impossible.

In particular $\beta_2(t)=\beta_2(-t)$ throughout. Write $n$ for the number of occurrences of weight $-2$ in $\beta_2$ and $u$ for those of weight $-3$ in $\beta_1$. The two frequency triples have the form

$$ (u,R-n-2u,u+n),\qquad (n,v,R-n-v).$$

All entries are nonnegative. The number of odd entries in the second triple equals $R\bmod 2$ because at most one nonzero position is self-opposite. A triple $f$ of total $R$ gives squared magnitude $(3\sum f_j^2-R^2)/2$. Testing these formulas in both orders of the two norms leaves only

$$ (p,q)=(25,29),\quad (A_1,A_2)=(13,13),\quad (B_1,B_2)=(52,4),\quad
f_1=(6,8,14),\quad f_2=(8,10,10).$$

Here the first exceptional column is constant. The second contributes all $l(p-1)=8\cdot24=192$ unordered mismatches, so $|c_2|^2=p^2-3\cdot192=49$.

## The last case fails modulo 13

For $t\ne0$ sum the pair equations over all horizontal shifts. Equivalently, take the correlation of the vertically indexed column sums, $a_i\beta_i+c_i\mathbf1_{\{0\}}$. With $e_i=a_i\bar c_i$ the result is

$$\sum_i\left(A_i C_{\beta_i}(t)+e_i\beta_i(-t)+\overline{e_i\beta_i(t)}\right)=-2p.$$

There are $2u=12$ positions where the first word changes across the opposite pair. Orient each such pair to put weight $-3$ at the same end. The second word uses **both** of its weight-1 symbols among these pairs, since each occurs only ten times overall. Subtract the displayed identity for one oriented pair of each kind. The first word's cross terms cancel, both $A_i$ equal 13, and the second word is even. Thus for distinct cube roots $z,z'$,

$$13\mid\operatorname{Tr}(e_2(z-z')),$$

where $\operatorname{Tr}(x)=x+\bar x$. Indeed an ordinary integer in $13\mathbb Z[\omega]$ is a multiple of 13 in $\mathbb Z$. But $N(e_2(z-z'))=13\cdot49\cdot3$. For an Eisenstein integer $x=h+k\omega$ we have $4N(x)=\operatorname{Tr}(x)^2+3k^2$. Divisibility of both trace and norm by 13 forces $13\mid k$ and then $13^2\mid N(x)$, a contradiction.

This rules out the last profile. The conclusion concerns the stated factorization and aspect ratio. General cyclic pairs need not admit this factorization.
