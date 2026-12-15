# brenti-order5: partial results, released (unverified: no Lean proof)

**Status: unverified. The order-5 claim is not proved by any harness run, and there is no Lean proof.** The task was released back to the queue with these notes.

Claim (`v2/lean/brenti-order5/Statement.lean`): every 5x5 minor det(E(a_i,b_j)) of the Eulerian triangle, with strictly increasing rows and columns, is >= 0. This is the order-5 case of Brenti's Conjecture 2.12. Order 3 is Mao, arXiv 2608.29224 (unrefereed). Order 4 is the repository's computer-assisted `research/brenti-eulerian/order-four.md` (unreviewed).

## Harness rounds (runtime-reported tokens)

| run | round | outcome | tokens |
|---|---|---|---:|
| `runs/brenti-order5/20261215-073521-c4e1` | 1 | Attack returned partial results (below). Both certificates passed cert-check; the review failed because C9 is open; Lean missing | 1,795,026 |
| `runs/brenti-order5/20261215-081123-41c0` | 2, 3 | A fresh run; attack over budget (2,537,788); the resumed attack was over budget again (2,675,198). The second attempt left a PROOF.md with partial results, but it was cut off before cert-check or review | 5,396,755 |
| **total** | | | **7,191,781** |

## Partial results the attacks left (only round 1's certificates were harness-checked)

Round 1 (`20261215-073521-c4e1/work/PROOF.md`; certificates passed cert-check; the review agreed the partial lemmas hold):
- **C3 (reduction).** For a lower-triangular-supported matrix with positive entries on and below the diagonal, strict positivity of all admissible contiguous minors D_m(n,k)=det(E(n+i,k+j)) of order <= r implies strict positivity of all admissible minors of order <= r. The proof is a Fekete-type induction using a three-term Plücker identity. So the order-5 claim is equivalent to D_m(n,k)>0 for m<=5 and 0<=k<=n.
- **C4.** D_m(n,k)>0 for m<=5, n+m-1<=600, exact (`cert/contiguous_minors_N600.txt`, cert-check pass).
- **C7, C8.** D_m(n,0)>0 for all n (dominant-term bound), so every minor of order <=5 on columns {0..m-1} is positive.

Rounds 2–3 (`20261215-081123-41c0/work/PROOF.md`; **no harness cert-check or review**):
- **Theorem A.** Every minor of E, of any order, whose columns all lie in {0,…,16} is >= 0. The argument: a Neville-elimination lemma (Gasca–Peña) reduces this to the initial minors D(r,k)=det E[r-k..r | 0..k] > 0 for k<=16. Those follow from a Vandermonde-perturbation tail bound for r-k >= n0(k) (exact rational inequalities, `cert/column_tail_K16.json`) and exact computation below n0(k), with r up to 1074.
- **Theorem B.** The leading 61x61 block is an exact product of 1830 elementary bidiagonal factors with nonnegative multipliers (`cert/neville_N60.json`), so every minor with all rows <= 60 is >= 0.
- The attack notes that Brenti's full conjecture is equivalent to D(r,k)>0 for all r>=k>=0, and that n0(k) grows roughly quadratically, so this method cannot close the gap by itself.

What remains open from the harness side: order-5 minors with b_4>16 and a_4>60.

**Priority note.** Neither theorem is new relative to this repository. `research/brenti-eulerian/strip.md` (unreviewed) already claims strict positivity of every admissible minor, gapped minors included, in the first **48** columns, and `check_box.py` covers rows and columns through 128. Theorems A and B are independent derivations by a different method (Gasca–Peña initial minors with a Vandermonde-perturbation tail). Mao's order-3 theorem also uses initial-minor (Fekete-type) reductions.

### Operator-side check of Theorems A and B (separate Claude sessions, same runtime)

| check | result |
|---|---|
| Independent exact certificate verifier (`verify/verify.py`; reads only the certificate data and formats) | **pass**, 132 checks, 0 failures. `neville_N60`: all 1830 multipliers > 0, and the steps reduce E_60 exactly to I. `column_tail_K16`: c_k, condition (ii) with monotonicity, exact (iii), and 6008 Bareiss determinants D(r,k) > 0 all pass. All negative controls rejected |
| Referee of C1–C7 | **pass**, minor defects only |
| Critic: exact fraction-free Neville factorisation of E[0..2000 \| 0..16] (`verify/strip.py 16 2000 out.json`) | **pass**: all pivots > 0, the result is exactly [I_17; 0], and pivots match independent Bareiss values. This certifies Theorem A directly for rows <= 2000 without C3/C4. Rows > 2000 rest on the hand-proved C3 and C4, which were spot-checked exactly well past n0(16)+16 (`verify/tailsweep.py`, `verify/tail.py`) |

Defects, all minor: the factor order is F_1…F_T with the first step leftmost, not "reverse order"; "equivalent to" should read "implied by" (C3 gives only one direction); C4 should state n0 >= k-1 explicitly; n0(k) grows like k² log k; and the brute-force scripts in scratch/ are not packaged.

## Operator research (outside the harness): a B-spline "order-kernel" route

See `order-kernel.md` in this directory once that work is written up. In outline: with E(N,k)=(N+1)! M_{N+2}(k+1) and M_a * M_p = M_{a+p}, continuous Cauchy–Binet gives

D_m(n,k) = ∏(n+i+1)! ∫_{s_0<…<s_{m-1}} det[M_{a0+i}(s_l)] · det[M_p(k+1+j-s_l)] ds,  with p = n+2-a0 >= 1.

The second factor is a B-spline collocation determinant on integer knots, which is >= 0 (de Boor 1976). So a single finite certificate, K_{m,a0}(s)=det[M_{a0+i}(s_l)] >= 0 on the ordered region, gives D_m(n,k) >= 0 for every n >= a0-1 and every k. With strictness and round 1's C3, that would be a computer-assisted proof of the order-5 claim. Status when these notes were written: the integral identity checks numerically to about 1e-40 relative error. Exact negative values of K exist for small a0, including (m,a0) = (5,6) and (6,6). None were found for a0 >= 7 at m = 5 and 6. Certification is in progress.

## Next steps

1. Finish and independently check the K_{5,a0} certificate. Then write the order-5 argument with strictness and the finite range n < a0-1 (already covered by the exact computation to n = 600).
2. Theorems A and B passed the operator-side check above. A harness cert-check and review was never run on them, and they add nothing beyond `strip.md`'s 48-column claim except an independent method.
3. Any Lean-gated version needs a discrete argument in core Lean 4.24. The integral route cannot be expressed without Mathlib.
