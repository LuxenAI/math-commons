Status: unverified candidate, computer-assisted, no Lean formalisation, not reviewed by a different GitHub owner.

# Orders 10 to 14 of Brenti's Conjecture 2.12: assembly through the almost-everywhere gluing chain

Directory `order10plus/`. Paths are relative to this directory. Date: 2026-12-16. This file and `addendum/` are the
only things written by this assembly step; no input was edited, and nothing was committed or pushed.

This addendum states, for r = 10, 11, 12, 13 and 14, the theorem "every minor of E of order ≤ r is ≥ 0, and it is
> 0 iff it is admissible", and assembles its proof. It adds no new certificate. The sources are:

- **GLUING-AE** = `../gluing-ae/GLUING-AE.md`, sha256 `fe475b76…11e5a`: the almost-everywhere ("a.e.") gluing
  theorem (Theorem 4.1), its chain (Corollary 5.1), and the a.e. form of the TP_r assembly (Lemma 2.3,
  Proposition 7.2, Theorems 7.1 and 7.3).
- **The certificates** in `certs/` for the chains (r,θ) = (10,17), (11,19), (12,22), (13,24), (14,26)
  (`README.md`, `CERTIFIER-RESULT.md`), and their blind verification (`verify/README.md`: **VERIFIED**, 32 checks
  and 0 failures per chain).
- **ADDENDUM** = `../order7plus/ADDENDUM.md`, sha256 `5276a8cb…128b`: the assembly of T_7–T_9, whose §§2–6 are
  written for general r. Section 2 below says, row by row, which of its steps are reused verbatim and exactly what
  changes when strict G\* and Lemma S are replaced by the a.e. route.

New here:
1. **The change analysis (§2).** Its central point: ADDENDUM §4.1 step 5 obtains K_{m,θ}(s\*) > 0 from G\*(m,θ)
   ("by section 3.2", the "Consequence (staircases)"), and G\*(m,θ) for m < r comes from Lemma S. G_ae says nothing at a fixed point (GLUING-AE §6, row 40).
   So with ADDENDUM §4.1 kept as written, **S1 becomes a required finite input** (route W1). GLUING-AE
   Proposition 7.2 is a second repair that needs no S1 (route W2). Both routes are available for every r here.
2. **The ECT piece criterion with dyadic subdivision (§3.3)**, needed for one piece at r = 11.
3. **`addendum/assembly_checks.py`**, an independent sanity layer (§8). It includes an exhaustive exact census of
   every r×r minor of E with row and column indices ≤ r+4, for each r = 10..14.

## 0. Result

### 0.1 Exact statement (target match)

**Source.** F. Brenti, *Some open problems on Coxeter groups and unimodality*, arXiv:2410.09897v1, §2. The
quotations below are verbatim from `../order5/order-kernel/literature/primary-quotes.md` (sha256 `f6969e72…024b`;
PDF sha256 `b2057e1d…db10` recorded there), in the order in which they appear there.

> "A real (finite or infinite) matrix A := (A_{i,j})_{i,j∈N} is said to be totally positive (or, TP, for short,
> sometimes more appropriately called totally nonnegative, [62]) if all the minors of A have nonnegative
> determinant."

> "For n ∈ P and k ∈ N let A(n, k) be the corresponding Eulerian number (so, A(n, k) is the number of permutations in
> S_n that have k descents). The following conjecture was first put forward in [25, Conj. 6.10].
>
> Conjecture 2.12. The matrix A := (A(n + 1, k))_{n,k∈N} is totally positive.
>
> It has been checked that (A(n + 1, k))_{0≤n,k≤44} is TP."

**The matrix.** E(n,k) := A(n+1,k) is the number of permutations of {1, …, n+1} with exactly k descents, for
integers n, k ≥ 0. Descents are counted from 0, so E(n,0) = 1, and E(n,k) = 0 for k > n. This is Brenti's matrix
(A(n+1,k))_{n,k∈N} entry for entry, with N = {0, 1, 2, …} and no index shift (`../order5/order-kernel/MANUSCRIPT.md`
§1.2; recomputed against a descent count in check P0, §8).

**Minors.** For sorted rows α = (a_1 < … < a_ρ) and sorted columns β = (b_1 < … < b_ρ) of nonnegative integers,
[α|β] := det(E(a_i, b_j))_{i,j≤ρ} is the minor of order ρ. It is **admissible** if b_s ≤ a_s for every s. **TP_r**
means: every minor of order ≤ r is ≥ 0.

**Target statement at order r** (r = 10, …, 14). For every 1 ≤ ρ ≤ r and all integers 0 ≤ a_1 < … < a_ρ and
0 ≤ b_1 < … < b_ρ, det(E(a_i, b_j))_{1≤i,j≤ρ} ≥ 0. This is `../order7plus/STATEMENT.md` ("Exact statement" and
"TP_r", sha256 `ba7c433d…7910`) with r ∈ {10, …, 14} in place of r ∈ {7, 8, 9}.

**Match.**
- "all the minors of A" are the determinants of finite square submatrices with sorted rows and columns in N. The
  target is exactly the part of that condition with order ≤ r. So T_r is the **order-≤ r case of Conjecture 2.12**,
  a partial result. The full conjecture (every order) is not claimed, nor is any order r ≥ 15.
- The strict sign pattern (> 0 iff admissible, = 0 otherwise) is proved alongside. It is not part of the conjecture.
- Brenti's remark that (A(n+1,k))_{0≤n,k≤44} was checked to be TP concerns a finite truncation with minors of every
  order. T_r concerns the infinite matrix with minors of order ≤ r. Neither implies the other.
- The order-≤ 3 case is Mao, arXiv:2608.29224v1, Theorem 1.1, quoted in the same file. This addendum does no
  literature search.

### 0.2 The theorems

**Theorem T_r (r = 10, 11, 12, 13, 14).** Let 1 ≤ ρ ≤ r, and let 0 ≤ a_1 < … < a_ρ and 0 ≤ b_1 < … < b_ρ be
integers. Then det(E(a_i, b_j))_{i,j≤ρ} ≥ 0. It is > 0 if and only if b_s ≤ a_s for every s.

**Kernel offsets.** θ_10 = 17, θ_11 = 19, θ_12 = 22, θ_13 = 24, θ_14 = 26.
- θ_r is the smallest θ ≥ r+1 for which every ECT item of the chain (r,θ) holds. Every θ′ with r+1 ≤ θ′ < θ_r is
  rejected by an exact negative Wronskian value at the top stage (`certs/threshold_r{r}.json`, `README.md` §2.1;
  recomputed here, check A3).
- The proof uses only θ_r ≥ r+1 and the certificates of the chain (r, θ_r). Minimality of θ_r is not used.

T_14 implies T_10–T_13. Each is stated on its own because each rests on its own chain and its own certificates, so
an error confined to the certificates of one chain leaves the others standing. T_10 also implies T_7–T_9 of
ADDENDUM, which have their own proofs.

### 0.3 The proof in outline

Fix r ∈ {10, …, 14} and θ = θ_r. For m ≥ 1 put D_m(n,k) := det(E(n+i, k+j))_{0≤i,j<m}.

1. **Kernel (§3).** GLUING-AE Corollary 5.1 applies to the certified chain (r,θ). It gives Theorem K^ae_r: for
   every m ≤ r, K_{m,θ}(s) ≥ 0 at every ordered s ∈ R^m, and G_ae(m,θ).
2. **The range n ≥ θ−1 (§4.1).** R1 writes D_m(n,k) as ∏_{i<m}(n+i+1)! times ∫_{ordered} K_{m,θ} G_{p,k}. The
   integrand is ≥ 0 by step 1 and L4. Near the staircase point s\* = s^σ given by the window, G_{p,k} > 0 by MS (3.1)
   with Lemma 3.2(i) or Lemma T, and K_{m,θ} > 0 either at s\* by S1 (route W1) or almost everywhere by G_ae (route
   W2, GLUING-AE Proposition 7.2). So D_m(n,k) > 0.
3. **The range n ≤ θ−2 (§4.2).** S2 computes the finitely many D_m(n,k) exactly; all are > 0.
4. **All minors (§5).** C3(r) with C1, as in ADDENDUM §5, turns steps 2 and 3 into Theorem T_r.

### 0.4 Inputs and their review status

Every author, checker, verifier and referee below ran under one operator. Nothing has been reviewed by a different
GitHub owner.

| input | used for | review status |
|---|---|---|
| GLUING-AE `fe475b76…11e5a` | Theorem 4.1, Corollary 5.1, Lemmas 2.1, 3.2–3.5, 4.2–4.4, M1–M4 (both routes); Lemma 2.3 (S_ae), Proposition 7.2, M5 (route W2); Theorem 7.3 as the template of §6 | two referee reports on this exact hash: `../gluing-ae/review-r1-1/REPORT.md` (lens 1, genericity and measure theory): **correct**, 5 wording defects; `../gluing-ae/review-r1-2/REPORT.md` (lens 2, analysis and algebra): **minor**, D1 (Lemma 4.4's hypothesis line omits (C_ae), which its proof uses; Theorem 4.1 assumes (C_ae), so it is unaffected) and wording D2–D4. The defects are unrepaired, and the file's own first line still reads "unreviewed draft" (it was not edited after the reviews) |
| `../gluing/GLUING.md` (GLUING) `e14a5f2a…b3b9` | Lemmas 2.1, 2.2(a)(b), 2.3, 3.1, Corollary 3.2, Lemma 3.3, §4.1, Lemmas 4.1, 4.4–4.6, as listed in GLUING-AE §4.1 | review2: correct, three wording defects (`../gluing/review2/REPORT.md`) |
| ADDENDUM `5276a8cb…128b` | §2 (general-r audit), §4.1 steps 1–4 and 6, §4.2, §4.3, §5 (C1–C3), §6 steps 2, 4, 5 | `../order7plus/referee/REPORT.md`: pass, 4 minor defects (`../order7plus/REVIEW-STATUS.md`); none affects these sections |
| `../order5/order-kernel/MANUSCRIPT.md` (MS) `ad652fdc…711b` | L0–L3, R1 (§2); Lemma 3.1, (3.1), Lemma 3.2(i), Lemma T (§3); C1–C3 (§6) | referee3 round 2: pass (`../order5/order-kernel/referee3/round2/REPORT.md`) |
| `../order5/order-kernel/supplement/L4-PROOF.md` `1b01e161…2b86` | L4-TN (Theorem) and Remark 6.4 | accepted by referee3 in rounds 1 and 2 |
| `certs/{ect,cae,s1s2}_r{r}_t{θ}.json` and `certs/threshold_r{r}.json`, r = 10..14 | (A_μ), (C_ae,μ), S2, S1 (and the choice of θ) | certifier and second routes (`README.md` §§2–3, `audit_certs.py`); blind verifier `verify/` (VERIFIED, 5 × 32 checks); recomputations here (§8) |

## 1. Definitions and conventions

As ADDENDUM §1: the B-splines M_q (M_1 = 1_{[0,1)}), the kernel K_{m,θ}(s) = det[M_{θ+i}(s_l)]_{i,l<m}, the
collocation factor G_{p,k}(s) = det[M_p(k+1+j−s_l)]_{l,j<m}, ordered points, Σ_θ = {1/2, 3/2, …, θ−1/2},
s^σ = (σ, σ+1, …, σ+m−1), the regions Ω_{μ,b} and Ω°_{μ,b}, G\*(μ,b), ECT(μ,b), the chain b(μ) = a+m−μ. In
addition (GLUING-AE §1.2 and §3):

- **G_ae(μ,b)**: the set {s ∈ Ω_{μ,b} : K_{μ,b}(s) ≤ 0} is Lebesgue-null (GLUING-AE Definition 1.1). G\* implies
  G_ae; the converse is not claimed.
- **H^{(μ,b)}_{n0−1}** and **D^{(μ,b)}_{n0}** as in GLUING §1.5, for every 1 ≤ n0 ≤ μ−1. ADDENDUM §1 states them
  for 3 ≤ n0 only, because its strict (C_μ) starts at n0 = 3; the a.e. route also uses n0 = 2.
- **Cells** (GLUING-AE Lemma 3.3). For N = μ−n0, c ∈ Z^N with b ≤ c_1 ≤ … ≤ c_N and c_r ≤ b+n0+r−2, the cell is
  C_c = {x : c_r < x_r < c_r+1 for every r, and x_r < x_{r+1} whenever c_r = c_{r+1}}. The cells are the connected
  components of D^{(μ,b)}_{n0}, and on the closure of C_c, H equals a polynomial Ĥ_c.
- **(A_μ)** = ECT(μ, b(μ)) for μ = 2..r, and **(C_ae,μ)**: for μ = 3..r, every 2 ≤ n0 ≤ μ−1 and every cell C_c of
  D^{(μ,b(μ))}_{n0}, H^{(μ,b(μ))}_{n0−1} is not identically zero on C_c (GLUING-AE Corollary 5.1).
- **S1(r,θ)**: K_{m,θ}(s^σ) > 0 for every 1 ≤ m ≤ r and every σ ∈ Σ_θ (r·θ values).
- **S2(r,θ)**: D_m(n,k) > 0 for every 1 ≤ m ≤ r and 0 ≤ k ≤ n ≤ θ−2 (r·θ(θ−1)/2 values).

## 2. What changes relative to ADDENDUM §§2–6

### 2.1 The two replacements and their one consequence

1. **Strict kernel → a.e. kernel.** GLUING Theorem 4.0 and Corollary 5.1 (conclusion G\*) are replaced by GLUING-AE
   Theorem 4.1 and Corollary 5.1 (conclusion G_ae). The strict hypothesis (C_μ), "H > 0 on D for 3 ≤ n0 ≤ μ−1",
   certified by Lemma H and a leaf census (ADDENDUM §3.4), becomes (C_ae,μ), "H ≢ 0 on each cell for 2 ≤ n0 ≤ μ−1",
   certified by one exact nonzero value per cell (GLUING-AE Lemmas 3.3(c) and 3.4). The ECT hypotheses (A_μ) are
   unchanged.
2. **Lemma S is gone.** ADDENDUM Lemma S (G\*(m,a) ⇒ G\*(m−1,a), §3.2) needs G\*, which the a.e. chain does not
   give. Its a.e. analogue is GLUING-AE Lemma 2.3 (G_ae(m,a) ⇒ G_ae(m−1,a)).

**The consequence.** ADDENDUM §3.2 "Consequence (staircases)" derives K_{m,θ}(s^σ) > 0 from G\*(m,θ), because
s^σ ∈ Ω°_{m,θ}. ADDENDUM §4.1 step 5 uses exactly this ("K_{m,θ}(s\*) > 0 by section 3.2"). A null exceptional set
may contain any given point, so G_ae gives no value at s^σ (GLUING-AE §6, row 40: "not available from G_ae").
**Step 5 therefore loses its justification.** Everything else in ADDENDUM §§4–6 stands. There are two repairs, and
each suffices:

- **Route W1 (S1 required).** Keep ADDENDUM §4.1 as written and justify step 5 by S1: K_{m,θ}(s\*) is the S1 value at
  (m, σ). S1 changes role from "cross-check, not an input" (ADDENDUM §4.2, and "Not needed" in §7) to a **required
  finite input**: r·θ exact values, all > 0. It is certified for every r here (§4.2). Route W1 uses G_ae only through
  "K ≥ 0 at every ordered point", and needs neither GLUING-AE Lemma 2.3 nor Proposition 7.2 nor M5.
- **Route W2 (no S1).** Replace ADDENDUM §4.1 steps 5–6 by GLUING-AE Proposition 7.2: G_{p,k} > 0 on a ball B ∋ s\*,
  K_{m,θ} > 0 a.e. on B by G_ae(m,θ), and the integral of a nonnegative function that is > 0 a.e. on a set of positive
  measure is > 0 (M5). G_ae(m,θ) for m < r comes from GLUING-AE Lemma 2.3. S1 is then only a cross-check.

The proofs of §§4–6 below are written so that either route completes them. The dependency list of §7 gives both.

### 2.2 ADDENDUM §2 (the general-m and general-θ audit), row by row

ADDENDUM §2 reads the quantifiers of every step for a use of a bound on m, of m ≤ 6, or of a particular θ, and finds
none. Those findings are reused. Only the "instance used" column changes, and some rows are replaced or dropped.

| ADDENDUM §2 row | status here | instance used here |
|---|---|---|
| L0 (MS §2.1) | unchanged | all n |
| L1 (MS §2.2) | unchanged | all N |
| L2 (MS §2.3) | unchanged | a = θ+i ≤ θ_14+13 = 39, b = p ≥ 1 |
| L3 (MS §2.4) | unchanged (m only a size) | m ≤ 14 |
| R1 (MS §2.4) | unchanged (θ ≥ 1, n ≥ θ−1, all k) | θ ∈ {17, 19, 22, 24, 26}, m ≤ r, n ≥ θ−1 |
| L4-TN (L4-PROOF, Theorem) | unchanged | p ≥ 1, m ≤ 14 |
| G ≥ 0 (L4-PROOF Remark 6.4; MS Lemma 3.1 for p = 1) | unchanged | p ≥ 1, m ≤ 14 |
| (3.1) (MS §3.3) | unchanged | m ≤ 14 |
| Lemma 3.2(i) (MS §3.3) | unchanged | k ≤ θ−1 |
| Lemma T (MS §3.4) | unchanged (needs h ≤ p−1, no bound on m) | 1 ≤ h ≤ p−1, m ≤ 14 |
| window (ADDENDUM §4.1 step 3) | unchanged | θ ∈ {17, 19, 22, 24, 26} |
| B-spline facts (GLUING Lemma 2.1) | unchanged | q ≤ 39 |
| zero block; Ω° to all ordered points (GLUING Lemma 2.2) | (a) and (b) unchanged; **(c) "G\* ⇒ K ≥ 0" replaced by GLUING-AE Lemma 2.1 "G_ae ⇒ K ≥ 0"** (M4 and continuity) | b ∈ {θ, …, θ+r−1} at the top; b(μ) ≥ μ+1 ≥ 3 at every stage |
| closure (i) (GLUING Lemma 2.3) | unchanged | a = θ, m ≤ r |
| Lemma E (GLUING Lemma 3.1, Corollary 3.2) | unchanged; used for P(0) in GLUING-AE Theorem 4.1 | every stage (μ, b(μ)) |
| Plücker (GLUING Lemma 3.3) | unchanged; used in GLUING-AE Lemma 4.2 at every (s, j) | every stage |
| Theorem G (GLUING Theorem 4.0) | **replaced** by GLUING-AE Theorem 4.1 (G_ae) | stages (μ, b(μ)), 2 ≤ μ ≤ r |
| chain (GLUING Corollary 5.1) | **replaced** by GLUING-AE Corollary 5.1 | (10,17), (11,19), (12,22), (13,24), (14,26) |
| Lemma S (ADDENDUM §3.2) | **not used** on W1; replaced by GLUING-AE Lemma 2.3 (S_ae) on W2 | a = θ, m ≤ r |
| ECT piece criterion (ADDENDUM §3.4) | unchanged in substance; extended to dyadic subdivision (§3.3) | 54 / 65 / 77 / 90 / 104 Wronskians |
| Lemma H (ADDENDUM §3.4) | **not used**; replaced by GLUING-AE Lemmas 3.3–3.4 | — |
| Lemma V (MS §4.4) | **not used** (it entered only through Lemma H) | — |
| C1, C2 (MS §§6.1–6.2) | unchanged | m ≤ 14 |
| C3 (MS §6.3; ADDENDUM §5) | unchanged (induction on the order, no bound on r) | r ∈ {10, …, 14} |

**New rows** (results used here that ADDENDUM did not use). All are in GLUING-AE and are stated for general orders:

| result | quantifiers in GLUING-AE | how m and a enter | instance used here |
|---|---|---|---|
| M1–M4 (null sets of polynomials, coordinate selections, Tonelli for slices, density) | any dimension | dimension only | dimensions ≤ 2r |
| Lemma 2.1 (G_ae ⇒ K ≥ 0 at nondecreasing s) | μ ≥ 1, b ≥ 2 | continuity (b ≥ 2) | every stage; (m, θ) |
| Lemma 3.2 (K_{m−1,a+1} ≥ 0 ⇒ H ≥ 0 on the closed set) | m ≥ 2, a ≥ m+1, 1 ≤ n0 ≤ m−1 | GLUING Lemma 4.4 with d = m−1; two-sided derivatives k ≤ n0−2 ≤ a−4 | every stage |
| Lemma 3.3 (cells, components, polynomiality) | μ ≥ 2, b ≥ μ+1, 1 ≤ n0 ≤ μ−1 | combinatorics of c; pieces of U_1 | every (C_ae) item |
| Lemma 3.4 (one exact nonzero value per cell) | μ ≥ 2, b ≥ μ+1, 2 ≤ n0 ≤ μ−1 | Lemma 3.3(c) and M1 | every cell |
| Lemma 3.5 (H ≥ 0 and H > 0 a.e. on D) | (B_ae) and (C_ae) | M1, D_1 ⊆ Ω_{m−1,a+1} | every stage |
| Lemmas 4.2–4.4 (push identity, push chain with free auxiliary points, generic auxiliary points) | 1 ≤ N ≤ m−1 | coordinate selections (M2), Tonelli (M3) | every stage |
| Theorem 4.1 (G_ae) | m ≥ 2, a ≥ m+1 | a ≥ m+1 exactly as in GLUING §4.10 (GLUING-AE §4.6) | stages (μ, b(μ)), 2 ≤ μ ≤ r |
| Corollary 5.1 (a.e. chain) | m ≥ 1, a ≥ m+1 | induction on μ | (r, θ_r) |
| Lemma 2.3 (S_ae), route W2 only | m ≥ 2, a ≥ 2 | last-column expansion and Tonelli | a = θ, m ≤ r |
| Proposition 7.2, route W2 only | θ ≥ 2, m ≥ 1 | m only a size; window as in ADDENDUM | (m, θ), m ≤ r |
| M5, route W2 only | any dimension | — | dimension m ≤ 14 |

GLUING-AE's own audit of every step (its §6, rows 1–45) and review r1-1 (§2, "audit of every invocation") record the
same: no bound on m and no particular a or θ is used beyond a ≥ m+1 (or b ≥ 2 where stated). I re-read the
statements above for their quantifiers; each chain here has b(μ) = θ+r−μ ≥ μ+1 at every stage μ ≤ r, because
θ ≥ r+1.

### 2.3 ADDENDUM §§3–6, step by step

| ADDENDUM | what it says | here |
|---|---|---|
| §3.1 Theorem K_r, first bullet | G\*(m,θ) for every m ≤ r | **dropped.** Replaced by G_ae(m,θ) (Theorem K^ae_r, §3.1). No pointwise strict statement about K_{m,θ} on Ω° is claimed for r ≥ 10 |
| §3.1 Theorem K_r, second bullet | K_{m,θ} ≥ 0 at every ordered s, m ≤ r | same statement, now from GLUING-AE Corollary 5.1(b), (c) |
| §3.2 Lemma S | G\*(m,a) ⇒ G\*(m−1,a) | not used (W1); replaced by GLUING-AE Lemma 2.3 (W2) |
| §3.2 Consequence (staircases) | s^σ ∈ Ω°_{m,θ}, hence K_{m,θ}(s^σ) > 0 | the membership still holds (it is used by Proposition 7.2, step 1); **the positivity is not available** from G_ae. W1: it is S1. W2: not needed |
| §3.3 proof of Theorem K_r | GLUING Corollary 5.1, Lemma 2.2(c), Lemma 2.3, Lemma S | replaced by §3.2 here: GLUING-AE Corollary 5.1, Lemma 2.1, GLUING Lemma 2.3 (and GLUING-AE Lemma 2.3 on W2) |
| §3.4 ECT piece criterion | single Bernstein leaf per piece, positive interior knots | reused; extended to dyadic subdivision (§3.3) |
| §3.4 Lemma H, cells, census programs, inventory, trust base | strict (C_μ) by leaf census | replaced by the gate (GLUING-AE Lemma 3.4) and its evidence (§3.3–§3.4) |
| §3.4 controls | (6,7), (7,10), (8,12) rejected; synthetic census defects | analogous controls for the ECT step and the gate (`README.md` §2.5; `verify/` N1–N3) |
| §4 preamble | m = 1: D_1(n,k) = E(n,k) > 0 by L0 | unchanged |
| §4.1 steps 1–4 | R1; integrand ≥ 0; window; G(s\*) > 0 | unchanged. Step 2 cites Theorem K^ae_r instead of Theorem K_r |
| §4.1 step 5 | K_{m,θ}(s\*) > 0 by §3.2 | **W1: S1 value at (m, σ).** The remark for k ≥ θ (the value is ∏_l M_{θ+l}(1/2), MS §5.1) is unchanged. **W2: replaced** together with step 6 |
| §4.1 step 6 | continuity; ball B with K·G > c > 0; integral ≥ c·vol(B) | W1: unchanged. W2: Proposition 7.2 steps 1–5 |
| §4.2 S2 | input | unchanged in role; new data (§4.2) |
| §4.2 S1 | cross-check, not an input | **W1: required input.** W2: cross-check |
| §4.3 Proposition B_r | D_m(n,k) > 0 for all m ≤ r, 0 ≤ k ≤ n | same statement, for the five chains |
| §5 C1, C2, monotone replacement, Lemma C3(r), Corollary | every order | unchanged and reused verbatim (§5) |
| §6 steps 1–5 | the proof of T_r | step 1 → §3; step 3 → §4.1 (W1 or W2); steps 2, 4, 5 unchanged |
| §7 dependencies; "Not needed: S1" | — | replaced by §7 here; S1 is needed on W1 |

## 3. The kernel

### 3.1 Statement

**Theorem K^ae_r.** Let (r,θ) be (10,17), (11,19), (12,22), (13,24) or (14,26). For every 1 ≤ m ≤ r:
- K_{m,θ}(s) ≥ 0 at every s ∈ R^m with s_0 ≤ … ≤ s_{m−1};
- G_ae(m,θ) holds: K_{m,θ} > 0 on Ω_{m,θ} outside a null set.

This is GLUING-AE Theorem 7.1 for these chains. G\*(m,θ) is not claimed.

### 3.2 Proof

GLUING-AE Corollary 5.1 needs m ≥ 1 and a ≥ m+1. Here (m,a) = (r,θ), and 17 ≥ 11, 19 ≥ 12, 22 ≥ 13, 24 ≥ 14 and
26 ≥ 15. Its hypotheses are (A_μ) for μ = 2..r and (C_ae,μ) for μ = 3..r, 2 ≤ n0 ≤ μ−1, with b(μ) = θ+r−μ. Section 3.3
establishes them. The corollary then gives:
- (a) G_ae(μ, b(μ)) for every μ = 1..r, in particular G_ae(r,θ). Here (B_ae) at stage μ is the conclusion of stage
  μ−1, so no pointwise strict statement is needed anywhere in the induction;
- (b) K_{r,θ} ≥ 0 at every nondecreasing s (GLUING-AE Lemma 2.1);
- (c) for every m ≤ r: G_ae(m,θ), and K_{m,θ} ≥ 0 at every nondecreasing s. The two halves have separate proofs
  (GLUING-AE §5, proof of (c)): G_ae(m,θ) follows from (a) by GLUING-AE Lemma 2.3 applied r−m times; the ≥ part
  follows from (b) by GLUING Lemma 2.3 applied r−m times ("GLUING Lemma 2.3 gives the ≥ part as well"). ∎

Route W1 uses only the ≥ part of (c), through GLUING Lemma 2.3. The G_ae part, and with it GLUING-AE Lemma 2.3, is
used only on route W2.

### 3.3 The finite inputs (A_μ) and (C_ae,μ)

**ECT piece criterion with dyadic subdivision.** Fix an item ECT(μ,b) with b ≥ μ+1, an index k ≤ μ and a unit piece
[j, j+1] with 0 ≤ j ≤ b−1.
- On [j, j+1], W_k equals a polynomial P_j (GLUING Lemma 2.1(ii)), and W_k is continuous on R (GLUING Definition
  1.4, since b ≥ μ+1).
- Let 0 = t_0 < t_1 < … < t_L = 1 be the endpoints of the leaves of a dyadic tree on [0,1]. On a leaf [t_i, t_{i+1}]
  write P_j(j + t_i + (t_{i+1}−t_i)u) = Σ_ℓ c_{i,ℓ} B^d_ℓ(u). If every c_{i,ℓ} ≥ 0 and some c_{i,ℓ} > 0, then
  W_k > 0 on the open leaf (j+t_i, j+t_{i+1}), because every B^d_ℓ is > 0 on (0,1).
- If moreover W_k > 0 at every split point j+t_i (0 < t_i < 1) and at every interior knot j = 1, …, b−1, then W_k > 0
  on (0,b): the open leaves, the split points and the interior knots cover (0,b).

With L = 1 for every piece this is the criterion of ADDENDUM §3.4. The certificates record, for every piece, the
preorder code of the tree ("0" = leaf, "1" = split at the midpoint), the leaf count, and equal positive one-sided
values at the interior knot. The certifier accepts a leaf only if its Bernstein coefficients are ≥ 0 with one > 0,
and, when its left end lies in (0,b), only if its first coefficient (a positive multiple of W_k there) is > 0
(`README.md` §2.2). The blind verifier recomputes every leaf's coefficients and every split-point and knot value
(`verify/README.md` §2). **Only one piece of one Wronskian is subdivided in all five chains:** W_11 of ECT(11,19) on
[3,4], split once at 7/2. Every other piece is a single leaf.

**The (C_ae) gate.** By GLUING-AE Lemma 3.3(c), H = Ĥ_c on the closure of the cell C_c, with Ĥ_c a polynomial. If
H(p) ≠ 0 at one point p ∈ C_c, then Ĥ_c is not the zero polynomial, so H is not identically zero on C_c. This is
(C_ae) for that cell, and it uses only Lemma 3.3(c). Lemma 3.4 adds that the value is then > 0, given the lower stage;
so a computed positive value is a consistency check (review r1-2, D3), and a negative value would have refuted an
input. The gate evaluates H exactly at one recipe point p_c of each cell: inside each group of g equal c_r, the points
are x = c + t_k with t_k = (k+1)⌊64/(g+1)⌋/64, k = 0..g−1. These lie in C_c (strictly increasing within the group,
inside (c, c+1)). No cell needed a fallback point.

**Inventory** (`README.md` §0; `certs/summary.json`; `verify/README.md` §1).

| r | θ | (A_μ): items / Wronskians / Bernstein leaves (subdivided pieces) | (C_ae,μ): items = C(r−1,2) / cells | values of H at the primary points |
|---|---|---|---|---|
| 10 | 17 | 9 / 54 / 1,074 (0) | 36 / 16,786 | all > 0; 0 zero, 0 negative |
| 11 | 19 | 10 / 65 / 1,446 (1) | 45 / 58,775 | all > 0; 0 zero, 0 negative |
| 12 | 22 | 11 / 77 / 1,969 (0) | 55 / 208,000 | all > 0; 0 zero, 0 negative |
| 13 | 24 | 12 / 90 / 2,512 (0) | 66 / 742,887 | all > 0; 0 zero, 0 negative |
| 14 | 26 | 13 / 104 / 3,146 (0) | 78 / 2,674,426 | all > 0; 0 zero, 0 negative |

**Which programs decided each input.** All use exact integer or rational arithmetic; no sign is decided in floating
point.

| input | first program (certificate) | second route (same certifier task, no shared evaluation code) | blind verifier (`verify/verify.py` `543d4cf3…f129`) | this addendum (§8) |
|---|---|---|---|---|
| θ rejections (choice of θ only) | `threshold.py` with `ectc.W_indep` | `audit_certs.py` (primitives of `../order7plus/check_chain.py`) | X1: recomputed by two routes | A3: own evaluator, equal and < 0 |
| (A_μ) | `ectc.py` / `chain_ect.py`: Bareiss over Z[t], integer Bernstein leaves | `verify_ect.py` → `../order7plus/check_chain.check_ect` (Cox–de Boor pieces over Q[t], Fraction Bernstein); r = 10 also: the order7plus certificate `chain_m10_a17_leafc.json` (Bernstein and Sturm), re-verified by `check_chain.py --ect-only` | A2–A6: own pieces, Bareiss at nodes, Newton interpolation, every leaf and split point | A1: structure; A2: every knot, midpoint and split-point value > 0 |
| (C_ae,μ) | `cae.py`: truncated-power pieces, flint `fmpz_mat.det`, per-item digest | `cae_replay.py`: Cox–de Boor values, derivative formula, pure-Python Bareiss; every digest line recomputed | C1–C9: own enumeration, own H, every `digest_primary` reproduced | C1: structure; C2: every `digest_primary` reproduced by an own evaluator |
| S2 | `s1s2.py`: flint and pure-Python Bareiss, must agree | `audit_certs.py`: explicit Eulerian formula, Fraction elimination | S2: integer Bareiss, all values equal | S2: all values equal |
| S1 (input on W1) | `s1s2.py`: truncated powers with `fmpq_mat` and Cox–de Boor with Fractions, must agree | — (`audit_certs.py` checks presence and sign) | S1: all values equal; triangular product; Cox–de Boor on a subset | S1: all values equal |

The second routes and `audit_certs.py` come from the certifier task (two sessions of it); `check_chain.py` comes from
an earlier session; the blind verifier was written by a different session, blind to the certifier's code, from
GLUING-AE and the definitions (`verify/README.md` §6). All of them ran under the same operator.

### 3.4 Remarks on the evidence

- **r = 14, secondary points.** `certs/cae_r14_t26.json` records no secondary-point data (`README.md` §2.3 and §6;
  `verify/README.md` §3, finding 1). The secondary points are a sanity check of H ≥ 0, not part of the gate. The
  blind verifier recomputed them anyway: 2,674,426 values, all > 0.
- **Runs before the restart.** The gates and replays of r = 13 and r = 14, and the ECT second route of r = 12, 13
  and 14, ran in the certifier's first session and were not re-run after the container restart (`README.md` §6). The
  blind verifier re-decided all of these inputs from the certificates (VERIFIED), and §8 reproduces every gate digest
  of r = 13 and r = 14.
- **r = 14, replay in two parts.** The replay ran as two processes over a partition of the 78 items (`README.md`
  §2.3). Check H3 (§8) re-reads both logs and confirms that the two item sets partition 0..77.
- **H^(10,17)_2.** The strict census of this item, which the strict route would need, is not used and nothing here
  depends on it. G\*(10,17) is not claimed.

## 4. Strict positivity of the contiguous minors

Fix (r,θ) among the five chains and 1 ≤ m ≤ r. For m = 1, D_1(n,k) = E(n,k) > 0 for 0 ≤ k ≤ n by L0; the argument
below also covers m = 1.

### 4.1 The range n ≥ θ−1

Let n ≥ θ−1 and 0 ≤ k ≤ n, and put p := n+2−θ ≥ 1.

1. **R1** (MS §2.4; ADDENDUM §4.1 step 1, unchanged):
   D_m(n,k) = ∏_{i<m}(n+i+1)! ∫_{s_0<…<s_{m−1}} K_{m,θ}(s) G_{p,k}(s) ds.
2. **The integrand is ≥ 0 at every ordered s** (ADDENDUM §4.1 step 2): K_{m,θ}(s) ≥ 0 by Theorem K^ae_r, and
   G_{p,k}(s) ≥ 0 by L4-PROOF Remark 6.4 (MS Lemma 3.1 for p = 1).
3. **The window** (ADDENDUM §4.1 step 3, unchanged): σ := min(k+1, θ) − 1/2 ∈ Σ_θ, s\* := s^σ, and
   h := k + 1/2 − σ is an integer with 0 ≤ h ≤ p−1 (h = 0 iff k ≤ θ−1).
4. **G at s\*** (ADDENDUM §4.1 step 4, unchanged): G_{p,k}(s\*) = det[μ_{h+j−l}]_{l,j<m} with μ_i = M_p(i+1/2) (MS
   (3.1)). This is μ_0^m > 0 if h = 0 (MS Lemma 3.2(i)) and > 0 by MS Lemma T if 1 ≤ h ≤ p−1.

Then either route finishes the proof.

**Route W1 (S1 required; ADDENDUM §4.1 steps 5–6 with step 5 re-justified).**
- 5′. **K at s\*.** σ ∈ Σ_θ and m ≤ r, so K_{m,θ}(s\*) is one of the r·θ values of S1(r,θ). It is an exact rational
  number > 0 (§4.2). For k ≥ θ it is also ∏_l M_{θ+l}(1/2) (MS §5.1).
- 6. **Continuity** (unchanged). θ ≥ 2, so K_{m,θ} is continuous (GLUING Lemma 2.1(iii)). Every argument
  k+1+j−s\*_l of G is a half-integer, near which M_p is a single polynomial (locally constant if p = 1), so G_{p,k} is
  continuous near s\*. s\* is strictly ordered. So there are a ball B around s\* inside the ordered chamber and c > 0
  with K·G > c on B. The integrand is ≥ 0 on the whole chamber (step 2), so the integral is ≥ c·vol(B) > 0.

**Route W2 (no S1; GLUING-AE Proposition 7.2).** Its hypotheses are K_{m,θ} ≥ 0 at every ordered s and G_ae(m,θ),
both given by Theorem K^ae_r (the latter through GLUING-AE Lemma 2.3).
- s\* ∈ Ω_{m,θ}, since 0 < σ < θ. G_{p,k} is continuous near s\* and G_{p,k}(s\*) > 0, and Ω_{m,θ} is open, so
  there is a ball B ∋ s\* with B ⊆ Ω_{m,θ} and G_{p,k} > 0 on B.
- By G_ae(m,θ), K_{m,θ} > 0 on B outside a null set, so K·G > 0 a.e. on B, and λ(B) > 0.
- The integrand is ≥ 0 on the whole ordered chamber, so the integral is > 0 (GLUING-AE M5).

So **D_m(n,k) > 0 for every n ≥ θ−1 and 0 ≤ k ≤ n**, by either route.

### 4.2 The range n ≤ θ−2 (S2), and S1

R1 does not apply when n ≤ θ−2. S2 is the exact computation of D_m(n,k) for every m ≤ r and 0 ≤ k ≤ n ≤ θ−2. S1 is
the exact computation of K_{m,θ}(s^σ) for every m ≤ r and σ ∈ Σ_θ. Every σ that the window produces lies in Σ_θ, and
every σ ∈ Σ_θ occurs (k = 0, …, θ−1), so S1 is exactly the set of values that route W1 needs.

| r | θ | S2: range | S2 values, all > 0 | S2 margin, θ−1 ≤ n ≤ θ+8 (not an input), all > 0 | S1 values (input on W1), all > 0 | certificate |
|---|---|---|---|---|---|---|
| 10 | 17 | m ≤ 10, n ≤ 15 | 1,360 | 2,150 values, 16 ≤ n ≤ 25 | 170 | `certs/s1s2_r10_t17.json` |
| 11 | 19 | m ≤ 11, n ≤ 17 | 1,881 | 2,585 values, 18 ≤ n ≤ 27 | 209 | `certs/s1s2_r11_t19.json` |
| 12 | 22 | m ≤ 12, n ≤ 20 | 2,772 | 3,180 values, 21 ≤ n ≤ 30 | 264 | `certs/s1s2_r12_t22.json` |
| 13 | 24 | m ≤ 13, n ≤ 22 | 3,588 | 3,705 values, 23 ≤ n ≤ 32 | 312 | `certs/s1s2_r13_t24.json` |
| 14 | 26 | m ≤ 14, n ≤ 24 | 4,550 | 4,270 values, 25 ≤ n ≤ 34 | 364 | `certs/s1s2_r14_t26.json` |

The S2 counts are r·θ(θ−1)/2 and the S1 counts r·θ. Each value was computed by `s1s2.py` by two routes that must
agree, by the blind verifier, and here (checks S2 and S1 of §8: every stored value recomputed by an own evaluator and
equal). At σ = θ−1/2 each S1 value equals ∏_l 2^{1−θ−l}/(θ+l−1)!. The certificates label S1 a "cross-check" (field
`kind`, and `pass_S1_crosscheck`), following GLUING-AE Proposition 7.2, that is, route W2. On route W1 the same
recorded values (`S1_values`, `S1_all_positive`) are a required input. The margin column is the certificate field
`S2_count_margin` (with `S2_margin_nmax` = θ+8), recomputed by check S2+.

### 4.3 Proposition B_r

**Proposition B_r.** For (r,θ) ∈ {(10,17), (11,19), (12,22), (13,24), (14,26)}: D_m(n,k) > 0 for every 1 ≤ m ≤ r
and every 0 ≤ k ≤ n.

*Proof.* §4.1 for n ≥ θ−1 (route W1 or W2) and §4.2 for n ≤ θ−2. ∎

## 5. From contiguous minors to all minors

ADDENDUM §5 is reused verbatim: the setting (any real L with L(n,k) = 0 for k > n and L(n,k) > 0 for 0 ≤ k ≤ n; E is
one by L0), C1 for any m, C2 for any m ≥ 2 (MS §6.2; GLUING Lemma 3.3), monotone replacement, **Lemma C3(r) for every
r ≥ 1** (induction on the order, then on d(α) with β consecutive, then on d(β), with the two tables of admissibility
and sign claims), and the Corollary (every minor of order ≤ r is ≥ 0, and > 0 iff admissible). Its proof ends "No step
uses a bound on m or r." Nothing in it refers to the kernel, to G\*, to Lemma S or to S1, so the a.e. route changes
nothing here. Here it is applied at r ∈ {10, …, 14}. Check "C3 bookkeeping" of §8 re-checks the claims of both tables
for m = 10..14, and "C2 identities" the identities with the claimed signs on E.

## 6. Proof of Theorems T_10 to T_14

Let (r,θ) ∈ {(10,17), (11,19), (12,22), (13,24), (14,26)}.

1. **Theorem K^ae_r** (§3). GLUING-AE Corollary 5.1 with the certified (A_μ) and (C_ae,μ) of the chain (r,θ) (§3.3),
   GLUING-AE Lemma 2.1 and GLUING Lemma 2.3 give K_{m,θ} ≥ 0 at every ordered point for every m ≤ r; GLUING-AE
   Lemma 2.3 gives G_ae(m,θ) for every m ≤ r.
2. **R1 and L4** (MS §2.4; L4-PROOF Remark 6.4; MS Lemma 3.1). For n ≥ θ−1, D_m(n,k) is ∏(n+i+1)! times the integral
   of a function that is ≥ 0 at every ordered point.
3. **Window and positivity near s\*** (§4.1): G_{p,k}(s\*) > 0 by MS (3.1) with Lemma 3.2(i) or Lemma T; then route
   W1 (S1 at s\*, continuity) or route W2 (GLUING-AE Proposition 7.2). D_m(n,k) > 0 for n ≥ θ−1, 0 ≤ k ≤ n, m ≤ r.
4. **S2** (§4.2). D_m(n,k) > 0 for 0 ≤ k ≤ n ≤ θ−2 and m ≤ r. With step 3 this is Proposition B_r.
5. **C3(r) and C1** (ADDENDUM §5), applied to L = E, which satisfies its hypotheses by L0. So every minor of E of order
   ≤ r is ≥ 0, and it is > 0 iff it is admissible. ∎

This is GLUING-AE Theorem 7.3 for the five chains, with its step 1 spelled out in both routes.

## 7. Dependencies of each theorem

**Common to T_10–T_14 (r-independent):**
- GLUING-AE (`fe475b76…11e5a`): M1–M4, Lemma 2.1, Lemmas 3.2–3.5, Lemmas 4.2–4.4, Theorem 4.1, Corollary 5.1.
  **Route W2 additionally:** Lemma 2.3 (S_ae), Proposition 7.2, M5.
- GLUING (`e14a5f2a…b3b9`): Lemma 2.1, Lemma 2.2(a)(b), Lemma 2.3, Lemma 3.1, Corollary 3.2, Lemma 3.3, §4.1,
  Lemmas 4.1, 4.4, 4.5, 4.6 (as used by GLUING-AE §4.1).
- ADDENDUM (`5276a8cb…128b`): §2 (general-r audit, as updated in §2.2 here), §4.1 steps 1–4 (and 6 on W1), §5 (C1–C3
  at general r).
- MS (`ad652fdc…711b`): L0–L3, R1, Lemma 3.1, (3.1), Lemma 3.2(i), Lemma T, C1–C3 (and §5.1 for the remark in step
  5′). Not used: Lemma V, Theorems A, A6 and B.
- L4-PROOF (`1b01e161…2b86`): the Theorem (L4-TN) and Remark 6.4.
- This addendum: the change analysis (§2), the ECT piece criterion with subdivision (§3.3), the two routes of §4.1.

**Not used:** GLUING Theorem 4.0 and Corollary 5.1 (strict route), Lemma S, Lemma H, Lemma V, the Hermite leaf census,
`../order7plus/leafc.c`, `../order7plus/verify/census.c`, the strict census of H^(10,17)_2, and Mao's Theorem 2.5 as
a citation.

**Order-dependent inputs.** Every file is in `certs/`; its sha256 is in §10. "Programs" lists the programs that
decided the input; it suffices that any one per cell is correct, together with CPython integer/Fraction arithmetic
(and FLINT 0.9.0 where flint is named).

| theorem | (A_μ), μ = 2..r | (C_ae,μ), μ = 3..r | S2(r,θ) | S1(r,θ): route W1 only | θ ≥ r+1 |
|---|---|---|---|---|---|
| T_10 | `ect_r10_t17.json` (9 items); `ectc.py`, `verify_ect.py`/`check_chain.py`, `verify/verify.py`; also `../order7plus/certs/chain_m10_a17_leafc.json` (9 ECT items, `ect.py` with Bernstein and Sturm), re-verified by `check_chain.py --ect-only` (`logs/r10_check_chain_ect_order7plus_cert.log`, `../order7plus/logs/check_chain_m10_a17_ect.log`) | `cae_r10_t17.json` (36 items, 16,786 cells); `cae.py`, `cae_replay.py`, `verify/verify.py`; also the exploratory gate of GLUING-AE §8 on the same chain (row "C (10,17)", `../gluing-ae/checks/ae_checks.py`), whose 16,786 recorded points `crosscheck.py` X3 re-evaluates with the certifier's evaluator (cells identical, all H > 0) | `s1s2_r10_t17.json` (1,360); `s1s2.py`, `audit_certs.py`, `verify/verify.py` | `s1s2_r10_t17.json` (170); `s1s2.py`, `verify/verify.py` | 17 ≥ 11 |
| T_11 | `ect_r11_t19.json` (10 items; one subdivided piece); `ectc.py`, `verify_ect.py`/`check_chain.py`, `verify/verify.py` | `cae_r11_t19.json` (45 items, 58,775 cells); `cae.py`, `cae_replay.py`, `verify/verify.py` | `s1s2_r11_t19.json` (1,881); as for T_10 | `s1s2_r11_t19.json` (209) | 19 ≥ 12 |
| T_12 | `ect_r12_t22.json` (11 items); as for T_11 | `cae_r12_t22.json` (55 items, 208,000 cells); as for T_11 | `s1s2_r12_t22.json` (2,772) | `s1s2_r12_t22.json` (264) | 22 ≥ 13 |
| T_13 | `ect_r13_t24.json` (12 items); as for T_11 | `cae_r13_t24.json` (66 items, 742,887 cells); as for T_11 (gate and replay from the first certifier session, §3.4) | `s1s2_r13_t24.json` (3,588) | `s1s2_r13_t24.json` (312) | 24 ≥ 14 |
| T_14 | `ect_r14_t26.json` (13 items); as for T_11 | `cae_r14_t26.json` (78 items, 2,674,426 cells, primary points only); `cae.py`, `cae_replay.py` (two parts), `verify/verify.py` | `s1s2_r14_t26.json` (4,550) | `s1s2_r14_t26.json` (364) | 26 ≥ 15 |

The logs of each run are `logs/{ect,verify_ect,cae,cae_replay,s1s2}_r{r}_t{θ}.log` and `logs/threshold_r{r}.log` (for
r = 14 the replay logs are `logs/cae_replay_r14_t26_part{0,1}of2.log`), `logs/audit_certs.log`, and
`verify/logs/verify_r{r}.txt`.

**Status of the two routes.** Route W1 needs S1 and avoids GLUING-AE Lemma 2.3, Proposition 7.2 and M5. Route W2
needs those three and avoids S1. Every input of both routes is certified for every r here, so T_r follows from
either. A defect in exactly one of {S1(r,θ)} and {GLUING-AE Lemma 2.3, Proposition 7.2} would leave T_r standing.

## 8. Checks made for this addendum

`addendum/assembly_checks.py` (log `addendum/logs/assembly_checks.log`) ends with `ASSEMBLY CHECKS: ALL PASS`:
85 checks, 0 failures, exit code 0, 1,356 s wall time on one process under `nice` and `ulimit -v 4000000`, with
python-flint 0.9.0 used as an exact determinant (Python 3.13.18). The log header records the script's sha256
(`e8987b04…7d3f7`, equal to §10). The script:
- uses exact integer and Fraction arithmetic only (flint `fmpz_mat.det` is exact); no sign is decided in floating
  point;
- imports nothing from this repository;
- was written without reading the code of the certifier (`*.py` here), of the blind verifier (`verify/verify.py`) or
  of `../order7plus/addendum/assembly_checks.py`. From the certifier side it uses only what the certificates state:
  field names, the point recipes and the digest line format;
- falls back to pure-Python Bareiss with `--no-flint` (then the gate replay is capped; see its docstring).

None of these checks is a proof step. They test that the evidence is what §§3–4 say it is, and they test the
assembled conclusion on a finite window.

| tag | what it checks | result |
|---|---|---|
| H0–H4 | GLUING-AE hash; all 105 rows of `SHA256SUMS` recomputed; for each r, the four certificates = `SHA256SUMS` = `certs/summary.json` (verdict `all_finite_inputs_of_theorem_7_3_certified`); the certifier's verdict lines; for r = 14, the two replay parts partition the 78 items; the blind verifier's log for each r: `verify.py` `543d4cf3…`, certificate hashes equal to the current files, 32 checks, 0 failed, VERIFIED | pass |
| H5 | `../order7plus/certs/chain_m10_a17_leafc.json` (`46579e6a…18eb`): its 9 ECT items are ECT(μ, 27−μ), μ = 2..10, all pass (Bernstein and Sturm), and on all 1,074 pieces they have the same degrees and Bernstein codes as `certs/ect_r10_t17.json`; the r = 10 `check_chain.py --ect-only` log says 9/9 and ALL ECT ITEMS VERIFIED | pass |
| P0–P3 | E(n,k) = descent count (n ≤ 7) = recurrence = explicit sum (n ≤ 60), E(n,n) = 1, E(n,k) > 0 iff 0 ≤ k ≤ n; L1 for N ≤ 45 (1,265 identities); truncated powers = Cox–de Boor at 980 exact points (q ≤ 41); derivative formula at 300 points | pass |
| A1 r | ECT certificate structure: item list ECT(μ, θ+r−μ), μ = 2..r; Wronskians k = 1..μ; pieces j = 0..b−1 once each; all flags; degree = k(b−1); codes well formed with the recorded leaf counts; interior knots recorded equal and > 0 | pass for r = 10..14 (54 / 65 / 77 / 90 / 104 Wronskians; 1,074 / 1,446 / 1,969 / 2,512 / 3,146 leaves) |
| A2 r | own Wronskian evaluator (truncated-power derivatives, leading principal minors): W_k > 0 at every interior knot, every piece midpoint and every split point | 1,020 / 1,380 / 1,892 / 2,422 / 3,042 knot values, 1,074 / 1,445 / 1,969 / 2,512 / 3,146 midpoint values and the split point 7/2 (r = 11): all > 0 |
| A3 r | every threshold witness W_k(x) < 0 recomputed: equal to the stored value | 6 / 7 / 9 / 10 / 11 witnesses, all equal and < 0 |
| C1 r | gate certificate structure: item list of Corollary 5.1, C(r−1,2) items; per item cells = ballot formula = own DP count = recorded positive values; 0 zero, 0 negative, no fallback, nothing unresolved | pass |
| C2 r | **own replay of the gate**: own cell enumeration, own evaluator (truncated powers, rows scaled by (q−1)!·64^{q−1}, flint determinant); every `digest_primary` reproduced, every H > 0 | every item of every chain: 16,786 / 58,775 / 208,000 / 742,887 / 2,674,426 cells (1 / 5 / 29 / 162 / 826 s); all digests equal |
| C3 r | secondary points (sanity, not an input): `digest_secondary` reproduced for r = 10, 11 (16,786 and 58,775 cells), all H > 0; r = 14 records none (confirmed); r = 12, 13 not replayed here | pass |
| S2 r | every required D_m(n,k) recomputed (own E): > 0 and equal to the certificate | 1,360 / 1,881 / 2,772 / 3,588 / 4,550 values |
| S1 r | **every S1 value recomputed** (own evaluator): > 0 and equal to the certificate; triangular product at σ = θ−1/2 | 170 / 209 / 264 / 312 / 364 values |
| S2+ r | margin θ−1 ≤ n ≤ θ+8 (overlaps the R1 range; not an input) | all > 0 |
| W window | σ ∈ Σ_θ, h integer, 0 ≤ h ≤ p−1, h = 0 iff k ≤ θ−1, 0 < σ < θ, for θ−1 ≤ n ≤ θ+300, all five θ | 259,871 pairs (n,k), pass |
| G window | G_{p,k}(s^σ) = det[μ_{h+j−l}] > 0 for m ≤ r, θ−1 ≤ n ≤ θ+21, 0 ≤ k ≤ n, all five chains; (3.1) directly in a sample | 45,517 cases (3,864 distinct (m,p,h)), all > 0; (3.1) in 30 cases |
| T | Lemma T for m ≤ 14, p ≤ 30, 0 ≤ h ≤ p−1; = 0 at h = −1 and h = p (controls) | 7,350 determinants, pass |
| L4 | random collocation determinants det[M_p(y_l − j_r)] (m = 10..14) and G_{p,k} at random ordered points (m ≤ 14): none < 0 | 260 values, none < 0 (113 > 0) |
| K Omega° | K_{m,θ} > 0 at random exact points of Ω°_{m,θ}, m ≤ r, all five chains (generic points; sanity of G_ae, not of any fixed point); the identity K_{m,a}(s,t) = M_{a+m−1}(t)·K_{m−1,a}(s) for t ∈ (a+m−2, a+m−1) used in GLUING-AE Lemma 2.3, exactly | 360 points, all > 0; identity in 330 cases |
| C2 identities | random Step-1/Step-2 instances of ADDENDUM §5 on E, m = 10..14, indices ≤ 40: the three-term identity exact, every factor of the claimed sign | 200 instances, pass |
| C3 bookkeeping | m = 10..14, every admissible pair of m-subsets of {0..m+2}: every admissibility and dispersion claim of the two tables of ADDENDUM §5 | 935,068 induction steps and 50 base cases, pass |
| V1, V0 | census code validated: for orders ρ = 1..7 with indices ≤ ρ+4, every census value equals a direct integer Bareiss determinant, and the census admissibility test equals b_s ≤ a_s (923,701 minors); controls at order 6: a lower-left entry replaced by ±10^40 yields 5,292 negative admissible minors, an entry put above the diagonal yields 30,492 nonzero inadmissible minors (the census can fail) | pass |
| **C3 census r** | **every r×r minor of (E(a,b))_{0≤a,b≤r+4}, exactly**: admissible ones > 0, all others = 0 | see below |
| V2 r | 1,500 uniform and 1,500 admissible-by-construction sampled pairs per r; after removing duplicates 2,992 / 2,996 / 2,997 / 2,999 / 2,997 census values (1,893 / 1,852 / 1,862 / 1,851 / 1,825 admissible), each equal to a direct integer Bareiss and a direct flint determinant | pass |
| V3 r=10 | the r = 10 census redone by direct flint determinants of all 9,018,009 minors, with admissibility tested directly as b_s ≤ a_s: same counts | pass (127 s) |

**The exhaustive census.** For each r, every pair of r-subsets α, β of {0, …, r+4} is enumerated, C(r+5, 5)² pairs.
The value det E[α, β] is computed exactly through Jacobi's complementary-minor identity from the exact integer inverse
of the unitriangular matrix (E(a,b))_{0≤a,b≤r+4}: det E[α,β] = (−1)^{Σα+Σβ} det E^{−1}[β^c, α^c], a 5×5 minor
computed by exact Laplace dynamic programming. Admissibility β ≤ α (elementwise) is tested as β^c ≥ α^c
(elementwise), which is equivalent by prefix counts. The method is validated exhaustively at orders 1–7 (V1),
by sampled direct determinants at every r (V2), and at r = 10 by a complete direct census (V3).

| r | window | minors C(r+5,5)² | admissible: all > 0 | inadmissible: all = 0 | violations | time |
|---|---|---|---|---|---|---|
| 10 | {0, …, 14} | 9,018,009 | 2,186,184 | 6,831,825 | 0 | 6 s (direct, V3: 127 s, same counts) |
| 11 | {0, …, 15} | 19,079,424 | 4,504,864 | 14,574,560 | 0 | 12 s |
| 12 | {0, …, 16} | 38,291,344 | 8,836,464 | 29,454,880 | 0 | 23 s |
| 13 | {0, …, 17} | 73,410,624 | 16,604,784 | 56,805,840 | 0 | 42 s |
| 14 | {0, …, 18} | 135,210,384 | 30,046,752 | 105,163,632 | 0 | 76 s |

Each row sums correctly (admissible + inadmissible = C(r+5,5)²). On this window the census confirms the conclusion of
T_r at order exactly r; minors of order < r on the same window were covered at orders 1–7 by V1, and for orders
8 to r−1 they are not enumerated here.

## 9. Status boundary

- **Review.** Nothing here has been reviewed by a different GitHub owner. All the evidence cited ran under one
  operator: MS, L4-PROOF and their referees; GLUING and its referees; GLUING-AE and its two referee reports; ADDENDUM
  and its referee; the certifier (two sessions); the blind verifier; and this assembly. This addendum itself has not
  been reviewed. Its new parts are the change analysis (§2), the subdivision form of the ECT piece criterion (§3.3),
  the two routes of §4.1 and their dependency split (§7), and `addendum/assembly_checks.py`.
- **GLUING-AE's status.** Its first line still says "unreviewed draft". The two referee reports on its exact hash are
  "correct" and "minor"; their defects are unrepaired and are wording, plus one incomplete hypothesis line (r1-2 D1,
  Lemma 4.4) that does not affect Theorem 4.1. T_10–T_14 stand or fall with GLUING-AE Theorem 4.1 and Corollary 5.1;
  route W2 also with its Lemma 2.3 and Proposition 7.2.
- **Formalisation.** There is no Lean formalisation of any statement here.
- **Computer input.** All arithmetic in every certificate, verifier and check is exact. The proof needs, for each r,
  that the certificates of the chain (r, θ_r) are correct (§7). Each input class was decided by the certifier (S1 by
  two internal routes of `s1s2.py`; every other class also by a second program of the certifier task) and by the
  blind verifier. §8 reproduces S1, S2 and every gate digest in full, and the ECT items only in part (values at knots,
  midpoints and split points; the Bernstein leaves are not recomputed here).
- **What is claimed.** T_10, T_11, T_12, T_13 and T_14, as unverified candidates, conditional on the correctness of the
  cited proofs (GLUING-AE, GLUING, ADDENDUM §§2, 4, 5, MS, L4-PROOF) and of the computations.
- **What is not claimed.** Any order r ≥ 15 (`README.md` §6: not attempted; only θ(15) ≥ 26 is known); the full
  Conjecture 2.12; G\*(m,θ) or any pointwise strict statement about K_{m,θ} on Ω° for r ≥ 10; strict (C_μ) at any
  chain here; necessity of (C_ae); the cell-count formula as a proof step (it is used only as a consistency check).
- **The census of §8** is a finite sanity check of the conclusion on the window {0, …, r+4}. It is not a proof of T_r.
- **Git.** Nothing was committed or pushed by this step. The repository HEAD at the time was
  `65d6d09b1eb72f85f2204a7af449a8671975fe37`. This file, `addendum/`, `verify/README.md`, `verify/logs/`,
  `verify/manifest.json` and `verify/run_resumable.sh` are untracked, and `verify/verify.py` and `verify/VERIFIER.md`
  are modified relative to HEAD; these files are pinned only by the hashes below. The repository `.gitignore` excludes
  `*.log`: the certifier's `logs/*.log` (rows of `SHA256SUMS`) are not tracked, and
  `addendum/logs/assembly_checks.log` needs `git add -f`.

**Reproduction** (from this directory):

    nice python3 -I -B addendum/assembly_checks.py > SCRATCH/assembly_checks.log 2>&1   # about 23 min, one process
    sha256sum -c addendum/SHA256SUMS

Redirect the log to a scratch path so that the hashed log is not overwritten. The heavy runs of the inputs are
`run_all.sh` (`README.md` §8) and `verify/run_resumable.sh` (`verify/README.md` §5).

**Compute used for this addendum:** development runs of `assembly_checks.py` (quick mode and single sections, each a
few minutes at most), one full run (23 min), `sha256sum`, and small JSON inspections; at most one process at a time, under `nice`, beside
the operator's background census. No background process remains. No network use.

## 10. SHA-256 of the files this addendum depends on

`addendum/SHA256SUMS` holds the rows below in `sha256sum` format, plus this file; run `sha256sum -c
addendum/SHA256SUMS` from this directory. Paths are relative to `order10plus/`.

| file | sha256 | role |
|---|---|---|
| **outside order10plus/** |  |  |
| `../gluing-ae/GLUING-AE.md` | `fe475b76d66e39a76bb748d4e139fabbb011ab75a0998004df091007d5e11e5a` | a.e. gluing theorem: Thm 4.1, Cor 5.1, Lemmas 2.1, 2.3, 3.2-3.5, 4.2-4.4, Prop 7.2, M1-M5 |
| `../gluing-ae/review-r1-1/REPORT.md` | `ea1d9f930150d1d2ff28817aeec1d6f427275d0c34af77728db9e0a6d0699480` | referee report on GLUING-AE (lens 1): correct |
| `../gluing-ae/review-r1-2/REPORT.md` | `f0a6b8d8d623158c32bc40fe4015abdaaadff8de024c29ad2647b0e685955f52` | referee report on GLUING-AE (lens 2): minor |
| `../gluing/GLUING.md` | `e14a5f2a931165c6a4796d4a52f471495572ecad288bf89300eb1c48d032b3b9` | strict gluing paper: lemmas used by GLUING-AE |
| `../gluing/review2/REPORT.md` | `317755d85ef98cbaf75468776f4cdd1cc98d09ef99a868cd8d94bfe16544dafc` | review of GLUING: correct |
| `../order7plus/ADDENDUM.md` | `5276a8cb83244f4e772a5365ea1f3422898aaf9e62cf92fd55dfe5244d02128b` | general-r assembly (§§2–6 used) |
| `../order7plus/STATEMENT.md` | `ba7c433dc7ce067ec266aa4f910add08456031ecba239afc2d17fcc480e57910` | exact statement template |
| `../order7plus/REVIEW-STATUS.md` | `82e163e08986b0756d63367b33f95badf94e3267a78c705d2bebc5cf959ce07d` | review status of ADDENDUM |
| `../order7plus/referee/REPORT.md` | `f79a514416548c2c421d564aa7ae4cfca3daddb2f64b4fe496f86195040680c3` | referee report on ADDENDUM: pass |
| `../order7plus/README.md` | `8dd188a4530e9f1441fa297e5c9869a4bc84ec77b124bb22214f9e8c13ed7cc8` | order7plus overview |
| `../order7plus/certs/chain_m10_a17_leafc.json` | `46579e6a9fe94f401780476e01c836376c6c6f61772382ba8ccbeaec904a18eb` | second ECT certificate for chain (10,17) (check H5) |
| `../order7plus/check_chain.py` | `5434ee0c13a64fe5f5dc00c8db13550b43794a7ede90d7599c01f70da7fba372` | second-route ECT checker |
| `../order7plus/logs/check_chain_m10_a17_ect.log` | `a8b5a2825233cf011a59bcfc8eefa429529900bc486349c5794ff8309dd05dd3` | check_chain.py --ect-only on chain (10,17) |
| `../order5/order-kernel/MANUSCRIPT.md` | `ad652fdc3ade1e36be56c47a6134b8ad6bd8ccdd2153585ae822634663cc711b` | MS: L0-L3, R1, Lemma 3.1, (3.1), Lemma 3.2(i), Lemma T, C1-C3 |
| `../order5/order-kernel/supplement/L4-PROOF.md` | `1b01e161d911935d7399b53fb4d211041190b7704dee9d144950fe62bc8f2b86` | L4-TN and Remark 6.4 |
| `../order5/order-kernel/referee3/round2/REPORT.md` | `092c794781b07c21de9cbd3339d85eda18c5e2915a314a3a4ff92e0e55b309ac` | review of MS and L4-PROOF: pass |
| `../order5/order-kernel/literature/primary-quotes.md` | `f6969e72ca093d1f2431fb5ce3b5d742fa9e613e1a25e1ebe4cf10b115bd024b` | pinned Brenti and Mao quotations |
| **order10plus/ top level** |  |  |
| `CERTIFIER-RESULT.md` | `8447c32dd5603453b351d1221ee1115165dc5b70315cc7fd0354c290b4eeeb83` | certifier return |
| `SHA256SUMS` | `492971a140a4a6da5f0d41358c11bf22cf51cf8a530839fb1d242bcf056b77e8` | certifier manifest (105 rows, all listed below) |
| **order10plus/ SHA256SUMS rows (recomputed, all equal)** |  |  |
| `README.md` | `8937fcf5d67a45c31eb934e113b395ab491db3c5fb6ae557cd72108a2a34ea7f` | certifier report for r = 7..14 |
| `audit_certs.py` | `a1afd7c24118ae1623b48fbe4c28c3fbeb13b559bb75e45c7e3933cd2a6afa38` | certifier program |
| `bsp.py` | `e8b318af08843420ca687d86ab6153ecd39094526523d0d9292d4d15cce3b03a` | certifier program |
| `cae.py` | `03ebc6aaa5e0e1fbf15e5f68152720fc4665e6427c2fae0fea80aaeaeb1e98f6` | certifier program |
| `cae_replay.py` | `3aab39e4b5be9c5a9c873c605206ca185c3c5137d24c050878532144bd23641e` | certifier program |
| `certs/cae_r10_t17.json` | `7dcb9532b268037f87c2c75d11b7d28e6359d89653cd6759ed63c402186162a9` | (C_ae,mu) gate r = 10 |
| `certs/cae_r11_t19.json` | `dfaa7c805f30d383e2b9f0010f3f6003c5c61b7184e7e775d027277add6f193e` | (C_ae,mu) gate r = 11 |
| `certs/cae_r12_t22.json` | `4f3a5c2f3d7c17533bd79bbefa6c7d9dbb1ee246293574f9d95c3faff4461563` | (C_ae,mu) gate r = 12 |
| `certs/cae_r13_t24.json` | `f0f9f5404b40a51091569628846d4e7bf209b649b67d10a718ff3ac6832d826d` | (C_ae,mu) gate r = 13 |
| `certs/cae_r14_t26.json` | `24eca8bac78928ef0a43121fe86779c318c3f68aad03fd6a8bd1e5bf9dd321d3` | (C_ae,mu) gate r = 14 |
| `certs/cae_r7_t11.json` | `c37e903303775dcd80a2e7b6d7727cd91a1e63b99ed9bd42fc5a32cff98dc996` | chain r = 7 (not used here) |
| `certs/cae_r8_t13.json` | `caddc54ad1604b5b82f8d44fc058efece72623698d778fb112eb2f66158aaad2` | chain r = 8 (not used here) |
| `certs/cae_r9_t15.json` | `c6c88d599c1b9988c585acfe9e82b89ce6ccb52624e035dc0e628a5b3b2fecca` | chain r = 9 (not used here) |
| `certs/controls.json` | `df7a667f11540333e73f4f76aaa4bc327894101e1819017b29c6b14c5131e3a7` | controls (not an input) |
| `certs/ect_r10_t17.json` | `096b31fd3ba3727ac85d31b3426645c3f7cf06bd544a286ca1cb55abc0122185` | (A_mu) r = 10 |
| `certs/ect_r11_t19.json` | `8d9149b0ee44608c240d07c00741fafb7cbe392f6cc80d3ce5260038a0e0509f` | (A_mu) r = 11 |
| `certs/ect_r12_t22.json` | `e36fb966ffbf26112cc841f743bfa25fc56d2f9b5dd09e3c5d06924c34642f4c` | (A_mu) r = 12 |
| `certs/ect_r13_t24.json` | `b09823067ed980b1f4d6b934c33b581ca7ef73db5fb6915c738b8cec891789ae` | (A_mu) r = 13 |
| `certs/ect_r14_t26.json` | `f489e0a3a4ae5e66a699da53aab1375066aba5d18249d34a2944f89dc2c8c045` | (A_mu) r = 14 |
| `certs/ect_r7_t11.json` | `86175061ed00e29215fc14ed9e29472bdf95b592d0d36fbc8106238b3bc8a8e8` | chain r = 7 (not used here) |
| `certs/ect_r8_t13.json` | `e9c39dc5352be907b1d3fc975c9456f572b246b1735f1bfb9f7f7e1f19bbd9cc` | chain r = 8 (not used here) |
| `certs/ect_r9_t15.json` | `7710e6fa026fe5cc636df18da6ef8b2663e984a4019aa8f393fe0ad05f2b1cd0` | chain r = 9 (not used here) |
| `certs/s1s2_r10_t17.json` | `e28e9e46c7ec48a087955cbebcf9edaeb6f1183d5d1fd40760892a3506a48fd5` | S2 and S1 r = 10 |
| `certs/s1s2_r11_t19.json` | `99284c986b92b170c1b9c78a5f84f3c4021a869d8e1b52c71ec448e9577f4307` | S2 and S1 r = 11 |
| `certs/s1s2_r12_t22.json` | `f0868adc5e555cb2bc73eb17d3f6c6ee94a062fc949c91ecf0995a9d6156b70b` | S2 and S1 r = 12 |
| `certs/s1s2_r13_t24.json` | `7c2ab2795fd5b8f9fcba9e74e0268b630ed279b6a71bbae0b779ff77ef72d3b0` | S2 and S1 r = 13 |
| `certs/s1s2_r14_t26.json` | `d193d6a0cf1a5737989bfe4131e600721179f68e2ca708839c1fe5e10f034947` | S2 and S1 r = 14 |
| `certs/s1s2_r7_t11.json` | `af41946963fd739d6787a057f72e9179d622cbcf8ee5d04ac9281e831d063351` | chain r = 7 (not used here) |
| `certs/s1s2_r8_t13.json` | `460032c08ff2534a66287f3c7e8411a22eeee646522a0a3f4ccf83c1d0a10436` | chain r = 8 (not used here) |
| `certs/s1s2_r9_t15.json` | `853202e9c9e35fcdc709c67a00a96291354dc61489477070e93c45e680433a92` | chain r = 9 (not used here) |
| `certs/summary.json` | `03e8ee150eb40002be1102412d44757c82e1075aa8d7447ed2242980a6ab0f9f` | summary of certificates |
| `certs/threshold_r10.json` | `11b8f46fdb59d2cc053b06348c95231b144350241fa074c3f2367a3c92a9bfc9` | choice of theta r = 10 |
| `certs/threshold_r11.json` | `59c07eaa171f2d492ce538757f4a1e7c4812f5df97ae080f465ec375632aceeb` | choice of theta r = 11 |
| `certs/threshold_r12.json` | `ffe71b5fa6fe6d6335ec430906231f41aa7903c822d0e0ce7f239b30b59d444b` | choice of theta r = 12 |
| `certs/threshold_r13.json` | `bc116e203837919a54815e4624334b73deb34dc02661cedd7885b4cfff8c0a75` | choice of theta r = 13 |
| `certs/threshold_r14.json` | `8575317bb8fd73a1022ad5d25f1d542d9851896903837f9014770f928c9a6aa4` | choice of theta r = 14 |
| `certs/threshold_r7.json` | `14b66808326815a25635832c5b864cbb94589cb349949dc4f60935a2f64f3e4a` | chain r = 7 (not used here) |
| `certs/threshold_r8.json` | `52877dab680449fb924ed8af56ef357f99abe589c02f8ac020637b6bc80f0cfa` | chain r = 8 (not used here) |
| `certs/threshold_r9.json` | `fec1c31e32f3c1dcfadaa2ed61355f68de9ac04d9915faa5729dac30232e5ab7` | chain r = 9 (not used here) |
| `chain_ect.py` | `cd677c12bae426c67b2081234636c2307debeb14530c99038c952c254c221b67` | certifier program |
| `controls.py` | `0ad6b235db6f02f2b36751261157a9ac1dddf7805e970da8ce1d47c26bb8ae50` | certifier program |
| `crosscheck.py` | `022bb9ead384277c5dd1255f5cc356a1a8ee1d3af91e737f0d4fe88f6ea2bc03` | certifier program |
| `ectc.py` | `b5b11df0a5db2bd257885d460d36fcfd2e6ffac3716e80baed35ec4919f630c7` | certifier program |
| `logs/audit_certs.log` | `62d304d5a2ade9ea923b8d6a0d6524e903a188dfa475cf864497f34875932546` | log |
| `logs/cae_r10_t17.log` | `69a290d6ae86effda570b3cb1108da8ecb1c037520c55b393ed0ddb88406bca6` | log |
| `logs/cae_r11_t19.log` | `93f5fb366394dbae85cafb574111891f2057d9ff60be792c6e2424d75250a603` | log |
| `logs/cae_r12_t22.log` | `6a983a8979f1cc0bf144cb76fa669502e29bf92045f79c80211be1932672eca2` | log |
| `logs/cae_r13_t24.log` | `5724cee0218d4a8ac2f1dbd8f3669a67ae44ae9abcc4d1cfe1c76b54ccde676f` | log |
| `logs/cae_r14_t26.log` | `5a44ffab66072d7eed88961a033e25f8f280727f7fd8801fcf950517c6536c95` | log |
| `logs/cae_r7_t11.log` | `f970157cc334e370848b07a893c273ac945e98027e5901a77a48ae60238402ea` | log, r = 7 (not used here) |
| `logs/cae_r8_t13.log` | `1e791b8379e92a7a754e85e99d0685f7810288048b39d3c2467d017f92b124e3` | log, r = 8 (not used here) |
| `logs/cae_r9_t15.log` | `0ddb59a1a5a5bdf2a6064cb11f6801f3efe8e006ddae94a68a1e710add49277d` | log, r = 9 (not used here) |
| `logs/cae_replay_r10_t17.log` | `296976e1377d8e7f266ebf70b64e46c718ec185d8be17faf754ed9b9e3330656` | log |
| `logs/cae_replay_r11_t19.log` | `6682436a6618a7cc6b15eeec646f0fe64412ffb8a57b3228084a03cce18332d9` | log |
| `logs/cae_replay_r12_t22.log` | `01b74837df7c518bfdee95bcde3192a487f9583930c043eecb3ef0edfc33c735` | log |
| `logs/cae_replay_r13_t24.log` | `7cd033bcb772f063cf7464733a85218e1b5250d936ef7066c699b49cecad397d` | log |
| `logs/cae_replay_r14_t26_part0of2.log` | `6110525286820a23af7e4728401ad8e84cf08d5cdc25f9c5f05e9d76ae7067fa` | log |
| `logs/cae_replay_r14_t26_part1of2.log` | `ac231d35e0db84204875cf02f09e784c8418e8cde31cad9115635329b85e7677` | log |
| `logs/cae_replay_r7_t11.log` | `77acde1bb5880d81f973b978a6eef86d9044b631adbb820fbd99fe6b4b82c5f8` | log, r = 7 (not used here) |
| `logs/cae_replay_r8_t13.log` | `3c823fbdd773f4cc91185c3a7b887829941b05eebbd39ffd8e03cee8662ab62b` | log, r = 8 (not used here) |
| `logs/cae_replay_r9_t15.log` | `b75e4e5fe05a2d7226ec2fc0aacf4a01a53b3d90dbd04e826ae9d617d32daf8f` | log, r = 9 (not used here) |
| `logs/controls.log` | `df73124e9e10e0e6c2566eff1865844bdde51ea243a39e824e2d94b1960aa037` | log |
| `logs/crosscheck.log` | `5164183056eefb1ce88a784aed4947cfbe011441fd7b0e81d697155b1ba775d8` | log |
| `logs/ect_r10_t17.log` | `7fa495eb4ccecbe62fb0a6e2b962328e1af23e5db02cf7f2fcd5f820ac5a85c1` | log |
| `logs/ect_r11_t19.log` | `8dcac87a73b584bb02c88526753dd556a8427bf384e695ae274e47ee576327fe` | log |
| `logs/ect_r12_t22.log` | `e1d31ec44fb76f0c77bca973ced4fd01feb8e2b18f8b6befdc297bbcc8674884` | log |
| `logs/ect_r13_t24.log` | `af6f33c065e96f6b47dcc54cf8a8c074584c6bcd9fdb329d0b1312fe94063c3b` | log |
| `logs/ect_r14_t26.log` | `1aa100a8e4c7d5a19abf5316206d37285bc01c0314dd0f4d4d9758e4acafced6` | log |
| `logs/ect_r7_t11.log` | `071e722f5e9826758e454d615eb8594f6d4be8895169a682ad869d4a3b685974` | log, r = 7 (not used here) |
| `logs/ect_r8_t13.log` | `99d436615b687236ba89535e7db394648e71bff69da7bc521ebef11423d1a93a` | log, r = 8 (not used here) |
| `logs/ect_r9_t15.log` | `237513aee041c65a1aa3690b9ea5bfdc3c14947b0c178db8efab3a17f57bedca` | log, r = 9 (not used here) |
| `logs/r10_check_chain_ect_order7plus_cert.log` | `03af38e911ef383defa814c090407a38c47b3356aabc7a6be7d1d7ccda6a6643` | log |
| `logs/s1s2_r10_t17.log` | `b20c452769e219d3242dcd43b171c56dc73e14ad31b4c43082e185f33a798b5b` | log |
| `logs/s1s2_r11_t19.log` | `e9cbe0d10ecfea66c922c641d92063bf0da9bbdae166efaa25495d33a5225e3a` | log |
| `logs/s1s2_r12_t22.log` | `4e5e1de28bd770bcc514c77dfbd0b5f82f267570597ade0e02acac78bf5eaec2` | log |
| `logs/s1s2_r13_t24.log` | `c0b5c32ef5c6ec04986581fd2093e352e9776da0a1753f93c5a36c156cc41b95` | log |
| `logs/s1s2_r14_t26.log` | `cb96b08363317d803d6adb2f0bef66ed00770d27464cdec0ca6f6b57142ce5e1` | log |
| `logs/s1s2_r7_t11.log` | `4f90388459436cf1911b7d5ebd6eb2162878fb27f3230f72db3544b002f042ef` | log, r = 7 (not used here) |
| `logs/s1s2_r8_t13.log` | `21c3faf40d75e2eee35ad20b1a20a0520ad09c7c792b6adfeb2208644f3ed648` | log, r = 8 (not used here) |
| `logs/s1s2_r9_t15.log` | `c380cc2ca6c377fa4040522e2601fab7310b93e735c0180411bdbb3a80c56ce5` | log, r = 9 (not used here) |
| `logs/sanity_minors.log` | `df16a7a23909d8d0a6a11b1799efc7f507271fe049f6de95e413ac1747a98355` | log |
| `logs/summarize.log` | `5c8506381172aca971491d1c8d53597843a70fc75687a8409aaf87fab34b49a5` | log |
| `logs/threshold_r10.log` | `f74902a22a003f7c4d131e261b5d4b69deba5ce45753b458ea6f7d45119f6b0f` | log |
| `logs/threshold_r11.log` | `90aff4bdce7973256f0cac6d465baaa7a18920c162a9e2b9222f423cd901b6d9` | log |
| `logs/threshold_r12.log` | `c4776ee4789a216f34a280a73e39d5bd60851ed60528a251409e8a63c43203ea` | log |
| `logs/threshold_r13.log` | `9ddf2dffebcc1fe784d36f1fbe2bc19b666ae32c428eb91d345ac2abf5989139` | log |
| `logs/threshold_r14.log` | `ccef7d09f44a5c7f71d1c3374dc1a3e8f63fe0e28b7ae97d6781ef9e66c74cbc` | log |
| `logs/threshold_r7.log` | `136e260522d5a6f4199c0b5a1868ccbab73c03e7c9b52ad78876a9ea070f9fd3` | log, r = 7 (not used here) |
| `logs/threshold_r8.log` | `c68791a48e7b9bd0f56736423a2344a6d4109e23a979ed1ee0e940a9fd0bcd85` | log, r = 8 (not used here) |
| `logs/threshold_r9.log` | `b909664d6c6565bfa0eccb304d406f1d97a59f369d8adc94d05802b734919bfc` | log, r = 9 (not used here) |
| `logs/verify_ect_r10_t17.log` | `2766bf7fe64efe40f236b1f969732a6b53b29b984af5d05146687f7d5cf76e62` | log |
| `logs/verify_ect_r11_t19.log` | `8dd784e7da4e0653dc515e3e8a1f3050490632e288b1e0b21ad1f9ee47ae2371` | log |
| `logs/verify_ect_r12_t22.log` | `2c471cfc5db5cc6354af136b35278546d211f8bfda37858b7f8864a27eb2b2e2` | log |
| `logs/verify_ect_r13_t24.log` | `2f65e79385ca434fd00da940923f59f593b10ee62e307eaaf877cd5a5784c14c` | log |
| `logs/verify_ect_r14_t26.log` | `e9249da89e12768dc2a96a4ed3437843b6c16674bf1e6346400cc22242ef6365` | log |
| `logs/verify_ect_r7_t11.log` | `5d46540862a1c270d2ae6dc6aeeeee1bc55b816402a878c64a4aae68568d9fc5` | log, r = 7 (not used here) |
| `logs/verify_ect_r8_t13.log` | `5e162f60a69dfcbb6c98a8bfd1262360c40d70caa81f9721bec923fb2ab530ba` | log, r = 8 (not used here) |
| `logs/verify_ect_r9_t15.log` | `288cceccfa006a63b1c4fbfff3ac9db9913853eab4b5e11014fb520d3b3ccac9` | log, r = 9 (not used here) |
| `run_all.sh` | `e5ca9242a4a1b44a6ed197f5a2245db1ff5a20a85f0c8a96214b574a9774da3f` | certifier program |
| `run_chain.sh` | `b86969dd67c8450680580f532233e55d35ee05675d6536911573a13ab3077b7b` | certifier program |
| `s1s2.py` | `d4d8af010118bd2c881234d2658bef628c0bab4e5553430846d3456e7353880a` | certifier program |
| `sanity_minors.py` | `6ca64b1c70bbdf592c4972b7438e51e0392151fe2f7952bf56a0b778d2da3040` | certifier program |
| `summarize.py` | `4c6de9d5c4b1c75cd556231c8498974f4c0ac3c25f312f68d38046abf41fa19f` | certifier program |
| `threshold.py` | `07f8b4f6e932a1e93acf0ef410eae43369d5060f876874ed4bfcf2be5b567fbe` | certifier program |
| `verify_ect.py` | `8bf64f0c98201ef7016977818cd654969701280c6c79361bde42ac9d707581ad` | certifier program |
| **order10plus/verify/** |  |  |
| `verify/README.md` | `d047fa0bdda558686bcd4df04d5a24f69499acc2ef551bff55b06d821b217c78` | blind verifier report: VERIFIED |
| `verify/VERIFIER.md` | `81c9c09183202a26a922781a96111467e38673a3f9245c9f1cf8dd43188830cf` | blind verifier specification |
| `verify/verify.py` | `543d4cf3011e74031009378bf9e2858e3e4d6bf1b8957277c9d519fe901ef129` | blind verifier program |
| `verify/manifest.json` | `f2f87290a8279883445a0e7c134a2971769e3673de45a320f0f787715b9bf86c` | verifier manifest |
| `verify/run_resumable.sh` | `71dfee49c516e62285e9181f793abac820faf92da15a5860190bc6ba3af967e0` | verifier runner |
| `verify/verify_run_first.txt` | `f4b13f8efe033fb07c3d80fbfef8cb317669426272c1f7f03b3f7baeb2947cef` | verifier run record (first) |
| `verify/verify_run.txt` | `300e5657a90a7c7a57dfe50af9cfaeccd445d21fce482a97a440ffb77d763360` | verifier run record |
| `verify/logs/laneA.txt` | `0a5c1c88c0a9cb473a3ab3b59e4791b463346423e23585b39e042f4cf6e5b3aa` | verifier lane A (r = 14) |
| `verify/logs/laneB.txt` | `97834433c06eb9a979a13be884483f6a4c38bdf09a62fba3308479a0645bdd65` | verifier lane B (r = 10..13) |
| `verify/logs/verify_r10.txt` | `8fb9e6354d5a7f31dd4b083d6b8360290eec69b71462f1853977903edc553995` | verifier log r = 10: VERIFIED, 32 checks, 0 failed |
| `verify/logs/verify_r11.txt` | `8d9da433ed6cf844c8a51828bdf98659d5792f21b702dd96c68f1fa8f1b7ce2e` | verifier log r = 11: VERIFIED, 32 checks, 0 failed |
| `verify/logs/verify_r12.txt` | `2b9d1172c41af1d636512dab65c2fbcb2f9e430597a041c3fc64ad614c584934` | verifier log r = 12: VERIFIED, 32 checks, 0 failed |
| `verify/logs/verify_r13.txt` | `d72070fca920dddb7752113cd85b76dccb84dfbb8a6506a5f3377aa2e335f1ba` | verifier log r = 13: VERIFIED, 32 checks, 0 failed |
| `verify/logs/verify_r14.txt` | `877ba24442fafcd06fb62697b0ce4918c0f712554779de8556d9bf4679438f27` | verifier log r = 14: VERIFIED, 32 checks, 0 failed |
| **order10plus/addendum/** |  |  |
| `addendum/assembly_checks.py` | `e8987b04da6eee933c43aa775da37fb8a629c155be1626ec2118285387c7d3f7` | assembly sanity checks (this step) |
| `addendum/logs/assembly_checks.log` | `dbcb6010322145ec58621ae0cf379fa28f51464bcd2dd366f3af4e477b48272c` | its full run log |

The table has 140 files: 17 outside `order10plus/`, 2 at its top level, the 105 rows of `SHA256SUMS` (each recomputed
and equal, `README.md` among them; the rows for r = 7, 8, 9 and the controls are listed because `SHA256SUMS` pins them, and are not inputs of
T_10–T_14), 14 in `verify/` and 2 in `addendum/`. Not inputs: `verify/logs/superseded_4b038960/` (the logs of a
superseded verifier version, `verify/README.md` §4) and `../order7plus/addendum/assembly_checks.py` (named in §8
only). The hash of this file is in `addendum/SHA256SUMS` (a file cannot contain its own hash).
