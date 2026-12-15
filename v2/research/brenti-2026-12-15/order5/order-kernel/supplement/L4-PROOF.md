# Supplement: a self-contained proof of L4-TN (cardinal B-splines, integer knots)

**Review status: accepted, then revised after review.** referee3 re-derived this proof in full and
accepted it at sha256 `ed18843728c27aa9e56d6c074f3d1848c44800e9d0fefe85df3908b24759b645`
(`referee3/round1/REPORT.md`). referee3 ran under the same operator as the author, so this is not the
review by a different GitHub owner that the project requires. The accepted text is in git at 23387bc,
unchanged at 67b1651. This file was revised after that review, for referee3's defect D3 only. This
paragraph was added, Remark 6.3 was reworded and Remark 6.5(iii) was corrected. The Statement, §§0–5,
Remarks 6.1, 6.2, 6.4 and 6.6, and §§7–8 are unchanged. The revision has not been reviewed.

This supplement replaces the citation of **L4-TN** in `MANUSCRIPT.md` §3.2 by a complete proof. It uses
only the definition of $M_p$ in `MANUSCRIPT.md` §1.4 and three elementary facts: the Leibniz expansion
of a determinant, the Cauchy–Binet formula for a product of an $m\times N$ and an $N\times m$ matrix, and
linearity and affine substitution for integrals of bounded, compactly supported, piecewise continuous
functions. No result of Karlin, de Boor, Floater, Schoenberg–Whitney, or about multiple knots,
variation diminution or continuity is used.

Route: uniform dyadic refinement, the midpoint case of Boehm/Oslo knot insertion. Each B-spline on the
integer knots is a fixed combination of B-splines on the knots $2^{-r}\mathbb Z$. The coefficient matrix
is a product of $r$ matrices. Each is a positive multiple of every second row of the $p$-th power of a
$0/1$ bidiagonal matrix. Once $2^{-r}$ is small compared with the gaps between the evaluation points,
the fine collocation matrix has ordered row supports, and every minor of it is a product of entries.
Cauchy–Binet then finishes the proof.

## Statement proved

Notation as in `MANUSCRIPT.md` §1.4: $M_1=\mathbf 1_{[0,1)}$ and $M_{q+1}(x)=\int_0^1M_q(x-u)\,du$ for
every real $x$ and every $q\ge1$.

> **Theorem (L4-TN).** Let $p\ge1$ and $m\ge1$ be integers. Let $y_0<y_1<\dots<y_{m-1}$ be real numbers
> and $j_0<j_1<\dots<j_{m-1}$ integers. Then
> $$\det\big[M_p(y_l-j_r)\big]_{l,r=0}^{m-1}\;\ge\;0 .$$
> In other words, the kernel $(y,j)\mapsto M_p(y-j)$ on $\mathbb R\times\mathbb Z$ is totally nonnegative.

This is exactly the statement of L4-TN in `MANUSCRIPT.md` §3.2. It holds for **every $p\ge1$**: $p=1$ is
included, with the manuscript's convention $M_1=\mathbf 1_{[0,1)}$. The points may lie on knots
(integers) or anywhere else; no perturbation or continuity argument is needed. Only nonnegativity is
proved. The strict-positivity criterion of §3.5 (Schoenberg–Whitney) is **not** proved here; see
Remark 6.5.

## 0. Conventions

- A *minor* of a matrix $X$ whose rows and columns are indexed by totally ordered sets is
  $\det X[R,C]$, where $R=(\rho_1<\dots<\rho_k)$ and $C=(c_1<\dots<c_k)$ are finite and strictly
  increasing, and $X[R,C]=(X_{\rho_a,c_b})_{a,b=1}^k$. $X$ is **TN** (totally nonnegative) if all its
  minors, of every order $k\ge1$, are $\ge0$.
- For a matrix $X$ with columns indexed by $\mathbb Z$, $\operatorname{supp}_X(\rho)=\{c:X_{\rho,c}\ne0\}$
  is the support of row $\rho$. A $\mathbb Z\times\mathbb Z$ matrix is **row-finite** if every row
  support is finite. For row-finite $X$ and any $Y$, $(XY)_{\rho,c}=\sum_wX_{\rho,w}Y_{w,c}$ is a finite
  sum. If $Y$ is also row-finite, then $\operatorname{supp}_{XY}(\rho)\subseteq
  \bigcup_{w\in\operatorname{supp}_X(\rho)}\operatorname{supp}_Y(w)$ is finite.
- $\binom pn=0$ for integers $n<0$ or $n>p$. Pascal's rule $\binom{p+1}n=\binom pn+\binom p{n-1}$ then
  holds for all integers $n$.

## 1. Properties of $M_p$

**Lemma 1.** For every integer $p\ge1$:

- **(P0)** $M_p(x)$ is defined for every real $x$, and $0\le M_p\le1$. $M_1$ is a step function. For
  $p\ge2$, $M_p$ is continuous.
- **(P1)** $M_p(x)\ge0$ for all $x$.
- **(P2)** $M_p(x)=0$ if $x<0$ or $x\ge p$.
- **(P3)** (two-scale relation) for **every** real $x$,
  $$M_p(x)=2^{1-p}\sum_{k=0}^{p}\binom pk\,M_p(2x-k).$$

*Proof.* (P0)–(P2), by induction on $p$. For $p=1$ they are immediate. Assume them for $p$. Then
$M_{p+1}(x)=\int_{x-1}^{x}M_p(s)\,ds$ is the integral of a bounded, piecewise continuous function over an
interval of length $1$. It is defined, it lies in $[0,1]$ because $0\le M_p\le1$, and it is continuous in
$x$ (indeed $1$-Lipschitz). If $x<0$, then $[x-1,x]\subset(-\infty,0)$, where $M_p=0$. If $x\ge p+1$,
then $[x-1,x]\subset[p,\infty)$, where $M_p=0$. In both cases $M_{p+1}(x)=0$.

(P3), by induction on $p$. For $p=1$, the identity
$\mathbf 1_{[0,1)}(x)=\mathbf 1_{[0,1)}(2x)+\mathbf 1_{[0,1)}(2x-1)$ holds at every $x$, because
$[0,1)$ is the disjoint union of $[0,\tfrac12)$ and $[\tfrac12,1)$. Assume (P3) for $p$. The definition
of $M_{p+1}$ reads $M_{p+1}(x)=\int_{\mathbb R}M_p(x-s)\,M_1(s)\,ds$ for every real $x$. For each fixed
$s$, apply (P3) for $p$ at the point $x-s$, and the case $p=1$ at the point $s$:
$$M_p(x-s)\,M_1(s)=2^{1-p}\sum_{a=0}^{p}\sum_{b=0}^{1}\binom pa\binom1b\,M_p(2x-a-2s)\,M_1(2s-b).$$
Every term is bounded, piecewise continuous and compactly supported in $s$, so we may integrate term by
term. Substituting $v=2s-b$ (so $ds=dv/2$ and $2x-a-2s=2x-a-b-v$),
$$\int_{\mathbb R}M_p(2x-a-2s)\,M_1(2s-b)\,ds=\tfrac12\int_{\mathbb R}M_p(2x-a-b-v)\,M_1(v)\,dv
=\tfrac12\,M_{p+1}(2x-a-b).$$
Hence $M_{p+1}(x)=2^{-p}\sum_{a,b}\binom pa\binom1b M_{p+1}(2x-a-b)=2^{-p}\sum_{c=0}^{p+1}\binom{p+1}c
M_{p+1}(2x-c)$, by $\binom pc\binom10+\binom p{c-1}\binom11=\binom{p+1}c$. This is (P3) for $p+1$. ∎

(P0)–(P2) are also `MANUSCRIPT.md` (F2). (P3) is the classical two-scale (Lane–Riesenfeld) relation of
cardinal B-splines. Its proof above uses only the definition.

## 2. Matrix lemmas

**Lemma 2.1 (ordered supports).** Let $X$ have real nonnegative entries, rows indexed by a totally ordered
set and columns by $\mathbb Z$. Suppose that for any two rows $\rho<\rho'$, every element of
$\operatorname{supp}_X(\rho)$ is $\le$ every element of $\operatorname{supp}_X(\rho')$. Then every square
submatrix $X[R,C]$ satisfies $\det X[R,C]=\prod_{a=1}^kX_{\rho_a,c_a}\ge0$. In particular $X$ is TN.

*Proof.* By Leibniz, $\det X[R,C]=\sum_\sigma\operatorname{sgn}\sigma\prod_aX_{\rho_a,c_{\sigma(a)}}$.
Suppose the term of $\sigma$ is nonzero. Then $c_{\sigma(a)}\in\operatorname{supp}_X(\rho_a)$ for every
$a$. For $a<b$ we have $\rho_a<\rho_b$, so $c_{\sigma(a)}\le c_{\sigma(b)}$ by the hypothesis. The two are
different because $\sigma$ is injective and the $c$'s are distinct, so $c_{\sigma(a)}<c_{\sigma(b)}$ and
$\sigma(a)<\sigma(b)$. A strictly increasing permutation of $\{1,\dots,k\}$ is the identity. So only the
identity term can be nonzero, and it is $\prod_aX_{\rho_a,c_a}\ge0$. ∎

**Lemma 2.2 (products).**
(a) *(Cauchy–Binet.)* For a $k\times N$ matrix $P$ and an $N\times k$ matrix $Q$,
$\det(PQ)=\sum_{S}\det P[\,\cdot\,,S]\,\det Q[S,\,\cdot\,]$. The sum runs over the $k$-element subsets
$S\subseteq\{1,\dots,N\}$, listed in increasing order. It is empty (and $\det PQ=0$) if $N<k$.
(b) If $X,Y$ are $\mathbb Z\times\mathbb Z$ matrices, $X$ is row-finite, and $X$ and $Y$ are TN, then $XY$
is TN. If $Y$ is also row-finite, so is $XY$.

*Proof.* (a) is the classical Cauchy–Binet formula. (b) Fix $R=(\rho_1<\dots<\rho_k)$ and
$C=(c_1<\dots<c_k)$, and let $W=\bigcup_a\operatorname{supp}_X(\rho_a)$, a finite set listed
increasingly. For $\rho\in R$, $(XY)_{\rho,c}=\sum_{w\in W}X_{\rho,w}Y_{w,c}$. So
$(XY)[R,C]=X[R,W]\,Y[W,C]$, and by (a)
$\det(XY)[R,C]=\sum_{S\subseteq W,|S|=k}\det X[R,S]\,\det Y[S,C]\ge0$. Row-finiteness was noted in §0. ∎

**Lemma 2.3 (the binomial Toeplitz matrix).** Let $U$ be the $\mathbb Z\times\mathbb Z$ matrix with
$U_{s,i}=1$ if $i-s\in\{0,1\}$ and $U_{s,i}=0$ otherwise. For $q\ge1$ let $T^{(q)}_{s,i}=\binom q{i-s}$.
Then $T^{(q)}=U^q$ (the $q$-fold product). $T^{(q)}$ is row-finite and TN.

*Proof.* $T^{(1)}=U$. Also
$(T^{(q)}U)_{s,i}=T^{(q)}_{s,i}+T^{(q)}_{s,i-1}=\binom q{i-s}+\binom q{i-s-1}=\binom{q+1}{i-s}$ by
Pascal's rule, so $T^{(q+1)}=T^{(q)}U$. Row $s$ of $U$ has support $\{s,s+1\}$. For $s<s'$ we have
$s+1\le s'$, so $U$ satisfies the hypothesis of Lemma 2.1 (supports may touch) and is TN. Induction with
Lemma 2.2(b) shows that $U^q$ is row-finite and TN. ∎

## 3. The refinement matrices

Fix $p\ge1$. Define the $\mathbb Z\times\mathbb Z$ matrix
$$A_{j,i}=2^{1-p}\binom p{i-2j}\qquad(j,i\in\mathbb Z),$$
and set $A^{(0)}=I$ and $A^{(r+1)}=A^{(r)}A$.

**Lemma 3.1.** $A$ is row-finite, with $\operatorname{supp}_A(j)=\{2j,\dots,2j+p\}$, and TN.

*Proof.* Row-finiteness is clear. $A_{j,i}=2^{1-p}T^{(p)}_{2j,i}$. For $R=(j_1<\dots<j_k)$, the tuple
$2R=(2j_1<\dots<2j_k)$ is again strictly increasing, and $A[R,C]=2^{1-p}T^{(p)}[2R,C]$. Hence
$\det A[R,C]=2^{(1-p)k}\det T^{(p)}[2R,C]\ge0$ by Lemma 2.3. ∎

**Lemma 3.2 (iterated refinement).** For every $r\ge0$, $A^{(r)}$ is row-finite and TN. Moreover, for
every real $y$ and every **integer** $j$,
$$M_p(y-j)=\sum_{i\in\mathbb Z}A^{(r)}_{j,i}\,M_p(2^ry-i)\qquad\text{(a finite sum).}$$

*Proof.* Row-finiteness and TN follow by induction from Lemmas 2.2(b) and 3.1, starting from
$A^{(0)}=I$, which is TN by Lemma 2.1. For the identity, $r=0$ is trivial. Assume it for $r$. Apply (P3)
at $x=2^ry-i$, with $i\in\mathbb Z$, and write $i'=2i+k$:
$$M_p(2^ry-i)=2^{1-p}\sum_{k=0}^p\binom pk M_p(2^{r+1}y-2i-k)=\sum_{i'\in\mathbb Z}A_{i,i'}\,M_p(2^{r+1}y-i').$$
Substitute this into the identity for $r$. The double sum is finite, so it may be regrouped:
$M_p(y-j)=\sum_{i'}\big(\sum_iA^{(r)}_{j,i}A_{i,i'}\big)M_p(2^{r+1}y-i')=\sum_{i'}A^{(r+1)}_{j,i'}M_p(2^{r+1}y-i')$. ∎

The script also checks the explicit form of these rows: $\sum_iA^{(r)}_{j,i}z^{i-2^rj}=
2^{r(1-p)}(1+z+\dots+z^{2^r-1})^p$, so $\operatorname{supp}_{A^{(r)}}(j)=\{2^rj,\dots,2^rj+(2^r-1)p\}$.
The proof does not use this.

## 4. Separated points

**Lemma 4.** Let $y_0<\dots<y_{m-1}$ be real, and let $r\ge0$ satisfy $2^r(y_{l+1}-y_l)\ge p$ for
$0\le l<m-1$ (no condition if $m=1$). Put $F_{l,i}=M_p(2^ry_l-i)$ for $0\le l<m$ and $i\in\mathbb Z$. Then:

- $F\ge0$ entrywise;
- row $l$ is supported in $S_l:=\mathbb Z\cap(2^ry_l-p,\;2^ry_l]$;
- for $l<l'$, every element of $S_l$ is smaller than every element of $S_{l'}$.

Consequently $\det F[R,C]\ge0$ for all $R\subseteq\{0,\dots,m-1\}$ and all finite $C\subset\mathbb Z$ with
$|R|=|C|$.

*Proof.* $F\ge0$ by (P1). If $F_{l,i}\ne0$, then $0\le2^ry_l-i<p$ by (P2), so $i\in S_l$. For $l<l'$,
$i\in S_l$ and $i'\in S_{l'}$, we get $i\le2^ry_l\le2^ry_{l'}-p<i'$, because
$2^r(y_{l'}-y_l)\ge2^r(y_{l+1}-y_l)\ge p$. The last claim is Lemma 2.1. ∎

## 5. Proof of the Theorem

Let $p$, $m$, $y_0<\dots<y_{m-1}$ and $j_0<\dots<j_{m-1}$ be given. Let $\delta=\min_l(y_{l+1}-y_l)>0$
(take $r=0$ if $m=1$), and choose $r\ge0$ with $2^r\delta\ge p$. Let
$W=\bigcup_{t<m}\operatorname{supp}_{A^{(r)}}(j_t)$. It is finite by Lemma 3.2. List it as
$w_1<\dots<w_N$. By Lemma 3.2, for all $l,t$,
$$M_p(y_l-j_t)=\sum_{n=1}^{N}F_{l,w_n}\,A^{(r)}_{j_t,w_n},$$
with $F$ as in Lemma 4. So the matrix $C=[M_p(y_l-j_t)]_{l,t}$ is the product $PQ$ of the $m\times N$
matrix $P=F[\,\cdot\,,W]$ and the $N\times m$ matrix $Q_{n,t}=A^{(r)}_{j_t,w_n}$. By Cauchy–Binet
(Lemma 2.2(a)),
$$\det C=\sum_{S\subseteq W,\;|S|=m}\det F[(0,\dots,m-1),S]\cdot\det A^{(r)}[J,S],\qquad
J=(j_0<\dots<j_{m-1}),$$
because $Q[S,\cdot\,]$ is the transpose of $A^{(r)}[J,S]$ ($S$ and $J$ both listed increasingly). Every
first factor is $\ge0$ by Lemma 4, and every second factor is a minor of the TN matrix $A^{(r)}$
(Lemma 3.2), hence $\ge0$. So $\det C\ge0$. If $N<m$, the sum is empty and $\det C=0$. ∎

By Lemma 2.1, the only nonzero terms of the sum have $S=\{i_0<\dots<i_{m-1}\}$ with $i_l\in S_l$. This
gives the explicit nonnegative expansion
$\det C=\sum_{i_0\in S_0,\dots,i_{m-1}\in S_{m-1}}\prod_lM_p(2^ry_l-i_l)\cdot\det A^{(r)}[J,(i_0,\dots,i_{m-1})]$,
with at most $p^m$ terms. The script checks it exactly.

## 6. Remarks: scope, where the hypotheses enter, consequences

**6.1 The half-open convention.** The pointwise identity
$\mathbf 1_{[0,1)}(x)=\mathbf 1_{[0,1)}(2x)+\mathbf 1_{[0,1)}(2x-1)$ is the base case of (P3). The same
holds for $\mathbf 1_{(0,1]}$, but not for $\mathbf 1_{[0,1]}$ (at $x=\frac12$ the right side is $2$). For
$p\ge2$, the value of $M_1$ on a null set does not change $M_p$, so the theorem for $p\ge2$ does not
depend on any convention. Lemma 4 uses only (P1) and (P2).

**6.2 No continuity, no perturbation.** The points $y_l$ may coincide with integer or dyadic knots.
Lemma 4 needs only $\operatorname{supp}M_p\subseteq[0,p)$, and $\delta>0$ comes from the strict
ordering of the $y_l$. The strict ordering of the $j_t$ makes $\det A^{(r)}[J,S]$ a minor in the sense
of §0.

**6.3 Where integrality of the shifts is used, and what fails without it.** Integrality enters only in
Lemmas 3.1/3.2: row $j$ of $A$ is row $2j$ of $T^{(p)}$, which needs $2j\in\mathbb Z$, and the iteration
needs every intermediate index in $\mathbb Z$. The script exhibits negative $3\times3$ minors of
$[M_p(y_l-t_r)]$ when the shifts are general reals ($p=1$), lie in $\frac13\mathbb Z$ ($p=1,2$), or
lie in $\frac14\mathbb Z$ ($p=1,2,3$) (C11). So the statement is false for general real shifts, for
example in $\frac13\mathbb Z$ or $\frac14\mathbb Z$. It stays true for shifts in $\frac12\mathbb Z$.
This small extension follows from the proof and is not needed: *for
$j_0<\dots<j_{m-1}$ in $\frac12\mathbb Z$ the determinant is still $\ge0$.* Indeed, (P3) gives
$M_p(y-j)=\sum_i2^{1-p}T^{(p)}_{2j,i}M_p(2y-i)$ with $2j\in\mathbb Z$. So
$[M_p(y_l-j_t)]=[M_p(2y_l-i)]_{l,i\in W}\cdot\big(2^{1-p}T^{(p)}[2J,W]\big)^{T}$. Cauchy–Binet, the
Theorem (at the points $2y_l$) and Lemma 2.3 finish the proof. As expected, the script finds no negative
minor among 22,553 minors with half-integer shifts.

**6.4 Direct consequence for $G_{p,k}$ (all $p\ge1$, no symmetry needed).** For ordered
$s_0<\dots<s_{m-1}$ and any integer $k$, reverse the order of both the rows and the columns of
$[M_p(k+1+j-s_l)]_{l,j<m}$ (the determinant is unchanged). This gives
$$G_{p,k}(s)=\det\big[M_p(y'_l-j'_r)\big]_{l,r<m},\qquad y'_l=-s_{m-1-l},\quad j'_r=-(k+m-r),$$
with $y'$ and $j'$ strictly increasing. So the Theorem gives $G_{p,k}(s)\ge0$ for every $p\ge1$, every
integer $k$ and every ordered $s$. This is the "Consequence" of `MANUSCRIPT.md` §3.2, without using (F3).
For $p=1$ it is consistent with Lemma 3.1 there. The script checks the identity and the sign (C10).

**6.5 Not proved here.** (i) The Schoenberg–Whitney criterion of `MANUSCRIPT.md` §3.5 (a minor is $>0$
iff its diagonal entries are $>0$). The manuscript does not need it, because strictness is handled by
Lemma T (§3.4). (ii) Total positivity for non-uniform or multiple knot sequences. (iii) The statement
for general real shifts. It is false there, for example for shifts in $\frac13\mathbb Z$ or
$\frac14\mathbb Z$. Shifts in $\frac12\mathbb Z$ remain TN (Remark 6.3).

**6.6 Relation to the classical proofs (attribution only, from memory, not checked).** This is the
knot-insertion route (Boehm's algorithm and the Oslo algorithm, 1980), which textbook and lecture-note
proofs of B-spline collocation total positivity use. Here it is specialised to uniform midpoint insertion
(Lane–Riesenfeld subdivision). Those proofs insert each $y_l$ with multiplicity $p-1$, so that the fine
collocation matrix becomes a partial identity. That needs B-splines with multiple knots. Here the knots
stay simple and uniform. The points are separated instead (Lemma 4), which keeps everything inside the
cardinal integer-knot setting of the manuscript. None of these sources is used in the proof.

## 7. Adversarial self-check of each step

| Step | Possible gap | Status |
|---|---|---|
| (P3) induction | integrals of products; substitution | finitely many terms, each bounded, piecewise continuous, compact support; substitution $v=2s-b$ is affine. Closed. |
| (P3), $p=1$ | convention at $0,\tfrac12,1$ | holds pointwise for $\mathbf 1_{[0,1)}$ (6.1). Closed. |
| Lemma 2.1 | zero rows, touching supports | zero rows give determinant $0$, which is the diagonal product. Touching is allowed because the $c$'s are distinct. Closed. |
| Lemma 2.2(b) | bi-infinite products | all sums finite (row-finite $X$); Cauchy–Binet on the finite window $W$. Closed. |
| Lemma 3.1 | row selection $j\mapsto2j$ | strictly increasing, so a minor of $A$ is a scaled minor of $T^{(p)}$. Closed. |
| Lemma 3.2 | regrouping a double sum | finite sum. Closed. |
| Lemma 4 | points on knots, $p=1$ | only $\operatorname{supp}M_p\subseteq[0,p)$ and $M_p\ge0$ used. Closed. |
| §5 | orientation of $Q$ versus $A^{(r)}$ | $Q[S,\cdot\,]=A^{(r)}[J,S]^T$ and $\det$ is transpose-invariant. Closed. |
| §5 | existence of $r$ | $\delta>0$ since the $y_l$ are strictly increasing. Closed. |

No step depends on a computation. The script below is a sanity check of the identities, not part of the
proof.

## 8. Exact-arithmetic sanity script

`supplement/l4_proof_checks.py` (Python 3, `fractions.Fraction` and integers only, one process). Run
`nice python3 supplement/l4_proof_checks.py`. Output: `supplement/l4_proof_checks_out.txt`. Exit status 0
iff every check passes. It checks the intermediate identities of the proof, not only the end result:

- **C1** Two independent evaluators of $M_p$ agree at 7,860 rational points, $p\le12$. One builds exact
  piecewise polynomials from the convolution definition; the other is the truncated-power formula (F1).
- **C2** (P1) and $M_p\le1$ on the grid $\frac1{96}\mathbb Z$. (P2) is checked against the raw
  truncated-power formula, because the piecewise evaluator vanishes off $[0,p)$ by construction.
- **C3** (P3) exactly at 12,204 rational points ($p\le12$), with both evaluators.
- **C4** $U^q=T^{(q)}$ by explicit row-vector products (Pascal, $q\le12$). Each row of $A$ equals
  $2^{1-p}$ times row $2j$ of $T^{(p)}$. $U$ has ordered supports.
- **C5** TN of finite windows of $U$, $T^{(p)}$, $A$, $A^{(2)}$, $A^{(3)}$: 526,072 exact minors, all
  $\ge0$. The row supports of $A^{(r)}$ are exactly $\{2^rj,\dots,2^rj+(2^r-1)p\}$.
- **C6** The iterated refinement identity of Lemma 3.2 for $p\le7$, $r\le4$ (17,150 exact identities),
  with $A^{(r)}$ computed as the matrix product. The row generating function is
  $2^{r(1-p)}(1+\dots+z^{2^r-1})^p$.
- **C7** Lemma 2.1 on 300 random matrices with ordered (often touching) supports: every square minor
  equals its diagonal product. Negative control: overlapping supports give determinant $-1$.
- **C8** Lemma 4 on 320 configurations ($p\le8$, $m\le4$): generic, on-knot/half-integer, clustered at
  spacing $\frac1{200}$, and separated. Each is tested with $r=r_{\min}$ and $r_{\min}+1$, giving 640
  cases.
- **C9** The Cauchy–Binet assembly of §5, in the same 640 cases. First, $C=FA^{(r)T}$ holds entrywise.
  Then the reduced sum over $S_0\times\dots\times S_{m-1}$ equals $\det C$ exactly in all 640 cases, and
  the full sum over all $m$-subsets of $W$ does so in the 359 cases where it is affordable. All 109,470
  terms are $\ge0$.
- **C10** End result: 249,752 minors of order $\le5$ of random collocation matrices ($p\le8$; on-knot,
  half-integer, clustered and generic points) are $\ge0$. The reorientation identity of 6.4 holds in
  180 cases.
- **C11** Negative controls (6.1, 6.3): six negative $3\times3$ minors, for real shifts and for shifts in
  $\frac13\mathbb Z$ and $\frac14\mathbb Z$, with $p\le3$. $\mathbf 1_{[0,1]}$ violates (P3) at
  $x=\frac12$. Also the half-integer extension (22,553 minors $\ge0$).

Recorded run (`supplement/l4_proof_checks_out.txt`, 2026-12-15): `TOTAL 1074888 checks, 0 failures`,
`ALL PASS`, exit status 0, about 23 s on one core. The first line of the output file records the
script's sha256.
