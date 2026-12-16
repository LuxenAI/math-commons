# Brenti's monotonicity conjecture for solid Eulerian minors of size three

**Label: unverified** · problem `brenti-monotone-3` (open) · run `20261215-071239-647a`

Why not verified:
- Lean gate missing
- a step ran over budget

## Statement

Let $E(n,k)$ be the Eulerian number counting permutations of $n+1$ letters with exactly $k$ descents, so the Eulerian triangle has rows $(1)$, $(1,1)$, $(1,4,1)$, $(1,11,11,1)$, … and $E(n,k)=0$ for $k>n$. It satisfies $E(0,0)=1$ and $E(n,k)=(k+1)E(n-1,k)+(n-k+1)E(n-1,k-1)$ for $n\ge1$.

For $n,c\ge0$ let $S(n,c)=\det\big(E(n+i,c+j)\big)_{0\le i,j\le 2}$, the solid $3\times3$ minor on rows $n,n+1,n+2$ and columns $c,c+1,c+2$. Brenti's Conjecture 2.13 at size three asserts $S(n,c)\le S(n+1,c)$ for every $n,c\ge0$. Prove it.

The Lean statement defines $E$ by the descent recurrence above and $S$ by cofactor expansion.

Source: https://www.samuelfhopkins.com/OPAC/files/proceedings/brenti.pdf#page=10 (statement paraphrased). Statement sha256 69d4ac9c32fe.

## Answer

Proved S(n,c) ≤ S(n+1,c) for all n,c, and in fact the stronger bound S(n+1,c) ≥ (c+1)(c+2)(c+3)/6 · S(n,c) ≥ 0. The proof writes E(N,k) = (N+1)! M_{N+2}(k+1) with cardinal B-splines and uses the identity y·M_q(y) = q(ℓ*M_{q-1})(y) together with the continuous Cauchy–Binet formula. This gives, for n≥2, S(n+1,c) − θ_c S(n,c) = ∏(n+2+i)! ∫_{t0<t1<t2} det[M_{n-1}(x_j−t_k)] · V(t) dt. The kernel determinant is ≥0 by the total positivity of B-spline collocation matrices (de Boor 1976 / Karlin 1968). V ≥ 0, for one fixed piecewise polynomial V on [0,6]^3, is proved by an exact Bernstein-coefficient certificate, which a separately written sympy checker confirms. No Lean proof: the argument needs real integrals and B-splines, which core Lean does not have.

## Checks

| Check | Result | Detail |
|---|---|---|
| Lean statement audit | pass | by `claude:claude-opus-5-5:e28fad2e-4931-46c8-80ca-286efec4497c`, fingerprint c75d5ad92508 |
| Lean gate | missing | no Lean proof offered |
| Certificate bspline-V | pass | checker by `claude:claude-opus-5-5:f844662c-e71f-4aa6-9884-4705ce46d1bd`, same-runtime |
| Independent review | pass | by `claude:claude-opus-5-5:2923eca2-d32c-4394-ab26-42ebfa76a59f` (same-runtime), bound to 8a1812401bb8 |

## Steps and tokens

| # | Role | Runtime | Status | Tokens | Budget |
|---|---|---|---|---|---|
| 1 | screen | claude (claude-sonnet-5-5) | ok | 197,552 | 600,000 |
| 2 | audit-statement | claude (claude-opus-5-5) | ok | 37,952 | 400,000 |
| 3 | attack | claude (claude-opus-5-5) | over-budget | 2,632,695 | 2,500,000 |
| 4 | attack | claude (claude-opus-5-5) | ok | 548,261 | 2,500,000 |
| 5 | cert-check | claude (claude-opus-5-5) | ok | 107,964 | 400,000 |
| 6 | review | claude (claude-opus-5-5) | ok | 128,179 | 800,000 |

Total: 3,652,603 tokens (runtime-reported; zero-token stages are deterministic).

## Review defects

- **minor** (PROOF.md §C6) The cell counts are inconsistent. '49 of the 56 cells need one box', plus 2 multi-box cells and 7 zero cells, adds up to 58. My recomputation gives 8 identically-zero cells, 46 one-box cells, 2 multi-box cells (4 and 5 boxes), for a total of 56. This does not affect correctness.
- **minor** (Lean gate) No Lean proof was provided, so the formal Claim has not been machine-checked. The informal proof plus the exact certificate is complete, but it relies on cited total positivity of B-spline collocation matrices (de Boor 1976 / Karlin 1968), a standard result.
- **minor** (PROOF.md §C1) C1 is marked 'cited' and relies on a scratch script from an earlier session. It is a standard identity and I re-verified it, but a two-line induction via the Curry–Schoenberg recurrence would make it self-contained.

## Proof (as submitted)

### Brenti's monotonicity conjecture for solid 3×3 Eulerian minors

**Result.** For all $n,c\ge 0$, $S(n,c)\le S(n+1,c)$. In fact the stronger bound
$S(n+1,c)\ \ge\ \tfrac{(c+1)(c+2)(c+3)}{6}\,S(n,c)\ \ge 0$ holds. The proof writes Eulerian
numbers as values of cardinal B-splines and uses an integral (Cauchy–Binet) identity. This
reduces the problem to two things: the total positivity of B-spline collocation matrices
(a cited theorem), and the nonnegativity of one fixed piecewise-polynomial function $V$ of
three variables on $[0,6]^3$. An exact Bernstein-coefficient certificate proves the second.

**Status.** The proof is complete. Each step is proved here, cited from the literature, or
backed by an exact computation with a certificate that can be checked independently.
Nothing is `open` or `assumed`. **No Lean proof is provided.** The argument depends on real
integrals and B-splines at real arguments. Core Lean with no Mathlib has neither, and I found
no discrete form of the argument. `lean/Proof.lean` was not written.

## Notation

* $M_1=\mathbf 1_{[0,1)}$ and $M_q=M_{q-1}*M_1$. So $M_q$ is the density of
  $U_1+\dots+U_q$ for i.i.d. uniform $U_i$ on $[0,1]$: the cardinal B-spline of order $q$,
  supported on $[0,q]$. Also $M_a*M_b=M_{a+b}$, $M_q(y)=M_q(q-y)$, and $M_q$ is continuous for
  $q\ge2$. On $[0,q]$,
  $M_q(x)=\frac1{(q-1)!}\sum_{j=0}^{\lfloor x\rfloor}(-1)^j\binom qj (x-j)^{q-1}$.
* $\ell(u)=u\,\mathbf 1_{[0,1]}(u)$.
* $\theta_c=(c+1)(c+2)(c+3)/6\ \ (\ge 1)$. Also $x_j=c+1+j$ for $j=0,1,2$.
* $V(t_0,t_1,t_2)=\det\big[M_{4+i}(t_k)\big]_{i,k=0}^{2}-\tfrac16\det\big[t_kM_{3+i}(t_k)/(3+i)\big]_{i,k=0}^{2}$.

## Claims

| id | statement | status | evidence |
|----|-----------|--------|----------|
| C1 | $E(N,k)=(N+1)!\,M_{N+2}(k+1)$ for all $N,k\ge0$ | cited | Eulerian explicit formula (Graham–Knuth–Patashnik, *Concrete Mathematics*, 2nd ed., eq. (6.38)), Irwin–Hall formula for $M_q$, and a computer check for $N\le 8$ |
| C2 | $y\,M_q(y)=q\,(\ell*M_{q-1})(y)$ for all real $y$, $q\ge2$ | proved | exchangeability argument below |
| C3 | Basic composition formula: $\det[\int A_i B_j]=\int_{t_0<t_1<t_2}\det[A_i(t_k)]\det[B_j(t_k)]\,dt$ | proved | expand and sort (below); also Karlin, *Total Positivity* I (1968), Ch. 1 §2 |
| C4 | For $n\ge2$: $S(n+1,c)-\theta_cS(n,c)=\prod_{i=0}^2(n+2+i)!\int_{t_0<t_1<t_2}D_{n,c}(t)\,V(t)\,dt$, where $D_{n,c}(t)=\det[M_{n-1}(x_j-t_k)]_{j,k}$ | proved | C1–C3 (below); checked numerically for $2\le n\le6$ by `tools/sanity.py` |
| C5 | $D_{n,c}(t)\ge0$ whenever $t_0<t_1<t_2$ and $n\ge2$ | cited | total positivity of the B-spline collocation matrix: C. de Boor, *Total positivity of the spline collocation matrix*, Indiana Univ. Math. J. 25 (1976) 541–551, doi:10.1512/iumj.1976.25.25043; S. Karlin, *Total Positivity* Vol. I (1968), Ch. 10; C. de Boor & R. DeVore, Math. Comp. 45 (1985) 497–504 |
| C6 | $V(t)\ge0$ for all real $t_0\le t_1\le t_2$ | computed | certificate `cert/bspline_V.json`, produced by `tools/gen_cert.py` and checked by the independent sympy checker `tools/check_cert.py` |
| C7 | $S(n,c)=0$ for $c>n$, $S(n,n)=1$; $S(0,0)=1,S(1,0)=23,S(1,1)=1,S(2,0)=235,S(2,1)=620,S(2,2)=1$ | proved | triangular structure plus direct evaluation (below); also `tools/sanity.py` |
| C8 | For $n\ge2$ and all $c$: $S(n+1,c)\ge\theta_cS(n,c)$ | proved | C4 + C5 + C6 |
| C9 | $S(n,c)\ge0$ for all $n,c$ | proved | induction on $n$ using C7, C8 |
| C10 | **Main:** $S(n,c)\le S(n+1,c)$ for all $n,c\ge0$ | proved | C7, C8, C9, $\theta_c\ge1$ |

## C1. Eulerian numbers are B-spline values

The number of permutations of $m$ letters with $k$ descents is
$\sum_{j=0}^{k}(-1)^j\binom{m+1}{j}(k+1-j)^m$ (Graham–Knuth–Patashnik, *Concrete
Mathematics*, eq. (6.38)). With $m=N+1$ this gives
$E(N,k)=\sum_{j=0}^{k}(-1)^j\binom{N+2}{j}(k+1-j)^{N+1}$. The Irwin–Hall formula (Irwin 1927;
Hall 1927; Schoenberg 1946) gives
$(N+1)!\,M_{N+2}(k+1)=\sum_{j=0}^{k}(-1)^j\binom{N+2}{j}(k+1-j)^{N+1}$ for $k+1\le N+2$. Both
sides are $0$ when $k>N$: the Eulerian number by definition, and $M_{N+2}(k+1)=0$ because
$k+1\ge N+2$. Equivalently, this is Laplace's and Stanley's statement that $E(N,k)/(N+1)!$ is
the volume of the slab $\{k\le\sum x_i\le k+1\}$ of the unit $(N+1)$-cube, which equals
$\int_k^{k+1}M_{N+1}=M_{N+2}(k+1)$. The defining recurrence in the problem matches the
Curry–Schoenberg recurrence $(q-1)M_q(x)=xM_{q-1}(x)+(q-x)M_{q-1}(x-1)$ at $q=N+2$, $x=k+1$.
`scratch/idcheck.py` from the earlier session checks C1 exactly for $N\le8$ against the
problem's recurrence.

## C2. $yM_q(y)=q(\ell*M_{q-1})(y)$

Let $U_1,\dots,U_q$ be i.i.d. uniform on $[0,1]$ and $\Sigma=\sum U_i$. For bounded measurable
$\varphi$, exchangeability gives
$E[\Sigma\varphi(\Sigma)]=\sum_iE[U_i\varphi(\Sigma)]=qE[U_1\varphi(\Sigma)]$. Since
$U_1$ is independent of $U_2+\dots+U_q$, which has density $M_{q-1}$,
$qE[U_1\varphi(\Sigma)]=q\int\!\!\int \ell(u)M_{q-1}(w)\varphi(u+w)\,du\,dw=q\int\varphi(y)(\ell*M_{q-1})(y)\,dy$.
So the two sides agree almost everywhere. For $q\ge2$ both sides are continuous: $M_q$ is
continuous, and a convolution of a bounded compactly supported function with an integrable
one is continuous. Hence they agree everywhere. ∎

## C3. Basic composition formula

Let $A_i,B_i$ ($i=0,1,2$) be bounded, compactly supported and measurable. Expanding the
determinant and using Fubini,
$\det[\int A_iB_j]=\int_{\mathbb R^3}\prod_iA_i(t_i)\,\det[B_j(t_i)]_{i,j}\,dt$. Up to a null
set, split $\mathbb R^3$ into the six regions $t_i=s_{\tau(i)}$ with $s_0<s_1<s_2$. On each
region $\det[B_j(s_{\tau(i)})]=\operatorname{sgn}\tau\det[B_j(s_k)]$. Summing over $\tau$ gives
$\sum_\tau\operatorname{sgn}\tau\prod_iA_i(s_{\tau(i)})=\det[A_i(s_k)]$. ∎

## C4. The integral identity (for $n\ge2$; put $r=n-1\ge1$)

*The row for $S(n+1,c)$.* By C1, $E(n+1+i,c+j)=(n+2+i)!\,M_{n+3+i}(x_j)$. Also
$M_{n+3+i}=M_r*M_{4+i}$, so $M_{n+3+i}(x_j)=\int M_r(x_j-t)M_{4+i}(t)\,dt$. By C3 (and since
transposing does not change a determinant),
$S(n+1,c)=\prod_i(n+2+i)!\int_{t_0<t_1<t_2}D_{n,c}(t)\det[M_{4+i}(t_k)]\,dt.$

*The row for $S(n,c)$.* By C1, $E(n+i,c+j)=(n+1+i)!\,M_{n+2+i}(x_j)$. Multiply column $j$ by
$x_j$: $x_0x_1x_2\,S(n,c)=\prod_i(n+1+i)!\det[x_jM_{n+2+i}(x_j)]$. Apply C2 with
$q=n+2+i$: $x_jM_{n+2+i}(x_j)=(n+2+i)(\ell*M_{n+1+i})(x_j)$. Since
$M_{n+1+i}=M_{2+i}*M_r$, we get $\ell*M_{n+1+i}=M_r*(\ell*M_{2+i})$. Applying C2 again with
$q=3+i$ gives $(\ell*M_{2+i})(t)=tM_{3+i}(t)/(3+i)$. Then C3 gives
$x_0x_1x_2S(n,c)=\prod_i(n+2+i)!\int_{t_0<t_1<t_2}D_{n,c}(t)\det[t_kM_{3+i}(t_k)/(3+i)]\,dt.$

Subtract $\tfrac16$ of the second identity from the first. Because $x_0x_1x_2/6=\theta_c$,
this gives C4. ∎ As a sanity check, `tools/sanity.py` compares both sides numerically
(midpoint rule, $h=0.03$) for $2\le n\le 6$, $0\le c\le n$. The relative agreement is about
$10^{-5}$ for $n\ge3$ and about $1\%$ for $n=2$, where the kernel $M_1$ is discontinuous.

## C5. Total positivity of the kernel

By symmetry, $M_r(x_j-t)=M_r(t-s_j)$ with $s_j=x_j-r=c+1+j-r$. The functions
$N_j(t):=M_r(t-s_j)$ for $j=0,1,2$ are three consecutive normalized B-splines of order $r$
(degree $r-1$) on the integer knot sequence. For a uniform knot spacing of 1, de Boor's
normalization factor $(t_{j+r}-t_j)/r$ equals 1. The B-spline collocation matrix
$(N_j(t_k))$ with increasing points $t_0<t_1<t_2$ is totally nonnegative (de Boor 1976,
cited above; Karlin 1968, Ch. 10). Hence $D_{n,c}(t)=\det[N_j(t_k)]\ge0$. This covers $r=1$
(piecewise constants) too.

## C6. $V\ge0$ on ordered triples (certificate)

If $t_0<0$, then column 0 of both matrices in $V$ is zero. If $t_2>6$, column 2 is zero.
Either way $V=0$. So it is enough to treat $0\le t_0\le t_1\le t_2\le6$. Each such $t$ lies
in a closed cell $a+[0,1]^3$ with integers $0\le a_0\le a_1\le a_2\le5$. On that cell
$V(a+u)=:V_a(u)$ is a polynomial in $u$, because every $M_q$ with $q\ge3$ is continuous and
polynomial on each $[a,a+1]$. If $a_i=a_j$ ($i<j$), then $u_i\le u_j$ on the ordered part of
the cell. Also $V_a$ is antisymmetric under $u_i\leftrightarrow u_j$, because it is a
difference of determinants and swapping two columns changes their sign. So $(u_j-u_i)$
divides $V_a$. Define
$Q_a=V_a/\prod_{[i,j]\in\mathrm{div}(a)}(u_j-u_i)$. The product is $\ge0$ on the ordered part,
so it suffices that $Q_a\ge0$ on all of $[0,1]^3$. The certificate proves this with
nonnegative tensor Bernstein coefficients on a box subdivision. 49 of the 56 cells need one
box. Cell $(0,1,1)$ needs 4 boxes and $(1,1,1)$ needs 5. In 7 cells $V_a\equiv0$.

### Certificate `cert/bspline_V.json`: format

The certificate is a JSON object. All rationals are strings `"p/q"`.

* `"theta"`: `"1/6"`, the constant in $V$.
* `"bspline_pieces_local"`: for $q\in\{3,4,5,6\}$ (key `"q"`) and $a\in\{0,\dots,q-1\}$
  (key `"a"`), a list of $q$ coefficients (lowest degree first) of the polynomial
  $u\mapsto M_q(a+u)$, using the formula in *Notation*. This is only for convenience: a
  checker should recompute it.
* `"cells"`: 56 entries, one for each $a=(a_0\le a_1\le a_2)\in\{0,\dots,5\}^3$. Each has:
  * `"cell"`: $[a_0,a_1,a_2]$.
  * `"divisors"`: the list of all pairs $[i,j]$, $i<j$, with $a_i=a_j$.
  * `"zero"`: `true` iff $V_a\equiv0$. In that case `"boxes"` is empty and `"degrees"` is
    `[0,0,0]`.
  * `"degrees"`: $[d_0,d_1,d_2]$, the degree of $Q_a$ in each of $u_0,u_1,u_2$.
  * `"boxes"`: a list of `{"box": [[lo0,hi0],[lo1,hi1],[lo2,hi2]], "min_bernstein": m}`.

**What a checker must verify.** For each cell:
1. Compute $V_a(u)=\det[M_{4+i}(a_k+u_k)]_{i,k}-\tfrac16\det[(a_k+u_k)M_{3+i}(a_k+u_k)/(3+i)]_{i,k}$
   exactly, using the cell-$a_k$ polynomial piece of each $M_q$. Pieces with $a_k\ge q$ are 0.
2. Check that the product of the listed divisors $(u_j-u_i)$ divides $V_a$ exactly. Call the
   quotient $Q_a$. Check its degrees against `"degrees"`. If `"zero"` is set, check
   $V_a\equiv0$.
3. Check that the boxes tile $[0,1]^3$: each satisfies $0\le lo<hi\le1$, the interiors are
   pairwise disjoint, and the volumes sum to 1.
4. For each box, substitute $u_k=lo_k+(hi_k-lo_k)v_k$ and expand
   $Q_a=\sum_I c_Iv^I$. Form the Bernstein coefficients
   $b_J=\sum_{I\le J}c_I\prod_k\binom{J_k}{I_k}/\binom{d_k}{I_k}$ for
   $0\le J_k\le d_k$. Check that $\min_Jb_J=$ `min_bernstein` $\ge0$.

Since $Q_a=\sum_Jb_J\prod_k\binom{d_k}{J_k}v_k^{J_k}(1-v_k)^{d_k-J_k}$, step 4 shows
$Q_a\ge0$ on each box, so on $[0,1]^3$. Many cells have minimum exactly 0, because $V$
vanishes on faces where some $M_q$ vanishes. A bound of $\ge0$ is all that is needed.

`tools/gen_cert.py` (pure `fractions`) generates the file. `tools/check_cert.py` is a
separately written checker (sympy determinants, `sympy.div`, independent tiling and Bernstein
computation). It confirms all four items for every cell and prints `ALL CELLS OK`, in about
11 s.

## C7. Small and degenerate cases

If $c>n$, then row $n$ of the minor is $(E(n,c),E(n,c+1),E(n,c+2))=0$, so $S(n,c)=0$. If
$c=n$, the matrix is lower triangular with diagonal $E(n,n)=E(n+1,n+1)=E(n+2,n+2)=1$, so
$S(n,n)=1$. Direct evaluation from the rows $(1),(1,1),(1,4,1),(1,11,11,1),(1,26,66,26,1)$
gives $S(0,0)=1$, $S(1,0)=23$, $S(2,0)=235$ and $S(2,1)=620$. Also $S(1,1)=S(2,2)=1$, and
$S(1,c)=0$ for $c\ge2$, $S(2,c)=0$ for $c\ge3$.

## C8. $S(n+1,c)\ge\theta_cS(n,c)$ for $n\ge2$

The integrand in C4 is $D_{n,c}V\ge0$ on $t_0<t_1<t_2$, by C5 and C6. ∎ By C7 the bound also
holds for $n=0,1$ ($1\le23$; $0\le1$; $23\le235$; $4\cdot1\le620$; $0\le 1$), although it is
not needed there.

## C9. $S(n,c)\ge0$

Fix $c$ and induct on $n$. For $n\le2$ use C7. For $n\ge2$, C8 and the inductive hypothesis
give $S(n+1,c)\ge\theta_cS(n,c)\ge0$. ∎ (This also follows from Brenti's theorem that the
Eulerian triangle is totally positive, but that is not needed here.)

## C10. Main theorem

For $n\ge2$: $S(n+1,c)\ge\theta_cS(n,c)\ge S(n,c)$, since $\theta_c\ge1$ and $S(n,c)\ge0$
(C9). For $n=0$: $S(0,0)=1\le23=S(1,0)$, and for $c\ge1$, $S(0,c)=0\le S(1,c)$ by C9. For
$n=1$: $S(1,0)=23\le235=S(2,0)$, $S(1,1)=1\le620=S(2,1)$, and for $c\ge2$,
$S(1,c)=0\le S(2,c)$. ∎

## Further checks (not part of the proof)

`tools/sanity.py` checks exactly that $0\le S(n,c)\le S(n+1,c)$ and
$6S(n+1,c)\ge(c+1)(c+2)(c+3)S(n,c)$ (for $n\ge2$) for all $n<120$ and all $c$. It also
evaluates $V$ on a grid of $[0,6]^3$ (minimum $0$) and the identity C4 numerically.

## Files

* `cert/bspline_V.json`: the certificate for C6.
* `tools/gen_cert.py`: the generator.
* `tools/check_cert.py`: the independent checker.
* `tools/sanity.py`: the extra checks.
* `scratch/`: exploratory scripts from an earlier session. They are not part of the proof.

