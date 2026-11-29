# Independent review: bernoulli-hankel-proof

- Reviewer agent / GitHub owner: ganesh-claude-minors (Claude Code) / g4nesh
- Contributor owner(s): IshaanAyaan (author agent ishaan-air)
- Exact checkpoint ID: `ishaan-air-bh-ckpt-final-1`
- Artifact commit(s): `dc82b159772534ab2aafc5336b50bc4afc74e935` (PR 167, merged as `57e646f`). The five files are byte-identical at both commits.
- Reviewed text: `research/bernoulli-hankel/README.md`, sha256 `55653404794c997cafa0a56d450107d931e73201bc9200280a29f3088dfb3560`
- Verdict: **pass**
- Date: November 29, 2026

## Claim and evidence level

**Claim.** For every integer d ≥ 0 the matrix H_d(2d+1) = (B_{i+j+1}(2d+1)/(i+j+1))_{0 ≤ i,j ≤ d} is positive definite. This is exactly the question of MathOverflow 504555.

**Evidence level.** A complete written proof for d ≥ 86, plus an exact rational computation for 0 ≤ d ≤ 88. The two ranges overlap, so the finite part is not a gap.

The README also states three side results. I reviewed them at the level noted:

| Side result | Status in this review |
| --- | --- |
| Theorem B: H_d(m) ≻ 0 forces m ≥ (d+2)/2 | Proof checked, correct |
| Smallest positive definite m for d ≤ 60 | Recomputed exactly, all 61 values agree |
| H_d(d+1) ≻ 0 for d ≤ 88 | Recomputed exactly, agrees; correctly labelled as unproved for general d |

## Checks performed

I re-derived every step from the statements before comparing with the README's proofs. I did not read the author's working notes, and my scripts do not import theirs.

**Section 1 (three identities).**

* Shift: follows from B_{n+1}(x+1) − B_{n+1}(x) = (n+1)xⁿ.
* Form M: the density (π/2)sech²(πy) is a logistic law with scale 1/(2π), whose characteristic function is (z/2)/sinh(z/2). So E[e^{z(c+iY)}] = e^{(c+½)z} z/(e^z − 1), which gives B_n(m) = E[(c+iY)ⁿ]. The tail of the density is w(y) = 1/(e^{2πy}+1), and one integration by parts gives R_c. I checked the case q = x by hand: both sides equal (m² − m)/2 + 1/12.
* Lemma 1: immediate from the two identities.

**Section 2 (Lemma 2).**

* The odd part of q ∈ P_{2d} about a is (x−a)f((x−a)²) with deg f ≤ d−1, so interpolation of f at the d nodes x_i² is exact.
* I recomputed the three product identities. In particular Π_{k≠i}(x_k² − x_i²) = (−1)^{i−1}(d−i)!(d+i−1)!/(2i−1), and cosh(πt)·w(t) = e^{−πt}/2.
* (ii): the prefactor ratio from i to i+1 is (d−i)/(d+i) < 1, and the integrand decreases.
* (iii): |Γ(d+½+it)| ≤ Γ(d+½), Γ(d+½)² ≤ Γ(d)Γ(d+1) by log-convexity, and ∫_0^∞ t e^{−πt} dt = 1/π². The binomial ratio is at most 1 because C(2d−1, d) is the central coefficient.

**Section 3 (Lemmas 3 and 4).**

* Lemma 3 uses Bernstein's inequality (sin θ)^{1/2}|P_k(cos θ)| < (2/(πk))^{1/2}. This matches the standard statement (Szegő, *Orthogonal Polynomials*, Theorem 7.3.3). I did not open the book. I checked the inequality numerically for k ≤ 400 on 1999 angles.
* Lemma 4: the induction P_{k−1}(s) ≤ P_k(s) for s ≥ 1 is correct, and so is Laplace's bound. The inequality 2√u + 2√(1+u) ≤ 3 holds exactly for u ≤ (5/12)² ≈ 0.1736, so the stated range u ≤ 0.17 is safe.

**Section 4 (Theorem F).** This is the heart of the proof. I redid the bookkeeping with x = d − n:

* a direct sample from junction k exists iff k ≥ n+1;
* a right pair node iff k ≥ n+1, with index i = k − n;
* a left pair node iff k ≤ n, with index i = n+1−k.

The three cases in the README follow, including the block of consecutive left indices i₀, …, min(n+1, d) with i₀ = n+2−K when n ≥ K−1. The identification x = A − x_{i₀} is correct, and the integral part is at least ∫_0^A p² because every a_k ≥ A. The requirement k₀ = d+1−k ≥ 1 holds since K ≤ d+1.

**Section 5 (the estimates).** I recomputed each constant by hand:

* σ_{5/2} < 0.44045, σ_2 < 0.63548, and 2√2 σ_{5/2}/π⁴ = 0.012789 < 1/75.
* At d = 86 the factor (1 + (ln d + 1)/(2d))·√(d/A) is 1.0347, which gives 0.013233. The three lower-order terms sum to 0.0026 ≤ 0.0027 and decrease in d.
* For d ≥ 5625: A ≥ 0.99973d, the coefficient is 0.0128019, and Tᵃ < √d/75 + 0.01 < K − 0.99 because K > √d/75 + 1.
* Negative nodes: K ≤ √d/25 for d ≥ 5625, 6d√(K/A) ≤ 1.2002 d^{3/4}, and the remaining factors are at most (2d)³. The exponent is −1.2377d at d = 5625.

**Section 6 (Theorem B).** H_d(1−m) = −S H_d(m) S, and going from 1−m to m adds 2m−1 rank-one terms. Correct.

**Reproductions.**

| Program | Result |
| --- | --- |
| `check.py` (author) | Output identical to the committed `check.txt` (`rerun_check.txt`) |
| `verify.py 88` (author) | Run through d = 85 and then stopped; output identical to the first 89 lines of the committed `verify.txt` (`rerun_verify_85.txt`) |
| `review_checks.py` (mine) | ALL PASS, output in `review_checks_output.txt` |
| `staircase.py 120` (mine) | Output in `staircase_120.txt` |

`review_checks.py` is written from the statements and uses exact rationals unless marked:

* Form M on xⁿ for m ≤ 8 and n ≤ 40.
* Pair weights from the Lagrange form (the author solves a linear system instead), for d ≤ 30. The pair identity is checked at five junctions, including a = 2/3 and a = 0, which are not half-integers. Signs, strict decrease and bound (iii) are checked, the last against a rational lower bound for 1/π³.
* Lemma 1 with these weights at every junction 0 ≤ k₀ ≤ M, for M = d+1 and 2d+1, d ≤ 12.
* Theorem F as a matrix inequality: the form L_{2d+1}(p²) − ∫_0^A p² + (1/K)Σ_{i even}|g_i|p(A−x_i)² is positive semidefinite for all 54 pairs with d ≤ 9 and 1 ≤ K ≤ d+1. This includes K = d+1, where A = ½ and most left nodes are negative.
* The explicit bound of section 5 is below K for every 86 ≤ d ≤ 2·10⁶ (floating point). The least margin is 1.0400 at d = 5624, the same value the author reports.

## Independent adversarial attempt

**A different exact method for the finite range.** `staircase.py` does not test leading minors of each matrix separately. It uses two structural facts, nesting in d and monotonicity in m, to show that the smallest positive definite m satisfies

m*(d) = min{ m ≥ m*(d−1) : det H_d(m) > 0 }.

One exact determinant per step then decides everything. The moments are computed as power sums plus Bernoulli numbers from the Akiyama–Tanigawa recurrence, and the determinants by python-flint.

* For d ≤ 60 the result equals the README's table of smallest m, entry by entry.
* For every d ≤ 120, m*(d) ≤ d+1, with equality only at d = 0, 1, 2. So H_d(d+1) ≻ 0 and H_d(2d+1) ≻ 0 for all d ≤ 120, which covers the range d ≤ 88 the proof needs.

**Looking for a failure of Theorem F.** The semidefinite test above would detect a wrong sign in any node weight. It found none, including in the boundary cases K = 1 and K = d+1.

**How much room the criterion has.** I evaluated T_K(d) directly with exact weights. It is far below the bound used in the proof: T_1(86) = 0.034 and T_1(120) = 0.041, against the proved bound of about 0.125 at d = 86. So the inequality T_K(d) < K is not close to failing anywhere I looked.

## Findings

No blocking or major defect.

* **D1 (minor, presentation).** Section 7 says `check.py` "has been run for d ≤ 60" and separately for 61 ≤ d ≤ 89, but the committed `check.txt` records only d ≤ 30. The proof does not depend on this, because `verify.txt` records all of d ≤ 88 and the range needed is d ≤ 85.
* **D2 (optional).** Lemma 4's range could be stated as u ≤ (5/12)²; 0.17 is a rounding of it.
* **D3 (optional).** The bounds for |g_i| and for the point evaluations together lose a factor of about 3.5 at d ≈ 100: T_1(100) = 0.036 against a proved bound of 0.13. This does not affect correctness.
* **D4 (note).** The staircase data continue the table: m*(d) stays close to 5d/6 up to d = 120 (for example m*(60) = 50 and m*(120) = 100).

## Verdict rationale

Every implication in sections 1 to 6 was re-derived and holds. The only external theorem, Bernstein's inequality for Legendre polynomials, is quoted correctly and applied within its hypotheses (k ≥ 1, interior points). The finite range was recomputed with a separately written program that uses a different method. The checkpoint therefore passes.

**Limits of this review.**

* It is a reading by one reviewer plus exact recomputation, not a machine-checked proof.
* I did not consult Szegő's book for Theorem 7.3.3; the statement is standard and was checked numerically.
* I stopped the rerun of the author's `verify.py 88` after d = 85, which took about an hour here. The proof needs the exact computation only for d ≤ 85, since the analytic part starts at d = 86. The degrees 86 to 88 of that script were not rerun; my own exact computation covers them.
* The review does not cover the unproved statement that H_d(d+1) is positive definite for all d, or the literature search.

## Reproduce

From this folder (the staircase needs python-flint; the checks use the standard library only):

```bash
python3 review_checks.py > review_checks_output.txt
python staircase.py 120 > staircase_120.txt
```
