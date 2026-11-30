# Every admissible Eulerian minor of order four is positive

A computer-assisted proof for Francesco Brenti’s Conjecture 6.10 through order four. The full conjecture covers every order. Jianxi Mao proved the order-three result and, in Remark 1.2, reported a symbolic route through 126 order-four minors. Mao did not present that computation as a verified proof. The certificate below independently derives its local polynomials, including the nontrivial sign cancellations. It does not establish historical priority for the order-four assertion. [Mao, Theorem 1.1, Remark 1.2, Theorem 2.5](https://arxiv.org/html/2608.29224v1)

Let $A(n,k)$ be the number of permutations on $n+1$ letters with $k$ descents. It is zero for $k>n$. We prove that $\det A[I,J]>0$ whenever $I=(i_1<\cdots<i_4)$, $J=(j_1<\cdots<j_4)$ and $j_t\le i_t$ for every $t$. The remaining order-four minors vanish by triangularity. Combined with Mao’s Theorem 1.1, this gives total nonnegativity through order four.

## Recovering consecutive rows from a seed

Write $g_S(x)=\prod_{a\in S}(1+r_ax)$, $c_I=\prod_{a\in I}(1+r_a)$ and define $D_d h=(1+(d+1)x)h+x(1-x)h'$. Put $R_0(S)=g_S$ and $R_{i+1}(S)=D_{|S|+i}R_i(S)$. The Eulerian recurrence and the negative-root theorem imply that for every $n$ we can choose $n$ positive $r_a$ so that $R_i([n])$ is row $n+i$ of the triangle as a generating polynomial. The empty product covers $n=0$. [Mao, equation (6) and Lemma 3.1](https://arxiv.org/html/2608.29224v1#S3)

For any $S$ the rows have a subset expansion
$$R_i(S)=\sum_{I\subseteq S,\ |I|\le i} u_{i,|I|}(x)c_I g_{S\setminus I}(x).\tag{1}$$
To check it, use $(1-x)g_T'+|T|g_T=\sum_{a\in T}(1+r_a)g_{T\setminus\{a\}}$, obtained term by term from the product. With $u_{0,0}=1$ and out-of-range subscripts zero, the product rule gives
$$u_{i+1,j}=(1+(i+j+1)x)u_{i,j}+x(1-x)u'_{i,j}+jx\,u_{i,j-1}.$$
The last coefficient counts which of the $j$ selected roots was added last. Thus $\deg u_{i,j}\le i$ and these polynomials are independent of $|S|$. The replay uses the following explicit rows of $u$.

| $i$ | $j=0$ | $j=1$ | $j=2$ | $j=3$ |
|---|---|---|---|---|
| 0 | $1$ | | | |
| 1 | $1+x$ | $x$ | | |
| 2 | $1+4x+x^2$ | $3x+3x^2$ | $2x^2$ | |
| 3 | $1+11x+11x^2+x^3$ | $7x+22x^2+7x^3$ | $12x^2+12x^3$ | $6x^3$ |

## Reduction to seven finite polynomial calculations

For four polynomials $h_0,\ldots,h_3$, let $[h]_L$ denote the determinant of their four coefficient rows on the ordered columns $L$. Expand each row of $[R([n])]_K$ using (1), and group its four choices $I_0,\ldots,I_3$ by their union $U$. Then $m=|U|\le0+1+2+3=6$. Every polynomial in such a term is divisible by $g_{[n]\setminus U}$. Let $\Phi_U(L)$ be the sum, over the tuples with this exact union, of the four-row local minors with row $i$ equal to $u_{i,|I_i|}c_{I_i}g_{U\setminus I_i}$. For increasing nonnegative sets $L,K$ define $T_g(a,b)=[x^{b-a}]g$, with zero for a negative degree. Multiplication by $g$ on coefficient rows is right multiplication by $T_g$. Multilinearity and Cauchy–Binet give
$$[R([n])]_K=\sum_{U\subseteq[n],\ |U|\le6}\ \sum_{|L|=4}\Phi_U(L)\det T_{g_{[n]\setminus U}}[L,K].\tag{2}$$
All sums are finite. Each local row has degree at most $m-|I_i|+i$. Since $U\setminus I_i\subseteq\bigcup_{j\ne i}I_j$, we have $m-|I_i|\le 6-i$. Every nonzero local minor therefore uses columns from $0$ through $6$. The checkers also test all four-column sets through $m+3$, the maximum degree before grouping, and find that all columns above six disappear.

There are two ways to compute the local polynomial. The first is its exact-union definition. The second regards $g_{U\setminus S}R_i(S)$ as the sum of precisely the choices $I_i\subseteq S$ in (1), with the unused factors restored, then subtracts all proper supports by subset inversion:
$$\Phi_U(L)=\sum_{S\subseteq U}(-1)^{m-|S|}\big[\,g_{U\setminus S}R_0(S),\ldots,g_{U\setminus S}R_3(S)\,\big]_L.\tag{3}$$
Indeed, a tuple of choices with union $V\subseteq U$ has multiplicity $\sum_{V\subseteq S\subseteq U}(-1)^{m-|S|}$, which is one for $V=U$ and zero otherwise. Each local polynomial is symmetric in the $m$ parameters and has degree at most four in each parameter. Each root occurs to at most the first power per coefficient row, either in $c_I$ or in $g_{U\setminus I}$. This bound makes tensor interpolation on five values per variable an identity of polynomials, including parameters not used in the computation.

## Exact positivity certificate

Both checkers give the following counts. Each monomial orbit consists of all exponent vectors related by permutation. Positive and negative counts refer to its common ordinary monomial coefficient before balancing.

| $m$ | Column sets checked | Nonzero polynomials | Positive orbits | Negative orbits | Transfers |
|---:|---:|---:|---:|---:|---:|
| 0 | 1 | 1 | 1 | 0 | 0 |
| 1 | 5 | 3 | 9 | 0 | 0 |
| 2 | 15 | 9 | 52 | 0 | 0 |
| 3 | 35 | 19 | 186 | 0 | 0 |
| 4 | 70 | 25 | 454 | 6 | 7 |
| 5 | 126 | 34 | 881 | 12 | 16 |
| 6 | 210 | 35 | 962 | 0 | 0 |

The certificate uses normalized symmetric monomials $M_\alpha$, the average over permutations of $r^\alpha$. An orbit of size $N_\alpha$ with ordinary coefficient $b_\alpha$ contributes $N_\alpha b_\alpha M_\alpha$. If two exponents $a\ge b+2$ are changed to $a-1,b+1$, that average can only decrease on nonnegative inputs. To see this, pair each summand with its swap of those two variables. After removing the common nonnegative factors the difference is
$$u^b v^b(u-v)(u^{a-b-1}-v^{a-b-1})\ge0.$$
This is the elementary balancing step of Muirhead’s inequality. Each transfer removes an equal amount of a donor’s positive mass and a recipient’s negative mass. What was removed is a nonnegative multiple of $M_{\rm donor}-M_{\rm recipient}$. The replay checks that the recipient can be reached by actual balancing steps, that each donor can fund its transfer, and that every residual coefficient is nonnegative. As an example, in the four-parameter polynomial on columns $1,2,3,4$ the orbit $(1,1,1,1)$ contributes $-984$. The orbits $(0,0,1,3)$ and $(0,0,2,2)$ donate 840 and 144. All 23 transfers can be inspected with `--witnesses`. We conclude $\Phi_U(L)\ge0$ for every possible local support and every nonnegative assignment.

## From local signs to all indices

The Toeplitz matrix of $1+rx$ is upper bidiagonal with diagonal entries one and superdiagonal entries $r\ge0$. Every minor is nonnegative because any nonzero determinant term uses order-preserving assignments. Thus a product of such matrices is totally nonnegative by Cauchy–Binet on a sufficiently large finite truncation. All terms in (2) are nonnegative.

For a solid minor based at row $n$ and column $k$, admissibility is $0\le k\le n$. In (2) the term for empty $U$ and $L=(0,1,2,3)$ has $\Phi_\varnothing(L)=1$. Its Toeplitz minor with columns $K=(k,k+1,k+2,k+3)$ is strictly positive. In the bidiagonal product for $g_{[n]}$, choose $k$ factors in which **all four** consecutive indices advance by one, and use the diagonal minor in each remaining factor. The minors in this product have positive weights $r_a^4$ or one, respectively. For $k=0$ it is the all-diagonal choice, including the empty product when $n=0$. Equation (2) therefore gives strict positivity for every admissible solid of order four. Mao proves strict positivity of all admissible minors of lower orders. Apply his Theorem 2.5 on any finite leading truncation to obtain the stated result for arbitrary row and column gaps. Triangularity gives zero for inadmissible minors. [Mao, Lemma 2.1 and Theorem 2.5](https://arxiv.org/html/2608.29224v1#S2)

## Reproduce

Use standard Python 3 with assertions enabled. The two checkers share no code. One evaluates (3) at $0,1,2,3,4$, uses Lagrange interpolation, and finds transfers. The other enumerates exact covers in (1) directly, uses forward differences at $-2,-1,0,1,2$, and checks all 23 prespecified transfers by individual balancing steps. Sorting parameter and exponent tuples only identifies permutations within each group because the local polynomials are symmetric. A zero or negative interpolation parameter is a formal evaluation of a polynomial identity. Positivity is asserted on nonnegative parameters.

~~~sh
python3 -I -B brenti_tp4_certificate.py --witnesses
python3 -I -B brenti_tp4_replay.py
~~~

The result is a finite exact computer-assisted argument for infinitely many minors. Independent mathematical review remains necessary for project acceptance. Order five and the full Brenti conjecture remain outside this proof.
