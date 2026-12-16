# Brenti's total positivity conjecture for the Eulerian triangle at order five

**Label: unverified** · problem `brenti-order5` (open) · run `20261215-081123-41c0`

Why not verified:
- parked at attack: attack did not finish (over-budget: claude stopped at 2675198 tokens, over the 2500000-token budget)
- no Lean gate receipt
- review missing
- a step ran over budget

## Statement

Let $E(n,k)$ be the Eulerian number counting permutations of $n+1$ letters with exactly $k$ descents, so the Eulerian triangle has rows $(1)$, $(1,1)$, $(1,4,1)$, $(1,11,11,1)$, … and $E(n,k)=0$ for $k>n$. It satisfies $E(0,0)=1$ and $E(n,k)=(k+1)E(n-1,k)+(n-k+1)E(n-1,k-1)$ for $n\ge1$.

Brenti's Conjecture 2.12 asserts that the Eulerian triangle is totally nonnegative. Mao proved every minor of order at most three is nonnegative (arXiv 2608.29224, Theorem 1.1) and reported symbolic evidence for order four. Prove the order-five case: for all strictly increasing row indices $a_0<\cdots<a_4$ and strictly increasing column indices $b_0<\cdots<b_4$,
$$\det\big(E(a_i,b_j)\big)_{0\le i,j\le4}\ge0.$$

The Lean statement defines $E$ by the descent recurrence above and the determinant by Laplace expansion along the first row.

Source: https://www.samuelfhopkins.com/OPAC/files/proceedings/brenti.pdf#page=10 (statement paraphrased). Statement sha256 1f9c99a76268.

## Checks

| Check | Result | Detail |
|---|---|---|
| Lean statement audit | pass | by `claude:claude-opus-5-5:c3596da9-daf5-4a79-84da-4f35281606b1`, fingerprint a65f2742b817 |

## Steps and tokens

| # | Role | Runtime | Status | Tokens | Budget |
|---|---|---|---|---|---|
| 1 | screen | claude (claude-sonnet-5-5) | ok | 183,769 | 600,000 |
| 2 | attack | claude (claude-opus-5-5) | over-budget | 2,537,788 | 2,500,000 |
| 3 | attack | claude (claude-opus-5-5) | over-budget | 2,675,198 | 2,500,000 |

Total: 5,396,755 tokens (runtime-reported; zero-token stages are deterministic).

## Proof (as submitted)

### Brenti's conjecture for the Eulerian triangle, order five — partial results

**Result in one sentence.** I could **not** prove the order-five claim in general, so it stays **open** here. I did prove that $\det(E(a_i,b_j))_{0\le i,j\le 4}\ge 0$ whenever $b_4\le 16$ or $a_4\le 60$. In both cases the bound actually holds for minors of *every* order.

So this file does **not** prove `MC.Claim`. No Lean proof is provided (`lean/Proof.lean` is not written).

Notation: $E(n,k)$ is as in the statement, rows $n\ge0$, columns $k\ge0$, and $E(n,k)=0$ for $k>n$. $E[\alpha\mid\beta]$ is the submatrix with row list $\alpha$ and column list $\beta$, both increasing. Define
$$D(r,k):=\det E[r-k,\dots,r\mid 0,\dots,k]\qquad(r\ge k\ge 0),\qquad D(r,-1):=1 .$$
These are the minors on consecutive rows and the initial columns.

## Claims

| id | statement | status | evidence |
|----|-----------|--------|----------|
| C1 | If $b_j>a_j$ for some $j$, then the minor $\det E[a\mid b]$ is $0$, so only "admissible" minors ($b_j\le a_j$ for all $j$) matter. | proved | §C1 |
| C2 | Closed form: $E(n,k)=\sum_{l=0}^{k}(-1)^{k-l}\binom{n+2}{k-l}(l+1)^{n+1}$ for all $n,k\ge 0$. | proved | §C2 (generating-function check of the recurrence) |
| C3 | Neville lemma: let $K\ge0$. If $D(r,k)>0$ for all $0\le k\le K$ and all $r\ge k$, then every minor of $E$ (any order, any rows) whose columns lie in $\{0,\dots,K\}$ is $\ge 0$. | proved | §C3 |
| C4 | Tail bound: for each $1\le k\le 16$ there is an explicit $n_0(k)$ such that $D(n+k,k)>0$ for all $n\ge n_0(k)$. | proved (exact rational inequalities checked by computer) | §C4, `cert/column_tail_K16.json` |
| C5 | $D(r,k)>0$ exactly for $1\le k\le16$ and $k\le r<n_0(k)+k$. | computed | §C5, `cert/column_tail_K16.json`, `scripts/column_tail.py check` |
| C6 | **Theorem A.** Every minor of $E$ with all columns in $\{0,\dots,16\}$ is $\ge 0$. In particular the order-5 claim holds whenever $b_4\le 16$. | proved (from C3 + C4 + C5) | §C6 |
| C7 | **Theorem B.** The leading block $E_{60}=(E(n,k))_{0\le n,k\le 60}$ is an exact product of 1830 elementary bidiagonal matrices $I+m\,e_{i,i-1}$ with $m\ge0$. Hence every minor of $E$ with all rows $\le 60$ is $\ge 0$. In particular the order-5 claim holds whenever $a_4\le 60$. | computed | §C7, `cert/neville_N60.json` |
| C8 | Independent brute force: every admissible minor of order 2–5 with $a_{\max}\le 16$ is **strictly** positive (8 836 464 order-5 minors). | computed | §C8 |
| C9 | The order-5 claim for all $a_0<\dots<a_4$, $b_0<\dots<b_4$ (`MC.Claim`). | **open** | not proved. The case $b_4>16$ and $a_4>60$ remains. |

The main result therefore rests on the **open** claim C9. **The problem is not solved.**

---

## C1. Vanishing of non-admissible minors
Suppose $b_j>a_j$. For $i\le j$ and $l\ge j$ we have $b_l\ge b_j>a_j\ge a_i$, so $E(a_i,b_l)=0$. The matrix therefore has a zero block of size $(j+1)\times(5-j)$. Since $(j+1)+(5-j)>5$, the determinant is $0$. The same argument works at any order.

## C2. Closed form
Put $A_n(t)=\sum_k E(n,k)t^k$ and $S_n(t)=\sum_{m\ge0}(m+1)^{n+1}t^m$. Multiply the recurrence (with $E(n-1,-1)=0$) by $t^k$ and sum:
$\sum_k(k+1)E(n-1,k)t^k=A_{n-1}+tA_{n-1}'$ and $\sum_k(n-k+1)E(n-1,k-1)t^k=t(nA_{n-1}-tA_{n-1}')$. This gives
$$A_n=(1+nt)A_{n-1}+t(1-t)A_{n-1}' ,\qquad A_0=1.$$
The series $B_n:=(1-t)^{n+2}S_n$ satisfies the same relation. We have $B_0=(1-t)^2\sum(m+1)t^m=1$. Also $S_n=S_{n-1}+tS_{n-1}'$, so
$(1+nt)B_{n-1}+t(1-t)B_{n-1}'=(1-t)^{n+1}\big[(1+nt)S_{n-1}-(n+1)tS_{n-1}+t(1-t)S_{n-1}'\big]=(1-t)^{n+2}(S_{n-1}+tS_{n-1}')=B_n$.
Hence $A_n=B_n$. Reading off coefficients gives the formula, valid for all $k\ge0$; for $k>n$ both sides are $0$.
(This is the classical formula; see Graham–Knuth–Patashnik, *Concrete Mathematics*, eq. (6.38), with $E(n,k)=\langle{n+1\atop k}\rangle$.)

## C3. Neville lemma (bounded columns)
Fix $K$ and $N\ge K$, and let $F=E[0..N\mid 0..K]$. Run Neville elimination on $F$. For $k=0,\dots,K$, and for $i=N,N-1,\dots,k+1$ in that order, replace row $i$ by row $i-m(i,k)\cdot$row $(i-1)$, where $m(i,k)=F^{(k)}[i][k]/F^{(k)}[i-1][k]$ and $F^{(k)}$ is the current matrix at the start of stage $k$.

*Pivot identity.* Assume $D(r,k')>0$ for $k'<k$. Then for $i\ge k$:
$$F^{(k)}[i][k]=D(i,k)/D(i-1,k-1).$$
Proof: at stage $s$, row $i$ (for $i\ge s+1$) is changed only by subtracting the current row $i-1$. By induction, after stages $0..k-1$ row $i$ equals (original row $i$) $-\sum_{t=1}^k c_t\,$(original row $i-t$), and its entries in columns $0..k-1$ are zero. Adding multiples of other rows does not change a determinant. So
$\det E[i-k..i\mid0..k]=F^{(k)}[i][k]\cdot\det E[i-k..i-1\mid 0..k-1]$, i.e. $D(i,k)=F^{(k)}[i][k]\,D(i-1,k-1)$. ∎

So if all $D(r,k)>0$ ($k\le K$), every pivot is positive and every multiplier is positive:
$$m(i,k)=\frac{D(i,k)\,D(i-2,k-1)}{D(i-1,k)\,D(i-1,k-1)}>0 .$$
Row $i$ of $E$ vanishes beyond column $i$, and stages only subtract rows that vanish beyond column $i-1$. Also $D(i,i)=1$, because that block is unitriangular. So the final matrix is $\binom{I_{K+1}}{0}$.

Undoing the steps gives $F=\big(\prod (I+m(i,k)e_{i,i-1})\big)\binom{I_{K+1}}{0}$, with the product taken in reverse order of the steps. Each factor $I+m\,e_{i,i-1}$ with $m\ge0$ is totally nonnegative (TN), and so is $\binom{I}{0}$. By Cauchy–Binet a product of TN matrices is TN, so $F$ is TN. Since $N$ is arbitrary, the lemma follows. ∎

(This is the standard Neville-elimination/bidiagonal-factorization argument of Gasca–Peña, *Total positivity and Neville elimination*, Linear Algebra Appl. 165 (1992) 25–44. It is fully re-proved above.)

## C4. Tail bound for $D(n+k,k)$
Let $n=r-k\ge0$. By C2, $E(n+i,j)=(j+1)^{n+i+1}(1+e_{ij})$ with
$e_{ij}=\sum_{l<j}(-1)^{j-l}\binom{n+i+2}{j-l}\big(\tfrac{l+1}{j+1}\big)^{n+i+1}$.
Pulling $(j+1)^{n+1}$ out of column $j$ gives
$$D(n+k,k)=\big((k+1)!\big)^{n+1}\det(W+\Delta),\qquad W_{ij}=(j+1)^i,\quad \Delta_{ij}=(j+1)^ie_{ij}.$$
Here $W$ is a Vandermonde matrix on the nodes $1<2<\dots<k+1$, so $\det W=\prod_{j\le k}j!>0$.

Let $X=W^{-1}\Delta$. If $\|X\|_\infty<1$ then every eigenvalue of $X$ has modulus $<1$. Hence $\det(I+tX)\neq0$ for $t\in[0,1]$; it equals $1$ at $t=0$ and is continuous, so $\det(I+X)>0$ and $D>0$.

We use the bound $\|X\|_\infty\le c_k\max_i\sum_j(j+1)^i\hat e_{ij}(n)$, where $c_k=\|W^{-1}\|_\infty$ (computed exactly) and $\hat e_{ij}(n)=\sum_{l<j}\binom{n+i+2}{j-l}\big(\tfrac{l+1}{j+1}\big)^{n+i+1}\ge|e_{ij}|$.

Going from $n$ to $n+1$, each summand of $\hat e_{ij}$ is multiplied by $\rho=\frac{l+1}{j+1}\cdot\frac{n+i+3}{n+i+3-(j-l)}$, and $\rho$ is decreasing in $n$. So if

* (ii) $\rho<1$ at $n=n_0$ for all $i,j\le k$ and $l<j$, and
* (iii) $c_k\max_i\sum_j(j+1)^i\hat e_{ij}(n_0)<1$,

then (iii) holds for every $n\ge n_0$, and therefore $D(n+k,k)>0$ for all $n\ge n_0$.

The thresholds used are $n_0(k)=4,15,34,60,95,137,188,247,316,393,480,576,682,798,924,1059$ for $k=1,\dots,16$, with $c_k=3,8,20,45,105,224,504,1050,2310,4752,10296,21021,45045,91520,194480,393822$. Conditions (ii) and (iii) are exact rational inequalities. `scripts/column_tail.py check` verifies them with `fractions.Fraction`.

## C5. Finite range
For each $1\le k\le16$ and $k\le r<n_0(k)+k$ (that is, up to $r=1074$), $D(r,k)$ was computed exactly by fraction-free Bareiss elimination on the integer matrix. It is positive in every case. Also $D(r,0)=E(r,0)=1$.

## C6. Theorem A
C4 and C5 give $D(r,k)>0$ for all $r\ge k$ and $0\le k\le 16$. C3 with $K=16$ then shows that every minor of $E$ with columns in $\{0,\dots,16\}$ is $\ge0$. That includes every order-5 minor with $b_4\le16$.

## C7. Theorem B (rows $\le 60$)
`cert/neville_N60.json` lists the 1830 Neville steps $(i,k,m)$ for the full $61\times61$ block. The listed steps take $E_{60}$ to $I$, so $E_{60}=\prod(I+m\,e_{i,i-1})$ with all $m\ge0$, and $E_{60}$ is TN by Cauchy–Binet. Every minor of $E$ with rows $\le60$ is a minor of $E_{60}$ (columns beyond $60$ give zero columns). This holds for every order, including 5.

Observation (computed, not used): for $k\ge1$, $m(i,k)$ is strictly decreasing in $i$ and stays above $k+1$, for $i\le60$. By C3, Brenti's full conjecture is equivalent to $D(r,k)>0$ for all $r\ge k\ge0$.

## C8. Brute force
`scratch/exact.py N 5` enumerates every admissible minor of order 2–5 with rows $\le N$, using exact Laplace expansion with shared prefixes. For $N=16$ every one is strictly positive: 1 456 560 of order 4 and 8 836 464 of order 5.

For $N\le9$ it agrees with a separate `Fraction` Gaussian-elimination brute force (`scratch/brute.py`). That check also confirms that the non-admissible minors are exactly $0$.

## C9. What is missing
This does not cover minors with $b_4>16$ and $a_4>60$; those are the ones left. The bounded-column method needs $D(r,k)>0$ for **all** $k$, not just $k\le16$, and the order-5 case alone does not reduce to finitely many $k$ by C3. The thresholds $n_0(k)$ grow roughly quadratically in $k$, so no fixed computation closes the gap.

A uniform proof of $D(r,k)>0$ in both $r$ and $k$ would prove Brenti's full conjecture. I did not find one.

## Certificates

### `cert/neville_N60.json`
JSON object `{"N": 60, "steps": [[i, k, "p/q"], ...]}`.
* Start from the exact integer matrix $A=(E(n,k))_{0\le n,k\le N}$, with $E$ given by the recurrence in the statement and $E(n,k)=0$ for $k>n$.
* Process `steps` **in the listed order**. Each step $[i,k,\text{"p/q"}]$ means: with $m=p/q$ (a reduced rational, $q>0$), replace row $i$ of $A$ by row $i - m\cdot$ row $(i-1)$, across all columns.
* The check passes if every $m\ge0$ and the final matrix is exactly the identity $I_{N+1}$.

That gives $E_N=\prod_{\text{reverse order}}(I+m\,e_{i,i-1})$ with $m\ge0$, so $E_N$ is TN. The entry $k$ is informational (the column being cleared) and is not needed for the check. Checker: `scripts/check_neville.py`.

### `cert/column_tail_K16.json`
JSON object `{"K": 16, "entries": [{"k": k, "n0": n0, "WinvNorm": "c/1", "tailBoundApprox": float}, ...]}` for $k=1..16$. For each entry the checker must verify:
1. $c_k=\max_i\sum_j|(W^{-1})_{ij}|$ with $W=((j+1)^i)_{0\le i,j\le k}$. The stored `WinvNorm` is informational, so recompute it.
2. (ii) of §C4 at $n=n_0$.
3. (iii) of §C4 at $n=n_0$, exactly.
4. $D(r,k)>0$ for $k\le r\le n_0+k-1$, exactly.

`tailBoundApprox` is the float value of the left side of (iii), for orientation only. Checker: `scripts/column_tail.py check cert/column_tail_K16.json`, about 10 minutes in CPython.

## Sources
* F. Brenti, *Combinatorics and total positivity*, J. Combin. Theory Ser. A 71 (1995) — Conjecture (Eulerian triangle TN); see the problem's source link.
* M. Gasca, J. M. Peña, *Total positivity and Neville elimination*, Linear Algebra Appl. 165 (1992) 25–44. The method in C3 is re-proved here.
* R. Graham, D. Knuth, O. Patashnik, *Concrete Mathematics*, 2nd ed., eq. (6.38). The formula in C2 is re-proved here.

