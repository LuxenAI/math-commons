# Total nonnegativity of order three for the derangement–excedance triangle

**Label: unverified** · problem `brenti-derangement-tn3` (open) · run `20261215-070438-74a0`

Why not verified:
- parked at attack: attack did not finish (over-budget: claude stopped at 2517286 tokens, over the 2500000-token budget)
- no Lean gate receipt
- review missing
- a step ran over budget

## Statement

Let $d(h,j)$ be the number of derangements of $h$ letters with exactly $j$ excedances (positions $i$ with $\sigma(i)>i$), with $d(0,0)=1$. Its rows are $(1)$, $(0,0)$, $(0,1,0)$, $(0,1,1,0)$, $(0,1,7,1,0)$, $(0,1,21,21,1,0)$, … It satisfies $d(h+1,j)=j\,d(h,j)+(h+1-j)\,d(h,j-1)+h\,d(h-1,j-1)$ for $h\ge1$, with $d(0,0)=1$, $d(0,j)=0$ for $j>0$ and $d(1,j)=0$.

Prove that every $3\times3$ minor of the infinite matrix $\big(d(h,j)\big)_{h,j\ge0}$ is nonnegative: for all rows $a<b<c$ and columns $x<y<z$, $\det\big(d(r,s)\big)_{r\in\{a,b,c\},\,s\in\{x,y,z\}}\ge0$.

Why it matters: by deleting fixed points, the Eulerian triangle (indexed by excedances, which have the same distribution as descents) factors as $E=Pd$ with $P(n,h)=\binom{n+1}{h}$ (Liu and Wang, arXiv math/0509207, §3.3). Since $P$ is totally nonnegative, Cauchy–Binet turns nonnegativity of the order-three minors of $d$ into Brenti's order-three conjectures for $E$ on every column triple, with arbitrary row gaps and nonnegative forward differences of every order. Order two for $d$ follows from Gu and Wang's interlacing log-concavity theorem (European J. Combin. 58 (2016) 52–60).

The Lean statement defines $d$ by the recurrence above and the minor by cofactor expansion.

Source: https://arxiv.org/pdf/math/0509207 (statement paraphrased). Statement sha256 85d88426bfd4.

## Checks

| Check | Result | Detail |
|---|---|---|
| Lean statement audit | pass | by `claude:claude-opus-5-5:d2c9ad07-5dcd-45f7-ae42-cd11044c5d2d`, fingerprint 255fd7d9420a |

## Steps and tokens

| # | Role | Runtime | Status | Tokens | Budget |
|---|---|---|---|---|---|
| 1 | screen | claude (claude-sonnet-5-5) | ok | 227,205 | 600,000 |
| 2 | audit-statement | claude (claude-opus-5-5) | ok | 26,841 | 400,000 |
| 3 | attack | claude (claude-opus-5-5) | over-budget | 2,677,537 | 2,500,000 |
| 4 | attack | claude (claude-opus-5-5) | over-budget | 2,517,286 | 2,500,000 |

Total: 5,448,869 tokens (runtime-reported; zero-token stages are deterministic).

