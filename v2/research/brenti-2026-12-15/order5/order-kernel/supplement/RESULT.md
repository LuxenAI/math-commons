# L4 proof attempt, return value (workflow wf_48a8ba6f-a44)

Structured return of the agent that wrote supplement/L4-PROOF.md (its first version, sha256 ed188437...). The file was later revised after referee3 round 1 (current sha256 1b01e161...). Same operator.

## outcome

proved

## file

/home/user/math-commons/v2/research/brenti-2026-12-15/order5/order-kernel/supplement/L4-PROOF.md

## sha256

ed18843728c27aa9e56d6c074f3d1848c44800e9d0fefe85df3908b24759b645

## statement

Theorem (L4-TN). The definitions are those of MANUSCRIPT.md §1.4: M_1 = 1_[0,1) and M_{q+1}(x) = ∫_0^1 M_q(x-u) du. Let p >= 1 and m >= 1 be integers, let y_0 < ... < y_{m-1} be reals and let j_0 < ... < j_{m-1} be integers. Then det[M_p(y_l - j_r)]_{l,r<m} >= 0. Equivalently, the kernel (y,j) -> M_p(y-j) on R x Z is totally nonnegative. This holds for every p >= 1, including p = 1 under the half-open convention, and also when points lie on knots. No continuity or perturbation is needed. Only nonnegativity is proved. The Schoenberg-Whitney strict-positivity criterion (MANUSCRIPT §3.5) is not proved.

## details

I wrote a complete, self-contained proof of L4-TN for every p >= 1. It follows route (a), restricted to uniform dyadic (midpoint) refinement, so every knot stays simple. Every step closes; no step depends on a computation.

Proof structure (supplement/L4-PROOF.md):
- Lemma 1 proves the needed properties of M_p from the convolution definition alone:
  - (P0)/(P1) 0 <= M_p <= 1;
  - (P2) M_p = 0 outside [0,p);
  - (P3) the two-scale relation M_p(x) = 2^{1-p} sum_k C(p,k) M_p(2x-k) at every real x. The proof is by induction. The base case is the pointwise split 1_[0,1) = 1_[0,1/2) + 1_[1/2,1), and the step integrates against M_1 with the substitution v = 2s-b.
- Lemma 2.1 (ordered supports): take a nonnegative matrix in which, for rows rho < rho', every column in the support of rho is <= every column in the support of rho'. Supports may touch. Then every square minor equals the product of its diagonal, and the matrix is TN. The proof is by Leibniz: only the identity permutation survives.
- Lemma 2.2: Cauchy-Binet. A product of a row-finite TN Z x Z matrix with another TN matrix is TN, using finite windows.
- Lemma 2.3: U (ones on the diagonal and superdiagonal) is TN by Lemma 2.1. T^(p)_{s,i} = C(p, i-s) equals U^p by Pascal's rule, so it is TN.
- Lemma 3.1: A_{j,i} = 2^{1-p} C(p, i-2j) equals 2^{1-p} T^(p)_{2j,i}, so every minor of A is a positive multiple of a minor of T^(p) on rows 2j. Hence A is TN. This is the one place where integrality of the shifts j is used.
- Lemma 3.2: A^(r) = A^(r-1) A is row-finite and TN, and M_p(y-j) = sum_i A^(r)_{j,i} M_p(2^r y - i) for real y and integer j.
- Lemma 4: if 2^r * min gap >= p, then F_{l,i} = M_p(2^r y_l - i) has row supports in (2^r y_l - p, 2^r y_l]. These supports are strictly ordered, so F is TN by Lemma 2.1.
- Section 5: Cauchy-Binet gives det C = sum_S det F[:,S] * det A^(r)[J,S], a sum of nonnegative terms.

Remarks in the file:
- 6.1: the half-open convention is needed only in the p = 1 base case of (P3); 1_[0,1] fails there.
- 6.2: no continuity is needed.
- 6.3: the proof also gives TN for half-integer shifts. Shifts in (1/3)Z and (1/4)Z give negative minors, which the script checks, so integer shifts cannot be replaced by a finer lattice.
- 6.4: G_{p,k}(s) = det[M_p(y'_l - j'_r)] with y'_l = -s_{m-1-l} and j'_r = -(k+m-r). This gives G >= 0 for all p >= 1 directly, without the symmetry property (F3).
- 6.5: what is not proved.
- 6.6: attribution only.
- Section 7: an adversarial step-by-step gap table.

Sanity script: supplement/l4_proof_checks.py (sha256 b62b01a33e7824a9d87e688b931b78e7a0d513075087869d8c4b279734299aba). It uses exact Fraction and integer arithmetic in a single process, run under nice with ulimit -v 4000000, and takes about 23 s. It checks:
- C1: two independent M_p evaluators agree (convolution piecewise polynomials versus truncated powers F1).
- C2: (P1) and (P2).
- C3: (P3) at 12,204 rational points.
- C4: U^q equals the binomial Toeplitz matrix, and A is 2^{1-p} times the even rows of T.
- C5: 526,072 minors of windows of U, T, A, A^(2) and A^(3) are >= 0, and the row supports of A^(r) are exact.
- C6: the iterated refinement identity, 17,150 exact cases with r <= 4.
- C7: Lemma 2.1 on random matrices, plus a negative control.
- C8: the fine supports are ordered, in 640 cases.
- C9: the Cauchy-Binet assembly. The reduced sum equals det C in 640 cases and the full window sum does in 359 cases; all terms are >= 0.
- C10: 249,752 end-result minors are >= 0, and the reorientation identity holds.
- C11: negative controls and half-integer shifts.

The recorded output is supplement/l4_proof_checks_out.txt (sha256 495d6eed57b915ac5343c0bef7248e6a3ccc39968acc1abee16b6444f596842e): TOTAL 1074888 checks, 0 failures, ALL PASS, exit status 0.

Nothing was committed or pushed. No existing files were edited, including MANUSCRIPT.md, the certificates, and everything under certifier/, checker*/, referee*/, critic/, hunter/, theory/ and runs/. The only new files are in supplement/.

