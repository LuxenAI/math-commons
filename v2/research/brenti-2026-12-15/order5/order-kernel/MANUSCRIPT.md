Status: unverified candidate, computer-assisted, no Lean formalisation, not reviewed by a different GitHub owner.

# Brenti's total-positivity conjecture for the Eulerian triangle at order five: a computer-assisted proof through a B-spline order kernel

Date: 2026-12-15. Every path in this file is relative to `order-kernel/`, that is to
`v2/research/brenti-2026-12-15/order5/order-kernel/`. This is the single manuscript for the argument
(defect D1). It restates, re-derives and cross-references the evidence that is spread over
`../../../../runs/brenti-order5/20261215-073521-c4e1/work/PROOF.md` (the "run PROOF.md"),
`theory/PROOF-DRAFT.md`, `certifier/`, `checker/`, `checker-c/`, `referee/`, `critic/`,
`literature/` and `CITATIONS.md`. Two new items are added here: Lemma T (§3.4), which removes the
Schoenberg–Whitney citation from the proof, and the auxiliary checks in `manuscript-aux/`.

## 0. Overview

### 0.1 Result

Let $E(n,k)$ be the number of permutations of $[n+1]$ with exactly $k$ descents ($n,k\in\mathbb N$),
so $E(n,k)=0$ for $k>n$.

> **Theorem 1.** For all naturals $a_0<a_1<\dots<a_4$ and $b_0<b_1<\dots<b_4$,
> $$\det\big(E(a_i,b_j)\big)_{0\le i,j\le 4}\ \ge\ 0 .$$
> More precisely, for every $r\le5$, every $r\times r$ minor $\det(E(a_i,b_j))_{i,j<r}$ is $\ge0$, and it
> is $>0$ if and only if $b_s\le a_s$ for every $s$.

### 0.2 Structure of the proof

For $1\le m\le 5$ put $D_m(n,k)=\det(E(n+i,k+j))_{0\le i,j<m}$ (contiguous minors), and fix
$a_0(m)=1,4,5,7$ for $m=2,3,4,5$.

1. **Integral representation (L1–L3, proved in §2).** For $n\ge a_0-1$ and $p=n+2-a_0$,
   $D_m(n,k)=\prod_{i<m}(n+i+1)!\int_{s_0<\dots<s_{m-1}}K_{m,a_0}(s)\,G_{p,k}(s)\,ds$, with the order
   kernel $K_{m,a_0}(s)=\det[M_{a_0+i}(s_l)]$ and the collocation factor
   $G_{p,k}(s)=\det[M_p(k+1+j-s_l)]$. Here $M_q$ is the cardinal B-spline of order $q$.
2. **Collocation factor (L4, §3).** $G_{p,k}\ge0$ on ordered points. This is the classical total
   nonnegativity of B-spline collocation matrices and is the **only external theorem the proof cites**.
   Strict positivity of $G$ at the points the proof uses is proved here (Lemma 3.2 and Lemma T). It does
   not need the Schoenberg–Whitney theorem.
3. **Theorem A (computer-assisted, §4).** $K_{m,a_0}\ge0$ on ordered points for
   $(m,a_0)\in\{(2,1),(3,4),(4,5),(5,7)\}$. The proof is a Bernstein-subdivision certificate, checked
   exactly by three separately written checkers (§4.6; all under one operator).
4. **Theorem B (strictness, §5).** $D_m(n,k)>0$ for all $1\le m\le5$ and $0\le k\le n$. This follows
   from items 1–3, the exact values S1 of $K$ at half-integer staircases, and the exact values S2 for the
   finite range $n\le a_0-2$.
5. **Fekete-type reduction (C1–C3, proved in §6).** Strict positivity of the contiguous minors of
   order $\le r$ is **sufficient** for: every minor of order $\le r$ is $\ge0$, and $>0$ iff admissible.
   With $r=5$ this gives Theorem 1.

| id | statement | status | section | evidence |
|---|---|---|---|---|
| L0 | Eulerian recurrence; $E(n,k)>0$ iff $0\le k\le n$ | proved | 2.1 | `manuscript-aux/aux_checks_out.txt` P0 |
| L1 | $E(N,k)=(N+1)!\,M_{N+2}(k+1)$ | proved | 2.2 | `aux_checks` L1, `certifier/strict_check.py` T1, `checker/verify.py` C0b, `checker-c` selftest |
| L2 | $M_a*M_b=M_{a+b}$ | proved | 2.3 | |
| L3, R1 | basic composition formula; integral representation | proved | 2.4 | exact check `referee/ref_identity.py`, `referee/ref_identity5.py` (D5) |
| L4-TN | $\det[M_p(y_l-j_r)]\ge0$ | **cited** | 3.2 | bounded exact check `critic/l4_check.py` |
| Lemma 3.2 | $G$ triangular with positive diagonal on the two strips | proved | 3.3 | `critic/l4_check.py` part T, `aux_checks` W |
| Lemma T | $G>0$ at every half-integer staircase in the window | proved (new here, unreviewed) | 3.4 | `aux_checks` T1–T3, `critic/l4_check.py` part C |
| A | $K_{m,a_0}\ge0$ | computer-assisted | 4 | 4 certificates, 3 checkers |
| S1 | $K_{m,a_0}(\sigma+l)_{l<m}>0$, $\sigma\in\{\frac12,\dots,a_0-\frac12\}$ | exact computation | 5.2 | `strict_check.py`, `verify.py`, `aux_checks` |
| S2 | $D_m(n,k)>0$ for $n\le a_0-2$ | exact computation | 5.3 | same |
| B | $D_m(n,k)>0$ for all $m\le5$, $0\le k\le n$ | proved from the above | 5.4 | |
| C1–C3 | zero block, three-term identity, reduction | proved | 6 | `referee/ref_misc_out.txt` (random checks of C2) |

### 0.3 Repair of the earlier referee's defects

| defect | what was wrong | repair in this file |
|---|---|---|
| D1 | no single manuscript | this file states and proves every link, and points to the evidence for every computation |
| D2 | L4 citation not pinned to theorem numbers | §3.2 states L4-TN with exact hypotheses and pins it to Karlin 1968, Ch. 10, Thm 4.1, de Boor 1976, de Boor–DeVore 1985, Thm 2, and Floater 2022, Thm 2. **The pin is secondary only:** no primary text was read and no page numbers were obtained (`CITATIONS.md` §2a). Strictness no longer depends on a citation (§3.3–3.4). The Schoenberg–Whitney 1953 paper is no longer cited for strictness, because it concerns Pólya frequency functions and $M_p$ is not one (§3.5) |
| D3 | "equivalent" where only "sufficient" holds | §6.3 states C3 as a sufficient condition and gives the counterexample to the converse for general triangular matrices |
| D4 | `stats.minors` disagrees with the leaf counts; `stats.time` makes hashes vary | §4.7: `stats.minors` also counts the minors evaluated at split nodes (recomputed exactly). `stats.time` is wall time; regenerated files are byte-identical apart from that value (checked today). No certificate file was edited |
| D5 | midpoint rule cited for R1 | §2.5 cites the exact rational checks `referee/ref_identity.py` (17 cases) and `referee/ref_identity5.py` (5 cases, including $m=5$, $a_0=7$), re-run today |
| D6 | gluing Theorem G in the main proof | Theorem G is not used anywhere here. `theory/PROOF-DRAFT.md` §5 is unreviewed supplementary material only (§7.1) |

## 1. Statement

### 1.1 The Eulerian triangle

$E(n,k)$ counts permutations of $\{1,\dots,n+1\}$ with exactly $k$ descents. The first rows are
$(1)$, $(1,1)$, $(1,4,1)$, $(1,11,11,1)$. Set $E(n,k)=0$ for $k<0$ or $k>n$.

### 1.2 Brenti's conjecture: source and quotation status

**Only secondary quotations were available.** The primary PDF was not fetched (`CITATIONS.md` §0:
`arxiv.org`, `export.arxiv.org` and `samuelfhopkins.com` were unreachable). The following fragments are
search-snippet text of F. Brenti, *Some open problems on Coxeter groups and unimodality*,
arXiv:2410.09897v1, published in Proc. Sympos. Pure Math. 110 (2024), Conjecture 2.12. The repository pins
it at proceedings p. 10, a page that was not re-read:

> "the matrix $A := (A(n+1,k))_{n,k\in\mathbb N}$ is totally positive"

> "$(A(n+1,k))_{0\le n,k\le 44}$ is TP"

The conjecture goes back to an earlier survey of Brenti, where it is Conjecture 6.10. Whether that survey
is *Combinatorics and total positivity*, J. Combin. Theory Ser. A 71 (1995) 175–218, or the 1996 Kluwer
chapter *The applications of total positivity to combinatorics, and conversely* (Gasca–Micchelli eds.,
pp. 451–473) is unresolved. Secondary sources date it "1996" (`CITATIONS.md` §1.2). In this literature,
"totally positive" means that every minor is $\ge0$. This is quoted from Mao, arXiv:2608.29224 (snippet):
"A matrix is called totally positive if its minors of all orders are nonnegative. It is totally positive
of order r (TP$_r$) if its minors of all orders at most r are nonnegative."

### 1.3 How the order-five claim sits inside the conjecture

- If Brenti's $A(n,k)$ counts permutations of $[n]$ with $k$ descents, his matrix $(A(n+1,k))$ is exactly
  $E$. If it counts $k-1$ descents (1-based), his matrix is $E$ preceded by a zero column. A minor using a
  zero column vanishes, so total nonnegativity of each order is the same for both. Starting the rows at
  $n=1$ removes row $(1,0,0,\dots)$ and changes nothing either (`CITATIONS.md` §1.3).
- The campaign target (`../../../../bank/open/brenti-order5.json`, Lean `Claim` in
  `../../../../lean/brenti-order5/Statement.lean`) is the statement of Theorem 1 for minors of order
  exactly 5. Theorem 1 proves TP$_5$: all minors of order $\le5$ are $\ge0$, with the exact sign pattern.
- Brenti's conjecture is TP$_r$ for every $r$. Theorem 1 is its $r\le5$ case. Published progress stops
  at $r=3$ (Mao, arXiv:2608.29224, Theorem 1.1). For $r=4$ see §6.5.

### 1.4 Notation

- For finite increasing index tuples $\alpha=(a_1<\dots<a_m)$ and $\beta=(b_1<\dots<b_m)$,
  $[\alpha\mid\beta]=\det(L(a_i,b_j))_{i,j}$ for the matrix $L$ under discussion, with rows and columns
  always in increasing order. The minor is **admissible** if $b_s\le a_s$ for all $s$. The
  **dispersion** of $\alpha$ is $d(\alpha)=a_m-a_1-(m-1)\ge0$; $d(\alpha)=0$ means consecutive indices.
- $D_m(n,k)=\det(E(n+i,k+j))_{0\le i,j<m}$. It is admissible iff $k\le n$.
- $M_1=\mathbf 1_{[0,1)}$ and $M_{q+1}=M_q*M_1$, i.e. $M_{q+1}(x)=\int_0^1M_q(x-u)\,du=\int_{x-1}^xM_q$.
  This is the cardinal B-spline of order $q$ (degree $q-1$) with knots $0,1,\dots,q$.
- $K_{m,a}(s)=\det[M_{a+i}(s_l)]_{i,l=0}^{m-1}$ (rows are orders, columns are points) and
  $G_{p,k}(s)=\det[M_p(k+1+j-s_l)]_{l,j=0}^{m-1}$ (rows are points). Points are always ordered,
  $s_0<s_1<\dots<s_{m-1}$.
- $\Sigma_{a_0}=\{\tfrac12,\tfrac32,\dots,a_0-\tfrac12\}$, and $s^\sigma=(\sigma,\sigma+1,\dots,\sigma+m-1)$.
- In Theorem 1 the letters $a_i,b_j$ are row and column indices, as in the target statement. From here
  on, $a_0=a_0(m)$ denotes the kernel offset of §0.2, and minors are indexed by $\alpha=(a_1<\dots<a_m)$
  and $\beta=(b_1<\dots<b_m)$.

## 2. The integral representation (L1–L3)

### 2.1 L0: the Eulerian recurrence

**L0.** $E(0,0)=1$, and for $n\ge1$ and all integers $k$,
$E(n,k)=(k+1)E(n-1,k)+(n-k+1)E(n-1,k-1)$. Moreover $E(n,k)>0$ iff $0\le k\le n$.

*Proof.* Delete the letter $n+1$ from a permutation of $[n+1]$. This gives a permutation $w$ of $[n]$,
and $w$ has $n+1$ slots where $n+1$ can be reinserted. If $w$ has $j$ descents, inserting $n+1$ at the end
or inside a descent keeps $j$ descents ($j+1$ slots). Inserting it at the front or inside an ascent gives
$j+1$ descents ($n-j$ slots). Hence $E(n,k)=(k+1)E(n-1,k)+(n-(k-1))E(n-1,k-1)$. For $0\le k\le n$ the
identity permutation (for $k=0$), or induction on $n$ using the first term (for $k\le n-1$) or the
second term (for $k=n$), gives $E(n,k)>0$. ∎

`manuscript-aux/aux_checks.py` part P0 compares the recurrence with a brute-force descent count for
$n\le7$.

### 2.2 Cardinal B-splines and L1

**(F1) Truncated powers.** With $(y)_+^0=\mathbf 1[y\ge0]$,
$$M_q(x)=\frac1{(q-1)!}\sum_{i=0}^{q}(-1)^i\binom qi(x-i)_+^{q-1}.$$
*Proof.* For $q=1$ the right side is $\mathbf 1[x\ge0]-\mathbf 1[x\ge1]=M_1(x)$. If it holds for $q$, then
$\int_{x-1}^x(y-i)_+^{q-1}dy=[(x-i)_+^q-(x-i-1)_+^q]/q$, also for $q-1=0$. So
$M_{q+1}(x)=\frac1{q!}\sum_i(-1)^i\big[\binom qi+\binom q{i-1}\big](x-i)_+^q$, and Pascal's rule finishes
the induction. ∎

**(F2) Elementary properties.**
- $M_q(x)=0$ for $x<0$ and for $x\ge q$. By induction, $\int_{x-1}^xM_q=0$ when $x\le0$ or $x-1\ge q$.
- On each cell $[c,c+1)$, $M_q$ is a polynomial of degree $\le q-1$, by (F1).
- $M_q(x)=x^{q-1}/(q-1)!$ on $[0,1)$, from the $i=0$ term of (F1). In particular
  $M_q(\tfrac12)=2^{1-q}/(q-1)!>0$.
- $M_q$ is continuous for $q\ge2$, as an integral of a bounded function.

**(F3) Symmetry.** For $q\ge2$, $M_q(x)=M_q(q-x)$ for all $x$. *Proof.* $M_1(x)=M_1(1-x)$ except at
$x\in\{0,1\}$. If $M_q(y)=M_q(q-y)$ for almost every $y$, then
$M_{q+1}(q+1-x)=\int_0^1M_q(q+1-x-u)\,du=\int_0^1M_q(x-1+u)\,du=\int_0^1M_q(x-v)\,dv=M_{q+1}(x)$
for every $x$. ∎

**(F4) Cox–de Boor.** For $q\ge2$ and every real $x$,
$(q-1)M_q(x)=x\,M_{q-1}(x)+(q-x)\,M_{q-1}(x-1)$.
*Proof.* Insert (F1) for $q-1$ into the right side and shift the summation index in the second sum. The
coefficient of $(-1)^i(x-i)_+^{q-2}/(q-2)!$ is
$x\binom{q-1}i-(q-x)\binom{q-1}{i-1}=x\binom qi-q\binom{q-1}{i-1}=(x-i)\binom qi$,
because $q\binom{q-1}{i-1}=i\binom qi$. Finally $(x-i)(x-i)_+^{q-2}=(x-i)_+^{q-1}$, including $q=2$. The
sum is $(q-1)M_q(x)$ by (F1). ∎

**L1.** For all $N\ge0$ and all integers $k$, $E(N,k)=(N+1)!\,M_{N+2}(k+1)$.
*Proof.* Put $F(N,k)=(N+1)!M_{N+2}(k+1)$. Apply (F4) with $q=N+2$ and $x=k+1$, and multiply by $N!$:
$F(N,k)=(k+1)F(N-1,k)+(N+1-k)F(N-1,k-1)$ for $N\ge1$. This is the recurrence L0. The initial row is
$F(0,k)=M_2(k+1)=\delta_{k0}$ ($M_2$ is the hat function with $M_2(1)=1$ and $M_2(0)=M_2(2)=0$), which
is $E(0,k)$. Both sides vanish for $k<0$ and $k>N$ by (F2) and L0. Induction on $N$ gives $F=E$. ∎

Exact checks: `aux_checks.py` L1 ($N<30$, $-2\le k\le N+2$), `certifier/strict_check.py` T1 ($N\le25$),
`checker/verify.py` C0b ($N\le12$), `checker-c` selftest.eulerian ($N\le12$, from both adjacent pieces).
The identity is classical in other forms (Laplace/Stanley slab volumes; Wang–Xu–Xu, arXiv:0808.2349,
Thm 1.1; GKP (6.38)). Those citations are attribution only.

### 2.3 L2: convolution

**L2.** For integers $a,b\ge1$, $M_a*M_b=M_{a+b}$ at every point.
*Proof.* Convolution of bounded, compactly supported measurable functions is defined at every point, and
it is associative there by Fubini. Induct on $b$: $b=1$ is the definition, and
$M_a*M_{b+1}=M_a*(M_b*M_1)=(M_a*M_b)*M_1=M_{a+b}*M_1=M_{a+b+1}$. ∎

Fix $a_0\ge1$ and $n\ge a_0-1$, and put $p=n+2-a_0\ge1$. Since $(a_0+i)+p=n+i+2$, L1 and L2 give
$$E(n+i,k+j)=(n+i+1)!\int_{\mathbb R}M_{a_0+i}(s)\,M_p(k+1+j-s)\,ds .\tag{2.1}$$

### 2.4 L3: basic composition formula, and the representation R1

**L3 (Andréief 1886; Karlin 1968, Ch. 1, Eq. (2.5); attribution only).** Let $f_i,g_j$ ($0\le i,j<m$) be
bounded, measurable and compactly supported on $\mathbb R$. Then
$$\det\Big[\int f_i\,g_j\Big]_{i,j}=\int_{s_0<\dots<s_{m-1}}\det[f_i(s_l)]_{i,l}\;\det[g_j(s_l)]_{l,j}\,ds .$$
*Proof.* Expand the left side over permutations $\pi$ and use Fubini (the integrands are bounded with
compact support):
$$\det\Big[\int f_ig_j\Big]=\sum_\pi\operatorname{sgn}\pi\prod_i\int f_i\,g_{\pi(i)}=\int_{\mathbb R^m}\prod_if_i(s_i)\,\det[g_j(s_i)]_{i,j}\,ds.$$
Split $\mathbb R^m$ into the $m!$ open chambers $\{s_{\tau(0)}<\dots<s_{\tau(m-1)}\}$. The diagonals have
measure zero. On the chamber of $\tau$, substitute $u_l=s_{\tau(l)}$. The matrix $[g_j(s_i)]_{i,j}$ is
$[g_j(u_l)]_{l,j}$ with its rows permuted by $\tau^{-1}$, so its determinant is
$\operatorname{sgn}\tau\cdot\det[g_j(u_l)]$. Summing over $\tau$ gives
$\sum_\tau\operatorname{sgn}\tau\prod_lf_{\tau(l)}(u_l)=\det[f_i(u_l)]_{i,l}$. ∎

No continuity is needed, so $p=1$ and $a_0=1$ (indicator functions) are allowed. Apply L3 to
$f_i=M_{a_0+i}$ and $g_j(s)=M_p(k+1+j-s)$, and pull the row factors $(n+i+1)!$ out of (2.1):

> **R1.** For $a_0\ge1$, $m\ge1$, $n\ge a_0-1$, $p=n+2-a_0$ and every integer $k$,
> $$D_m(n,k)=\prod_{i<m}(n+i+1)!\;\int_{s_0<\dots<s_{m-1}}K_{m,a_0}(s)\,G_{p,k}(s)\,ds .$$

### 2.5 Exact check of R1 (D5)

The run PROOF.md and the theory draft checked R1 with a midpoint rule (`theory/identity_check.py`). That
check is superseded. The exact checks are:

- `referee/ref_identity.py`: exact rational integration of the piecewise-polynomial integrand over all
  ordered cell patterns, compared with Bareiss determinants of Eulerian numbers. 17 cases with
  $m=2,3,4$ and $a_0\in\{1,2,3,4,5\}$. They include $p=1$, $k=0$ and $k=n$; for example
  $(m,n,k,a_0)=(4,7,3,5)$ gives $D=923997656073147734232$ on both sides.
- `referee/ref_identity5.py`: the same by symmetrisation inside equal cells. 5 cases, including
  $(m,n,k,a_0)=(5,6,0,7)$, $(5,6,6,7)$ ($p=1$) and $(5,8,3,7)$. The last gives
  $D=964113981417189254044351580831352$ on both sides.

Every case prints `EQUAL` (`referee/ref_identity_out.txt`, `referee/ref_identity5_out.txt`). Both were
re-run on 2026-12-15 in 47 s and 27 s (`manuscript-aux/rerun_out.txt`). R1 is proved in general above.
These checks guard against convention errors: row versus column orientation, index shifts, the half-open
convention, and $p=1$.

## 3. The collocation factor (L4)

### 3.1 $G$ as a B-spline collocation determinant

For $p\ge2$, (F3) gives $M_p(k+1+j-s_l)=M_p(y_l-j)$ with $y_l=s_l+p-k-1$. So
$G_{p,k}(s)=\det[N_j(y_l)]_{l,j<m}$, where $N_j=M_p(\cdot-j)$ is the B-spline of order $p$ with the simple
knots $j,j+1,\dots,j+p$, and $y_0<\dots<y_{m-1}$. On unit knots the cardinal normalisation (integral 1)
and the partition-of-unity normalisation coincide. So $G$ is a square minor of the B-spline collocation
matrix $(N_j(y_l))_{l,j}$, with increasing points and increasing B-spline indices.

### 3.2 L4-TN (cited)

> **L4-TN.** Let $p\ge1$, let $y_0<\dots<y_{m-1}$ be real and let $j_0<\dots<j_{m-1}$ be integers. Then
> $\det[M_p(y_l-j_r)]_{l,r<m}\ge0$.

**Hypotheses in the sources.** A nondecreasing knot sequence, here $\mathbb Z$ with simple knots. B-splines
of order $p$ normalised to a partition of unity, here $M_p(\cdot-j)$. Strictly increasing points and
indices. The right-continuous convention at knots, which matches $M_1=\mathbf 1_{[0,1)}$. For $p\ge2$
knots play no role, since $M_p$ is continuous, and R1 needs $G\ge0$ only almost everywhere.

**Citations.** Access codes, from `CITATIONS.md` §2a: S = statement seen in a secondary source or
snippet; B = bibliographic data only.
- S. Karlin, *Total Positivity*, Vol. I, Stanford Univ. Press, 1968, **Ch. 10, Theorem 4.1** (S, through
  arXiv:1212.2777 and Floater, Calcolo 61 (2024)): "the kernel $N_{i,k}(x)$, depending on the variables
  $i$ and $x$, is totally positive". **Page not found.**
- C. de Boor, *Total positivity of the spline collocation matrix*, Indiana Univ. Math. J. **25** (1976)
  541–551 (B + S). **Theorem number not confirmed.**
- C. de Boor and R. DeVore, *A geometric proof of total positivity for spline interpolation*,
  Math. Comp. **45** (1985) 497–504, **Theorem 2** (S).
- M. S. Floater, *The Schoenberg–Whitney theorem and total positivity*, lecture notes, Univ. Oslo, 2022,
  **Theorem 2** (S; snippet fragment: for increasing points and increasing indices the collocation
  matrix "has non-negative determinant").

**Pinning status.** The theorem numbers come from secondary citations. No primary text was read and no
page number was confirmed (`CITATIONS.md`: `l4_pinned = false`). D2 is therefore repaired only up to this
level.

**Lemma 3.1 ($p=1$, proved).** $G_{1,k}(s)\in\{0,1\}$ for ordered $s$. *Proof.*
$M_1(k+1+j-s_l)=\mathbf 1[k+j<s_l\le k+j+1]$. So row $l$ has at most one nonzero entry, a $1$ in column
$j(l)=\lceil s_l\rceil-k-1$, and $j(l)$ is nondecreasing in $l$. If the determinant is nonzero, then
$l\mapsto j(l)$ is a nondecreasing bijection of $\{0,\dots,m-1\}$, hence the identity, and the matrix is
$I$. ∎

**Consequence.** $G_{p,k}(s)\ge0$ for all ordered $s$, all $p\ge1$ and all $k$. For $p\ge2$ use L4-TN
with $j_r=r$ and $y_l=s_l+p-k-1$ (§3.1); for $p=1$ use Lemma 3.1.

### 3.3 Where strict positivity of $G$ is needed; the triangular strips

Strictness is needed at one staircase $s^\sigma=(\sigma,\sigma+1,\dots,\sigma+m-1)$ with
$\sigma\in\Sigma_{a_0}$ (§5.1). Put $\mu_i=M_p(i+\tfrac12)$ for $i\in\mathbb Z$. By (F2) and (F3),
$\mu_i=0$ unless $0\le i\le p-1$, and $\mu_0=\mu_{p-1}=M_p(\tfrac12)>0$ (for $p=1$, $\mu_0=1$). With
$h:=k+\tfrac12-\sigma\in\mathbb Z$,
$$G_{p,k}(s^\sigma)=\det\big[M_p(k+1+j-\sigma-l)\big]_{l,j<m}=\det\big[\mu_{h+j-l}\big]_{l,j<m}.\tag{3.1}$$

**Lemma 3.2 (triangular strips; observation of `critic/l4_check.py`).**
- (i) If $k\le a_0-1$, take $\sigma=k+\tfrac12\in\Sigma_{a_0}$, so $h=0$. Entries with $j<l$ vanish, the
  matrix is upper triangular, and $G=\mu_0^m>0$.
- (ii) If $n-k\le a_0-1$, take $\sigma=k-n+a_0-\tfrac12\in\Sigma_{a_0}$, so $h=p-1$. Entries with $j>l$
  vanish, the matrix is lower triangular, and $G=\mu_{p-1}^m>0$.

*Proof.* (i) $h+j-l<0$ for $j<l$. (ii) $h+j-l\ge p$ for $j>l$. Membership in $\Sigma_{a_0}$ is the
stated inequality together with $0\le k\le n$. ∎

So strictness of $G$ is an issue only in the interior $k\ge a_0$, $n-k\ge a_0$ (hence $n\ge2a_0$). There
the proof takes $\sigma=a_0-\tfrac12$, so $h=k-a_0+1\in[1,p-1]$. Two independent arguments cover the
interior: Lemma T below (proved here) and the Schoenberg–Whitney criterion (§3.5, cited). Either one
suffices.

### 3.4 Lemma T: strictness at half-integer staircases without Schoenberg–Whitney

> **Lemma T.** For every $p\ge1$, $m\ge1$ and integer $0\le h\le p-1$,
> $\det[\mu_{h+j-l}]_{l,j<m}>0$, where $\mu_i=M_p(i+\frac12)$.

*Proof.*

(a) *The sequence.* Put $V_q(h)=2^{q-1}(q-1)!\,M_q(h+\tfrac12)$. Then $V_1(0)=1$, and (F4) at
$x=h+\tfrac12$, multiplied by $2^{q-1}(q-2)!$, gives
$$V_q(h)=(2h+1)V_{q-1}(h)+(2q-2h-1)V_{q-1}(h-1)\qquad(q\ge2).$$
So the $V_q(h)$ are positive integers for $0\le h\le q-1$ and vanish otherwise. They are the type-B
Eulerian numbers $B(q-1,h)$: for example $V_4=(1,23,23,1)$.

(b) *The generating polynomial.* $P_q(z)=\sum_hV_q(h)z^h$ satisfies
$P_q=(1+(2q-3)z)P_{q-1}+2z(1-z)P'_{q-1}$, read off from (a):
$\sum_h(2h+1)V_{q-1}(h)z^h=P_{q-1}+2zP'_{q-1}$ and
$\sum_h(2q-2h-1)V_{q-1}(h-1)z^h=z[(2q-3)P_{q-1}-2zP'_{q-1}]$.

(c) *Real roots.* Claim: $P_q$ has degree $q-1$ and $q-1$ distinct negative roots. For $q=1,2$,
$P_1=1$ and $P_2=1+z$. For the step, let $f=P_{q-1}$ have degree $d=q-2\ge1$, leading coefficient
$c>0$, $f(0)>0$, and simple roots $r_1>\dots>r_d$, all negative. Put $g=P_q$.
- The leading coefficient of $g$ is $(2q-3)c-2dc=c>0$, so $\deg g=d+1$.
- $g(r_i)=2r_i(1-r_i)f'(r_i)$ and $2r_i(1-r_i)<0$. Since $f>0$ on $(r_1,\infty)$ and the roots are
  simple, $\operatorname{sgn}f'(r_i)=(-1)^{i-1}$, so $\operatorname{sgn}g(r_i)=(-1)^i$.
- $g(0)=f(0)>0$ and $g(r_1)<0$ give a root in $(r_1,0)$. Sign changes give one root in each
  $(r_{i+1},r_i)$. $\operatorname{sgn}g(r_d)=(-1)^d$ while $g(z)\sim cz^{d+1}$ as $z\to-\infty$, which
  gives a root in $(-\infty,r_d)$.
- That is $d+1=\deg g$ distinct negative roots.

Hence $P_p(z)=\lambda\prod_{r=1}^{p-1}(z+\rho_r)$ with $\rho_r>0$ and $\lambda=V_p(p-1)>0$. Since
$\mu_i=V_p(i)/(2^{p-1}(p-1)!)$, the polynomial $\sum_i\mu_iz^i$ is a positive multiple of $P_p$.

(d) *Toeplitz factorisation.* For a finitely supported sequence $u$ on $\mathbb Z$, let $T_u$ be the
$\mathbb Z\times\mathbb Z$ matrix $(T_u)_{x,y}=u_{y-x}$. Then $T_uT_w=T_{u*w}$, and $u*w$ corresponds to
the product of generating polynomials. So $T_{\mu}=c'\,T_{\beta_1}\cdots T_{\beta_{p-1}}$ with $c'>0$,
where $T_{\beta_r}$ is upper bidiagonal with $\rho_r$ on the diagonal and $1$ on the superdiagonal. For
$p=1$ there are no factors and $T_\mu=\mu_0I$. The matrix in the lemma is the submatrix of $T_\mu$ with
rows $R=\{0,\dots,m-1\}$ and columns $C=\{h,\dots,h+m-1\}$.
- Because every factor is upper bidiagonal, all intermediate indices lie in a finite window. So the
  Cauchy–Binet formula applies with finite sums:
  $\det T[R,C]=c'^m\sum_{S_1,\dots,S_{p-2}}\prod_{t=1}^{p-1}\det T_{\beta_t}[S_{t-1},S_t]$, with
  $S_0=R$ and $S_{p-1}=C$.
- *Every minor of a nonnegative upper bidiagonal matrix $B$ is $\ge0$.* Take rows $r_1<\dots$ and
  columns $c_1<\dots$. If $c_1<r_1$, column $c_1$ vanishes on the chosen rows. If $c_1>r_1+1$, row $r_1$
  vanishes on the chosen columns. If $c_1=r_1$, the first column of the submatrix is
  $(B_{r_1r_1},0,\dots)^T$. If $c_1=r_1+1$, the first row is $(B_{r_1,r_1+1},0,\dots)$. Induction shows
  that the minor is $0$ or a product of entries.
- Hence every term of the Cauchy–Binet sum is $\ge0$. The term with $S_t=R+\min(t,h)$ uses the minor
  $\det T_\beta[S,S+1]=1$ (lower triangular with unit diagonal) in the first $h\le p-1$ factors and
  $\det T_\beta[S,S]=\rho^m>0$ in the others. It is $>0$, so the sum is $>0$. ∎

**Remarks.**
- The real-rootedness of type-B Eulerian polynomials is a theorem of Brenti (*q-Eulerian polynomials
  arising from Coxeter groups*, European J. Combin. 15 (1994) 417–441; attribution from memory, not
  checked). The proof in (c) is self-contained.
- Lemma T is **new in this manuscript and has not been reviewed**. `CITATIONS.md` §9 item 1 proposed
  this route.

**Sanity checks** (`manuscript-aux/aux_checks_out.txt`):
- T1: the recurrence of (a) agrees with the truncated powers for $p\le40$.
- T2: $P_p$ is squarefree with exactly $p-1$ negative real roots for $2\le p\le50$ (exact sympy Sturm count).
- T3: the $4100$ determinants of the lemma for $p\le40$, $m\le5$ and all $h$ are positive.
- `critic/l4_check.py` part C computed the same determinants for $m\le5$, every $h$, all $p\le700$ and
  $p\in\{1000,1500,2000\}$ (125,100 Toeplitz eliminations, all positive).

### 3.5 The Schoenberg–Whitney alternative (cited, not needed)

For $p\ge2$, increasing points $y_0<\dots<y_{m-1}$ and increasing integers $j_0<\dots<j_{m-1}$, the
minor $\det[M_p(y_l-j_r)]_{l,r}$ is $>0$ iff every diagonal entry $M_p(y_l-j_l)$ is $>0$, i.e. iff
$j_l<y_l<j_l+p$ for all $l$.
Sources: de Boor 1976 (positivity characterisation, theorem number unconfirmed); de Boor–DeVore 1985,
Thm 2; Floater 2022, Thm 2. The Floater snippet reads: "The determinant is positive if and only if
$B_{j_i}(x_i)>0$ for all $i$". All access is secondary, as in §3.2. Through §3.1, the diagonal entries
of (3.1) are all equal to $\mu_h$, which is positive exactly when $0\le h\le p-1$. So this criterion
gives the same conclusion as Lemma T. It is the route that `certifier/README.md` §4 used.

The draft's citation of Schoenberg–Whitney, Trans. AMS 74 (1953) 246–259, is withdrawn. That paper
treats translation determinants of Pólya frequency functions, and $M_p$ is not one. With non-integer
shifts, $M_p(x-t)$ has negative $3\times3$ minors: `critic/negctl_p23_out.txt` for $p=2,3$ and
`critic/l4_check_out.txt` part N for $p=1$. This shows that the integer-knot hypothesis of L4-TN is
essential.

### 3.6 Bounded computational evidence for L4

`critic/l4_check.py` (log `critic/l4_check_out.txt`, 446 s, not re-run today):
- **Part A.** Literal matrices $[M_p(k+1+j-s_l)]$ at 1464 random, clustered, on-knot and near-knot rational
  configurations, for $p=1..60$ and $p\in\{595,600,1000\}$. All 4,962,792 minors of orders $\le7$
  ($\le6$ for the large $p$) are $\ge0$, and each square minor is $>0$ exactly when its diagonal is
  positive (0 mismatches).
- **Part C.** As above, for (3.1).
- **Part T.** 2074 strip cases of Lemma 3.2 on the literal matrices.
- **Part V.** Two independent B-spline evaluators agree.

`aux_checks.py` part W checks the case split of §5.1 for $a_0-1\le n\le a_0+300$, and the literal
triangular structure for $n\le a_0+40$.

### 3.7 What remains cited

Only **L4-TN**, and only for $p\ge2$. It is load-bearing exactly for "$G\ge0$ almost everywhere" in R1,
that is for $D_m(n,k)\ge0$ for $n\ge a_0-1$. The exact computation C4 of the run PROOF.md shows
$D_m(n,k)>0$ for all $n+m-1\le600$, with no theory at all. It was re-run by the referee:
898,505 minors, all $>0$, every fingerprint line matching (`referee/rerun_C4_N600.txt`, 6 min 51 s).
So L4-TN is needed only for $n+m-1>600$. For $(m,a_0)=(5,7)$ that means $n\ge597$, i.e. $p\ge592$. The
proof below does not use C4; it is mentioned only to locate where the citation matters.

## 4. Theorem A: the order kernel is nonnegative

### 4.1 Statement and sharpness

> **Theorem A (computer-assisted, exact arithmetic).** For
> $(m,a)\in\{(2,1),(3,4),(4,5),(5,7)\}$ and all real $s_0<s_1<\dots<s_{m-1}$,
> $K_{m,a}(s)=\det[M_{a+i}(s_l)]_{i,l<m}\ge0$.

For $m=3,4,5$ the value of $a$ cannot be lowered by one:
- $K_{3,3}(\tfrac{15}{16},1,\tfrac98)=-75/1073741824$ (`checker/verify.py` C9e, re-run today), and
  $K_{3,3}(\tfrac{31}{32},\tfrac{33}{32},\tfrac98)=-112868489/105553116266496$ (`checker-c` selftest).
- $K_{4,4}(2,\tfrac{57}{28},\tfrac{29}{14},\tfrac{59}{28})<0$ and
  $K_{5,6}(\tfrac{83}{58},\tfrac{85}{58},\tfrac32,\tfrac{89}{58},\tfrac{91}{58})<0$, evaluated exactly
  (printed as floats) in `referee/ref_misc_out.txt`.

The unreviewed theory draft also reports exact negatives for smaller $a$ (`theory/PROOF-DRAFT.md`
§4.1). These negatives are why the proof uses a different $a_0$ for each $m$.

### 4.2 Domain reduction

Let $D=a+m-2$. Every $M_{a+i}$ with $i<m$ has order $\le a+m-1=D+1$, so it vanishes outside
$[0,D+1)$ by (F2). If some $s_l\notin[0,D+1)$, column $l$ is zero and $K=0$. Otherwise each $s_l$ lies in
exactly one cell $[c_l,c_l+1)$ with $c_l\in\{0,\dots,D\}$, and ordering makes $c_0\le\dots\le c_{m-1}$.
The **top patterns** are all $\binom{D+m}m$ nondecreasing cell tuples: 3, 56, 330 and 3003 for the four
cases.

*Zero block.* If $s_l\ge a+l$ for some $l$, then $M_{a+i}(s_{l'})=0$ for $i\le l\le l'$. This is an
$(l+1)\times(m-l)$ zero block, and $K=0$ (Frobenius–König). Among the top tuples, those with some
$c_l\ge a+l$ number 1, 8, 55 and 455 (`aux_checks` part Z). On such a top cell the Bernstein vectors
inherit the same zero block, so every leaf minor vanishes there. These counts equal the numbers of
all-zero leaves reported by the checkers, so the all-zero leaves are exactly these cells.

### 4.3 Patterns and subdivision

- A **pattern** is a tuple $I_0\le I_1\le\dots\le I_{m-1}$ of half-open dyadic intervals
  $(c,\mathit{num},L)=[c+\mathit{num}/2^L,\,c+(\mathit{num}+1)/2^L)$, each inside one unit cell.
  $I\le J$ means $I=J$ or $I$ lies entirely to the left of $J$.
- Its **region** is $\{s\text{ ordered}: s_l\in I_l\}$. Maximal runs of equal intervals are **groups**.
- **Splitting** a group of size $r$ whose interval is $I=I_L\cup I_R$ (left and right halves) gives the
  $r+1$ children $k=r,r-1,\dots,0$. Child $k$ has the first $k$ group positions in $I_L$ and the rest in
  $I_R$.

*Cover lemma.* The children's regions partition the parent region. *Proof.* For $s$ in the parent region,
let $k$ be the number of group points in $I_L$. Since $s$ is increasing and $I_L$ lies left of $I_R$,
these are the first $k$ group points. So $s$ lies in child $k$ and in no other child, and every child
region lies in the parent region. ∎

By induction, the leaves of a subdivision tree partition the region of its top pattern. The top regions
partition the ordered part of $[0,D+1)^m$.

### 4.4 The leaf lemma

On a leaf interval $I$ with local variable $t\in[0,1)$, each $M_{a+i}$ is one polynomial piece of degree
$\le a+i-1\le D$ (F2). So $f=(M_a,\dots,M_{a+m-1})^T=\sum_{j=0}^Db^I_j\,B^D_j(t)$, where
$B^D_j(t)=\binom Djt^j(1-t)^{D-j}$ and $b^I_j\in\mathbb Q^m$ are the Bernstein coefficient vectors.

**Expansion.** For $s$ in the region of a pattern with groups $g$, multilinearity of the determinant in
its columns gives
$$K(s)=\sum_{j_0,\dots,j_{m-1}}\det\big[b^{I_0}_{j_0},\dots,b^{I_{m-1}}_{j_{m-1}}\big]\prod_lB^D_{j_l}(t_l).$$
Inside a group the vectors $b^I_\cdot$ are the same, so the determinant is alternating in the indices of
that group. Terms with a repeated index inside a group vanish. Collecting the remaining terms by the
increasing index set $J_g$ of each group gives
$$K(s)=\sum_J\det[b_J]\prod_g\det\big[B^D_{\iota_k}(t_{l_q})\big]_{k,q},\tag{4.1}$$
where $J$ runs over index tuples that are strictly increasing within each group, $b_J$ places the sorted
indices $\iota_1<\dots<\iota_r$ of group $g$ at its positions $l_1<\dots<l_r$, and the group factor comes
from $\sum_\pi\operatorname{sgn}\pi\prod_qB_{\iota_{\pi(q)}}(t_{l_q})$.

**Lemma V (generalised Vandermonde).** For integers $0\le j_1<\dots<j_r$ and reals
$0\le x_1<\dots<x_r$, $\det[x_l^{j_k}]_{k,l}\ge0$, and it is $>0$ if $x_1>0$.

*Proof.* Let $x_1>0$. A nonzero $\phi(x)=\sum_{k=1}^rc_kx^{j_k}$ with distinct real exponents has at most
$r-1$ zeros in $(0,\infty)$. Induct on $r$: divide by $x^{j_1}$ and differentiate, and Rolle's theorem
gives a function with $r-1$ terms and at least one fewer zero. If that derivative is identically zero,
then $\phi=c_1x^{j_1}$ has no positive zeros. So the determinant does not vanish on the convex set
$\{0<x_1<\dots<x_r,\ 0\le j_1<\dots<j_r\text{ real}\}$. Its sign is therefore constant there, and at
$j=(0,1,\dots,r-1)$ it is the Vandermonde $\prod_{l<l'}(x_{l'}-x_l)>0$. If $x_1=0$, column 1 is the unit
vector $e_1$ when $j_1=0$ (expand along it to reduce to $r-1$) and zero otherwise. ∎

**Bernstein minors.** For $0\le t_1<\dots<t_r<1$, put $x=t/(1-t)$; it is increasing and lies in
$[0,\infty)$. Then $B^D_j(t)=\binom Dj(1-t)^Dx^j$, so
$\det[B^D_{\iota_k}(t_q)]=\prod_k\binom D{\iota_k}\prod_q(1-t_q)^D\det[x_q^{\iota_k}]\ge0$ by Lemma V.

> **Leaf lemma.** If $\det[b_J]\ge0$ for every $J$ in (4.1), then $K\ge0$ on the whole region of the
> pattern.

Replacing each $b^I_j$ by a positive multiple multiplies $\det[b_J]$ by a positive number. So the leaf
test may be run on primitive integer vectors, and then all minors are integer determinants. A leaf has
$\prod_g\binom{D+1}{r_g}$ minors. At a boundary point of a cell or dyadic interval the half-open
convention selects the right-hand piece. This matches $M_1=\mathbf 1_{[0,1)}$ and is immaterial for
$a\ge2$, where every $M_q$ is continuous.

**Proof of Theorem A from a certificate.** The certificate gives, for each top pattern, a subdivision tree
all of whose leaves pass the leaf test. By §4.2–4.3 the leaves cover every ordered $s$ with $K$ possibly
nonzero, and by the leaf lemma $K\ge0$ on each leaf. ∎

### 4.5 The certificates

Format (`certifier/README.md` §3):
- `m`, `a`, `D = a+m-2`.
- `tops`: all nondecreasing cell tuples, in `itertools.combinations_with_replacement` order.
- `tree[t]`: a preorder code list. `-1` is a leaf. `l >= 0` splits the group containing position $l$,
  and its children are visited in the order $k=r,\dots,0$.
- `stats`: informational, read by no checker (§4.7).

| file | $(m,a)$ | $D$ | tops | split nodes | leaves | max dyadic level | leaf minors | zero leaf minors | all-zero leaves | sha256 |
|---|---|---|---|---|---|---|---|---|---|---|
| `certifier/cert_m2_a1.json` | (2,1) | 1 | 3 | 0 | 3 | 0 | 6 | 3 | 1 | `e39534b1e6c3ca302e214669451014b0fff5312ec14b63bcf7a56263998bcf0a` |
| `certifier/cert_m3_a4.json` | (3,4) | 5 | 56 | 4 | 65 | 2 | 7,936 | 4,302 | 8 | `121cdf13ba50c884ff62f0fca7a1616643fb99383a0faf60b4c52b6ffdd8cbde` |
| `certifier/cert_m4_a5.json` | (4,5) | 7 | 330 | 17 | 375 | 2 | 686,610 | 387,642 | 55 | `d013a5aff071fb8fc1700b5200fcbde583b7fcee8397bae09121e6b121add2cf` |
| `certifier/cert_m5_a7.json` | (5,7) | 10 | 3003 | 18 | 3068 | 1 | 200,121,493 | 113,713,348 | 455 | `b884546eb8e1798c6376ba8236d8f1effef1c0746008fbba2991ac226b09e9ac` |

All counts were computed by the checkers from `tops` and `tree`. The three checkers agree on leaves, leaf
minors, all-zero leaves and maximum level; the zero-minor column is from `checker-c`. The hashes were
computed today with `sha256sum` and match `certifier/manifest.json`, `checker/manifest.json` and
`checker-c/manifest.json`. No leaf minor is negative.

### 4.6 The three checkers

All commands run from `order-kernel/`. The times are from today's re-run (`manuscript-aux/rerun.sh`, log
`manuscript-aux/rerun_out.txt`) on a shared 4-CPU machine, under `nice` and `ulimit -v 4000000`. Wall
times depend on the machine's load. An earlier run today, by a first version of `rerun.sh` that differed
only in its logging and whose log was replaced, took 144 s for the $(5,7)$ `check.py` halves and 67 s
for `verify.py`; it also ended with `RERUN: ALL PASSED`.

1. **`certifier/check.py`** (Python standard library; written by the certifier's author; imports nothing
   from the generator).
   - Commands: `python3 -B certifier/check.py certifier/cert_m2_a1.json`, the same for `m3_a4` and
     `m4_a5`, and for $(5,7)$ the two halves
     `python3 -B certifier/check.py certifier/cert_m5_a7.json --part 0/2` and `--part 1/2`.
   - What it checks: B-spline pieces from Cox–de Boor, Bernstein data by de Casteljau halving, all leaf
     minors by Laplace expansion, the minor count $\prod_g\binom{D+1}{r_g}$ per leaf, and 3 random minors
     per leaf re-evaluated by Fraction elimination. It also self-tests L1.
   - Output for $(5,7)$: `OK m=5 a=7 part 0/2: leaves=1539 minors=100171918 max_level=1` and
     `OK m=5 a=7 part 1/2: leaves=1529 minors=99949575 max_level=1`, i.e. 3068 leaves and 200,121,493
     leaf minors in total.
   - Time: 124 s wall for $(5,7)$ (two processes), under 1 s for the others.
2. **`checker/verify.py`** (Python; written from the definitions and the format section only, without
   reading the generator or `check.py`).
   - Command: `python3 -I -B checker/verify.py` (two worker processes).
   - What it checks: truncated-power pieces; the checklist C0–C9 of `checker/VERIFIER.md`, including the
     leaf identity (4.1) exactly at random points; an enumerator cross-check E0/E1; and negative
     controls C9a–e (every top-level split replaced by a leaf is rejected; dropped tops, a changed header
     and corrupted code lists are rejected; the all-leaf $(3,3)$ certificate is rejected).
   - Output: `VERIFIED`. Time: 52 s.
3. **`checker-c/kcheck`** (C + GMP; a third, separate implementation).
   - Command: `checker-c/build.sh && checker-c/kcheck certifier/cert_m5_a7.json`. The full reproduction
     with negative controls is `checker-c/run_all.sh`, run today in a temporary copy by `rerun.sh`.
   - What it checks:
     - pieces from the convolution recursion;
     - top coverage, tree parse and the children rule;
     - Bernstein data against direct evaluation and de Casteljau halving;
     - all minors in $\mathbb Z/2^{256}$, which is exact because the Hadamard bound is $\le2^{149}$;
     - a GMP Bareiss cross-check of every minor for $m\le4$ and of every 997th for $m=5$;
     - the leaf identity (4.1) exactly at two points of every leaf for $m\le4$ and of every 31st leaf for
       $m=5$.
   - The optional `checker-c/full_xcheck_m5.sh` recomputed all 200,121,493 minors of $(5,7)$ with GMP and
     checked (4.1) at every leaf (log `checker-c/full_xcheck_m5_out.txt`, 417 s, not re-run today).
   - Negative controls, each rejected by the intended check:
     - the all-leaf $(3,3)$ certificate (5 negative minors);
     - a split node of $(5,7)$ made a leaf (11 negative minors);
     - corrupted trees and tops;
     - every split node of every certificate turned into a leaf, one at a time: 4/4, 17/17 and 18/18
       rejected.
   - Output: `VERIFIED` for all four certificates. Time: 59 s for `run_all.sh`, including 12 s for
     $(5,7)$.

**Caveats.** All three checkers ran under the same operator. None of them is a review by a different
GitHub owner. Their correctness, and that of CPython, gcc, GMP and the hardware, is assumed. Further
controls are in `certifier/negctl_out.txt` (the generator never closes for $(3,3)$, $(4,4)$, $(5,5)$ and
$(5,6)$) and `certifier/tamper_out.txt`.

### 4.7 The `stats` block (D4)

`certifier/gen.py` adds `len(mins)` to `stats['minors']` at **every node it visits**: leaves, and also the
split nodes whose leaf test failed and which were then subdivided. So `stats.minors` counts leaf minors
plus split-node minors. `manuscript-aux/aux_checks.py` part D4 recomputes both numbers exactly from `tops`
and `tree` alone (a node with groups of sizes $r_g$ has $\prod_g\binom{D+1}{r_g}$ minors):

| file | `stats.nodes` | leaves + split nodes | `stats.minors` | leaf minors + split-node minors |
|---|---|---|---|---|
| `cert_m2_a1.json` | 3 | 3 + 0 | 6 | 6 + 0 |
| `cert_m3_a4.json` | 69 | 65 + 4 | 8,156 | 7,936 + 220 |
| `cert_m4_a5.json` | 392 | 375 + 17 | 696,452 | 686,610 + 9,842 |
| `cert_m5_a7.json` | 3086 | 3068 + 18 | 200,234,947 | 200,121,493 + 113,454 |

The leaf-minor counts are the ones the proof uses, and all three checkers report them. `stats.leaves`,
`stats.maxL` and `stats.zero_leaves` agree with the checkers.

`stats.time` is the generator's wall time in seconds (93.73 s stored for $(5,7)$; 78.46 s in today's
regeneration). Today `rerun.sh`
regenerated all four certificates from copies of `gen.py` and `bbcore.py` in a temporary directory. Each
regenerated file is **byte-identical to the stored one except for the value of `stats.time`**. So file
hashes vary between regenerations only through that field, and `tops` and `tree` are deterministic. The
certificate files were not edited.

## 5. Strictness: Theorem B

> **Theorem B.** $D_m(n,k)>0$ for all $1\le m\le5$ and $0\le k\le n$.

For $m=1$, $D_1=E(n,k)>0$ by L0. Let $m\in\{2,3,4,5\}$ with $a_0=a_0(m)\in\{1,4,5,7\}$.

### 5.1 The range $n\ge a_0-1$: the window argument

By R1, Theorem A and §3.2, the integrand $K_{m,a_0}G_{p,k}$ is $\ge0$ at every ordered point, so
$D_m(n,k)\ge0$. To get $>0$ it suffices to find one ordered point $s^*$ near which $K$ and $G$ are
continuous and both are positive: then the integrand is positive on an open set, and the integral is
positive.

Take $s^*=s^\sigma$ with $\sigma\in\Sigma_{a_0}$. All coordinates of $s^\sigma$, and all arguments
$k+1+j-s^\sigma_l$, are half-integers. They lie in the interiors of unit cells, where $K$ and $G$ are
polynomials, hence continuous. By (3.1), the **window** of admissible $\sigma$ is
$$W(n,k)=\Big\{\sigma\in\Sigma_{a_0}:\ 0\le k+\tfrac12-\sigma\le p-1\Big\}=\Sigma_{a_0}\cap\big[\,k-n+a_0-\tfrac12,\ k+\tfrac12\,\big].$$
Since $0\le k\le n$ and $n\ge a_0-1$, the interval has half-integer endpoints and meets
$[\tfrac12,a_0-\tfrac12]$. So $W(n,k)\neq\emptyset$. For every $\sigma\in W(n,k)$:

- $G(s^\sigma)>0$ by Lemma T (or by §3.5);
- $K(s^\sigma)>0$ by S1 (§5.2).

So $D_m(n,k)>0$. The proof can also be arranged so that each case uses the most elementary ingredient
(`aux_checks` part W checks this case split exactly for $a_0-1\le n\le a_0+300$):

| case | $\sigma$ | $K(s^\sigma)>0$ by | $G(s^\sigma)>0$ by |
|---|---|---|---|
| (i) $k\le a_0-1$ | $k+\tfrac12$ | S1 (exact values) | Lemma 3.2(i): upper triangular |
| (ii) $n-k\le a_0-1$ | $k-n+a_0-\tfrac12$ | S1 (exact values) | Lemma 3.2(ii): lower triangular |
| (iii) $k\ge a_0$ and $n-k\ge a_0$ | $a_0-\tfrac12$ | $K$ lower triangular, $=\prod_lM_{a_0+l}(\tfrac12)$ | Lemma T, or Schoenberg–Whitney (cited) |

In case (iii), $M_{a_0+i}(a_0-\tfrac12+l)=0$ for $l>i$ by (F2). So $K(s^\sigma)$ is the product of its
diagonal, $\prod_lM_{a_0+l}(a_0+l-\tfrac12)=\prod_lM_{a_0+l}(\tfrac12)>0$ by (F2) and (F3).

### 5.2 S1: exact values of $K$ at the staircases

$K_{m,a_0}(\sigma,\sigma+1,\dots,\sigma+m-1)$ for every $\sigma\in\Sigma_{a_0}$
(`manuscript-aux/aux_checks_out.txt` part S1; minima also in `certifier/strict_check_out.txt`,
`checker/verify_out.txt` and `referee/ref_misc_out.txt`):

| $(m,a_0)$ | $\sigma$ | $K_{m,a_0}(s^\sigma)$ |
|---|---|---|
| (2,1) | 1/2 | 1/2 |
| (3,4) | 1/2 | 14543/23592960 |
| | 3/2 | 1752553/35389440 |
| | 5/2 | 161381/35389440 |
| | 7/2 | 1/70778880 |
| (4,5) | 1/2 | 58749419713/43834436222976000 |
| | 3/2 | 15244945642823/8766887244595200 |
| | 5/2 | 12374651903669/8766887244595200 |
| | 7/2 | 921011003/1753377448919040 |
| | 9/2 | 1/43834436222976000 |
| (5,7) | 1/2 | 120743461893573464308577/211840722338223087420130197504000000 |
| | 3/2 | 2135369492838766704688373083/7565740083507967407861792768000000 |
| | 5/2 | 992388441266802367362877639/24018222487326880659878707200000 |
| | 7/2 | 19615882712588356459376219/1667932117175477823602688000000 |
| | 9/2 | 1377611512928025322390921/360273337309903209898180608000000 |
| | 11/2 | 130851027253892489/2521913361169322469287264256000000 |
| | 13/2 | 1/211840722338223087420130197504000000 |

All values are positive. In each case the minimum is attained at $\sigma=a_0-\tfrac12$. There it equals
$\prod_lM_{a_0+l}(\tfrac12)$, as computed in §5.1 (asserted exactly by `aux_checks`).

### 5.3 S2: the finite range $n\le a_0-2$

R1 needs $n\ge a_0-1$. The remaining ranges are $n\le2,3,5$ for $m=3,4,5$. There is nothing to check
for $m=2$ ($a_0=1$). Exact values of $D_m(n,k)$, $k=0,\dots,n$ (`aux_checks` part S2):

| $m$ | $n$ | $D_m(n,0),\dots,D_m(n,n)$ |
|---|---|---|
| 3 | 0 | 1 |
| 3 | 1 | 23, 1 |
| 3 | 2 | 235, 620, 1 |
| 4 | 0 | 1 |
| 4 | 1 | 425, 1 |
| 4 | 2 | 33145, 26525, 1 |
| 4 | 3 | 1472345, 38215345, 905765, 1 |
| 5 | 0 | 1 |
| 5 | 1 | 18129, 1 |
| 5 | 2 | 18349681, 2519664, 1 |
| 5 | 3 | 6950657889, 80290157311, 186123259, 1 |
| 5 | 4 | 1664634164641, 513156784110964, 122246093136916, 10119247684, 1 |
| 5 | 5 | 310564487722209, 1478973953220342138, 9213581459091026136, 106152847629819480, 461102826618, 1 |

All 37 values are positive integers. They are recomputed independently by:
- `certifier/strict_check.py` S2, all $n\le60$;
- `checker/verify.py` S2, $n\le30$;
- `referee/ref_misc_out.txt`, $n\le15$;
- C4 of the run PROOF.md, $n+m-1\le600$.

### 5.4 Proof of Theorem B

For $m=1$ use L0. For $2\le m\le5$ and $n\ge a_0-1$ use §5.1, which relies on R1, Theorem A, L4-TN
(or Lemma 3.1 when $p=1$), S1, and Lemma 3.2 or Lemma T. For $n\le a_0-2$ use S2. ∎

## 6. From contiguous minors to all minors (C1–C3), and the conclusion

In this section $L=(L(n,k))_{n,k\ge0}$ is any real matrix with $L(n,k)=0$ for $k>n$ and $L(n,k)>0$ for
$0\le k\le n$; by L0, $E$ is one. The minors $D^L_m(n,k)=\det(L(n+i,k+j))_{i,j<m}$ with $0\le k\le n$
are exactly the admissible minors with consecutive rows and consecutive columns.

### 6.1 C1: inadmissible minors vanish

**C1.** If $b_s>a_s$ for some $s$, then $[\alpha\mid\beta]=0$.
*Proof.* For $p\le s\le q$ we have $a_p\le a_s<b_s\le b_q$, so $L(a_p,b_q)=0$. Rows $1,\dots,s$ of the
minor are therefore supported on the $s-1$ columns $1,\dots,s-1$. They are linearly dependent, and the
determinant is $0$. ∎

### 6.2 C2: the three-term identity

**C2.** Let $A$ be any matrix and $\beta$ a set of $m$ columns, and let $\beta'=\beta\setminus\{t\}$ for
any one $t\in\beta$. Let $\omega$ be a set of $m-2$ rows, and let $i<j<l$ be rows not in $\omega$. Then
$$[\omega il\mid\beta]\,[\omega j\mid\beta']=[\omega ij\mid\beta]\,[\omega l\mid\beta']+[\omega jl\mid\beta]\,[\omega i\mid\beta'],$$
where $\omega xy$ is the row set $\omega\cup\{x,y\}$ in increasing order. The transposed identity, with
a row deleted from the row set and columns $i<j<l$ added to a column set $\omega$, follows by applying
C2 to $A^T$.

*Proof.*
1. Let $x_r\in\mathbb R^m$ be row $r$ of $A$ restricted to $\beta$, let $W$ be the rows $x_w$
   ($w\in\omega$) in increasing order, and let $e$ be the unit vector at the position $\pi$ of $t$ in
   $\beta$. Put $F(u,v)=\det(W;u;v)$, with $u$ and $v$ as the last two rows. $F$ is an alternating
   bilinear form.
2. Let $\nu(x)=\#\{w\in\omega:w>x\}$. Sorting gives $[\omega xy\mid\beta]=(-1)^{\nu(x)+\nu(y)}F(x_x,x_y)$
   for $x<y$.
3. Laplace expansion along an appended last row $e$ gives
   $[\omega x\mid\beta']=(-1)^{m+\pi+\nu(x)}F(x_x,e)$.
4. Every term of the identity therefore carries the factor $(-1)^{m+\pi+\nu(i)+\nu(j)+\nu(l)}$. After
   cancelling it, the identity reads $\Phi(u,v,w)=0$, where
   $$\Phi(u,v,w)=F(u,v)F(w,e)-F(u,w)F(v,e)+F(v,w)F(u,e)$$
   with $(u,v,w)=(x_i,x_j,x_l)$.
5. $\Phi$ is trilinear and alternating: swapping two arguments changes its sign, by direct inspection.
   It vanishes whenever an argument lies in $\operatorname{span}W$, because then the corresponding $F$
   factors vanish. If $W$ is dependent, $F\equiv0$. Otherwise $\Phi$ is a well-defined alternating
   3-form on the 2-dimensional space $\mathbb R^m/\operatorname{span}W$, hence zero. ∎

`referee/ref_misc_out.txt` checks C2 in 1212 exact random instances, deleting the first, last or an
interior column. The run PROOF.md also checks it, with `scripts/ident.py`.

### 6.3 C3: the reduction (a sufficient condition)

> **C3.** Let $r\ge1$. If $D^L_m(n,k)>0$ for all $1\le m\le r$ and all $0\le k\le n$, then every
> admissible minor of $L$ of order $\le r$ is $>0$. With C1, every minor of order $\le r$ is then $\ge0$,
> and it is $>0$ iff it is admissible.

*Proof.* Induction on the order $m\le r$. For $m=1$, $L(a,b)>0$ when $b\le a$. Let $m\ge2$ and assume
that every admissible minor of order $m-1$ is $>0$. By C1, every minor of order $m-1$ is then $\ge0$.

*Step 1 (consecutive columns $\beta$, any rows).* Fix $\beta=(b_1,b_1+1,\dots,b_1+m-1)$ and induct on
$d(\alpha)$ over admissible $\alpha$. If $d(\alpha)=0$, then $[\alpha\mid\beta]=D^L_m(a_1,b_1)>0$ by
hypothesis. If $d(\alpha)>0$, pick $j\notin\alpha$ with $a_1<j<a_m$. Put $i=a_1$, $l=a_m$,
$\omega=\{a_2,\dots,a_{m-1}\}$ and $\beta'=\beta\setminus\{b_m\}$, and apply C2. Its terms behave as
follows:
- $[\omega j\mid\beta']$: the sorted rows of $\omega\cup\{j\}$ come from $\{a_1,\dots,a_{m-1}\}$ by
  replacing $a_1$ with $j>a_1$, so they are elementwise $\ge a_s\ge b_s$. It is admissible of order
  $m-1$, hence $>0$.
- $[\omega l\mid\beta']$ (rows $a_2..a_m$, columns $b_1..b_{m-1}$) and $[\omega i\mid\beta']$ (rows
  $a_1..a_{m-1}$) are admissible of order $m-1$, hence $>0$.
- $[\omega jl\mid\beta]$: its rows come from $\alpha$ by replacing $a_1$ with $j$, so they are
  elementwise $\ge\alpha$ and it is admissible. Its dispersion is smaller, so it is $>0$ by the inner
  induction.
- $[\omega ij\mid\beta]$ has smaller dispersion. It is $>0$ by the inner induction if admissible, and $0$
  by C1 otherwise. So it is $\ge0$.

So the right side of C2 is $>0$ and $[\alpha\mid\beta]>0$.

*Step 2 (any $\beta$).* Induct on $d(\beta)$, with Step 1 as the base. If $d(\beta)>0$, pick
$j\notin\beta$ with $b_1<j<b_m$. Put $i=b_1$, $l=b_m$, $\omega=\{b_2,\dots,b_{m-1}\}$ and
$\alpha'=\alpha\setminus\{a_1\}$, and apply the transposed C2:
$$[\alpha\mid\omega il][\alpha'\mid\omega j]=[\alpha\mid\omega ij][\alpha'\mid\omega l]+[\alpha\mid\omega jl][\alpha'\mid\omega i].$$
- $[\alpha'\mid\omega j]$: its columns come from $\{b_2,\dots,b_m\}$ by replacing $b_m$ with $j<b_m$,
  so they are elementwise $\le b_{s+1}\le a_{s+1}$. It is admissible, hence $>0$.
- $[\alpha'\mid\omega l]$ (columns $b_2..b_m$) is admissible, hence $>0$. $[\alpha'\mid\omega i]$
  (columns $b_1..b_{m-1}$, with $b_s\le a_s<a_{s+1}$) is admissible, hence $>0$.
- $[\alpha\mid\omega ij]$: its columns are elementwise $\le\beta$, so it is admissible, and its
  dispersion is smaller. It is $>0$.
- $[\alpha\mid\omega jl]$ is $\ge0$, by the induction on $d(\beta)$ together with C1.

Hence $[\alpha\mid\beta]>0$. ∎

All auxiliary indices lie between existing ones, so the same proof works for a finite truncation
$0..N$. Here the hypothesis holds for all $n$, so it is applied to the infinite matrix.

**"Sufficient", not "equivalent" (D3).** The run PROOF.md (summary and C9) calls the order-five claim
"equivalent" to strict positivity of the $D_m(n,k)$. C1 and C3 give only sufficiency. For a general
lower-triangular-supported $L$ with positive lower triangle, the converse fails:
$L=\begin{pmatrix}1&0&0\\1&1&0\\1&1&1\end{pmatrix}$ is totally nonnegative, but its admissible
contiguous minor $D^L_2(1,0)$ (rows $\{1,2\}$, columns $\{0,1\}$) equals $0$. This counterexample is from
`theory/PROOF-DRAFT.md` §3. For $E$ itself both statements hold, as a consequence of Theorem 1. That is
a result, not an equivalence supplied by C1 and C3.

### 6.4 Proof of Theorem 1

$E$ satisfies the hypotheses on $L$ by L0. Theorem B gives $D_m(n,k)>0$ for all $1\le m\le5$ and
$0\le k\le n$. C3 with $r=5$ gives that every admissible minor of order $\le5$ is $>0$, and C1 gives that
every inadmissible one is $0$. In particular every $5\times5$ minor $\det(E(a_i,b_j))_{i,j\le4}$ is
$\ge0$. ∎

### 6.5 By-products: orders 3 and 4

The same argument with $r=3$ uses only $m\le3$, i.e. Theorem A for $(2,1)$ and $(3,4)$, S1 and S2 for
$m=3$. It gives TP$_3$ with the exact sign pattern. With $r=4$ it adds $(4,5)$ and gives TP$_4$.

- **Order 3** is Mao's theorem (arXiv:2608.29224, Theorem 1.1; snippet-level access). The argument here
  is an independent proof.
- **Order 4** is also claimed in `../../../../../research/brenti-eulerian/order-four.md`. That note uses
  a different method: Mao's real-root seed expansion, local polynomials, Muirhead balancing and a
  bidiagonal Toeplitz factorisation, with no splines. It is unreviewed. Mao's Remark 1.2 reports an
  AI-assisted argument for TP$_4$ that Mao does not regard as a proof.
- `../../../../../research/brenti-eulerian/order-five.md` records an exact obstruction to that seed
  method at order five. It does not concern the method here.
- Order 4 is of course also implied by Theorem 1.

## 7. What is not covered, open items, and computations

### 7.1 Not covered

- **Orders $\ge6$.** Not proved. The route needs $K_{6,a_0}\ge0$ for some $a_0$. The unreviewed theory
  draft reports that $K_{6,a}$ takes negative values for every $a\le7$, through closure from $m=5$ and
  a Wronskian sign condition (`theory/PROOF-DRAFT.md` §4.1–4.2). The certifier
  estimates $2.96\cdot10^{10}$ top-level minors at $a_0=8$ (`certifier/README.md` §7). An order-6 claim
  would also need C3 with $r=6$, which holds as stated. A sibling attempt, `../../order6-kernel/`, exists
  and was not read. According to the same unreviewed draft (§4.2), a Wronskian necessary condition forces
  $a_0(m)\ge w(m)$ with $w(m)=4,5,7,8,11,13,15,17$ for $m=3,\dots,10$, roughly $2m-3$. So no fixed $a_0$
  works for all orders, and this route does not by itself give Brenti's full conjecture.
- **No Lean formalisation.** The statement file `../../../../lean/brenti-order5/Statement.lean` exists.
  No proof of it is formalised; the argument uses real integrals and B-splines.
- **The gluing Theorem G is not part of this proof (D6).** `theory/PROOF-DRAFT.md` §5 contains Lemma E,
  the Plücker identity §5.2, Theorem G and its ECT/Hermite certificates. These give a second,
  structurally different argument for $K_{5,7}\ge0$, $K_{4,5}\ge0$ and $K_{3,4}\ge0$. That material is
  **unreviewed supplementary material**: its own §9 lists its index bookkeeping and Laplace signs as
  unchecked. Nothing in this manuscript depends on it. Theorem A rests only on the Bernstein certificates
  of §4.
- **Independent review.** None of this has been reviewed by a different GitHub owner. The checkers and
  the referee/critic passes in this directory were all run under the same operator.

### 7.2 Gaps and open items found while writing

1. **L4-TN is pinned only through secondary sources** (theorem numbers; no pages; de Boor 1976 theorem
   number unconfirmed). It is the one external theorem the proof needs, and only for $n+m-1>600$. To
   close this: read de Boor 1976 or Floater's notes (hosts `iumj.indiana.edu`, `uio.no`), or add a
   self-contained knot-insertion proof for integer knots (`CITATIONS.md` §9 item 2).
2. **Lemma T is new here and unreviewed.** The interior strictness can instead rest on the cited
   Schoenberg–Whitney criterion (§3.5). The proof needs only one of the two.
3. **Primary statement not read verbatim** (§1.2). The provenance of Conjecture 6.10 (JCTA 1995 versus
   the Kluwer chapter of 1996) is unresolved. This affects attribution only, not the mathematics.
4. **Stale manifests (provenance, not mathematics).** Several committed files no longer match their
   manifests:
   - `checker/manifest.json` records sha256 values for `checker/verify.py`, `checker/VERIFIER.md` and
     `checker/verify_out.txt` that do not match the committed files. It lists `f03cd457…`, `b69dd242…`
     and `2d5811d8…`; the files are `0b71713d…`, `1ab2e94e…` and `d0ec5f46…`. Its entries for the two
     auxiliary scripts `checker/explore33.py` and `checker/mutate_c7.py` are stale too (`f2ae5c8b…` and
     `cb8c1183…` listed; the files are `a05f8ffe…` and `f3291a06…`). This manuscript does not use them.
   - `certifier/manifest.json` likewise mismatches `certifier/README.md`: it lists `83cd5583…`, the file
     is `9007d74c…`. Its other 21 entries match.
   - The certificate hashes in all manifests do match, and every entry of `checker-c/manifest.json`
     matches.
   - This manuscript pins the current files (§8). Today's re-run used exactly these files and printed
     `VERIFIED`.
5. **Operational note.** For about six minutes during this session, three of my processes ran at once,
   one more than the shared-machine limit of two: an early aux-check run overlapped the first re-run
   driver. The logged results are unaffected.

### 7.3 Computations

Run from `order-kernel/` unless stated. Every command was run under `nice` and `ulimit -v 4000000`.
"Today" means 2026-12-15, through `manuscript-aux/rerun.sh`.

| # | command | role | runtime | last run |
|---|---|---|---|---|
| 1 | `python3 -B certifier/check.py certifier/cert_m{2_a1,3_a4,4_a5}.json` | Theorem A, checker 1 | 0.03 s, 0.06 s, 0.6 s | today |
| 2 | `python3 -B certifier/check.py certifier/cert_m5_a7.json --part 0/2` and `--part 1/2` (parallel) | Theorem A, checker 1 | 124 s wall | today |
| 3 | `python3 -I -B checker/verify.py` | Theorem A, checker 2; S1, S2 ($n\le30$) | 52 s | today |
| 4 | `checker-c/build.sh && checker-c/kcheck certifier/cert_m5_a7.json`; full: `checker-c/run_all.sh` | Theorem A, checker 3, with controls | 12 s; 59 s | today (temporary copy) |
| 5 | `checker-c/build.sh && checker-c/full_xcheck_m5.sh` | all $(5,7)$ minors by GMP; (4.1) at every leaf | 417 s | earlier (`checker-c/full_xcheck_m5_out.txt`) |
| 6 | `python3 -B certifier/strict_check.py` | S1, S2 ($n\le60$), T1, T2 | 4 s | today |
| 7 | `python3 -B referee/ref_identity.py` / `python3 -B referee/ref_identity5.py` | exact R1 (D5) | 47 s / 27 s | today |
| 8 | `python3 -B manuscript-aux/aux_checks.py` | P0, L1, D4, Z, S1, S2, W, T1–T3 | 53 s (62 s for the run logged in `manuscript-aux/aux_checks_out.txt`) | today |
| 9 | `python3 critic/l4_check.py` (default 700) | L4 bounded checks, parts V, N, T, C, A | 446 s | earlier (`critic/l4_check_out.txt`) |
| 10 | `python3 critic/negctl_p23.py` | non-integer shifts are not TN | seconds | earlier |
| 11 | `python3 -B gen.py m a` in a **copy** of `certifier/` | regeneration; determinism (D4) | 79 s for $(5,7)$ | today (temporary copy) |
| 12 | `python3 scripts/verify_cert.py 600 m out`, in the run directory `../../../../runs/brenti-order5/20261215-073521-c4e1/work/` | C4 cross-check, $n+m-1\le600$ | 6 min 51 s (referee re-run) | earlier (`referee/rerun_C4_N600.txt`) |
| 13 | `manuscript-aux/rerun.sh > manuscript-aux/rerun_out.txt 2>&1` | re-runs 1–4, 6–8 and 11; ends with `RERUN: ALL PASSED` | 7 min 25 s (11:53:06–12:00:31 UTC) | today |

Do **not** run `certifier/run_all.sh` or `certifier/gen.py` inside `certifier/`. They regenerate the
certificates in place and change the stored `stats.time`, hence the hashes.

## 8. Hashes of the files the proof depends on

sha256 values computed on 2026-12-15 with `sha256sum`, relative to `order-kernel/`. Groups: (P) carries
the proof; (C) certificate or checker; (L) log of a cited run; (X) cross-check or context only.

| file | role | sha256 |
|---|---|---|
| `certifier/cert_m2_a1.json` | C | `e39534b1e6c3ca302e214669451014b0fff5312ec14b63bcf7a56263998bcf0a` |
| `certifier/cert_m3_a4.json` | C | `121cdf13ba50c884ff62f0fca7a1616643fb99383a0faf60b4c52b6ffdd8cbde` |
| `certifier/cert_m4_a5.json` | C | `d013a5aff071fb8fc1700b5200fcbde583b7fcee8397bae09121e6b121add2cf` |
| `certifier/cert_m5_a7.json` | C | `b884546eb8e1798c6376ba8236d8f1effef1c0746008fbba2991ac226b09e9ac` |
| `certifier/check.py` | C | `820cbf4362b0d0b19902b50bc56d83d77a7db6e368f43c1cdf134fe9d2dbddd1` |
| `certifier/strict_check.py` | C | `4a6110819a49cea6b553f8fecab65ad1e89a4f0c8088904c6d58dfd385fde364` |
| `certifier/gen.py` | C (generator) | `a45177dcd43ed8b429906e3747183610973b609becf9cf1182720b57378d277b` |
| `certifier/bbcore.py` | C (generator) | `4f175717ddff235c8291816412c061ecd447c8f3a7681e5fa83a43351cc9713b` |
| `certifier/README.md` | P (method) | `9007d74c61691806ba8d47d5a511d9961ae8abdde56862523cf3f418dd07506a` |
| `certifier/run_all_out.txt` | L | `93fb9717dde712f4cf97e72400f1c58bcc72ea97786a422726a3351fe594cda8` |
| `certifier/strict_check_out.txt` | L | `9fed36928323cb1cd7cbbc4a759e8a3ed765829455c85aa714e40d378805a4c1` |
| `certifier/negctl.py` | C (control) | `d1391fd8493a5b74f259e28a7ce77d8097a18245c439a0963d5204a5cd8eb857` |
| `certifier/negctl_out.txt` | L | `2ffa1c0c5502ffb73f2dbc28a8f752bc5e4893249fa2983ead4e991b161c286b` |
| `certifier/tamper.py` | C (control) | `52e2f576aa763bced46d7cc82b9c814cbc9bac2821aee596d3520bc557252fa0` |
| `certifier/tamper_out.txt` | L | `5c45e1940d29de636b581098b19978956c6aae7519db8a48fb06a0636159017e` |
| `certifier/manifest.json` | X (stale README entry, §7.2) | `ec4e2e61dade286a83251b173eab593d6227f7d1698811cbf6357328dda1edd6` |
| `checker/verify.py` | C | `0b71713dc43b828276f4b1831c3e261af679cf77131e96894a3b27cbea7c85af` |
| `checker/VERIFIER.md` | C (checklist) | `1ab2e94ea5eccc4847b0004c8d2f9b98b72e4df59d092ef511fa1a2bee0a75e7` |
| `checker/verify_out.txt` | L | `d0ec5f4614481b86f023298c41c69453b1bc544816ce8dfbf99b5fe1de67ba35` |
| `checker/manifest.json` | X (stale, §7.2) | `58d4ba06bd904b387502244fda1ebf3351cda776e9626808dda802cb38f4f7be` |
| `checker-c/kcheck.c` | C | `a19d32a9fed3e3fce58d9c7e177aeca37c92e823745a249d5311bae88f155b7b` |
| `checker-c/build.sh` | C | `eb2caa58edc719f13464276962c2925af1e67a7cbfd96bfe7d7a941a57dd0aac` |
| `checker-c/run_all.sh` | C | `d86d4b47503ebac1648e1f7d2afa459d1c6500f938e5aa33998fe65e85f0f104` |
| `checker-c/run_all_out.txt` | L | `e1f869d492e5761f3dee08a8885ce5417f2ec4e33037c94577170e7f28a21b3c` |
| `checker-c/full_xcheck_m5.sh` | C | `4619e4724026f32dfdc682fadab42dd8d95d00d370060497208d933ee3066b11` |
| `checker-c/full_xcheck_m5_out.txt` | L | `3a46ccc63a2778272bde3a0326cc152cfd05b0b7b8c06c19a1bef9603bc86ce9` |
| `checker-c/README.md` | C (checklist) | `d938e6f97e80a8a098e46c1aac25ecdc0803188d9ec31171f8124998295911a3` |
| `checker-c/manifest.json` | X | `3df56b8d0b88c5b3a49307ae2ab2be2309055a5ed5f96ec587563a89b7e27145` |
| `referee/ref_identity.py` | C (R1 check) | `c62962ca285ed8b1ae8bb62330f55d92e9dd1ee504d7a93a6106c45a815616ff` |
| `referee/ref_identity_out.txt` | L | `0b3842889270439a7086839edee93d410937c400a1942fac4662547d05f14ea4` |
| `referee/ref_identity5.py` | C (R1 check) | `9b3247a168d8b59faca26a2d8d3bbb34fd5684f83963b66d0dd8a7ab6c96f05e` |
| `referee/ref_identity5_out.txt` | L | `6c5b7aa2a1334d1d11044c2e78529c77fae07ce4e419fd27b58561af4a6ec84f` |
| `referee/refcore.py` | C (imported by the two above) | `28c62fff36457314686d5e6fbca1b7e8812e50f0145881a4b33ab20e266e4925` |
| `referee/ref_misc.py` | X | `1809504bcf71f28250b35b2565b4c3df31d18d2e2240c30c8d1bb01cc5753cbd` |
| `referee/ref_misc_out.txt` | X | `8905c421a84033004439347a250cf7f1699df165e7fefcadddbfc62f67b6e584` |
| `referee/rerun_C4_N600.txt` | X | `4c9e5ce90d9c0c7d5f1f5c5fb12cb3311a406ab5be2fce93f24f64f8a4b275b0` |
| `critic/l4_check.py` | X (bounded L4) | `23c7584819faefa82feaf747acac0e1059315779e3e5d0173d7e9a39695ca702` |
| `critic/l4_check_out.txt` | X | `2c2b8426e85193da86e80247e79bc9f33b87fa38c7a6ef4b740a4b1887e47e52` |
| `critic/negctl_p23.py` | X | `cd4693c316ddf1f691821aa564a7947b816d10b97503adc02a8d24c61f6a6b21` |
| `critic/negctl_p23_out.txt` | X | `cf9160fd3e506ce91cf20107de81a396187b80e4e265d9064886d9a39456ca3e` |
| `manuscript-aux/aux_checks.py` | C (S1, S2, D4, Lemma T sanity) | `41d946cd0539c63dbf4d8d47dd1ad916227f3a8932a9c4185ab61b6f03c109b9` |
| `manuscript-aux/aux_checks_out.txt` | L | `45b8eca1815bb2562216651896872ac4901880c7ea7e1710798d44c77f217db3` |
| `manuscript-aux/rerun.sh` | C (re-run driver) | `9c7971937db95b69e031011c326659c6f072455beafdc2de7e80491c21ab7589` |
| `manuscript-aux/rerun_out.txt` | L | `82307f6e56318fa818230c4df957feecf540c95a3873dfd6b36d4bfb14213a3b` |
| `theory/PROOF-DRAFT.md` | P (source of L1–L4); §5 is supplementary (D6) | `de768012a54f6827887ed4c1d551a5cf02a6be65e950963bdbc58cd2aa93f85f` |
| `CITATIONS.md` | P (citations, statement status) | `d80e2acc3078b708c5de34e543394e53b973bf36d0db6ea40bffc924d34b0a0a` |
| `literature/STATEMENT.md` | X | `e89d65ef6c216fe750993387794595289fa6990540ff27be0634083063bba18f` |
| `literature/SCREEN.md` | X | `fdecde040483f1f85c76ddfb683b70af4df01077e0abab0c4a41f83077c18be4` |
| `../../../../runs/brenti-order5/20261215-073521-c4e1/work/PROOF.md` | P (source of C1–C3) | `08398ca271663e4a5b487ffa9a2d1167efcacd60d74df8d5dd12e4e150066145` |
| `../../../../runs/brenti-order5/20261215-073521-c4e1/work/cert/contiguous_minors_N600.txt` | X (C4) | `7134e17695be32620587c7ac133a336c94e41626a6d4031717a5bc70e5c1e56b` |
| `../../../../runs/brenti-order5/20261215-073521-c4e1/work/scripts/verify_cert.py` | X (C4) | `ae7b5020c278566537eaeccd42fe9acf6cb3daeb59d73c03898f98b3619dc230` |
| `../../../../lean/brenti-order5/Statement.lean` | X (target statement) | `67c92363ccd1b180ba982bd046efec7e5b8403de3dc07f1391d5bea0e30b227a` |
| `../../../../bank/open/brenti-order5.json` | X (target statement) | `dbfc9111d74d19ad025934602327d01e60ed3f699ae0335ad90330466110f9ae` |
| `../../../../../research/brenti-eulerian/order-four.md` | X (order 4, other method) | `5aabbe6998849c679abcfc1fdc113b3978e56d028a2fe29971a27463431cd895` |
| `../../../../../research/brenti-eulerian/order-five.md` | X (obstruction to the other method) | `88108000feb7a8ee5f9375d5050e692224461d0682be77d7a6436a425b7468fa` |

The sha256 of this manuscript itself is reported alongside it, since a file cannot contain its own hash.
