Status: blind verifier checklist, written before any verifier code. No Lean.

# Blind verification of the order10plus finite inputs: checklist

Directory `order10plus/verify/`. Paths are relative to `brenti-2026-12-15/`.

## 0. Evidence boundary

This checklist was derived from these sources only:
- `gluing-ae/GLUING-AE.md` (sha256 `fe475b76…11e5a`, re-checked): Theorem 7.3, Corollary 5.1, Lemmas 3.2, 3.3 and 3.4, Proposition 7.2.
- `order7plus/ADDENDUM.md` §1 (definitions) and §§4.1–4.2 (window argument, S2, S1).
- `gluing/GLUING.md` §1 (definitions of M_q, K, Ω, ECT, H, D).

From `order10plus/` I read only these:
- the certificate JSON files in `certs/`;
- `SHA256SUMS`;
- README §1 (statements certified) and §8 (file table and certificate provenance).

I did not open any `*.py` or `*.sh` file there, or anything in `logs/`. I did not open `order7plus/check_chain.py`, `core.py` or `ect.py`, or any script in `gluing-ae/checks/`. The certificate formats used below were inferred from the JSON files themselves.

## 1. The claim being verified

For (r,θ) ∈ {(10,17), (11,19), (12,22), (13,24), (14,26)}, the finite inputs of GLUING-AE Theorem 7.3 hold for the chain (r,θ). By that theorem these inputs, together with the proved general lemmas, give TP_r with the exact sign pattern. This verifier checks the finite inputs only. It does not check the general lemmas.

### Definitions used, from the sources and not from the certifier

- M_1 = 1_{[0,1)}, M_{q+1}(x) = ∫_{x−1}^{x} M_q. P_{q,j} is the polynomial piece of M_q on [j, j+1].
- **Chain** (Corollary 5.1): b(μ) = θ + r − μ for μ = 1..r. The hypotheses need θ ≥ r+1, and then b(μ) ≥ μ+1.
- **(A_μ) = ECT(μ, b(μ))**, μ = 2..r: W_k := det[M_{b+i}^{(ρ)}]_{ρ,i<k} > 0 on (0,b) for k = 1..μ.
- **(C_ae,μ)**, μ = 3..r, n0 = 2..μ−1, N = μ−n0, U_1 = (M_{b+1}, …, M_{b+μ−1}):
  - H^{(μ,b)}_{n0−1}(x) = det[U_1(b), U_1′(b), …, U_1^{(n0−2)}(b), U_1(x_1), …, U_1(x_N)], with two-sided derivatives at b.
  - The hypothesis is that H is not identically 0 on any cell C_c of D^{(μ,b)}_{n0}.
  - D^{(μ,b)}_{n0} = {b < x_1 < … < x_N : x_r ∉ Z, x_r < b + n0 + r − 1}.
  - 𝒞 = {c ∈ Z^N : b ≤ c_1 ≤ … ≤ c_N, c_r ≤ b + n0 + r − 2}.
  - C_c = {c_r < x_r < c_r + 1, and x_r < x_{r+1} whenever c_r = c_{r+1}}.
  - By Lemma 3.4, one exact value H(p) ≠ 0 at some p ∈ C_c certifies the cell. Lemma 3.2 then forces H(p) > 0. A negative value contradicts Lemma 3.2 and must be rejected.
- **S2(r,θ)**: D_m(n,k) = det(E(n+i, k+j))_{i,j<m} > 0 for 1 ≤ m ≤ r and 0 ≤ k ≤ n ≤ θ−2. Here E(n,k) = A(n+1,k), and A(n,k) is the number of permutations of [n] with exactly k descents. There are r·θ(θ−1)/2 values.
- **S1(r,θ)** (cross-check only, by GLUING-AE Proposition 7.2): K_{m,θ}(s^σ) = det[M_{θ+i}(σ+l)]_{i,l<m} > 0 for m ≤ r and σ ∈ Σ_θ = {1/2, …, θ−1/2}. There are r·θ values. At σ = θ−1/2 the matrix is triangular, and the value is ∏_{l<m} 2^{1−θ−l}/(θ+l−1)!.

### Arithmetic rules

- Python standard library only.
- Exact `int` and `fractions.Fraction` arithmetic only. No floats, `math` or `numpy`.
- `random` is used only through integer methods, to pick rational test points.
- Every sign is decided on an exact integer or Fraction.

## 2. Checklist

Each item below is one or more printed check lines of `verify.py`. The verifier prints `VERIFIED` and exits 0 only if every line passes.

### I. Input integrity

- I1. Every certificate file read appears in `order10plus/SHA256SUMS` with a matching sha256. Each file's hash is printed.
- I2. GLUING-AE.md has the sha256 given in the task.

### P. B-spline primitives (own derivation)

- P1. The pieces come from repeated integration: P_{q+1,j}(j+t) = ∫_t^1 P_{q,j−1} + ∫_0^t P_{q,j}, starting from P_{1,0} = 1. They are computed for q ≤ Q_max = 40, covering every order used (θ + r − 1 ≤ 39). (q−1)!·P_{q,j} has integer coefficients.
- P2. These pieces equal the truncated-power expansion (q−1)! M_q(j+t) = Σ_{ν≤j} (−1)^ν C(q,ν) (j−ν+t)^{q−1}, for every q ≤ Q_max and every j.
- P3. At every interior knot, the derivatives of order ≤ q−2 agree from both sides (C^{q−2}). This justifies the two-sided derivatives at b, and the continuity of W_k across knots.
- P4. Spot values agree with the Cox–de Boor recursion at random rational points. This is a sanity check.

### A. (A_μ): the ECT items of each chain

- A1. The item list is exactly {(μ, θ+r−μ) : μ = 2..r}. θ ≥ r+1, and b ≥ μ+1 for every item.
- A2. Every item lists the Wronskians k = 1..μ exactly once. Every Wronskian lists the pieces j = 0..b−1 exactly once. The recorded Bernstein degree equals k(b−1), the degree bound of W_k on a piece.
- A3. W_k on [j, j+1] is computed exactly. It is the k-th leading principal minor of the derivative matrix of the integer pieces, so one elimination per node gives every k.
  - It is evaluated in the homogenised variable u = t/(1−t) at the nodes u = 0..D and interpolated (Newton forward differences, integer arithmetic). The result is the scaled Bernstein coefficients β_i = C(D,i)·b_i.
  - Each polynomial is validated in three ways:
    - the forward differences are divisible by n!;
    - an extra node agrees;
    - a direct value at a random rational point of the open piece agrees. That value is a Fraction determinant from the truncated-power derivative formula, an independent route.
- A4. The certificate's subdivision code (preorder; `1` is a split at the midpoint, `0` is a leaf) is well formed. Its leaf count and maximum level match the certificate. On every leaf:
  - all Bernstein coefficients are ≥ 0;
  - not all of them are 0.

  At every internal split point the value is > 0. With A5, this gives W_k > 0 on the open piece.
- A5. At every interior knot j = 1..b−1, the value from the left piece (t = 1) equals the value from the right piece (t = 0), and it is > 0. The certificate's knot fields agree.
- A6. All certificate pass flags agree with the recomputation. Conclusion: W_k > 0 on (0,b) for every k and item, so (A_μ) holds.

### C. (C_ae,μ): the gate of each chain

- C1. The item list is exactly {(μ, b(μ), n0) : μ = 3..r, n0 = 2..μ−1}, which is C(r−1,2) items. N = μ−n0, and the names are consistent.
- C2. My enumeration of 𝒞 yields distinct tuples, and each satisfies the constraints. Its size equals:
  - an independent dynamic-programming count of the constraint set, which proves the enumeration is all of 𝒞;
  - the certificate's `cells` and `cells_formula`;
  - C(2N+n0−1, N) − C(2N+n0−1, N−1).

  The certificate's `total_cells` is the sum over the items.
- C3. The cells cover D. This is Lemma 3.3(b), re-derived as follows.
  - For x ∈ D, c := ⌊x⌋ is nondecreasing, has c_1 ≥ b and c_r ≤ b+n0+r−2, and x ∈ C_c.
  - Conversely, C_c ⊆ D for c ∈ 𝒞.
  - Computational checks:
    - For small items: every nondecreasing c in the widened box [b−1, b+μ−1]^N has its representative point in D if and only if c ∈ 𝒞. Membership of a whole open cell in D is decided by any one of its points, because all thresholds are integers.
    - For every item: random rational points of D have floor in 𝒞, and lie in that cell.
- C4. The certificate's points are recomputed from its recipe. The primary point is t_k = (k+1)·⌊64/(g+1)⌋/64 within each group of size g. Each point is strictly inside its claimed cell and lies in D. The recipe strings are those expected.
- C5. H(p) is computed exactly at every primary point (incremental fraction-free elimination over Z, with positive row scaling).
  - Every value must be ≠ 0. An exact 0 is inconclusive, and the certificate records no fallback, so a 0 is a failure.
  - Every value must also be > 0. A negative value contradicts Lemma 3.2.
- C6. The certificate's counters agree with the recomputation: primary positive/zero/negative, empty negative list, no unresolved cells, no fallback exceptions, pass flags.
- C7. `digest_primary` is reproduced from my exact values, using the line format stated in the certificate. This binds my values to the certifier's values.
- C8. Independent route on a sample of cells of every item: Fraction Gaussian elimination, with truncated-power values and derivatives, gives the same H.
- C9 (optional, `--secondary`). The secondary points are recomputed, and every value is ≥ 0. The counts and `digest_secondary` match.

### S. S2 (input) and S1 (cross-check)

- S0. Eulerian numbers: the recurrence, the explicit alternating sum, and a brute-force descent count for n ≤ 7 all agree.
- S1-S2 checks:
  - S2a. For 1 ≤ m ≤ r and 0 ≤ k ≤ n ≤ θ−2, D_m(n,k) is computed by integer Bareiss and is > 0. It equals the certificate value. The certificate lists exactly this index set (r·θ(θ−1)/2 values).
  - S2b. A Fraction-elimination cross-check is run on a subset.
  - S1a. K_{m,θ}(s^σ) is computed exactly for m ≤ r and σ ∈ Σ_θ, with B-spline values from the pieces, and is > 0. It equals the certificate value; there are r·θ values.
  - S1b. At σ = θ−1/2 the value equals ∏ 2^{1−θ−l}/(θ+l−1)!.
- W. Window: for n from θ−1 to θ+40 and 0 ≤ k ≤ n, σ = min(k+1,θ) − 1/2 ∈ Σ_θ and 0 ≤ h ≤ p−1. This is a sanity check of ADDENDUM §4.1 step 3.

### X. Extra claims in the bundle (not inputs of Theorem 7.3)

- X1. Threshold rejection witnesses: the recorded W_k(x) values are recomputed exactly at the recorded x and are negative.

### N. Negative controls

- N1. Chain (6,7):
  - The lower ECT items μ = 2..5 pass the same piece check.
  - ECT(6,7) fails: some W_k has a negative exact value, at the point recorded in `controls.json` (57/32), and its piece has a negative Bernstein coefficient.
  - K_{6,7} < 0 at an exact clustered point near the failure, (x, x+h, …, x+5h) with small rational h. I find this point myself.
  - The (6,7) gate passes. So (B_ae) and (C_ae) hold and (A) fails, and the pipeline must, and does, reject the chain.
- N2. Chain (7,10): the same, with ECT(7,10) failing at 9/4, and K_{7,10} < 0 at an exact clustered point.
- N3. Synthetic gate controls:
  - a duplicated derivative column makes H ≡ 0, which leaves every cell unresolved, so the item is rejected;
  - a negated value column gives negative values, so the item is rejected.

### T. Tamper tests: doctored copies of the certificates must be rejected

- T1 (ECT), any one of these doctorings must be rejected:
  - a piece deleted;
  - a duplicate j;
  - the degree field changed;
  - the knot sign flipped;
  - a Wronskian deleted;
  - the b of an item changed;
  - a subdivision code changed so that its leaf count is inconsistent;
  - a "pass" certificate for the failing chain (6,7).
- T2 (gate), any one of these doctorings must be rejected:
  - one hex digit of a digest changed;
  - an item removed;
  - a cell count changed;
  - the primary recipe changed;
  - a fallback exception injected;
  - the negative count changed.
- T3 (S2/S1), any one of these doctorings must be rejected:
  - one D value changed by +1;
  - one value deleted;
  - one S1 value changed.
- For every tamper test, the unaltered data passes the same check function.

## 2a. Amendment after the first full run (recorded, not hidden)

The first full run used `verify.py` with sha256 `6127f6ad…7592`. Its output is kept as `verify_run_first.txt`. It passed 94 of 96 checks. The two failures were C9 r=14 and C-cert r=14.

- The cause is that the r=14 gate certificate `cae_r14_t26.json` contains no secondary-point fields at all, neither `secondary` nor `digest_secondary`, in any of its 78 items. It still names the secondary recipe in `points`. The certificates for r = 7..13 contain both fields for every item.
- The first version compared the absent fields with the recomputation and counted absence as a mismatch.
- My own recomputation of the r=14 secondary points gave 2,674,426 values, all > 0.

C9 is therefore amended:
- Secondary points are a sanity check ("≥ 0 required"). They are not an input of Theorem 7.3 or Lemma 3.4, which need one exact nonzero value per cell, and the primary points supply that.
- The recomputed secondary values must be ≥ 0 for every item.
- If an item records both fields, they must match the recomputation.
- If it records neither, the line reports the count of such items.
- If it records exactly one of the two fields, that is a failure.

T2 gains two tamper tests: a half-removed secondary record, and a changed secondary count. No other check was changed.

## 2b. Resumption after a container restart (procedure only; recorded, not hidden)

The second full run, with the amended `verify.py` (sha256 `4b038960…6aab9`), was killed by a container restart at about
01:20 UTC on 2026-12-16. It had then printed passing lines up to A2-A6 r=14 and was inside the gate recomputation. Its
partial output is kept as `verify_run.txt`. It is not a verdict.

A resumed session re-read this checklist against GLUING-AE.md (sha256 re-checked), ADDENDUM §§1, 4.1–4.2 and GLUING §1.
It also read `verify.py` in full before reusing it. No change to any check or to `verify.py` was needed or made.

Restarts recur, so the run is split into resumable pieces. `run_resumable.sh` runs `verify.py --chains R --jobs 1
--secondary` once per chain, each in its own process with its own log `logs/verify_r{R}.txt`. A chain whose log is
complete, and was produced by the same `verify.py` hash, is skipped. At most two such processes run at once.

Each per-chain run repeats I, P, the controls N and the tamper tests T. T0–T3 then use that chain's own certificates,
so every chain gets its own tamper tests. The verdict rule of §3 applies to the union of the five logs.

**Tamper-harness fix.** In per-chain mode, T runs on r=14's own gate certificate, which records no secondary data (§2a).
The two secondary doctorings of `4b038960…` assumed the fields exist. They would have raised KeyError and ended the
r=14 run without a verdict. This was found by reading the code before the r=14 run reached T, so no run actually
crashed. The first lanes were stopped. Their logs are kept in `logs/superseded_4b038960/`: r=10, 11 and 12 complete
and VERIFIED, r=13 and r=14 partial.

`verify.py` was changed in the tamper section only:
- A doctoring that cannot be applied counts as "not rejected", so T1–T3 fails; it no longer aborts the run.
- A "half record" removes one secondary field, or injects only one if neither exists.
- A "wrong count" decrements the recorded count, or injects both fields with a wrong count.

No check of the certificates was changed. Before the rerun, the new harness was exercised on a scratch copy of the r=10
certificates with every secondary field removed. I1 rejected the copy (hash mismatch), C9 reported 36 items without
secondary data, all 18 doctored copies were rejected, and the run ended NOT VERIFIED without crashing. All five chains
were then rerun with the fixed `verify.py`, so every log of the pinned verdict carries the same hash.

## 3. Verdict rule

The verdict is VERIFIED only if every check of every chain (r,θ) in the run passes, and every negative control and tamper test is rejected. The verdict is pinned in `README.md` with the exact command, the output hash and the run time.
