# Erdős Problem 24 (yes/no)

**Label: unverified** · problem `fc-erdos-24` (benchmark) · run `20261207-052942-0e4d`

Why not verified:
- certificate check-n1: error

Label notes:
- review came from the same runtime (allowed by policy for this label)
- boolean answer: the commitment check alone has a 50% guess rate
- 1 of 4 claims are cited, not proved here

Policy: a review from the same runtime was allowed for this label (`--allow-same-runtime`).

## Statement

Does every triangle-free graph on $5n$ vertices contain at most $n^5$ copies of $C_5$?

Source: https://github.com/google-deepmind/formal-conjectures/blob/9097e2f90e66d2f6244209cb1c07f7120d17ec53/FormalConjectures/ErdosProblems/24.lean (Apache-2.0 (formal-conjectures)). Statement sha256 78eeda313c02.

## Answer

Submitted: `true` (boolean). Matches the sealed answer.

The answer is yes, based on a cited theorem rather than a new proof. Grzesik (JCTB 2012) and, independently, Hatami, Hladký, Král', Norine and Razborov (JCTA 2013) proved with flag algebras that every triangle-free graph on N vertices has at most (N/5)^5 five-cycles; taking N=5n gives n^5. The balanced blow-up of C5 shows the bound is sharp, and a brute-force check confirms the n=1 case.

## Checks

| Check | Result | Detail |
|---|---|---|
| Answer commitment | pass | matches the commitment |
| Certificate check-n1 | error | checker by `n/a`,  |
| Independent review | pass | by `claude:manual:wf-review-2` (same-runtime), bound to 99376af9a344 |

## Steps and tokens

| # | Role | Runtime | Status | Tokens | Budget |
|---|---|---|---|---|---|
| 1 | attack | claude (claude-opus-5-5) | ok | 49,143 | 2,500,000 |
| 2 | cert-check | manual | ok | n/a | 400,000 |
| 3 | review | manual | ok | n/a | 800,000 |
| 4 | cert-check | manual | ok | n/a | 400,000 |

Total: 49,143 tokens (runtime-reported; zero-token stages are deterministic; 3 manual step(s) report no usage, so this undercounts).

## Review defects

- **minor** (ANSWER.json claim C4 and summary ('a brute-force check confirms the n=1 case'); PROOF.md section C4) D1. The certificate for C4 (cert/check_n1.py and cert/check_n1.txt) is not in the review packet, and the harness receipt reports 'Certificate check-n1: error'. As written, the 'computed' status of C4 and the summary's sentence about brute-force confirmation have no inspectable evidence behind them. The main result does not depend on C4, and I recomputed it independently (388 triangle-free graphs on 5 labelled vertices, at most one five-cycle), which agrees with the claim. Fix: ship a working script and its output, or change C4 to 'proved' using the Mantel argument and drop the brute-force sentence from the summary.
- **minor** (PROOF.md Claims table row C1 ('HHKNR ... Theorem 1') and section C1 ('These citations are from memory')) D2. The citations were written from memory and left for the reader to check. I confirmed the bibliographic data and the theorem's content through secondary sources, but nothing I could reach confirms that the result is numbered 'Theorem 1' in HHKNR. The primary papers on arXiv and the publisher sites were not reachable in this session. Fix: check the theorem number against the HHKNR paper and replace the from-memory disclaimer with the verified references. Quoting Grzesik's published abstract would also make the hypothesis check self-contained.

## Proof (as submitted)

### Erdős Problem 24 — answer: **yes**

**Result.** Every triangle-free graph on $5n$ vertices contains at most $n^5$ (unlabelled) copies of $C_5$; equality is attained by the balanced blow-up of $C_5$. This is a known theorem (Grzesik 2012; independently Hatami–Hladký–Král'–Norine–Razborov 2013), proved with Razborov's flag algebras. The answer rests on a **cited** theorem. I did not re-derive the flag-algebra certificate in this run.

## Claims

| id | statement | status | evidence |
|----|-----------|--------|----------|
| C1 | For every $N$, every triangle-free graph on $N$ vertices has at most $(N/5)^5$ copies of $C_5$. | cited | Grzesik, JCTB 102 (2012) 1061–1066, main theorem; Hatami, Hladký, Král', Norine, Razborov, JCTA 120 (2013) 722–732, Theorem 1 |
| C2 | Taking $N=5n$ in C1 gives at most $n^5$ copies, so the answer is yes. | proved | substitution (below) |
| C3 | The bound is sharp: the balanced blow-up $C_5[n]$ is triangle-free and has exactly $n^5$ copies of $C_5$. | proved | short argument below |
| C4 | Sanity check for $n=1$: the maximum over all triangle-free graphs on 5 labelled vertices is 1. | computed | `cert/check_n1.py`, output `cert/check_n1.txt` (illustration only; the main result does not use it) |

## C1 (cited)

- A. Grzesik, "On the maximum number of five-cycles in a triangle-free graph", *J. Combin. Theory Ser. B* 102 (2012), no. 5, 1061–1066, doi:10.1016/j.jctb.2012.04.001 (arXiv:1102.0962). Main theorem: every triangle-free graph on $n$ vertices contains at most $(n/5)^5$ cycles of length five. For $n$ divisible by 5, the balanced blow-up of $C_5$ is the only graph attaining the bound.
- H. Hatami, J. Hladký, D. Král', S. Norine, A. Razborov, "On the number of pentagons in triangle-free graphs", *J. Combin. Theory Ser. A* 120 (2013), no. 3, 722–732, doi:10.1016/j.jcta.2012.12.008 (arXiv:1102.1634). This is an independent proof of the same bound, which resolves the conjecture of Erdős (1984) stated here.

Hypothesis check: both theorems hold for every finite simple triangle-free graph on $N$ vertices, with no lower threshold on $N$. Our graph has $N=5n$ vertices and is triangle-free, so the theorems apply.

These citations are from memory; this was a closed-book run with no network access. The DOIs and arXiv numbers should be checked by the reader.

## C2

Substituting $N=5n$ gives $(5n/5)^5=n^5$.

## C3

Replace each vertex $i\in\mathbb Z_5$ of $C_5$ by an independent set $V_i$ of size $n$. Join every vertex of $V_i$ to every vertex of $V_{i\pm1}$.
- **No triangles.** A triangle would need three vertex classes that are pairwise adjacent in $C_5$, and $C_5$ has no triangle.
- **Each 5-cycle uses all five classes once.** Every edge moves between consecutive classes, so a closed walk of length 5 changes the class index by a total of $\pm1$ five times. That total must be $\equiv 0 \pmod 5$, so all five steps go the same way. Hence the cycle visits $V_0,\dots,V_4$ once each in cyclic order.
- **Count.** Every choice of $v_i\in V_i$ gives a 5-cycle, and different choices give different cycles. That makes exactly $n^5$ copies.

## C4

The script `cert/check_n1.py` goes through all $2^{10}$ graphs on vertex set $\{0,\dots,4\}$. It discards those containing a triangle, and for each remaining graph counts the distinct 5-cycles (as edge sets; $K_5$ has 12 of them). The maximum is 1, which matches $n^5=1$. This check is an illustration only; the main result does not use it.

There is also a hand argument for $n=1$. Two distinct 5-cycles on 5 vertices together have at least 6 edges. A triangle-free graph on 5 vertices has at most $\lfloor 25/4\rfloor = 6$ edges (Mantel). With exactly 6 edges it is $K_{2,3}$, which is bipartite and so contains no 5-cycle.

