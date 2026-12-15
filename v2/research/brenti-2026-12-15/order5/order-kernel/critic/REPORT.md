# Critic report, round 1 (workflow wf_295f45cd-44b)

Verbatim structured return of the completeness critic. Same operator.

## verdict

Not ready to write up yet. The mathematics appears complete, and nothing has been found false. My exact check of the weakest link, the collocation step L4, passed. But four blocking items remain. (1) All new artifacts exist only in /tmp scratch. (2) There is no single bound manuscript, and the run's PROOF.md and RESULT.md still say "not proved". (3) The load-bearing classical theorem, total nonnegativity (TN) of B-spline collocation matrices plus Schoenberg-Whitney (SW) positivity, is cited from memory with no theorem number. (4) The conjecture statement comes only from search snippets, and the review required by the project, by a different GitHub owner, has not happened. Status: the order-5 case of Brenti's Conjecture 2.12 has a candidate computer-assisted proof, checked by the same workflow only.

## details

STATUS: The order-5 case (every minor of order <= 5 of the Eulerian triangle is >= 0, and > 0 exactly when admissible) has a candidate computer-assisted proof with no mathematical gap found. It has been checked only within this workflow and operator. It is not yet a citable proof, because the artifacts are not persisted, there is no single manuscript, the L4 citation is not pinned, the statement comes from snippets, and no different-owner review has been done.

## 1. Weakest link: L4, the collocation factor G_{p,k}(s) = det[M_p(k+1+j-s_l)]
Why this step:
- It is the only load-bearing step that is neither proved in any draft nor machine-checked.
- The other steps are covered: L1-L3 are proved, and the referee checked R1 exactly in 22 cases; Theorem A was checked by three exact implementations; S1 and S2 are exact; C1-C3 were re-derived twice. I also re-checked the admissibility bookkeeping of C3 Steps 1 and 2.
- L4 is cited from memory: "Karlin 1968 Ch.10; de Boor 1976". Its hypotheses are delicate: with real, non-integer shifts the kernel is not TN.
- Before this run, G had been tested only at the strictness point s* and only for p <= 45. The chain needs L4 exactly where C4 stops, at n > 600, i.e. p >= 595 for (m,a0)=(5,7).

## 2. My bounded exact check
- Script: critic/l4_check.py, standard library only, exact integers, my own B-spline code. Run as `python3 -I -B l4_check.py 700` under nice and ulimit -v 4000000, single process, 446 s. Output in l4_check_out.txt: OVERALL PASS, EXIT 0.
- **V (evaluator cross-checks).**
  - A Cox-de Boor half-integer table agrees with the truncated-power formula for p <= 80.
  - Partition of unity and symmetry hold for p <= 2000.
  - E(N,k) = (N+1)! M_{N+2}(k+1) for N < 30.
- **C (SW at the proof's own points).**
  - G(s*) reduces to the Toeplitz form det[M_p(c+j-l)]_{l,j<m} with c = max(0,k+1-a0)+1/2. So every (m,a0,n,k) maps to (p,c).
  - I checked all leading minors m = 1..5 > 0 for every half-integer c in (0,p), for all p <= 700 and for p in {1000, 1500, 2000}: 125,100 eliminations.
  - This is the first exact test reaching the n > 600 regime where the chain is actually used.
- **A (TN and SW at generic points).**
  - Setup: the literal R1 matrices [M_p(k+1+j-s_l)] at random, clustered (spacing 2^-20), on-knot, knot +- 2^-20 and half-integer-perturbed rational points.
  - Coverage: p = 1..60 with 7x7 blocks, and p in {595, 600, 1000} with 6x6 blocks. 1,464 configurations and 4,962,792 minors.
  - Result: 0 negative minors, and 0 cases where "minor > 0 iff all diagonal entries > 0" failed. The latter covers non-consecutive row and column subsets too.
- **N (negative controls).** With non-integer shifts, M_p(x-t) has exact negative 3x3 minors for p = 1, 2, 3 (negctl_p23_out.txt). So the test can detect failures, and the integer-knot hypothesis must be stated explicitly.
- **T (new observation that shrinks the citation).**
  - If k <= a0-1, take sigma = k+1/2. If n-k <= a0-1, take sigma = k-n+a0-1/2. Both sigma values lie in S1's set.
  - At s_l = sigma+l the literal G is triangular with positive diagonal: M_p(1/2) in the first case, M_p(p-1/2) in the second.
  - So SW strictness is needed only in the interior region k >= a0 and n-k >= a0 (so n >= 2a0). The TN statement G >= 0 is still needed for all p, i.e. for all n > 600.
  - Checked exactly on 2,074 strip cases with n <= a0+59.
- **Limit.** This is bounded evidence for a classical theorem. It does not replace the citation, because p is unbounded.

## 3. What is missing, in priority order
P0 (blocking):
1. **Persist the evidence.** certifier/, checker/, theory/, referee/ and critic/ exist only in the session scratchpad: none of the certificates is in the repository, and the run's RESULT.md still says "unverified / not proved". Commit them to a task branch with the sha256 manifests, open a draft PR, and cite an immutable commit in the ledger.
2. **One manuscript, bound by hashes (referee D1).** It should contain, in order:
   - the statement;
   - L1-L3 with proofs;
   - L4, pinned;
   - Theorem A: the leaf lemma (multilinearity plus Bernstein/generalized-Vandermonde TN), the domain partition, the certificate hashes and the run commands;
   - strictness: S1, plus the triangular strips from §2-T, plus SW in the interior; and the finite range S2;
   - C1-C3 and the conclusion.

   It should also: supersede PROOF.md's "C9 open"; change "equivalent" to "sufficient" (D3); fix stats.minors and stats.time in the certificate JSON so hashes reproduce (D4); cite an exact R1 check rather than the midpoint rule (D5); and drop Theorem G or move it to a separate document (D6).
3. **Pin L4.** Give the exact theorem, page and hypotheses for TN of B-spline collocation matrices and for the SW criterion "minor > 0 iff diagonal > 0". Candidates: de Boor, Indiana Univ. Math. J. 25 (1976) 541-551; Karlin, Total Positivity I, Ch. 10; Schumaker, Spline Functions, §4.8; de Boor, A Practical Guide to Splines, Ch. XIII. State the integer-knot hypothesis. Optionally make TN self-contained with Boehm knot insertion: collocation = 0/1 selection matrix times nonnegative bidiagonal matrices, about one page. Then cite SW only for the interior region.
4. **Primary-source statement.** Quote Brenti, Conjecture 2.12 (arXiv:2410.09897 / PSPUM 110, proceedings p. 10) verbatim, and check the indexing. A shifted zero column would be harmless, but the current wording is from search snippets.
5. **Independent review** by a different GitHub owner of the exact manuscript hash, re-running check.py, verify.py and strict_check.py, and optionally l4_check.py.

P1 (for publication):
6. **Prior art beyond snippets:**
   - Mao 2608.29224: full text, its references, and works citing it.
   - The Zhang 2025 thesis.
   - MathOverflow (the site search was refused), zbMATH and MathSciNet.
   - The repository's Wang-Yang spline Cauchy-Binet note, and formal-conjectures.
7. **Numbered citations** for:
   - the basic composition (Andreief/Karlin) formula, which is already proved in the draft;
   - generalized Vandermonde positivity (Gantmacher-Krein or Karlin);
   - the Eulerian/B-spline identity (Wang-Xu-Xu), which is already proved as L1;
   - the Fekete / Gasca-Pena context for C3.
8. **A second-language checker** (C+GMP or FLINT) for the 200M-minor (5,7) certificate; deterministic regeneration; and a record of the environment (CPython 3.13.18).

## 4. Order 6 and beyond
9. **m = 6.**
   - a0 = 8 is the first viable value. Exact negatives exist at (6,5), (6,6) and (6,7), and the Wronskian is negative for a <= 7. The hunter found no negatives at (6,8) or (6,9), but that is search evidence only.
   - Cost: about 2.96e10 top-level minors, roughly 150 times (5,7). a0 = 8 sits exactly at the Wronskian threshold, so expect extra subdivision.
   - Needs: a compiled exact checker (C+GMP, or int64 with a float prefilter and exact fallback), or the gluing route (Theorem G: ECT(6,8), G*(5,9) and Hermite certificates in <= 3 variables), which would then need its own review.
   - Also needed: S1 at a0 = 8, S2 for n <= 6, C3 with r = 6 (C3 is already general), and L4 (already general). This would give TP_6.
10. **m = 7 (a0 >= 11) and m = 8 (a0 >= 13).** The full Bernstein-minor test grows to about 1e13 or more minors, which is not feasible. A gluing/ECT route or a dimension-reducing leaf test is needed.
11. **All orders.** No fixed a0 works for the pointwise route: a0(m) is roughly 2m-3. A full proof would need:
    - a uniform theorem that K_{m,a} >= 0 for a >= a0(m), for example ECT via Wronskian asymptotics with explicit Edgeworth error plus the boundary Hermite conditions;
    - a uniform argument for the growing finite range n <= a0(m)-2.

    Alternatives: integrated rather than pointwise positivity, pairing K with the integer-knot cell structure of G, which might allow a fixed a0; or attacking Brenti's stronger Conjecture 2.13.

Reviewed hashes, matching the referee's list: PROOF.md 08398ca2…; PROOF-DRAFT 7342706e…; cert_m5_a7 b884546e…; check.py 820cbf43…; verify.py f03cd457…. My files: l4_check.py 23c75848…; negctl_p23.py cd4693c3….

## a0_by_m

```json
{
 "2": 1,
 "3": 4,
 "4": 5,
 "5": 7
}
```

