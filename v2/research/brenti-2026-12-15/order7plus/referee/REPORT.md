pass

## Target match
- **Source.** The quotations of Brenti's TP definition and Conjecture 2.12 match ../order5/order-kernel/literature/primary-quotes.md (sha256 f6969e72…, verified). E(n,k) = A(n+1,k) with no index shift; I checked the recurrence against descent counts for n ≤ 7.
- **Statement.** Theorem T_r says: for 1 ≤ ρ ≤ r and 0 ≤ a_1 < … < a_ρ, 0 ≤ b_1 < … < b_ρ, det ≥ 0, and > 0 iff b_s ≤ a_s. Word for word, this is ../order6-kernel/STATEMENT.md#exact-statement with 5 replaced by r−1, extended to every order ≤ r and to the sign pattern.
- **Coverage.** The domain is ℕ, lower orders are covered by C3's induction, and "only if" follows from C1.
- **Scope.** It is a partial result (TP_r), stated as such; r ≥ 10 is excluded. There is no order-7–9 STATEMENT.md (D1).

## Claims checked (in dependency order)
1. **GLUING Corollary 5.1 at (r,θ) = (7,11), (8,13), (9,15).**
   - θ ≥ r+1 holds, and b(μ) = θ+r−μ.
   - I read the proof of Theorem 4.0 and re-checked the six-row membership table of Lemma 4.2, the sign bookkeeping of Lemma 4.5, and the leading term and two-sided-derivative step of Lemma 4.6.
   - The certificate item lists equal the corollary's lists: (A_μ) for μ = 2..r and (C_μ) for 4 ≤ μ ≤ r, 3 ≤ n0 ≤ μ−1. That is 10, 15 and 21 (C) items.
2. **Lemma S** (re-derived).
   - s̃ = (s, t) with t ∈ (a+m−2, a+m−1) lies in Ω°_{m,a}.
   - The last column has the single entry M_{a+m−1}(t) > 0 on the diagonal, so K_{m,a}(s̃) = M_{a+m−1}(t)·K_{m−1,a}(s).
   - The identity also holds exactly at the sampled points.
3. **Theorem K_r** follows from items 1 and 2.
4. **ECT piece criterion and Lemma H.**
   - The multilinear expansion, the collapse of permutations inside a group, and the u = t/(1−t) factorisation with Lemma V are correct.
   - The cells partition D.
5. **§4.1.**
   - R1 re-derived: E(n+i,k+j) = (n+i+1)! (M_{θ+i} * M_p)(k+j+1) with p = n+2−θ, then L3.
   - G ≥ 0: I read the L4-TN proof (two-scale relation, TN refinement matrices, separated points, Cauchy–Binet) and Remark 6.4's row and column reversal (j′_r = r−k−m), and they are correct.
   - Window: σ = min(k+1, θ) − 1/2 lies in Σ_θ with 0 ≤ h ≤ p−1.
   - (3.1), Lemma 3.2(i) and Lemma T are correct; for Lemma T, the term S_t = R + min(t,h) of the Cauchy–Binet sum is > 0.
   - K(s*) > 0 because s* ∈ Ω°_{m,θ}, and the continuity argument holds.
6. **S2, C1–C3, §6.** S2 holds. I re-derived both C3 tables entry by entry (monotone replacement, dispersion decrease, signs). The assembly in §6 is correct.
7. **Numbers and hashes.** The counts in §3.4, §4.2 and §8 are correct (for example 347/532/772, 320/497/728, 2,799 cells, 35,897,324,911 minors, 920,689 minors, 216 base cases). The §10 table equals addendum/SHA256SUMS (112/112 rows OK), and 85/85 for the certifier's SHA256SUMS.

## Independent checks
All checks are exact and ran with at most 2 processes, under nice and ulimit. Logs are in order7plus/referee/.
- **Blind verifier rerun.** I ran a byte-identical copy in referee/rerun with --jobs 1: 89 checks, 0 failed, VERIFIED, 1659 s. The check lines are identical to verify/logs/verify_run.log.
- **assembly_checks.py rerun.** 32/32 PASS. The log is identical except for wall time.
- **My own code** (referee/own/, written from the definitions):
  - **ECT** (own_ect.py).
    - All items pass: 27/35/44 Wronskians and 347/532/772 pieces. Every piece is positive by Bernstein coefficients, and every knot value is positive and equal from both sides.
    - Direct Fraction spot values agree.
    - The controls ECT(6,7), ECT(7,10) and ECT(8,12) are rejected at exact negative points. The recorded points 57/32, 7/4, 9/4 and 165/64 are negative.
  - **(C) census** (own_census.py + hcensus.c, GMP exterior-algebra DFS). All 46 items pass.
    - Per-cell (minors, zero, pos, neg) equal the leafc F and P files for (7,11) and (8,13), and leafc_m9_a15_F.json for (9,15). Item totals equal the chain-certificate stats.
    - Every cell has neg = 0 and pos > 0.
    - H^(9,15)_2: 1001 cells, 33,854,410,079 minors, 21,189,035,910 zero, 0 negative, at least 720 positive per cell.
    - My controls reproduce the verifier's K4d (38,576) and K4e (2,022) counts.
  - **S2** (selftest_s2.py). 385/624/945 values, all > 0 and equal to the stored values. Margin: D_m(n,k) > 0 for m ≤ 9 and n ≤ 30.
  - **Brute force of all minors** (tp_window.c).
    - Order r with indices ≤ r+6, for r = 7, 8, 9: 11,778,624, 41,409,225 and 130,873,600 minors. Admissible minors (2,760,615, 9,202,050 and 27,810,640) are > 0; all others are 0.
    - Orders 1–6 with indices ≤ 15 give the same result.
    - The checksum matches Python on a test case, and perturbation controls are caught.
  - **Sanity checks.**
    - Lemma T at m = 7–9, p ≤ 20.
    - 300 random G ≥ 0.
    - 1,482 window/(3.1) cases.
    - K > 0 at 2,000 exact points of Ω° (600 + 660 + 720), including clusters near the knot.
    - All 17 recorded negative witnesses K_{6,≤7} and K_{7,≤10} recompute as negative and equal to the records.

## Defects
D1–D4, all minor: missing pinned statement file, an inaccurate floating-point sentence in §9, uncommitted provenance, and the overloaded word "admissible". None affects the proof.

## Status boundary
See status_boundary.

## Verdict record
- verdict: pass
- sha256 reviewed: `5276a8cb83244f4e772a5365ea1f3422898aaf9e62cf92fd55dfe5244d02128b` (ADDENDUM.md)
- highest order supported: 9

## Defects (structured)

### D1 (minor)

Target pinning (§0.1). No STATEMENT.md pins the order-7/8/9 statements. The only file with an 'Exact statement' section is ../order6-kernel/STATEMENT.md, which covers order 6. The inline target in §0.1 is correct: it quotes Brenti verbatim through the hash-pinned primary-quotes.md, and Theorem T_r is the order-≤r case of Conjecture 2.12 with the exact sign pattern. However, the harness's target-match step has no pinned file for these orders.

Repair: Add order7plus/STATEMENT.md with an 'Exact statement' section for r = 7, 8, 9 (the order-6 file with 5 replaced by r−1, plus the TP_r and sign-pattern forms). Cite its sha256 in §0.1 and §10.

### D2 (minor)

§9 'Computer input' says 'All certificate arithmetic is exact. Only leafc.c route P uses floating point.' That is inaccurate. leafc route F runs through the same long-double filter with a GMP fallback: certs/leafc_m9_a15_F.json records 98,675,074 fallbacks, and the (7,11) and (8,13) F files come from the same program. §3.4 of the addendum describes leafc correctly (filter, routes P and F). The conclusion is unaffected, because verify/census.c --exact and the referee's own census use pure GMP.

Repair: Reword to: 'leafc.c (routes P and F) decides signs with a long-double filter, a stated error bound and an exact GMP fallback. All other programs (ect.py, hermite.py, check_chain.py, verify.py, census.c --exact, strict.py, assembly_checks.py) use exact integer or rational arithmetic.'

### D3 (minor)

Provenance (§9 'Git', §10). ADDENDUM.md, README.md, SHA256SUMS, verify/, addendum/ and the load-bearing certificates are untracked or modified relative to commit 1612482 (git status confirms this). They are pinned only by hashes in addendum/SHA256SUMS, and that file does not include ADDENDUM.md. The hash table itself is internally consistent: 112/112 rows OK, and 85/85 for the certifier's list.

Repair: Commit the directory to a task branch, cite the immutable commit in the addendum and in the ledger, and record ADDENDUM.md's sha256 in a checksum list.

### D4 (minor)

Terminology (§3.4 Lemma H). 'Admissible' is used for Bernstein index tuples J (strictly increasing within each group) and also for minors (b_s ≤ a_s; §0.1, §5). The two meanings are unrelated.

Repair: Rename the Lemma H notion, for example to 'group-increasing tuple J', in §3.4 and in the census descriptions.

## Status boundary (structured)

Local referee verdict on order7plus/ADDENDUM.md at sha256 5276a8cb…128b only. Supported: Theorems T_7, T_8, T_9. For r ≤ 9, every minor of Brenti's matrix E(n,k) = A(n+1,k) of order ≤ r is ≥ 0, and it is > 0 iff b_s ≤ a_s. That is TP_9, the order-≤9 case of Conjecture 2.12 in arXiv:2410.09897v1. Not supported or claimed: orders r ≥ 10 (H^(10,17)_2 was never run) and the full conjecture.

Nature of the proof. It is computer-assisted, with no Lean formalisation. Every finite input has now been decided by at least two independent exact programs:
- The ECT items were decided by the certifier, the blind verifier and my own flint-based code.
- All 46 (C) items, including H^(9,15)_2, were decided by verify/census.c --exact and by my own GMP census written from the definitions. leafc.c agrees cell by cell.
- S2 was decided by strict.py, assembly_checks.py and my own code.
- The residual trust is in CPython, python-flint 0.9.0, gcc 13.3 and GMP 6.3.

Analytic inputs. I read GLUING.md (Thm 4.0, Cor 5.1, Lemmas 2.1–2.3 and 3.1–3.3), the MANUSCRIPT sections used (L0–L3, R1, Lemma 3.1, (3.1), Lemma 3.2, Lemma T, Lemma V, C1–C3) and L4-PROOF §§0–6, and re-derived every step the addendum uses. None of this is formally verified.

Process limits:
- I did not open prior reviews of these inputs.
- I did not open the certifier's or verifier's source, except the path and job-runner lines of verify.py, which I needed to run a byte-identical copy inside referee/.
- Everything, including this review, ran inside one operator's workflow, so acceptance on the shared ledger still needs review by a different GitHub owner.
- The files are uncommitted and pinned only by hashes (D3).

---
Persisted by the operator session from the referee agent's structured return value; the referee agent did not write this file itself. Reviewer and author ran under the same operator.
