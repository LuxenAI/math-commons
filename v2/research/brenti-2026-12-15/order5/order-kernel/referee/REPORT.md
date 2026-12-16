# Referee report, round 1 (workflow wf_295f45cd-44b)

Verbatim structured return of the referee agent. It reviewed the pre-manuscript documents. Same operator; this is not the different-owner review the project requires.

## verdict

changes. The mathematics checks out: the order-5 claim (every 5x5 minor of the Eulerian triangle is >= 0) is proved with computer assistance, and I found no gap or error. Nothing is false. It is not a pass because no single manuscript states and proves the target. The bound order-5 PROOF.md still says the claim is not proved, and one load-bearing classical citation is not pinned to a theorem number (D1, D2). Independent review by a different GitHub owner is still required.

## details

changes. The order-5 claim is proved with computer assistance. No mathematical gap was found; the needed fixes are packaging and citations.

**Files reviewed (sha256).** My verdict applies to these exact texts only.
- v2/runs/brenti-order5/20261215-073521-c4e1/work/PROOF.md: 08398ca271663e4a5b487ffa9a2d1167efcacd60d74df8d5dd12e4e150066145
- theory/PROOF-DRAFT.md: 7342706e783cdef734b77733ee15e081fab28e9a1590cd2d474918ef14b82844
- certifier/README.md: 83cd5583…0fe30
- certifier/check.py: 820cbf43…dbddd1
- certifier/strict_check.py: 4a611081…fde364
- certificates: cert_m2_a1 e39534b1…, cert_m3_a4 121cdf13…, cert_m4_a5 d013a5af…, cert_m5_a7 b884546e…
- checker/verify.py: f03cd457…836

All of these match the certifier and checker manifests.

## Target match
There is no STATEMENT.md for this run, so I compared against PROBLEM.md, bank/open/brenti-order5.json and the Lean `Claim`.
- **Target:** for all naturals a0<…<a4 and b0<…<b4, det(E(a_i,b_j)) >= 0, with E defined by the descent recurrence (E=0 for k>n).
- **Proved:** every minor of order <= 5 is > 0 when it is admissible (b_s <= a_s for all s) and 0 otherwise.
- This implies the target. The quantifiers, the index domain N and the zero convention all agree. The Lean E matches E=0 for k>n.

## Claims checked (in dependency order)
1. **L1: E(N,k) = (N+1)! M_{N+2}(k+1) for every integer k.**
   - I re-derived it: Cox-de Boor at x=k+1 gives the Eulerian recurrence.
   - Exact check for N<40 and k in [-3, N+3]. For this I built the B-spline pieces a third way, by integration, and checked them against the truncated-power formula and the symmetry M_q(x)=M_q(q-x).
2. **L2: M_a*M_b = M_{a+b} pointwise.** Hence E(n+i,k+j) = (n+i+1)! (M_{a0+i}*M_p)(k+1+j) with p = n+2-a0 >= 1. Correct.
3. **L3: Andreief (basic composition) formula.** It holds for bounded, compactly supported, measurable functions, so p=1 is allowed. It gives R1 with K = det[M_{a0+i}(s_l)] and G = det[M_p(k+1+j-s_l)]_{l,j}.
   - I checked R1 in exact rational arithmetic, integrating the piecewise polynomials over unit cells and ordered simplices.
   - 22 cases, m=2..5, including p=1, k=0 and k=n, and (m,n,k,a0) = (5,6,0,7), (5,6,6,7), (5,8,3,7). All are exactly equal.
4. **L4: G >= 0, and G > 0 under the Schoenberg-Whitney condition.**
   - M_p(k+1+j-s) = M_p(y-j) with y = s+p-k-1 (for p=1 this holds almost everywhere).
   - These are consecutive B-splines on simple integer knots evaluated at increasing points, so total nonnegativity of the collocation matrix applies (Karlin 1968; de Boor 1976). The hypotheses hold.
   - This step is cited, not reproved. p=1 is elementary.
5. **Theorem A: K_{m,a0} >= 0 for all real ordered s, for (m,a0) = (2,1), (3,4), (4,5), (5,7).** I re-derived the method:
   - Column l is zero when s_l < 0 or s_l >= a+m-1, so only s in [0, a+m-1) matters.
   - The top-level patterns are exactly the nondecreasing cell tuples.
   - Splitting a run of r equal intervals into children with k points on the left and r-k on the right partitions the parent region.
   - On a leaf, multilinearity plus antisymmetrisation inside each run gives K = sum_J det[b_J] * prod(Bernstein collocation minors).
   - Those minors are >= 0: up to positive factors they are generalised Vandermondes in x = t/(1-t).
   - Positive column scalings do not change signs.
   - So "every leaf minor >= 0" implies K >= 0. The computation was confirmed by three independent exact implementations (see Independent checks).
6. **Strictness for n >= a0-1.** Take sigma = min(k+1, a0) - 1/2 and s*_l = sigma + l.
   - K(s*) > 0 exactly (S1).
   - k+1-p < sigma < k+1 holds for every n >= a0-1 and 0 <= k <= n. I checked the algebra, so Schoenberg-Whitney gives G(s*) > 0.
   - Half-integers avoid all knots, so the integrand is continuous and > 0 near s*, and >= 0 almost everywhere. Hence D_m(n,k) > 0.
7. **Finite range n <= a0-2** (n <= 5 for m=5, n <= 3 for m=4, n <= 2 for m=3, nothing for m=2). Checked exactly.
8. **C1, C2, C3 of PROOF.md.** I re-derived all three.
   - C1: zero block, correct.
   - C2: correct for any deleted column or row and any position of i<j<l.
   - C3: the inner inductions on d(alpha) and d(beta) and the outer induction on m are sound. Each denominator is an admissible minor of order m-1, so it is > 0. I checked the admissibility of every term. C3 is correct as an implication for the infinite matrix E.
9. **Conclusion with r=5.** Every minor of order <= 5 is >= 0, which gives the target.

**Not load-bearing:**
- C4 (I re-ran it; it passes).
- The PROOF-DRAFT gluing route (Theorem G, Theorem 1).
- The Wronskian thresholds and the hunter's negative witnesses.

## Defects
- **D1 (major, presentation/assembly; no mathematical gap).** No single document proves the target, and the documents disagree:
  - PROOF.md (line 3, C9 row, "Status of the main claim") says the claim is not proved and C9 is open.
  - The certifier README's Theorem B relies on C3 and says it was not re-verified.
  - PROOF-DRAFT's Theorem 2 uses the gluing-route Theorem 1, not the certificate.
  - **Repair:** write one manuscript containing the statement; L1-L3; L4 with a pinned citation; Theorem A with the certificate hashes and the `python3 -I -B verify.py` command; the strictness argument and finite range; C1-C3; and the conclusion. Bind it to hashes.
- **D2 (minor to major, citation).** Total nonnegativity of spline collocation matrices and Schoenberg-Whitney strictness are load-bearing, but they are cited without theorem numbers (PROOF-DRAFT L4 says "from memory").
  - The hypotheses do hold: consecutive B-splines M_p(.-j) on simple integer knots, strictly increasing points, s* off the knots, and diagonal entries M_p(sigma-k-1+p) > 0.
  - **Repair:** pin the exact theorem in de Boor, Indiana Univ. Math. J. 25 (1976) 541-551 and/or Karlin 1968 Ch. 10, or de Boor, A Practical Guide to Splines, Ch. XIII.
  - Warning: the shortcut M_p = M_1 * M_{p-1} does not give an elementary proof, because M_1(y-t) is not TN_3. With y=(1, 1.5, 1.9) and t=(0.6, 0.95, 1.4) it gives [[1,1,0],[1,1,1],[0,1,1]], whose determinant is -1.
- **D3 (minor).** PROOF.md lines 3, 19 and 101 say the order-5 claim is "equivalent" to strict D_m > 0. Only sufficiency follows. **Repair:** say "sufficient".
- **D4 (minor).** The `stats.minors` field in the certificate JSON (8156; 696452; 200234947) disagrees with the actual leaf counts (7936; 686610; 200121493), and `stats.time` makes the file hashes non-reproducible. **Repair:** drop or correct these fields.
- **D5 (minor).** The R1 identity check in PROOF-DRAFT L3 is a midpoint rule with relative error up to 6e-8. **Repair:** cite an exact check instead, for example the referee's ref_identity*.py.
- **D6 (minor, scope).** PROOF-DRAFT Theorem G and its ECT/Hermite certificates are redundant with Theorem A, and I did not review them fully.
  - What I did: traced Steps 2-4 and the sign S(tau) = V(z) h_{a-n0}(tau) > 0, and re-ran indep_verify.py, which printed VERIFIED.
  - What I did not do: audit the Laplace signs or the diagonal-cell division in hermite_cert.py.
  - **Repair:** drop Theorem G from the main proof, or submit it separately.
- **D7 (minor, framing).** The operator's "clean" list is wrong. I confirmed exact negatives of K_{4,4}, K_{5,5}, K_{5,6} and K_{3,3} at rational points. This does not affect the proof, which uses a0 = 1, 4, 5, 7.

## Independent checks
All runs used nice, ulimit -v 4000000 and at most 2 processes, on CPython 3.13.18.
- **checker/verify.py, re-run:** printed VERIFIED with exit 0 in 47.8 s. The output is identical to verify_out.txt apart from timings.
- **certifier check.py, re-run** on all four certificates ((5,7) in two parts): all OK. strict_check.py: ALL STRICT CHECKS PASSED.
- **C4 checker (N=600), re-run:** ok. 898,505 minors, 6 min 51 s.
- **theory indep_verify.py, re-run:** all VERIFIED.
- **My own checker, ref_cert.py** (own B-spline pieces by integration; Bernstein conversion validated by interpolation at D+1 points; prefix exterior recursion; own tree parser; random point-location test of the partition). No negative minors in any case:

| (m,a0) | leaves | minors | all-zero leaves | negative |
|---|---|---|---|---|
| (2,1) | 3 | 6 | – | 0 |
| (3,4) | 65 | 7,936 | – | 0 |
| (4,5) | 375 | 686,610 | 55 | 0 |
| (5,7) | 3,068 | 200,121,493 | 455 | 0 |

  Negative controls: the all-leaf certificates for (3,3) and (4,4), and the unsplit (3,4) certificate, are all rejected.
- **ref_leafid.py:** the leaf identity holds exactly at 8 random points, 4 in (5,7) leaves and 4 in (3,4) leaves.
- **ref_identity.py and ref_identity5.py:** R1 holds exactly in all 22 cases.
- **ref_misc.py:**
  - S1 confirmed.
  - The Schoenberg-Whitney window holds and G(s*) > 0 for n <= a0+43.
  - D_m(n,k) > 0 for all m <= 5 and 0 <= k <= n <= 15.
  - C2 holds in 1212 exact random instances.
  - Brute force: all 925,045 minors of order 2-5 with indices <= 11 are > 0 if admissible and 0 otherwise.
- **ref_cluster.py:** 2,400 exact evaluations at clustered points for (3,4), (4,5) and (5,7) found no negatives; the controls at (3,3), (4,4) and (5,6) do find negatives.

## Status boundary
**Proved, computer-assisted:** every minor of order <= 5 of E is >= 0, and > 0 if and only if it is admissible. This rests on:
- exact CPython integer and Fraction computations: the Theorem A certificates (200M minors for (5,7)), S1 and the small cases;
- classical results: the Andreief formula (proved in the draft), generalised Vandermonde positivity, and total nonnegativity of spline collocation matrices with Schoenberg-Whitney strictness (cited, theorem numbers not yet pinned).

**Not covered:**
- order >= 6 (m=6 would need a0 >= 8 and was not attempted);
- the gluing route as a standalone proof;
- any Lean formalisation;
- a literature search beyond snippet level.

This is one referee's review within the same workflow and operator. The project rules still require independent review by a different GitHub owner before the shared ledger can accept it.

## a0_by_m

```json
{
 "2": 1,
 "3": 4,
 "4": 5,
 "5": 7
}
```

