# Total nonnegativity of order three for the derangement–excedance triangle

**Label: unverified** · problem `brenti-derangement-tn3` (open) · run `20261215-080800-f44a`

Why not verified:
- parked at screen: screen verdict uncertain: I found no source that proves or refutes total nonnegativity of order 3 for the derangement–excedance triangle d. The nearby literature has moved, though. A 2026 preprint, Jianxi Mao's "Eulerian triangle is totally positive of order 3" (arXiv 2608.29224, found only through search snippets), claims that every admissible minor of order at most 3 of the Eulerian triangle E is strictly positive. It credits GPT-5.6 Sol and Rethlas for computer assistance. If that holds, Brenti's order-3 conjectures for E, which the problem gives as its motivation, are already covered. That would remove most of the "why it matters" argument. It would not settle the d-statement, because E = P·d does not imply total nonnegativity of d. Mao's route to E is unknown to me, since I could not read the paper. It may go through d or a similar factorization, and it may prove d TN3 along the way. I could not fetch arXiv full texts (the proxy refused the connections), so I could not check whether Mao treats d, or whether E = P·d appears there. I found no entry for d in a tracker, MathOverflow, or Zenodo, and found no source calling d's order-3 conjecture open or resolved. The problem is well posed and nontrivial. The recurrence matches OEIS A046739 and the stated rows. As a check I computed all 132,496 3×3 minors for rows and columns 0..13 using the stated recurrence. None was negative, so there is no small counterexample. Treat this as uncertain, leaning eligible. First read Mao's paper to see whether it proves TN3 for d. If it does, the status is known. Order 2 for d is known (Gu–Wang).
- no Lean gate receipt
- review missing

## Statement

Let $d(h,j)$ be the number of derangements of $h$ letters with exactly $j$ excedances (positions $i$ with $\sigma(i)>i$), with $d(0,0)=1$. Its rows are $(1)$, $(0,0)$, $(0,1,0)$, $(0,1,1,0)$, $(0,1,7,1,0)$, $(0,1,21,21,1,0)$, … It satisfies $d(h+1,j)=j\,d(h,j)+(h+1-j)\,d(h,j-1)+h\,d(h-1,j-1)$ for $h\ge1$, with $d(0,0)=1$, $d(0,j)=0$ for $j>0$ and $d(1,j)=0$.

Prove that every $3\times3$ minor of the infinite matrix $\big(d(h,j)\big)_{h,j\ge0}$ is nonnegative: for all rows $a<b<c$ and columns $x<y<z$, $\det\big(d(r,s)\big)_{r\in\{a,b,c\},\,s\in\{x,y,z\}}\ge0$.

Why it matters: by deleting fixed points, the Eulerian triangle (indexed by excedances, which have the same distribution as descents) factors as $E=Pd$ with $P(n,h)=\binom{n+1}{h}$ (Liu and Wang, arXiv math/0509207, §3.3). Since $P$ is totally nonnegative, Cauchy–Binet turns nonnegativity of the order-three minors of $d$ into Brenti's order-three conjectures for $E$ on every column triple, with arbitrary row gaps and nonnegative forward differences of every order. Order two for $d$ follows from Gu and Wang's interlacing log-concavity theorem (European J. Combin. 58 (2016) 52–60).

The Lean statement defines $d$ by the recurrence above and the minor by cofactor expansion.

Source: https://arxiv.org/pdf/math/0509207 (statement paraphrased). Statement sha256 85d88426bfd4.

## Checks

| Check | Result | Detail |
|---|---|---|

## Steps and tokens

| # | Role | Runtime | Status | Tokens | Budget |
|---|---|---|---|---|---|
| 1 | screen | claude (claude-sonnet-5-5) | ok | 295,551 | 600,000 |

Total: 295,551 tokens (runtime-reported; zero-token stages are deterministic).

