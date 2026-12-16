# brenti-derangement-tn3: released without a result

**Status: unverified. No proof was found, no Lean proof exists, and no counterexample was found.** The task was released back to the queue with these notes.

Claim (`v2/lean/brenti-derangement-tn3/Statement.lean`): every 3x3 minor of d(h,j) is nonnegative. Here d(h,j) counts derangements of h letters with j excedances, with d(0,0)=1, d(1,·)=0 and d(h+1,j)=j d(h,j)+(h+1-j) d(h,j-1)+h d(h-1,j-1). Row and column triples are arbitrary and strictly increasing.

## Harness runs (runtime-reported tokens)

| run | outcome | tokens |
|---|---|---:|
| `runs/brenti-derangement-tn3/20261215-070105-b265` | screen over its 600k budget; no attack | 636,774 |
| `runs/brenti-derangement-tn3/20261215-070438-74a0` | screen eligible; audit ok; attack round 1 over budget (2,677,537); attack round 2 (resumed) over budget (2,517,286). Neither returned an answer | 5,448,869 |
| `runs/brenti-derangement-tn3/20261215-080800-f44a` | round 3, a fresh run. The screen parked as **uncertain** because it could not read Mao's arXiv paper (the proxy blocks arXiv) to rule out that it already covers d. The screen was not re-run | 295,551 |
| **total** | | **6,381,194** |

Neither attack round wrote a PROOF.md. The second left exact scripts in that run's `work/scripts/`: all admissible contiguous 2x2 and 3x3 minors are positive for bottom row <= 100. Its table, `cert/contiguous_H100.json`, was never independently checked. That round also left a symbolic check of the EGF and of the renewal recurrence d_h(t)=Σ_{b=2}^{h} C(h,b)(t+…+t^{b-1}) d_{h-b}(t).

## Counterexample search (outside the harness; finite checks, not a proof)

An operator-side Workflow agent ran these searches with exact integer arithmetic. The scripts are in `scripts/`. The raw outputs are not committed.

- **Table:** the recurrence matches inclusion-exclusion over Eulerian numbers for h<=160 and brute force for h<=9. Rows are symmetric with support 1<=j<=h-1 (h>=2).
- **Support lemma:** a minor on rows a<b<c and columns x<y<z is identically 0 unless x<=a-1, y<=b-1, z<=c-1. This is exact and was used for pruning.
- **Exhaustive:** every row triple with c<=73, with all column triples (columns >=c vanish). That box holds C(74,3)^2 ≈ 4.2·10^9 minors, and about 1.39·10^9 were evaluated after pruning. There were 0 negative minors. Every minor inside the support region is strictly positive.
- **Critic extension:** every minor with largest row 74 <= c <= 140 and arbitrary gaps, 48,110,304,549 minors. A C scanner in long double certified each one (det > 1e-15·perm; proved error about 8u·perm), with 4,020 sampled minors and all 67 per-row minima rechecked exactly. 0 flagged. So arbitrary gaps are covered exhaustively up to row 140.
- **Families and searches:** structured row families reach row 330; edge strips reach row 2000; simulated annealing reaches row 600; an interior asymptotic probe reaches row 1200. None found a negative minor.
- **Hardest regime:** consecutive rows (c-2,c-1,c) and consecutive columns near j ≈ 0.32c. There det/permanent ≈ 40.7/c^3, and c^3·min(det/perm) settles near 40.76 by c=1200. This matches a local Gaussian (TP kernel) heuristic. A proof has to be sharp there.

## Context

- `research/brenti-eulerian/monotone.md` (unreviewed) proves E = P d with P(n,h)=C(n+1,h). It shows nonnegativity of the r x r minors of d on a column set J implies Brenti's monotonicity for E on J. So this claim implies size-3 monotonicity of E for every column triple, which is open in the literature. That note also claims TN2 of d (via Gu–Wang) and the 3-column patterns (0,a,b) and (1,2,k).
- The size-3 monotonicity of E has an informal B-spline proof (`v2/research/brenti-2026-12-15/monotone-3/`). No comparable continuous model is known for d.

## Next steps

1. The screen's open question is now settled by reading Mao, arXiv:2608.29224v1 (operator reading, 2026-12-15). The PDF came from arXiv's public bulk mirror on Google Cloud Storage, `https://storage.googleapis.com/arxiv-dataset/arxiv/arxiv/pdf/2608/2608.29224v1.pdf`, which this environment can reach although arxiv.org is blocked. Short quotations are in `../order5/order-kernel/literature/primary-quotes.md`. Mao proves TP3 for E (Thm 1.1). His only extension is Theorem 4.1, for lower-triangular B with B_0 = 1 whose row polynomials satisfy B_{n+1}(x) = (1 + (nβ + α_n)x) B_n(x) + βx(1−x) B_n'(x), with β > 0, α_n > 0 and α_{n+1} − α_n + β ≥ 0. Its listed cases are type B, m-Stirling and r-colored Eulerian triangles. The derangement triangle d is not of this form. Row 1 of d is zero, the diagonal is zero, and its recurrence involves two earlier rows. So Mao does not cover d. A future screen can cite this and the mirror URL. Still open: the Zhang 2025 thesis, Mao's reference [27], was not located.
2. Look for a structural route that is sharp at j ≈ 0.32h: a planar network or production matrix for the three-term recurrence, or a continuous (spline-like) model of d.
3. Any proof that counts on the Lean gate must be discrete and work in core Lean 4.24.
