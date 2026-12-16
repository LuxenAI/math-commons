# Chain certification result (certifier agent return value)

Persisted verbatim by the operator session from the certifier agent's structured return value.

## (m, a0) = (7, 11): certified

- S2 pass: True
- certificate files: certs/chain_m7_a11.json, certs/strict_r7_t11.json, certs/leafc_m7_a11_P.json, certs/leafc_m7_a11_F.json

All Corollary 5.1 hypotheses certified exactly. The 6 ECT items (27 Wronskians) pass both Bernstein and Sturm, with one Bernstein leaf per unit piece. The 10 (C) items pass with the strict leaf lemma at top-cell level and no subdivision; the largest is H^(7,11)_2 (N=4, 90 cells, 3,403,179 minors, 0 negative). check_chain.py, an independent exact checker sharing no code with the certifier, reports ALL ITEMS VERIFIED. leafc routes P and F agree per cell (COMPARE: CONSISTENT). S2: D_m(n,k)>0 for m<=7 and 0<=k<=n<=19, where n<=9 is required (1,470 minors). S1 holds for all sigma in Sigma_11 and m<=7, by two evaluators, and the window check passes. TP_7 depends on this cert, GLUING Cor. 5.1, and MS/ADDENDUM items R1, L0-L3, L4-TN, Lemma 3.2(i)/T, window §3.1, S1, S2 and C1-C3. There is no dependence on leafc.c.

## (m, a0) = (8, 13): certified

- S2 pass: True
- certificate files: certs/chain_m8_a13.json, certs/strict_r8_t13.json, certs/leafc_m8_a13_P.json, certs/leafc_m8_a13_F.json

All hypotheses certified exactly in Python. The 7 ECT items (35 Wronskians) pass. The 15 (C) items pass with no subdivision; the largest is H^(8,13)_2 (N=5, 297 cells, 307,644,012 minors, 0 negative). check_chain.py reports ALL ITEMS VERIFIED, and leafc routes P and F are consistent. S2 holds for m<=8 and n<=21, where n<=11 is required (2,024 minors, all >0). S1 and the window check pass. The dependency list is the same as for r=7 with theta=13, and there is no dependence on leafc.c.

## (m, a0) = (9, 15): certified

- S2 pass: True
- certificate files: certs/chain_m9_a15_leafc.json, certs/leafc_m9_a15_F.json, certs/strict_r9_t15.json

The 8 ECT items (44 Wronskians) are certified in exact Python and re-verified by check_chain.py. The 21 (C) items are certified by the C sign census leafc.c via route P, which uses a long-double filter with a rigorous error bound, exact GMP Bareiss fallback and exact zero pruning. The independent input route F (full minors, checker data, no projection) agrees per cell on every item. The top item H^(9,15)_2 has N=6, 1001 cells and 33,854,410,079 minors (21,189,035,910 exactly zero, 0 negative), taking 1147 s on route P and 1801 s on route F. The (C) items were not replayed in exact Python. leafc.c was validated against the exact Python census on all 34 (C) items of (5,7), (6,8), (7,11) and (8,13) (331,899,433 minors, identical counts) and on the negative controls. S2 holds for m<=9 and n<=23, where n<=13 is required (2,700 minors, all >0), and S1 and the window check pass. TP_9 depends on the same list as r=7,8 plus the correctness of leafc.c, gcc 13.3 -O2 x87 long double, and GMP.

## (m, a0) = (10, 17): not-attempted

- S2 pass: False
- certificate files: certs/chain_m10_a17_leafc.json, certs/leafc_m10_a17_F_Nle5.json, certs/leafc_m10_a17_P_part10-4.json, certs/leafc_m10_a17_P_part9-3.json

Partial run; (10,17) is NOT certified. All 9 ECT items (54 Wronskians) pass, and check_chain.py verifies all 9. 27 of the 28 (C) items pass via leafc route P. Route F agrees on the 25 items with N<=5. The two N=6 items, H^(10,17)_3 (161,932,336,384 minors) and H^(9,18)_2 (71,249,416,238 minors), pass on route P only, each run as two cell-parity halves joined by merge_cells.py. The single missing hypothesis is H^(10,17)_2 (N=7, 3,432 cells, 4,406,872,868,736 leaf minors), which was not attempted: at about 3e7 minors/s/core it needs about 40 core-hours. No hypothesis failed. S1/S2 for r=10 were not run (s2_pass=false means not computed, not failed).

## Details

All files are in /home/user/math-commons/v2/research/brenti-2026-12-15/order7plus, and the certificate paths above are relative to it. Nothing outside that directory was written. Nothing was committed or pushed. No background processes remain. README.md has the results, methods, soundness arguments, per-r dependency lists, (10,17) costs and status boundary. run_all.sh reproduces everything. SHA256SUMS covers 85 files: code, README, certs and logs.

Inputs: GLUING.md (sha256 e14a5f2a...b3b9, review2 verdict correct), MANUSCRIPT.md (ad652fdc...), L4-PROOF.md (1b01e161...), ADDENDUM.md (9bf4add4...).

Pipeline validation:
- (5,7) and (6,8) chains are certified, and check_chain.py reports ALL ITEMS VERIFIED.
- The controls fail as required, each at the top ECT item with an exact negative:
  - (6,7): W_6 of ECT(6,7) < 0 at 57/32;
  - (7,10): W_7 of ECT(7,10) < 0 at 9/4;
  - (8,12): W_8 of ECT(8,12) < 0 at 165/64.
  In these three chains every Hermite item passes.
- test_controls.py prints CONTROLS: ALL BEHAVE. Its 13 synthetic controls cover ECT rejection, a flipped G row, a synthetic sign-changing kernel with exact value -1, leafc negative detection, and checker rejection of doctored, missing-cell, truncated-tree and negated-column certificates.
- sanity_K.py (not a proof step) recomputes all 17 recorded negatives (K_{6,a<=7}, K_{7,a<=10}) as < 0, and finds K > 0 at 300 exact Omega° points each for (7,11), (8,13) and (9,15).
- No genuine Hermite item failed anywhere. The (C) rejection path is therefore exercised only by synthetic controls.
- No subdivision was needed anywhere: every ECT piece was a single Bernstein leaf, and every (C) top cell was a single leaf.

S1 was confirmed exactly by truncated-power and Cox-de Boor evaluation, and the value at sigma=theta-1/2 equals the diagonal product. S2 was confirmed exactly by flint det and Bareiss for every m<=r.

TP_r dependencies, for r=7,8,9 with theta=11,13,15:
1. K_{m,theta} >= 0 for m<=r, from GLUING Corollary 5.1 applied to this directory's chain certificate. For r=9 this also requires leafc.c to be correct.
2. MS L0-L3 and R1.
3. L4-TN (L4-PROOF Theorem / Remark 6.4; MS Lemma 3.1).
4. MS (3.1), Lemma 3.2(i) and Lemma T.
5. ADDENDUM §3.1 window and continuity.
6. S1 at (m,theta) for m<=r (certs/strict_r*_t*.json).
7. S2 for n<=theta-2 and m<=r.
8. C1-C3 (MS §6; ADDENDUM §5).
Conditionally on these, E is TP_9 with the exact sign pattern: TP_7 and TP_8 need no C code, and TP_9 needs leafc.c.

Status boundary: all checking ran under a single operator, and no different GitHub owner has reviewed it. There is no Lean formalisation. The (9,15) chain and route-F runs predate some option-only code edits that do not affect those invocations. A heuristic remark that (C) with >= may follow from (B) is labelled as unverified and is not used.
