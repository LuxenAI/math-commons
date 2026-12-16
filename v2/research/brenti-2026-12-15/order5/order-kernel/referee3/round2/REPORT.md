# Referee report, round 2, on MANUSCRIPT.md sha256 ad652fdc3ade1e36be56c47a6134b8ad6bd8ccdd2153585ae822634663cc711b (workflow wf_48a8ba6f-a44)

Verbatim structured return of a fresh referee agent that wrote neither the manuscript nor the L4 supplement. Verdict: pass, three minor defects, Appendix L4 (supplement/L4-PROOF.md sha256 1b01e161...) accepted. Same operator, so this is not the different-owner review the project requires.

## verdict

pass

## sha256_reviewed

ad652fdc3ade1e36be56c47a6134b8ad6bd8ccdd2153585ae822634663cc711b

## l4_appendix_verdict

accepted

## defects

```json
[
 {
  "id": "D1",
  "severity": "minor",
  "text": "Stale commit status: \u00a70.4 rows 'no immutable commit' and '../README.md stale', \u00a70.5 row ref3-D2 and \u00a77.2(6). They say this revision, the revised supplement/L4-PROOF.md and referee3/ are not committed. The exact text reviewed here (sha256 ad652fdc\u2026), supplement/L4-PROOF.md at 1b01e161\u2026 and referee3/round1/ are now in git commit 50814a3 (checked with git show). The statement was true when written. It is the same kind of staleness as ref3-D2, and a file cannot record its own commit. ../README.md records neither 67b1651 nor 50814a3; the manuscript discloses this for 67b1651. Provenance only; no mathematics is affected.",
  "repair": "Record 50814a3 outside the file (../README.md or the ledger) as the immutable artifact of sha256 ad652fdc\u2026 and of supplement 1b01e161\u2026. In the next revision, write commit status as 'not committed at the time of writing' or keep it out of the hashed file."
 },
 {
  "id": "D2",
  "severity": "minor",
  "text": "The Appendix L4 heading reads 'Self-contained proof of L4-TN for integer knots', but the appendix only summarises the route and the review history. The proof itself (Lemma 1 (P0)\u2013(P3), Lemmas 2.1\u20132.3, 3.1, 3.2, 4 and \u00a75) is only in supplement/L4-PROOF.md, which \u00a78 pins (row P). So the one formerly cited link is not proved inside the single manuscript that round-1 D1 asked for. Presentation only: the supplement is pinned, its proof sections are byte-identical to the accepted text, and I re-derived it in full.",
  "repair": "Inline supplement \u00a7\u00a71\u20135 (about three pages) as Appendix L4, or retitle the appendix 'Summary of the self-contained proof in supplement/L4-PROOF.md' and keep the pin."
 },
 {
  "id": "D3",
  "severity": "minor",
  "text": "\u00a71.2, \u00a76.3 and \u00a76.5 give verbatim primary quotations (Brenti's definition, Conj. 2.12 and ref. [25]; Mao's Thm 1.1, Thm 2.5 and Remark 1.2). They rest on PDFs that are not archived. literature/primary-quotes.md records their sha256 but only an elided URL ('\u2026/arxiv/arxiv/pdf/...'). All six quotations match primary-quotes.md verbatim, but neither file can be re-extracted reproducibly from the repository. This affects attribution only, since the target statement is the bank JSON and Lean Claim, and the manuscript discloses that the PDF is not committed.",
  "repair": "Record the exact object paths (for example \u2026/pdf/2410/2410.09897v1.pdf and \u2026/2608/2608.29224v1.pdf) and the page of each quotation next to the pinned sha256, or archive the PDFs if the licence allows."
 }
]
```

## status_boundary

PROVED, subject to the trust base below. Theorem 1: for all naturals a_0<…<a_4 and b_0<…<b_4, det(E(a_i,b_j))_{i,j≤4} ≥ 0, where E(n,k) counts permutations of [n+1] with k descents. This matches STATEMENT.md#exact-statement word for word, and it is the bank target v2/bank/open/brenti-order5.json and the informal content of MC.Claim in v2/lean/brenti-order5/Statement.lean. I checked that Lean's E, with Nat subtraction, equals the L0 recurrence for n ≤ 40. The manuscript proves more: TP_5 with the exact sign pattern, i.e. every minor of order ≤5 is ≥0, and >0 iff b_s ≤ a_s. That includes independent proofs of orders 3 and 4.

RESTS ON:
(i) Exact computations.
- Theorem A certificates for (m,θ) in {(2,1),(3,4),(4,5),(5,7)}. Re-run today by me, all with identical counts (3068 leaves and 200,121,493 leaf minors for (5,7)): certifier/check.py; checker/verify.py, run in its directory; checker-c/kcheck in a scratch copy, with all negative controls rejected; and referee2's my_kcheck.py.
- S1 (17 values) and S2 (37 values), recomputed exactly by my own code.
(ii) Self-contained arguments, all re-derived by me in dependency order: L0, F1–F4, L1, L2, L3, R1, Lemma 3.1, Lemma 3.2, Lemma T(a)–(d), Lemma V, the cover lemma, the leaf lemma, the window argument and case (iii), C1, C2, C3 and §6.4. Also Appendix L4, i.e. supplement/L4-PROOF.md at sha256 1b01e161…, whose Statement and §§0–5 are byte-identical to the text accepted at ed188437… (git 23387bc). I accept it as complete and correct for its stated theorem: every p ≥ 1, real strictly increasing y, integer strictly increasing j. I also checked the reworded Remarks 6.3 and 6.5(iii), including the ½Z extension.
Trust base: CPython int and Fraction arithmetic, sympy, numpy, gcc/GMP and the hardware.

NOT COVERED:
- No Lean proof of MC.Claim.
- Orders ≥6 and Brenti's full conjecture. The manuscript notes that no fixed θ works for all orders.
- Not reviewed: the run's C4 computation, the theory draft's Theorem G, and order-four.md, strip.md and monotone-3, which are context only.
- Not re-run by me (none is load-bearing): checker-c/full_xcheck_m5.sh, critic/l4_check.py, critic/negctl_p23.py, the C4 checker, the run's scripts/ident.py and the gen.py regeneration.
- The primary PDFs were not available to me. The quotations were checked only against literature/primary-quotes.md.
- The classical L4 citations (Karlin, de Boor, de Boor–DeVore, Floater) and the attributions for Lemma T and C3 were not read in primary sources. They are attribution only.
- This review ran under the same operator as the authors and earlier referees. It does not meet the project rule requiring independent review by a different GitHub owner before acceptance on the shared ledger.

## details

All paths are relative to order-kernel/ (= /home/user/math-commons/v2/research/brenti-2026-12-15/order5/order-kernel). My outputs are in referee3/round2/fresh_*; their hashes are in referee3/round2/fresh_SHA256SUMS. The earlier files in referee3/round2/ (committed in 50814a3 by an earlier session) were neither used nor modified. I opened referee3/round1/REPORT.md only after finishing my own L4 derivation, and only to check the manuscript's claims about it.

HASH: MANUSCRIPT.md has sha256 ad652fdc…711b, equal to the writer's report, unchanged after all runs, and identical to git 50814a3. In git: 24d0e7c holds 1c039262… and 67b1651 holds 5529a684…, as stated.

TARGET MATCH: Theorem 1 equals STATEMENT.md#exact-statement and the bank JSON (naturals, strictly increasing rows and columns, order 5, det ≥ 0). §1.2–1.3 settle the index convention correctly from the quoted primary text: N includes 0, A(n+1,k) = E(n,k), with no shift.

CHANGES SINCE 24d0e7c (git diff, and word diff from 67b1651):
- §§2–6: only the renaming a_0/a → θ, plus added attributions, evidence pointers and the L4 status. No mathematical step changed. A grep confirms that bare 'a' remains only for row indices, the L2 orders and code field names.
- New material is accurate: the §0.4/§0.5 errata tables, the §3.2 'Proof used here', the rewritten §3.7, the §3.5 wording on real and ½Z shifts, the §6.3 Mao Thm 2.5 quotation with the 'admissible' caveat, §6.5, §6.6, the reorganised §7.2, §7.3 rows 16–17, §8 and Appendix L4.
- I checked these against the files:
  - the supplement diff 23387bc→50814a3 touches only the status paragraph and Remarks 6.3 and 6.5(iii);
  - the supplement hash is ed188437 at 23387bc and at 67b1651;
  - the referee3/round1 verdict, defects D1–D4 and the quoted sentence match its REPORT.md;
  - the logged numbers match: 282,707 checks / 52 s, 1,074,888 checks, 54/154/71/65/17 s;
  - referee2's counts match: 5,175 Lemma-T determinants, 1,947/1,917 C3 instances, 2,255,643 minors, 13/14 R1 cases, 20,000 L4 minors, and the exact K44 and K56 values;
  - the descriptions of monotone-3 and strip.md match their files.

EARLIER DEFECTS:
- ref2-D1: repaired. L4-TN is proved in the supplement, which I accept; the citations are attribution only, with the secondary pin disclosed.
- ref2-D2: repaired. 'New' is dropped, and Aissen–Schoenberg–Whitney, Edrei and Brenti 1994 are attributed (bibliographic data disclosed as from memory).
- ref2-D3: repaired.
- ref2-D4: repaired. Both manifests were regenerated with the note field. All entries match, including the 4 certificate entries in checker/manifest.json. The superseded prefixes are present in 24d0e7c.
- ref2-D5: repaired. The wording is now 'separate code bases', author statements are marked as unverifiable, and checker 4 is cited.
- CRITIC items: all repaired or disclosed.
  - The commits are real: 24d0e7c, d1e110e (primary-quotes.md, README), 23387bc and 67b1651.
  - The four review records were added in 24d0e7c, and their hashes equal §8.
  - Row 12 now names the harness checker.py, whose hash matches.
  - §4.5 now credits each count to the right checkers.
  - §3.7 and §7.2(1) agree.
  - The 144 s / 67 s claim was removed.
  - The attributions were added.
  - The README still lacks 67b1651 (disclosed); the new staleness is D1.
- ref3-D1–D4: repaired as described in §0.5.

CLAIMS RE-DERIVED: the full chain L0 → L1 → (2.1) → L3 → R1 → (§3.1/Remark 6.4) L4-TN → Lemma 3.1/3.2/T → Theorem A (cover, multilinear expansion (4.1), Lemma V, leaf lemma) → window argument → Theorem B → C1, C2 (signs (-1)^{ν(x)+ν(y)} and (-1)^{m+π+ν(x)}, and the alternating 3-form on the 2-dimensional quotient) → C3 (both inner inductions, every admissibility and dispersion claim) → Theorem 1. No gap was found.

APPENDIX L4, ADVERSARIAL:
- (P3) holds pointwise at every real x. The base case uses the disjoint union [0,1) = [0,½) ∪ [½,1); the step uses the substitution v = 2s−b on finitely many bounded, compactly supported terms. No limits are taken and no continuity at knots is used.
- Lemma 2.1: a nonzero Leibniz term forces σ to be increasing, so the determinant is the diagonal product, even when supports touch.
- Lemma 2.2(b): Cauchy–Binet on the finite window W; only X needs to be row-finite.
- Lemma 2.3: Pascal's rule gives T^(q+1) = T^(q)U.
- Lemma 3.1: A[R,C] = 2^{1−p}T^(p)[2R,C], and 2R is still strictly increasing.
- Lemma 3.2 is where integrality is used: the indices i, i' = 2i+k stay in Z, and the identity is claimed only for integer j.
- Lemma 4: i ≤ 2^r y_l ≤ 2^r y_{l'} − p < i' for every pair l < l'.
- §5: Q[S,·] = A^(r)[J,S]^T. The orientation is rows = coarse j, columns = fine i. r exists because δ > 0; m = 1 is trivial.
- The ½Z extension (Remark 6.3) and the reorientation y' = −s_{m−1−l}, j' = −(k+m−r) (Remark 6.4) are correct.

RE-RUNS (referee3/round2/fresh_rerun.sh → fresh_rerun_out.txt): nice, ulimit -v 4000000, at most 2 of my processes at once, with checker-c run in a scratch copy.
- checker/verify.py, run in its own directory: VERIFIED in 63 s, with C8 (5,7): 3068 leaves, 200,121,493 minors, 455 all-zero leaves; C9a–e pass.
- certifier/check.py: OK for all four certificates; (5,7) gives 1539+1529 leaves and 100,171,918+99,949,575 minors in 138 s.
- checker-c/run_all.sh: all four certificates VERIFIED, zero minors 387,642 and 113,713,348; NEGCTL a–e rejected; sweep 4/4, 17/17, 18/18.
- certifier/strict_check.py: all pass.
- manuscript-aux/aux_checks.py: all pass, 67 s.
- referee/ref_identity.py: 17/17 EQUAL. ref_identity5.py: 5/5 EQUAL.
- supplement/l4_proof_checks.py: 1,074,888 checks, 0 failures.
- referee2/round1/my_kcheck.py (fresh_my_kcheck_rerun.txt): all PASS, and every count in the §4.5 table reproduced.

HASHES (fresh_hash_check.py): all 105 §8 rows and all 4 §4.5 certificate hashes match sha256sum. The table history (55 → 93 → 105 rows; only the supplement row changed since 67b1651, plus 12 new referee3 rows) matches git exactly.

MY OWN EXACT CHECKS:
- fresh_ms_checks.py: 974,781 checks, 0 failures, 108 s. It covers:
  - L0 by brute force; Lean E equals L0;
  - L1 for N ≤ 25; F3 and F4;
  - the S1 table (17 values) and the S2 table (37 values) parsed from the manuscript and recomputed exactly;
  - Theorem B directly for n+m−1 ≤ 120;
  - Theorem 1 directly on all 925,189 minors of order ≤5 with indices ≤11 (sign pattern exact);
  - Lemma T for p ≤ 30 (2,325 determinants), and P_q real-rootedness for q ≤ 25 by Sturm count plus a squarefree test;
  - the window and case split on literal matrices (1,863 cases);
  - the four sharpness values;
  - the top and zero-block counts;
  - C2 (600 instances);
  - R1 by exact sympy integration over ordered cells in 8 cases, including p = 1 and θ = 3 for m = 3;
  - the 6 primary quotations, verbatim against literature/primary-quotes.md.
- fresh_l4_check.py, the one exact check of my own for Appendix L4: 180,912 checks, 0 failures, 23 s. It covers:
  - two independent M_p evaluators;
  - (P3) at knots, dyadic and generic points;
  - the A^(r) refinement identity and support;
  - TN of A^(r) on 93,808 minors, including non-consecutive rows;
  - for 624 adversarial configurations (on-knot, half-integer, clustered at spacing 1/64, generic), the full composed argument: Lemma 4 ordered fine supports, and Cauchy–Binet equal to det with every term ≥ 0;
  - 2,000 end-result minors;
  - the Remark 6.4 identity;
  - the ½Z extension (1,500 minors);
  - negative minors for shifts in Z/3 (p = 1, 2) and Z/4 (p = 1, 2, 3). My first, untargeted random search missed two of these controls; a targeted search and a hand-built Z/3 example (j = (0, 1/3, 2/3), y = (1/2, 5/6, 7/6), det −1) confirm them. This was a weakness of my search, not of the supplement.

No file outside referee3/round2/fresh_* was modified by me. The modified files under gluing/stress belong to another workflow.

