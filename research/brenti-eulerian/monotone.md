# Forward differences of Eulerian minors

Let $E(n,j)$ count permutations of $n+1$ letters with $j$ excedances. For strictly increasing lists of nonnegative integers $I,J$ of the same size, write
$$
F_{I,J}(t)=\det E[I+t,J],\qquad \Delta F(t)=F(t+1)-F(t).
$$
Brenti's Conjecture 2.13 asks for $\Delta F\ge0$ when each list is consecutive. He reported a finite check with indices through 44. [Brenti, Conjectures 2.12–2.13, p. 10](https://www.samuelfhopkins.com/OPAC/files/proceedings/brenti.pdf#page=10)

**Theorem.** For every row list $I$ and all integers $q,t\ge0$, $\Delta^q F_{I,J}(t)\ge0$ in each of these cases:

- $|J|=1$ or $|J|=2$, with arbitrary columns.
- $J=(0,a,b)$, where $0<a<b$.
- $J=(1,2,k)$ or $J=(0,1,2,k)$, where $k\ge3$.

In particular, Brenti's monotonicity holds at sizes one and two for all starting columns, at size three for starting columns zero and one, and at size four for starting column zero. The statement permits arbitrary row gaps and every order of forward difference.

## A transfer through the Pascal matrix

Let $d(h,j)$ count derangements of $h$ letters with $j$ excedances, including $d(0,0)=1$. Choose the set of letters moved by a permutation and delete its fixed points. Relabeling the moved letters in increasing order preserves each excedance. It follows that $E=P d$, where $P(n,h)=\binom{n+1}{h}$. [Liu and Wang, §3.3, immediately before (3.2)](https://arxiv.org/pdf/math/0509207)

For an integer $M\ge\max(I)+t+q+1$, truncate the inner indices to $0,\ldots,M$. Let $U$ have ones on the diagonal and first superdiagonal and zeros elsewhere. Pascal's recurrence gives $P[I+t+1,*]=P[I+t,*]U$. For any matrix $B$, denote by $C_r(B)$ its matrix of order-$r$ minors in increasing index order. Cauchy–Binet gives $C_r(AB)=C_r(A)C_r(B)$. The matrix $U$ is totally nonnegative: a nonzero term in a minor must match each source index to itself or its successor, so a strictly crossing pair of assignments is impossible. Every principal minor equals one. Therefore $C_r(U)-\mathrm{Id}$ has nonnegative entries. The Pascal matrix is totally nonnegative as well. For an elementary verification, $\binom{n+1}{h}$ counts paths from $(-n-1,0)$ to $(0,h)$ using steps $(1,0)$ or $(1,1)$. The path determinant counts disjoint path families because a pairing reversing the orders forces an intersection. All the following sums are finite. For $r=|J|$,
$$
\Delta^q F_{I,J}(t)=
 C_r(P[I+t,*])\,(C_r(U)-\mathrm{Id})^q\, C_r(d[*,J]).
$$
Thus nonnegativity of every minor of $d$ on the fixed columns $J$ suffices.

## The first two orders for the derangement matrix

Gu and Wang's interlacing log-concavity theorem for excedances in derangements gives
$$
\frac{d(h+1,j)}{d(h+1,j+1)}\le
\frac{d(h,j)}{d(h,j+1)}\qquad (h\ge3,\ 1\le j<h-1).
$$
These are the adjacent two-by-two inequalities. Multiplication first across each interval of columns and then comparison across successive rows gives all the two-by-two inequalities in the positive support. Indeed, a derangement on $h\ge2$ has positive counts exactly in columns $1,\ldots,h-1$. A cycle with exactly $j$ excedances is obtained by starting the cycle at 1, then listing $2,\ldots,j$, then $h,h-1,\ldots,j+1$. Thus whenever the negative cross product of a two-by-two minor is positive, both rows are positive throughout the required interval. Row zero has its only nonzero entry in column zero and row one vanishes. These observations also handle all boundary minors. In particular all minors through size two are nonnegative. A three-minor on columns $(0,a,b)$ vanishes unless it uses row zero. When it uses that row, expansion there leaves a nonnegative two-minor. [Gu and Wang, European J. Combin. 58 (2016), 52–60](https://doi.org/10.1016/j.ejc.2016.04.009) · [Definition of interlacing log-concavity, Chen, Wang and Xia, p. 89](https://msp.org/pjm/2011/254-1/pjm-v254-n1-p06-s.pdf)

## Three derangement columns

For $h\ge2$, $d(h,1)=1$. This follows from the coefficient recurrence below and $d(2,1)=d(3,1)=1$. Fix $k\ge3$ and put $x_h=d(h,2)$, $y_h=d(h,k)$. Reading coefficients in the derangement-polynomial recurrence gives
$$
d(h+1,j)=j d(h,j)+(h+1-j)d(h,j-1)+h d(h-1,j-1).
$$
A factor $h+1-j<0$ multiplies zero by the support. For fixed $j\ge2$ this proves $d(h+1,j)\ge j d(h,j)$ for $h\ge1$. The residual $g_h=y_{h+1}-k y_h$ is nondecreasing for $h\ge2$. Its first term is $(h+1-k)_+ d(h,k-1)$ and its second is $h d(h-1,k-1)$, both products of nonnegative nondecreasing sequences. Consequently
$$
\Delta y_{h+1}\ge k\Delta y_h\quad(h\ge2).
$$
The same recurrence gives $x_2=0, x_3=1$ and $x_{h+1}=2x_h+2h-1$ for $h\ge3$, hence $x_h=2^h-2h-1$ for $h\ge3$. Thus $\Delta x_2=1$, $\Delta x_h=2^h-2>0$ for $h\ge3$, and $\Delta x_{h+1}\le3\Delta x_h$ there. At $h=2$ we have $\Delta y_2=0$. It follows that $\Delta y_h/\Delta x_h$ is nondecreasing on $h\ge2$. For any three increasing rows in that range, each secant slope is a weighted average of these adjacent slopes over its interval, with weights $\Delta x_h>0$. The second secant slope is at least the first. This is exactly nonnegativity of the determinant on the columns $(1,x_h,y_h)$. Choosing row zero or one gives a zero determinant on $(1,2,k)$. Appending column zero at the left again either gives zero or reduces to the proven determinant. Applying the transfer finishes the theorem. [Liu and Wang, equation (3.2)](https://arxiv.org/pdf/math/0509207)

## All three-column patterns on consecutive rows via the order-four result

For $0<a<b<c$, write $D_n$ for the minor on rows $n,n+1,n+2$ and columns $(a,b,c)$, and $B_n$ for the same rows and columns $(0,a,b)$. The theorem above gives $B_{n+1}\ge B_n$. Let $M$ be the four-minor matrix on rows $n,\ldots,n+3$ and columns $(0,a,b,c)$. The Desnanot–Jacobi identity at its four corners is
$$
 B_n D_{n+1}-B_{n+1}D_n
 = \det M\,\det E[(n+1,n+2),(a,b)].
$$
Mao's Theorem 1.1 gives nonnegativity of the two-minor and strict positivity of every admissible three-minor. If $D_n=0$, then $D_{n+1}\ge0$ already. If $D_n>0$, triangular support forces $a\le n$, $b\le n+1$, $c\le n+2$, making $B_n$ admissible and strictly positive. Therefore $\det M\ge0$ suffices for $D_{n+1}\ge D_n$. This reduces the order-three monotonicity question to just four-minors on consecutive rows and columns containing zero. The [computer-assisted order-four proof](order-four.md) supplies this hypothesis for every choice of indices. Combining the results proves Brenti’s monotonicity conjecture for every three-row solid, and for every gapped column triple on three consecutive rows. The reduction proves a first-difference claim, and concerns consecutive rows. [Mao, Theorem 1.1 and Remark 1.2](https://arxiv.org/html/2608.29224v1)
