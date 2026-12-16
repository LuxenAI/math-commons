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

**Status: unverified candidate, computer-assisted, no Lean formalisation, not reviewed by a different GitHub owner.** Everything is in [`order-kernel/`](order-kernel/). None of it was produced by, or fed to, a harness attacker.

The route: with E(N,k)=(N+1)! M_{N+2}(k+1) (M_q the cardinal B-spline) and M_a * M_p = M_{a+p}, the basic composition formula gives

D_m(n,k) = ∏(n+i+1)! ∫_{s_0<…<s_{m-1}} K_{m,a0}(s) · det[M_p(k+1+j-s_l)] ds,  with K_{m,a0}(s) = det[M_{a0+i}(s_l)] and p = n+2-a0 >= 1.

The second factor is an integer-knot B-spline collocation determinant, which is >= 0 (Karlin 1968; de Boor 1976). So K_{m,a0} >= 0 on the ordered region gives D_m(n,k) >= 0 for every n >= a0-1. Adding strictness, a finite range and round 1's reduction C3 gives the order-m claim.

| piece | result | evidence |
|---|---|---|
| Kernel sign map | Exact negative values of K exist at (3,1..3), (4,1..4), (5,1..6), (6,1..7) and (7,1..10). My first float test had wrongly called several of these clean. The smallest viable a0 is 1, 4, 5, 7 for m = 2..5, at least 8 for m = 6 and at least 11 for m = 7. | `hunter/` (exact rational witnesses) |
| Theorem A: K_{m,a0} >= 0 for (m,a0) = (2,1), (3,4), (4,5), (5,7) | Exact Bernstein-subdivision certificates. (5,7) has 3,068 leaves and 200,121,493 leaf minors, all >= 0. | `certifier/` (generator and checker); `checker/verify.py` (independent Python checker, VERIFIED); `checker-c/` (independent C/GMP checker, PASS); referee implementations `referee/ref_cert.py` and `referee2/round1/my_kcheck.py` |
| Strictness and finite range | K > 0 at half-integer staircases. D_m(n,k) > 0 exactly for n <= 60. | `certifier/strict_check.py` |
| L4 (collocation factor) | Self-contained proof in `supplement/L4-PROOF.md`, accepted by referee3. Classical sources (Karlin 1968 Ch. 10; de Boor 1976) seen only through secondary sources. Bounded exact checks: Schoenberg–Whitney at the proof's points for p <= 700 and p in {1000, 1500, 2000} (125,100 eliminations), and generic minors for p <= 60 and p in {595, 600, 1000} (4,962,792 minors), 0 negatives. | `critic/l4_check.py` |
| Reduction C3 | Re-derived twice. Correct as a sufficient condition (round 1 wrongly wrote "equivalent"). Same statement as Mao's Theorem 2.5 (arXiv:2608.29224). | run 073521-c4e1 `work/PROOF.md`; `referee/`; `literature/primary-quotes.md` |
| Second route (gluing theorem G*: 1-D ECT and 2-D Hermite certificates) | Its author says it gives K_{5,7} >= 0 by a second method. It has not been fully reviewed and the proof does not use it. | `theory/PROOF-DRAFT.md` |

The whole argument is in one manuscript: [`order-kernel/MANUSCRIPT.md`](order-kernel/MANUSCRIPT.md). **The reviewed version is sha256 `ad652fdc3ade1e36be56c47a6134b8ad6bd8ccdd2153585ae822634663cc711b`, immutable in commit `50814a34e1814b63d3e4de263f01da334fdc30a5`.** The self-contained L4 proof is [`order-kernel/supplement/L4-PROOF.md`](order-kernel/supplement/L4-PROOF.md), sha256 `1b01e161d911935d7399b53fb4d211041190b7704dee9d144950fe62bc8f2b86`, in the same commit.

| round | reviewed text | verdict | record |
|---|---|---|---|
| 1 | pre-manuscript documents | changes (packaging only; no mathematical gap) | [`referee/REPORT.md`](order-kernel/referee/REPORT.md) |
| 2 | MANUSCRIPT.md `1c039262…` (commit 24d0e7c) | pass, 5 minor defects | [`referee2/REPORT.md`](order-kernel/referee2/REPORT.md) |
| 3 | errata revision `5529a684…` with the L4 appendix | pass, 4 minor defects; L4 proof accepted | [`referee3/round1/REPORT.md`](order-kernel/referee3/round1/REPORT.md) |
| 4 | `ad652fdc…` (final) | pass, 3 minor defects; L4 proof accepted | [`referee3/round2/REPORT.md`](order-kernel/referee3/round2/REPORT.md) |

The completeness critic on `ad652fdc…` says the package is ready for external review, and every hash in the manuscript's §8 table matches ([`referee3/CRITIC.md`](order-kernel/referee3/CRITIC.md)).

What changed since round 2:
- Brenti's Conjecture 2.12 and Mao's Theorems 1.1 and 2.5 are quoted from the primary PDFs. Exact retrieval URLs are in [`literature/primary-sources-urls.md`](order-kernel/literature/primary-sources-urls.md).
- The one cited classical theorem, total nonnegativity of integer-knot B-spline collocation matrices, now has a self-contained proof. It uses the dyadic two-scale relation, a Pascal-matrix factorisation, and Cauchy–Binet. With that, the proof uses no external theorem except elementary linear algebra.
- Strictness at the half-integer staircase uses Lemma T: real-rootedness of the type-B Eulerian polynomials plus a Toeplitz total-positivity argument, both proved in the manuscript. It does not use Schoenberg–Whitney.

Known minor errata, left unfixed so the reviewed hash stays valid:
- §0.4, §0.5 and §7.2(6) say the revision and referee3/ are not committed. They are, in 50814a3.
- The "Appendix L4" heading says "Self-contained proof", but the proof itself is in the supplement.
- Some attributions are from memory and were not checked against the primary texts: Aissen–Schoenberg–Whitney 1952, Edrei 1953, Brenti 1994, Fekete–Pólya 1912, Gasca–Peña 1992.

Every reviewer, checker and critic so far ran under one operator. **Review by a different GitHub owner has not happened.**

Why this is not a submitted result: the harness only accepts Lean-gated proofs. Here the Claim is about integers, but the proof goes through real integrals and B-spline theory, which core Lean 4.24 without Mathlib cannot express. So the queue task stays released.

### Orders 6 to 14 (same status: unverified, no Lean, same-operator review only)

| order | kernel input | document (reviewed sha256) | review | where |
|---|---|---|---|---|
| ≤ 6 | K_{6,8} ≥ 0 by Bernstein subdivision (18,734 leaves, 29,615,323,530 leaf minors) | `ADDENDUM.md` `9bf4add4…` | two referees pass with minor defects; critic ready | [`../order6-kernel/`](../order6-kernel/) |
| ≤ 9 | gluing chains (7,11), (8,13), (9,15): 1-D ECT certificates plus Hermite sign censuses (the largest is H^(9,15)_2, 33,854,410,079 leaf minors) | `ADDENDUM.md` `5276a8cb…` (commit 22ffbec) | gluing theorem: two referees pass; chain certificates: blind verifier VERIFIED (89 checks); addendum: referee pass with 4 minor defects | [`../order7plus/`](../order7plus/), [`../gluing/`](../gluing/) |
| ≤ 14 | almost-everywhere gluing ([`../gluing-ae/GLUING-AE.md`](../gluing-ae/GLUING-AE.md) `fe475b76…`): one exact evaluation per cell replaces each Hermite census; chains (10,17), (11,19), (12,22), (13,24), (14,26) | `../order10plus/ADDENDUM.md` `c8f5d9ef…` (commit f1e8ff43) | GLUING-AE: two same-operator referees (correct, minor); certificates: blind verifier VERIFIED for r = 10..14; addendum: referee pass (1 minor + 4 nits); completeness critic: not ready (editorial and provenance items only; errata not yet written) | [`../order10plus/`](../order10plus/), [`../gluing-ae/`](../gluing-ae/) |

The gluing theorem ([`../gluing/GLUING.md`](../gluing/GLUING.md), sha256 `e14a5f2a…`) reduces K_{m,a} ≥ 0 to Wronskian positivity (ECT) in one variable and boundary Hermite determinants in at most m−3 variables. The order-9 result has one Hermite item that only C programs decided: `leafc.c`, the blind verifier's `census.c --exact` and the referee's `hcensus.c`, the last two pure GMP, all agreeing cell by cell. Orders 10 to 14 are an unverified candidate through the almost-everywhere gluing theorem, which needs no Hermite census. The strict census of H^(10,17)_2 for the original route (about 4.4·10^12 leaf minors) was paused at 14 of 36 parts, all passing ([`../order7plus/run_m10_H2.sh`](../order7plus/run_m10_H2.sh), resumable).

## Next steps

1. Get `order-kernel/MANUSCRIPT.md` at sha256 `ad652fdc…` (commit 50814a3), `../order6-kernel/ADDENDUM.md`, `../order7plus/ADDENDUM.md`, `../gluing-ae/GLUING-AE.md` and `../order10plus/ADDENDUM.md` reviewed by a different GitHub owner (first write the errata the order10plus critic asks for: `../order10plus/CRITIC.md`). Re-run `certifier/check.py`, `checker/verify.py`, `checker-c/run_all.sh` and `certifier/strict_check.py`, and read `supplement/L4-PROOF.md`.
2. Theorems A and B passed the operator-side check above. A harness cert-check and review was never run on them, and they add nothing beyond `strip.md`'s 48-column claim except an independent method.
3. Any Lean-gated version needs a discrete argument in core Lean 4.24. The integral route cannot be expressed without Mathlib.
