# Brenti's monotonicity conjecture for Eulerian minors of size one and two

**Label: verified** · problem `brenti-monotone-2` (open) · run `20261215-070105-0a82`

## Statement

Let $E(n,k)$ be the Eulerian number counting permutations of $n+1$ letters with exactly $k$ descents, so the Eulerian triangle has rows $(1)$, $(1,1)$, $(1,4,1)$, $(1,11,11,1)$, … and $E(n,k)=0$ for $k>n$. It satisfies $E(0,0)=1$ and $E(n,k)=(k+1)E(n-1,k)+(n-k+1)E(n-1,k-1)$ for $n\ge1$.

Brenti's Conjecture 2.13 says that sliding a solid (consecutive rows and consecutive columns) block of the triangle down by one row never decreases its determinant. Prove this for blocks of size one and two, for every starting row $n\ge0$ and column $c\ge0$:

1. $E(n,c)\le E(n+1,c)$;
2. $E(n,c)E(n+1,c+1)-E(n,c+1)E(n+1,c);\le;E(n+1,c)E(n+2,c+1)-E(n+1,c+1)E(n+2,c)$.

The Lean statement defines $E$ by the descent recurrence above.

Source: https://www.samuelfhopkins.com/OPAC/files/proceedings/brenti.pdf#page=10 (statement paraphrased). Statement sha256 24193b7a701b.

## Answer

I proved both parts for every n, c ≥ 0, by hand and in Lean (`lean/Proof.lean` builds with `lake build Statement Proof` and depends only on the standard axioms propext, Classical.choice and Quot.sound). Part 1 follows directly from the recurrence. Part 2 rests on an exact identity: 2(D(n+1,c) − D(n,c)) = 2(n−c+2)²F(n,c−1) + 2(c²+3c+1)F(n,c) + 2(c+1)G(n,c) + (c+2)(2n−2c+5)H(n,c) + (n−c+3)H′(n,c), where F, G, H and H′ are 2×2 minors of rows n and n+1 and every coefficient is ≥ 0. Those minors are shown to be ≥ 0 by induction on n, using a second identity of the same kind for G and two chain identities for H and H′.

## Checks

| Check | Result | Detail |
|---|---|---|
| Lean statement audit | pass | by `claude:claude-opus-5-5:76576d58-e4b4-43e6-b52a-87b0dd34aba8`, fingerprint a3eba49db3c1 |
| Lean gate | pass | axioms: propext, Classical.choice, Quot.sound |
| Independent review | pass | by `claude:claude-opus-5-5:5eda89e4-5e7c-453e-9e3e-217cac51ecf3` (same-runtime), bound to ea3042908a46 |

## Steps and tokens

| # | Role | Runtime | Status | Tokens | Budget |
|---|---|---|---|---|---|
| 1 | screen | claude (claude-sonnet-5-5) | ok | 231,658 | 600,000 |
| 2 | audit-statement | claude (claude-opus-5-5) | ok | 37,798 | 400,000 |
| 3 | attack | claude (claude-opus-5-5) | ok | 1,044,517 | 2,500,000 |
| 4 | review | claude (claude-opus-5-5) | ok | 104,179 | 800,000 |

Total: 1,418,152 tokens (runtime-reported; zero-token stages are deterministic).

## Review defects

- **minor** (PROOF.md §C2, H(n,k) boundary case k=n+1) The text says 'a_{k+1}=b_{k+2}=0'. The entry that vanishes is b_{k+1} = e(n+1, n+2), not b_{k+2}. This is an index typo only; the conclusion H(n,n+1)=0 is correct, and the Lean proof handles this case correctly.

## Proof (as submitted)

### Brenti's monotonicity for Eulerian minors of size 1 and 2

**Result.** For all $n,c\ge 0$: $E(n,c)\le E(n+1,c)$, and
$D(n,c)\le D(n+1,c)$, where $D(n,c)=E(n,c)E(n+1,c+1)-E(n,c+1)E(n+1,c)$. Both are proved
below by hand, and the pinned Lean statement is proved in `lean/Proof.lean`
(`theorem MCProof.main : MC.Claim`). It uses only core Lean, no `sorry`, `native_decide` or extra
axioms; `#print axioms` lists only `propext, Classical.choice, Quot.sound`. It builds with
`cd lean && lake build Statement Proof`.

## Claims

| id | statement | status | evidence |
|----|-----------|--------|----------|
| C0 | $E(n,k)=0$ for $k>n$ (and $e(n,k)=0$ for $k<0$); $E(n,k)>0$ for $0\le k\le n$; the recurrence $E(n+1,k)=(k+1)E(n,k)+(n+2-k)E(n,k-1)$ holds for **all** $k\in\mathbb Z$ | proved | §C0; Lean `E_zero`, `E_pos`, `e_rec` |
| C1 | $E(n,c)\le E(n+1,c)$ | proved | §C1; Lean `part1` |
| C2 | the 2×2 minors $F,G,H,H'$ of rows $n,n+1$ (defined below) are $\ge 0$ for all $n\ge0$, $k\in\mathbb Z$ | proved | §C2; Lean `FG_all`, `H_nonneg`, `H'_nonneg` |
| C3 | the polynomial identities (★), (★★) and the chain identities | proved | symbolic expansion; Lean `algF`, `algG`, `H_chain`, `H'_chain` (by `grind`) |
| C4 | $D(n,c)\le D(n+1,c)$ | proved | §C4; Lean `F_step`, `part2` |

## Notation

Write $e(n,k)=E(n,k)$ for $k\in\mathbb Z$, with $e(n,k)=0$ for $k<0$. For a fixed row $n$, put
$a_k=e(n,k)$ and $b_k=e(n+1,k)$, and define the four minors of rows $n,n+1$:

* $F(n,k)=a_kb_{k+1}-a_{k+1}b_k$ (columns $k,k+1$; this is $D(n,k)$),
* $G(n,k)=a_kb_k-a_{k-1}b_{k+1}$,
* $H(n,k)=a_{k-1}b_{k+1}-a_{k+1}b_{k-1}$,
* $H'(n,k)=a_kb_{k-1}-a_{k-2}b_{k+1}$.

## C0. Basic facts

These follow by induction on $n$ from the defining recurrence. If $k>n+1$ then
$E(n+1,k)=(k+1)E(n,k)+(\cdot)E(n,k-1)=0$, because both terms vanish by induction. Positivity holds
because $E(n+1,k)\ge(k+1)E(n,k)>0$ for $k\le n$ and $E(n+1,n+1)=1\cdot E(n,n)$. The Lean
definition uses natural subtraction $n+1-k$, but that factor multiplies $E(n,k)=0$ whenever
$k>n+1$, so the recurrence holds with integer coefficients for every $k\in\mathbb Z$.
Lean: `e_rec`.

## C1. Size one

$E(n+1,0)=E(n,0)$, and for $c\ge1$ we have
$E(n+1,c)=(c+1)E(n,c)+(n+2-c)E(n,c-1)\ge E(n,c)$, since all terms are $\ge0$.

## C2. All minors $F,G,H,H'$ are nonnegative

We prove $P(n)$: $F(n,k)\ge0$ and $G(n,k)\ge0$ for all $k\in\mathbb Z$, by induction on $n$.

*Chain identities.* These are pure algebra:
$$a_k\,H(n,k)=a_{k-1}F(n,k)+a_{k+1}F(n,k-1),\qquad a_{k-1}\,H'(n,k)=a_kG(n,k-1)+a_{k-2}G(n,k).$$
Assume $P(n)$. If $0\le k\le n$ then $a_k>0$, so $H(n,k)\ge0$. Otherwise $H(n,k)=0$ directly:
for $k<0$, $a_{k-1}=b_{k-1}=0$; for $k=n+1$, $a_{k+1}=b_{k+2}=0$; for $k>n+1$,
$a_{k-1}=a_{k+1}=0$. Similarly, $H'(n,k)\ge0$ when $1\le k\le n+1$ (there $a_{k-1}>0$). Otherwise
$H'(n,k)=0$: for $k\le0$, $b_{k-1}=a_{k-2}=0$; for $k=n+2$, $a_k=b_{k+1}=0$; for $k>n+2$,
$a_k=a_{k-2}=0$.

*Base case.* Rows $0,1$ are $(1)$ and $(1,1)$, so every $F(0,k)$ and $G(0,k)$ is $0$ or $1$.

*Step.* Write $p,q,r,s=a_{c-2},a_{c-1},a_c,a_{c+1}$ and $m=n-c$. By C0,
$b_{c-1}=cq+(m+3)p$, $b_c=(c+1)r+(m+2)q$, $b_{c+1}=(c+2)s+(m+1)r$. The row-$(n+2)$ entries are
$e(n+2,c)=(c+1)b_c+(m+3)b_{c-1}$ and $e(n+2,c+1)=(c+2)b_{c+1}+(m+2)b_c$. Substituting these gives
two polynomial identities in $n,c,p,q,r,s$:

$$(\star)\quad 2F(n+1,c)=2F(n,c)+2(m+2)^2F(n,c-1)+2(c^2+3c+1)F(n,c)+2(c+1)G(n,c)+(c+2)(2m+5)H(n,c)+(m+3)H'(n,c),$$

$$(\star\star)\quad 2G(n+1,c)=2(j^2+3j+2)G(n,c-1)+2(c+1)^2G(n,c)+2(j+1)F(n,c-1)+(j+2)(2c+3)H'(n,c)+(c+2)H(n,c),\quad j=n+1-c.$$

Both identities were checked by full symbolic expansion (sympy gives difference $0$) and again in
Lean by `grind` (`algF`, `algG`).

For $0\le c\le n+1$ we have $m\ge-1$ and $j\ge0$, so every coefficient is $\ge0$. With $P(n)$ and the
nonnegativity of $H,H'$, this gives $F(n+1,c)\ge F(n,c)\ge0$ and $G(n+1,c)\ge0$. For $c<0$ or
$c>n+1$, $F(n+1,c)$, $F(n,c)$ and $G(n+1,c)$ are $0$ because the entries involved vanish (C0).
This proves $P(n+1)$. Lean: `F_step`, `G_step`, `FG_all`.

## C4. Size two

$D(n,c)=F(n,c)$, so (★) together with C2 gives $2(D(n+1,c)-D(n,c))\ge0$ for $0\le c\le n+1$. For
$c\ge n+2$ both sides are $0$. Lean: `part2` identifies `MC.solid2 n c` with `F n c` and applies
`F_step`.

## Remarks

* This proof uses no outside results. It re-derives 2×2 total positivity of the Eulerian
  triangle (rows $n,n+1$) as C2, because that is the input the monotonicity identity (★) needs.
* No computation-based certificate is needed: everything rests on the polynomial identities
  above, which are checked symbolically and in Lean.
* Numerically, $D(n+1,c)/D(n,c)\ge2$ for $n\le 8$, so the inequality has a lot of slack. This was
  only observed, not proved or used.

