Status: unverified candidate, computer-assisted, no Lean formalisation, not reviewed by a different GitHub owner.

# Orders 7, 8 and 9 of Brenti's Conjecture 2.12: assembly of the proof through the gluing chain

Directory: `order7plus/`. Every path below is relative to this directory. Date: 2026-12-15.

This addendum states, for r = 7, 8 and 9, the theorem "every minor of order ≤ r of E is ≥ 0, and it
is > 0 iff it is admissible". It then assembles the proof. It adds no new certificate.

- The kernel input comes from this directory's chain certificates (`README.md`), through Corollary 5.1
  of `../gluing/GLUING.md`.
- Everything else comes from earlier documents: the integral representation R1, the collocation factor
  L4, the strictness window, the finite check S2 and the reduction C3.
- Section 2 checks each step for generality in the order m and in the kernel offset θ.

Two things are new here:

- **Lemma S** (section 3.2): G\*(m,a) implies G\*(m−1,a). With it, the strict positivity of the kernel
  at the staircase points used by the window follows from Corollary 5.1. The exact values S1 become a
  cross-check rather than an input.
- **`addendum/assembly_checks.py`.** It is written from the definitions and imports nothing from this
  repository. It provides:
  - a second implementation of S2 and S1;
  - a structural re-check of the three chain certificates;
  - bounded sanity checks of the general lemmas at orders 7–9.

  Section 8 has the results.

Order 10 is not claimed. The (10,17) chain is missing one hypothesis, H^(10,17)_2 (`README.md` §7).

## 0. Result

### 0.1 Target

F. Brenti, *Some open problems on Coxeter groups and unimodality*, arXiv:2410.09897v1, §2. The quotations
are verbatim from `../order5/order-kernel/literature/primary-quotes.md`, as in `../order6-kernel/STATEMENT.md`.

> "A real (finite or infinite) matrix A := (A_{i,j})_{i,j∈N} is said to be totally positive (or, TP, for
> short, sometimes more appropriately called totally nonnegative, [62]) if all the minors of A have
> nonnegative determinant."

> "Conjecture 2.12. The matrix A := (A(n + 1, k))_{n,k∈N} is totally positive."

The matrix and its minors:
- `E(n,k) := A(n+1,k)` is the number of permutations of {1, …, n+1} with exactly k descents, for
  n, k ≥ 0. So `E(n,k) = 0` for k > n, and Brenti's matrix is exactly E, with no index shift
  (`../order5/order-kernel/MANUSCRIPT.md` §1.2).
- For sorted rows α = (a_1 < … < a_ρ) and sorted columns β = (b_1 < … < b_ρ), the minor
  `[α|β] := det(E(a_i,b_j))_{i,j≤ρ}` is **admissible** if b_s ≤ a_s for every s.
- **TP_r** means that every minor of order ≤ r is ≥ 0. This is the order-≤ r case of Conjecture 2.12.

### 0.2 The theorems

**Theorem T_r (r = 7, 8, 9).** Let 1 ≤ ρ ≤ r, and let 0 ≤ a_1 < … < a_ρ and 0 ≤ b_1 < … < b_ρ be
integers. Then det(E(a_i,b_j))_{i,j≤ρ} ≥ 0. It is > 0 if and only if b_s ≤ a_s for every s.

So E is TP_r with the exact sign pattern. T_9 implies T_8 and T_7, but each is stated on its own because
the trust bases differ:
- T_7 and T_8 rest on exact Python computations only.
- T_9 also rests on C code, for one Hermite item (section 7).

**Kernel offsets.** θ_7 = 11, θ_8 = 13 and θ_9 = 15. Each equals the Wronskian threshold w(r) of
`../order5/order-kernel/theory/PROOF-DRAFT.md` §4.2. That threshold is an unreviewed necessary
condition. It is used here only to choose θ, and no proof step depends on it.

### 0.3 The proof in outline

Fix r ∈ {7,8,9} and θ = θ_r. For m ≥ 1 put D_m(n,k) := det(E(n+i,k+j))_{0≤i,j<m}.

1. **Kernel (section 3).** Corollary 5.1 of GLUING applies to the certified chain (r,θ). It gives
   G\*(r,θ), and K_{m,θ}(s) ≥ 0 at every ordered s ∈ R^m for each m ≤ r. Lemma S then gives G\*(m,θ)
   for each m ≤ r.
2. **The range n ≥ θ−1 (section 4.1).** R1 writes D_m(n,k) as an integral of K_{m,θ}·G_{p,k}. The
   integrand is ≥ 0 by step 1 and L4. Near one staircase point it is > 0, by the window, Lemma 3.2(i)
   or Lemma T, and G\*. Hence D_m(n,k) > 0 for 0 ≤ k ≤ n and m ≤ r.
3. **The range n ≤ θ−2 (section 4.2).** S2 computes the finitely many D_m(n,k) exactly, and all are
   > 0.
4. **All minors (section 5).** C3 at order r, with C1, turns step 2 and step 3 into Theorem T_r.

### 0.4 Inputs and their review status

All the review below ran under one operator. Nothing has been reviewed by a different GitHub owner.

| input | used for | review status |
|---|---|---|
| `../order5/order-kernel/MANUSCRIPT.md` ("MS"), sha256 `ad652fdc…711b` | L0–L3, R1 (§2); Lemma 3.1, (3.1), Lemma 3.2, Lemma T (§3); Lemma V (§4.4); C1–C3 (§6) | referee3 round 2: pass (`../order5/order-kernel/referee3/round2/REPORT.md`) |
| `../order5/order-kernel/supplement/L4-PROOF.md`, `1b01e161…2b86` | L4-TN (Theorem) and Remark 6.4 | accepted by referee3 in rounds 1 and 2 |
| `../gluing/GLUING.md`, `e14a5f2a…b3b9` | Lemmas 2.1–2.3, Lemma 3.1 (Lemma E), Corollary 3.2, Lemma 3.3 (Plücker), Theorem 4.0 (Theorem G), Corollary 5.1 | review2: `correct`, three minor defects (`../gluing/review2/REPORT.md`) |
| `../order6-kernel/ADDENDUM.md`, `9bf4add4…8e21` | first statement of the window (§3.1) and of the general-r derivation of C3 (§5) | referee2 round 1: pass (`../order6-kernel/referee2/round1/REPORT.md`). Both arguments are re-derived below, so this file is cited for attribution |
| `certs/chain_m7_a11.json`, `certs/chain_m8_a13.json`, `certs/chain_m9_a15_leafc.json`, and the census files `certs/leafc_m{7_a11,8_a13}_{P,F}.json`, `certs/leafc_m9_a15_F.json` | hypotheses (A_μ) and (C_μ) of Corollary 5.1 | certifier and `check_chain.py` (`README.md` §§2–3); blind re-verification `verify/` (`verify/README.md`: VERIFIED); structural re-check here (section 8) |
| `certs/strict_r7_t11.json`, `certs/strict_r8_t13.json`, `certs/strict_r9_t15.json` | S2 (input); S1 (cross-check only) | `strict.py` (`README.md` §5); recomputed independently here (section 8) |

## 1. Definitions and conventions

- **B-splines.** M_1 := 1_{[0,1)} and M_{q+1}(x) := ∫_{x−1}^{x} M_q. These are the cardinal B-splines
  with knots 0, 1, …, q. MS §1.4 and GLUING §1.1 use the same definition, including the half-open
  convention for M_1.
- **Kernel and collocation factor.** For s ∈ R^m:
  - K_{m,θ}(s) := det[M_{θ+i}(s_l)]_{i,l<m}. Rows are orders and columns are points.
  - G_{p,k}(s) := det[M_p(k+1+j−s_l)]_{l,j<m}.

  GLUING writes the offset as a and MS writes it as θ. The kernel is the same determinant, with the same
  orientation (MS §1.4; GLUING §1.2).
- **Ordered points.** A tuple s is ordered if s_0 < … < s_{m−1}.
- **Staircases.** Σ_θ := {1/2, 3/2, …, θ−1/2}. For σ ∈ Σ_θ, the staircase point is
  s^σ := (σ, σ+1, …, σ+m−1).
- **Regions** (GLUING §1.3, the same as PROOF-DRAFT §1 and L5):
  - Ω_{μ,b} := {s ∈ R^μ : 0 < s_0 < … < s_{μ−1}, s_l < b+l for every l}.
  - Ω°_{μ,b} is Ω_{μ,b} with the hyperplanes {s_l = b+t} removed, for 0 ≤ l, t ≤ μ−1.
  - G\*(μ,b) means: K_{μ,b} > 0 on Ω°_{μ,b}.
- **ECT and the Hermite determinants** (GLUING Definition 1.4 and §1.5). Let b ≥ μ+1.
  - ECT(μ,b) means W_k := W(M_b, …, M_{b+k−1}) > 0 on (0,b), for k = 1, …, μ.
  - Put U_1 := (M_{b+1}, …, M_{b+μ−1}). For 3 ≤ n0 ≤ μ−1 put N := μ−n0 and
    H^{(μ,b)}_{n0−1}(x) := det[U_1(b), U_1′(b), …, U_1^{(n0−2)}(b), U_1(x_1), …, U_1(x_N)].
  - Its domain is D^{(μ,b)}_{n0} := {b < x_1 < … < x_N : x_r ∉ Z, x_r < b+n0+r−1}.
- **Chain** (GLUING Corollary 5.1). For a target (m,a) with a ≥ m+1, stage μ has b(μ) = a+m−μ.
  - (A_μ) is ECT(μ, b(μ)), for μ = 2..m.
  - (C_μ) is H^{(μ,b(μ))}_{n0−1} > 0 on D^{(μ,b(μ))}_{n0}, for μ = 4..m and 3 ≤ n0 ≤ μ−1.

## 2. Which steps depend on m or θ

Only two kinds of input depend on the order r:
- the certificates for the hypotheses (A_μ) and (C_μ) of the chain (r, θ_r);
- the finite check S2 of D_m(n,k) for n ≤ θ_r − 2 and m ≤ r.

Every other step is proved for every m, and for every θ wherever θ occurs. For each step, I read the
quantifiers of the statement and every step of the proof, looking for a use of a bound on m, of m ≤ 6,
or of a particular θ.

| step | statement used here | source | quantifiers in the source | how m and θ enter the proof | instance used |
|---|---|---|---|---|---|
| L0 | Eulerian recurrence; E(n,k) > 0 iff 0 ≤ k ≤ n | MS §2.1 | n ≥ 1, all k | m does not occur | all n |
| L1 | E(N,k) = (N+1)! M_{N+2}(k+1) | MS §2.2 | N ≥ 0, all integers k | m does not occur | all N |
| L2 | M_a ∗ M_b = M_{a+b} | MS §2.3 | a, b ≥ 1 | m does not occur | a = θ+i ≤ 23, b = p ≥ 1 |
| L3 | det[∫f_i g_j] = ∫_{ordered} det[f_i(s_l)] det[g_j(s_l)] ds | MS §2.4 | any m; f_i, g_j bounded, measurable and compactly supported | m is only a size. The proof sums over S_m and splits R^m into m! chambers | m ≤ 9 |
| R1 | D_m(n,k) = ∏_{i<m}(n+i+1)! ∫_{ordered} K_{m,θ} G_{p,k} ds, p = n+2−θ | MS §2.4 | θ ≥ 1, m ≥ 1, n ≥ θ−1, all integers k | L1, L2 and L3 only | θ ∈ {11,13,15}, m ≤ r, n ≥ θ−1 |
| L4-TN | det[M_p(y_l − j_r)]_{l,r<m} ≥ 0 for increasing real y and increasing integers j | L4-PROOF, Theorem | p ≥ 1, m ≥ 1 | m is only a size: Cauchy–Binet for an m×N times N×m product, and Lemma 4 for any number of separated points | p ≥ 1, m ≤ 9 |
| G ≥ 0 | G_{p,k}(s) ≥ 0 for ordered s | L4-PROOF Remark 6.4; MS Lemma 3.1 for p = 1 | every p ≥ 1, every k, every m | Reversing rows and columns gives y′_l = −s_{m−1−l} and j′_r = −(k+m−r). Both are increasing for every m. Lemma 3.1 holds for every m | p ≥ 1, m ≤ 9 |
| (3.1) | G_{p,k}(s^σ) = det[μ_{h+j−l}], with μ_i = M_p(i+1/2) and h = k+1/2−σ | MS §3.3 | any m | substitution | m ≤ 9 |
| Lemma 3.2(i) | h = 0 gives an upper triangular matrix, so G = μ_0^m > 0 | MS §3.3 | any m; θ enters only through Σ_θ | m is only the exponent | k ≤ θ−1 |
| Lemma T | det[μ_{h+j−l}]_{l,j<m} > 0 for 0 ≤ h ≤ p−1 | MS §3.4 | p ≥ 1, m ≥ 1; θ does not occur | Cauchy–Binet over bidiagonal Toeplitz factors. It needs h ≤ p−1 and no bound on m | 1 ≤ h ≤ p−1, m ≤ 9 |
| window | σ = min(k+1,θ) − 1/2 gives σ ∈ Σ_θ and 0 ≤ h ≤ p−1 | `../order6-kernel/ADDENDUM.md` §3.1; re-derived in §4.1 | θ ≥ 1, n ≥ θ−1, 0 ≤ k ≤ n | m does not occur | θ ∈ {11,13,15} |
| B-spline facts | support, pieces, smoothness, end pieces | GLUING Lemma 2.1 | q ≥ 1 | m does not occur | q ≤ 23 |
| zero block; Ω° to all ordered points | K = 0 off Ω, K continuous, G\* ⇒ K ≥ 0 on ordered s | GLUING Lemma 2.2 | μ ≥ 1, b ≥ 2 | Frobenius–König zero blocks of any size | b ∈ {θ, …, θ+r−1} |
| closure (i) | K_{m,a} ≥ 0 ⇒ K_{m−1,a} ≥ 0 | GLUING Lemma 2.3 | m ≥ 2, a ≥ 2 | last-column expansion | a = θ, m ≤ r |
| Lemma E | nested Wronskians > 0 on I ⇒ collocation determinants > 0 on I | GLUING Lemma 3.1, Corollary 3.2 | any m; a ≥ m+1 for B-splines | induction on m | all stages |
| Plücker | three-term identity | GLUING Lemma 3.3 | m ≥ 2, any deleted row | quotient by an (m−2)-dimensional span | all stages |
| Theorem G | (A) + (B) + (C) ⇒ G\*(m,a) | GLUING Theorem 4.0 | m ≥ 2, a ≥ m+1 | m is a size and the range of n0 ∈ {1, …, m−1}. a ≥ m+1 is used in three places, listed in GLUING §4.10: C^{m−1} smoothness, two-sided derivatives, and a ≥ n0 in Lemma 4.5 | stages (μ, b(μ)), 2 ≤ μ ≤ r |
| chain | (A_μ) and (C_μ) for μ ≤ m ⇒ G\*(μ, b(μ)) for every μ; K_{m′,a} ≥ 0 for every m′ ≤ m | GLUING Corollary 5.1 | m ≥ 1, a ≥ m+1 | induction on μ | (7,11), (8,13), (9,15) |
| Lemma S | G\*(m,a) ⇒ G\*(m−1,a) | §3.2 (new) | m ≥ 2, a ≥ 2 | last-column expansion | a = θ, m ≤ r |
| ECT piece criterion | Bernstein coefficients ≥ 0 and not all 0, together with positive knot values, give W_k > 0 on (0,b) | §3.4 | any degree | — | 27 / 35 / 44 Wronskians |
| Lemma H | leaf lemma for H on an open cell | §3.4 | μ ≥ 2, b ≥ μ+1, 3 ≤ n0 ≤ μ−1, any N, any d ≥ the piece degrees | multilinearity, and Lemma V for groups of any size | all (C) items |
| Lemma V | det[x_q^{j_k}] ≥ 0, and > 0 if x_1 > 0 | MS §4.4 | any r, any exponents | induction with Rolle's theorem | group sizes ≤ 6 |
| C1, C2 | inadmissible minors vanish; three-term identity | MS §§6.1–6.2 (C2 is also GLUING Lemma 3.3) | any order m | m is only a size | m ≤ 9 |
| C3 | strict positivity of every D_m(n,k) with m ≤ r ⇒ every admissible minor of order ≤ r is > 0 | MS §6.3; re-derived in §5 | every r ≥ 1 | induction on the order, with no bound on r | r ∈ {7,8,9} |

**Not used here:**
- Theorem A, the direct Bernstein certificates for K (MS §§4.2–4.5);
- Theorem A6, the order-6 certificate `../order6-kernel/cert_m6_a8.json`;
- the order-5 Theorem B;
- the Schoenberg–Whitney criterion;
- PROOF-DRAFT's own Theorem G. The version used is GLUING Theorem 4.0. It has the same definitions of
  Ω, Ω° and G\*, and the same hypotheses, with m ≥ 2 made explicit (`../gluing/review2/REPORT.md`,
  "Target match").

Lemma V enters only through Lemma H.

**Bounded sanity checks at orders 7–9** of the general lemmas are in section 8. They are not proof steps.
The earlier checks stop at m ≤ 6.

## 3. The kernel

### 3.1 Statement

**Theorem K_r.** Let (r,θ) be (7,11), (8,13) or (9,15). For every 1 ≤ m ≤ r:
- G\*(m,θ) holds, that is, K_{m,θ} > 0 on Ω°_{m,θ};
- K_{m,θ}(s) ≥ 0 at every ordered s ∈ R^m.

### 3.2 Lemma S (downward closure of G\*)

**Lemma S.** Let m ≥ 2 and a ≥ 2. Then G\*(m,a) implies G\*(m−1,a).

*Proof.* Let s = (s_0, …, s_{m−2}) ∈ Ω°_{m−1,a}. Then s_{m−2} < a+m−2. Choose any
t ∈ (a+m−2, a+m−1). This interval contains no integer, and t > s_{m−2}. Put s̃ := (s_0, …, s_{m−2}, t).

**s̃ lies in Ω°_{m,a}.**
- s̃ is strictly increasing and s̃_0 = s_0 > 0.
- For l ≤ m−2, s_l < a+l. Also t < a+m−1.
- No coordinate lies in {a, …, a+m−1}:
  - For l ≤ m−2, s_l avoids {a, …, a+m−2} by the definition of Ω°_{m−1,a}, and s_l < a+m−2 < a+m−1.
  - t is not an integer.

**Expanding along the last column.** For i ≤ m−2 we have t > a+m−2 ≥ a+i, so M_{a+i}(t) = 0 by GLUING
Lemma 2.1(i). Column m−1 of [M_{a+i}(s̃_l)] therefore has a single nonzero entry,
M_{a+m−1}(t) > 0, in the diagonal position, because 0 < t < a+m−1. Expanding along that column gives

  K_{m,a}(s̃) = M_{a+m−1}(t) · K_{m−1,a}(s).

The left side is > 0 by G\*(m,a), so K_{m−1,a}(s) > 0. ∎

This is the strict form of GLUING Lemma 2.3, and the computation is the same. `README.md` §5 states the
same argument in one sentence.

**Consequence (staircases).** Let σ ∈ Σ_θ and m ≥ 1. Then s^σ ∈ Ω°_{m,θ}:
- σ > 0;
- σ+l < θ+l, because σ < θ;
- every coordinate is a half-integer, so none is removed.

Hence G\*(m,θ) gives K_{m,θ}(s^σ) > 0. These are the values S1, which this addendum therefore does not
need as an input.

### 3.3 Proof of Theorem K_r

Corollary 5.1 needs m ≥ 1 and a ≥ m+1. Here (m,a) = (r,θ), and θ ≥ r+1 holds: 11 ≥ 8, 13 ≥ 9 and
15 ≥ 10. Its hypotheses are (A_μ) for μ = 2..r and (C_μ) for 4 ≤ μ ≤ r, 3 ≤ n0 ≤ μ−1, with
b(μ) = θ+r−μ. Section 3.4 establishes them. The corollary then gives:
- G\*(r,θ);
- K_{r,θ} ≥ 0 at every ordered s, by Lemma 2.2(c);
- K_{m,θ} ≥ 0 at every ordered s for every m ≤ r, by Lemma 2.3.

Applying Lemma S r−1 times to G\*(r,θ) gives G\*(m,θ) for every m ≤ r. For m = 1 this is
M_θ > 0 on (0,θ), which also follows from Lemma 2.1(i). ∎

### 3.4 The finite inputs (A_μ) and (C_μ)

**ECT piece criterion.** Fix an item ECT(μ,b) with b ≥ μ+1, an index k ≤ μ and a unit piece [j, j+1]
with 0 ≤ j ≤ b−1.
- Every M_{b+i} is a polynomial on [j, j+1] (GLUING Lemma 2.1(ii)). So on the open piece, W_k equals a
  polynomial P_j(j+t) in t.
- Write P_j(j+t) = Σ_i c_i B^d_i(t), with B^d_i(t) = C(d,i) t^i (1−t)^{d−i}. Every B^d_i is > 0 on
  (0,1). So if every c_i ≥ 0 and some c_i > 0, then W_k > 0 on (j, j+1).
- W_k is continuous on R (GLUING Definition 1.4, since b ≥ μ+1).
- So positivity on every open piece, together with W_k(j) > 0 at the interior knots j = 1, …, b−1,
  gives W_k > 0 on (0,b).

For every piece, the certificates record a single Bernstein leaf with all coefficients ≥ 0 and some
> 0. That is the criterion with no subdivision. They also record:
- a Sturm count of 0 roots in (0,1), with a positive sign at t = 1/2;
- for every piece with an interior left endpoint, a knot value that is positive and equal from both
  sides.

**Lemma H (leaf lemma for H on an open cell).**

*Setting.* Let μ ≥ 2, b ≥ μ+1, 3 ≤ n0 ≤ μ−1, N = μ−n0 and d = b+μ−2.
- Let c_1 ≤ … ≤ c_N be integers, and let C_c := {x : c_r < x_r < c_r+1, x_1 < … < x_N} be the open
  cell.
- On [c, c+1], write U_1(c+t) = Σ_{j=0}^{d} β^c_j B^d_j(t). This is possible because every entry of U_1
  is a polynomial of degree ≤ b+μ−2 = d there (GLUING Lemma 2.1(ii)).
- Put F := [U_1(b), …, U_1^{(n0−2)}(b)].
- A *group* is a maximal run of positions r with equal c_r.
- A tuple J = (j_1, …, j_N) ∈ {0, …, d}^N is *admissible* if j_r < j_{r′} whenever r < r′ lie in the
  same group.

*Statement.* Suppose det[F | β^{c_1}_{j_1}, …, β^{c_N}_{j_N}] ≥ 0 for every admissible J, and > 0 for at
least one. Then H^{(μ,b)}_{n0−1} > 0 on C_c.

*Proof.* Let x ∈ C_c and t_r := x_r − c_r ∈ (0,1). Inside each group the t_r are strictly increasing.
1. Expand H multilinearly in its last N columns.
2. Inside a group every column uses the same vectors β^c_·. So a term with a repeated index inside a
   group vanishes, and the remaining terms of a group can be collected over permutations. This gives
   H(x) = Σ_J det[F | β_J] · ∏_g det[B^d_{ι_k}(t_{r_q})]_{k,q}, where J runs over admissible tuples and
   ι are the sorted indices of group g (MS §4.4, (4.1), with the fixed columns F carried along).
3. Put u = t/(1−t), which is increasing and > 0 on (0,1). Then
   det[B^d_{ι_k}(t_q)] = ∏_k C(d,ι_k) · ∏_q (1−t_q)^d · det[u_q^{ι_k}].
4. This is > 0 by Lemma V (MS §4.4), because u_1 > 0.
5. So H(x) is a sum of terms (≥ 0)·(> 0), at least one of which is (> 0)·(> 0). ∎

*Scalings.* Positive scalings of rows, or of single vectors β^c_j, multiply each minor by a positive
factor. So the census may use primitive integer data.

*Cells.* D^{(μ,b)}_{n0} is the disjoint union of the cells C_c with b ≤ c_1 ≤ … ≤ c_N and
c_r ≤ b+n0+r−2. To see this, let x ∈ D. Its x_r are non-integers in (b, b+n0+r−1), so c_r = ⌊x_r⌋
satisfies these constraints. Conversely, such a cell gives x_r < c_r+1 ≤ b+n0+r−1.

*Use in the census programs.*
- `README.md` §2.2(4) states a more general leaf test, which also covers dyadic sub-leaves with a
  non-integer left end. It asks there for a positive minor of a restricted ("masked") form. On a top
  cell, every left end is an integer, the mask is empty, and the test is Lemma H.
- `verify/README.md` §2.3 states exactly Lemma H.
- Every (C) item here passed at top-cell level, so Lemma H suffices.
- The projected census (certifier route P; `verify/census.c`) uses det[F|V] = κ · det(GV) with a
  constant κ ≠ 0 whose sign is fixed exactly (`README.md` §2.2(2); `verify/README.md` §2.4).
- The projection-free routes compute det[F | β_J] directly. These are `check_chain.py`, leafc route F
  and the Python route of `verify/verify.py`.

**Inventory.** No subdivision was needed anywhere. The counts are those of `verify/logs/verify_run.log`.
The census of every cell and every item agrees exactly across all the programs that ran it.

| chain | ECT items / Wronskians / Bernstein leaves | (C) items = C(r−2,2) | leaf minors, all (C) items | largest (C) item |
|---|---|---|---|---|
| (7,11) | 6 / 27 / 347 | 10 | 3,656,394 | H^(7,11)_2, N = 4: 90 cells, 3,403,179 minors, 0 negative |
| (8,13) | 7 / 35 / 532 | 15 | 328,200,627 | H^(8,13)_2, N = 5: 297 cells, 307,644,012 minors, 0 negative |
| (9,15) | 8 / 44 / 772 | 21 | 35,897,324,911 | H^(9,15)_2, N = 6: 1001 cells, 33,854,410,079 minors (21,189,035,910 zero), 0 negative |

**Which programs decided each item.** All of them use exact arithmetic.

| hypothesis class | (7,11) | (8,13) | (9,15) |
|---|---|---|---|
| (A_μ) | `ect.py`: Bernstein and Sturm per piece (certifier). `check_chain.py`: separate exact Python, same author. `verify/verify.py`: blind verifier, Bernstein per piece. All interior-knot values were also recomputed here (section 8) | same | same |
| (C_μ), exact Python | all 10 items by `hermite.py` (certifier, projected census), `check_chain.py` (projection-free) and `verify/verify.py` (projection-free) | all 15 items, by the same three | `verify/verify.py` (projection-free) on 18 of the 21 items. `verify/extra_pycheck.py` (projection-free) on H^(9,15)_3 and H^(8,16)_2. **No Python run on H^(9,15)_2** |
| (C_μ), C programs | `leafc.c` routes P and F; `verify/census.c --exact` | same | `leafc.c` route P (in the chain certificate) and route F; `verify/census.c --exact` (pure GMP) on all 21 items |

The blind verifier read the certificates, `README.md` and the definitions in GLUING. It opened no code
in this directory (`verify/README.md` §1).

**Trust base of the kernel input.**
- **(7,11) and (8,13).** Every item was decided by three exact Python programs. Two of them,
  `ect.py`/`hermite.py` and `check_chain.py`, come from the certifier's session; `verify/verify.py`
  comes from the blind verifier's session. The C programs agree, but they are not needed.
- **(9,15).**
  - Every (A_μ) item was decided by three exact Python programs.
  - Every (C_μ) item except H^(9,15)_2 was decided by at least one exact Python program and by two C
    programs.
  - **H^(9,15)_2 was decided only by C programs.** They are `leafc.c` (certifier: a long-double filter
    with a stated error bound, an exact GMP fallback, and routes P and F) and `verify/census.c --exact`
    (verifier: GMP integers only, projected route).
  - Different sessions wrote these two programs. They agree on every per-cell (total, zero, pos, neg)
    count, over 1001 cells.
  - So (9,15) needs at least one of the two to be correct, together with gcc 13.3 and GMP 6.3.

`README.md` §§6 and 9 say that TP_9 depends on `leafc.c`. They were written before the blind check, and
the weaker requirement above is the accurate one.

**Controls.** Each of the chains (6,7), (7,10) and (8,12) fails at its top ECT item, at an exact
rational point (`README.md` §4; `verify/` K4a/b). K_{6,7} and K_{7,10} take recorded exact negative
values, so a correct pipeline must reject the first two. Synthetic sign defects are detected by every
census engine (`logs/test_controls.log`; `verify/` K4c–K4e). Section 8 recomputes the failing Wronskian
values.

## 4. Strict positivity of the contiguous minors

Fix r ∈ {7,8,9}, θ = θ_r and 1 ≤ m ≤ r. For m = 1, D_1(n,k) = E(n,k) > 0 for 0 ≤ k ≤ n by L0. The
argument below also covers m = 1.

### 4.1 The range n ≥ θ−1

Let n ≥ θ−1 and 0 ≤ k ≤ n, and put p := n+2−θ ≥ 1.

1. **R1** (MS §2.4, with θ ≥ 1 and n ≥ θ−1):
   D_m(n,k) = ∏_{i<m}(n+i+1)! ∫_{s_0<…<s_{m−1}} K_{m,θ}(s) G_{p,k}(s) ds.
2. **The integrand is ≥ 0 at every ordered s.** K_{m,θ}(s) ≥ 0 by Theorem K_r. G_{p,k}(s) ≥ 0 by
   L4-PROOF Remark 6.4 for every p ≥ 1, and by MS Lemma 3.1 at p = 1.
3. **The window.** Put σ := min(k+1, θ) − 1/2 and s\* := s^σ, and put h := k + 1/2 − σ, an integer.
   - If k ≤ θ−1, then σ = k+1/2 and h = 0.
   - If k ≥ θ, then σ = θ−1/2 and h = k−θ+1 ≥ 1. Also h ≤ n−θ+1 = p−1, since k ≤ n.
   - In both cases σ ∈ Σ_θ, because k ≥ 0, and 0 ≤ h ≤ p−1. Neither m nor any bound on θ beyond θ ≥ 1
     was used.
4. **G at s\*.** By MS (3.1), G_{p,k}(s\*) = det[μ_{h+j−l}]_{l,j<m} with μ_i = M_p(i+1/2).
   - If h = 0, MS Lemma 3.2(i) gives an upper triangular matrix, and G = μ_0^m = (2^{1−p}/(p−1)!)^m > 0.
     For p = 1 the matrix is the identity.
   - If 1 ≤ h ≤ p−1, MS Lemma T gives G > 0.
5. **K at s\*.** K_{m,θ}(s\*) > 0 by section 3.2: s\* ∈ Ω°_{m,θ}, and G\*(m,θ) holds by Theorem K_r. For
   k ≥ θ the value is also the triangular product ∏_l M_{θ+l}(1/2), by MS §5.1.
6. **Continuity.**
   - θ ≥ 2, so every M_{θ+i} is continuous (GLUING Lemma 2.1(iii)), and K_{m,θ} is continuous.
   - Every argument k+1+j−s\*_l of G is a half-integer. So M_p is a single polynomial near each of them
     (locally constant when p = 1), and G_{p,k} is continuous near s\*.
   - s\* is strictly ordered. So some ball B around s\* lies in the ordered chamber, and K·G > c > 0
     on B for some c.
   - The integrand is ≥ 0 everywhere on the chamber. Hence the integral is ≥ c·vol(B) > 0.

So **D_m(n,k) > 0 for every n ≥ θ−1 and 0 ≤ k ≤ n.**

### 4.2 The range n ≤ θ−2 (S2)

R1 does not apply when n ≤ θ−2. S2 computes D_m(n,k) for every m ≤ r and 0 ≤ k ≤ n ≤ θ−2. All of
them are positive integers.

| r | θ | range | values | first implementation | second implementation |
|---|---|---|---|---|---|
| 7 | 11 | m ≤ 7, n ≤ 9 | 385 | `strict.py` (`certs/strict_r7_t11.json`): flint `det` and a separate Bareiss, which agree; all > 0 up to n ≤ 19 | `addendum/assembly_checks.py`: L0 recurrence and integer Bareiss; all 385 values equal the stored ones exactly |
| 8 | 13 | m ≤ 8, n ≤ 11 | 624 | `certs/strict_r8_t13.json`; all > 0 up to n ≤ 21 | equal, all 624 |
| 9 | 15 | m ≤ 9, n ≤ 13 | 945 | `certs/strict_r9_t15.json`; all > 0 up to n ≤ 23 | equal, all 945 |

The value counts are Σ_{m≤r} Σ_{n≤θ−2} (n+1) = r·θ(θ−1)/2. As a margin, `assembly_checks.py` also finds
D_m(n,k) > 0 for every m ≤ 9 and 0 ≤ k ≤ n ≤ 45 (9,729 values). That range overlaps the range of 4.1,
and it is not a proof step.

**S1 (cross-check, not an input).** `strict.py` computed the values K_{m,θ}(s^σ) for σ ∈ Σ_θ and m ≤ r.
`assembly_checks.py` recomputes them with truncated powers, and with Cox–de Boor for a subset.
- They are 77, 104 and 135 values for r = 7, 8 and 9.
- All are > 0, and they equal the stored values exactly.
- At σ = θ−1/2 each equals ∏_l 2^{1−θ−l}/(θ+l−1)!.

Section 3.2 already gives their positivity.

### 4.3 Proposition B_r

**Proposition B_r.** For (r,θ) ∈ {(7,11), (8,13), (9,15)}: D_m(n,k) > 0 for every 1 ≤ m ≤ r and every
0 ≤ k ≤ n.

*Proof.* Use 4.1 for n ≥ θ−1 and 4.2 for n ≤ θ−2. ∎

## 5. From contiguous minors to all minors: C1–C3 at general r

This section restates MS §6 in the form used here, for every order. MS §6.3 proves C3 for every r ≥ 1,
and referee3 re-derived it in round 2. The same proof appears in `../order6-kernel/ADDENDUM.md` §5. I
re-derived it again and checked every admissibility claim. C3 is the same statement as Mao,
arXiv:2608.29224v1, Theorem 2.5, quoted verbatim in MS §6.3, under the reading b_s ≤ a_s of
"admissible". That theorem is attribution only, and the proof below does not use it.

**Setting.**
- L = (L(n,k))_{n,k≥0} is any real matrix with L(n,k) = 0 for k > n and L(n,k) > 0 for 0 ≤ k ≤ n. E is
  one, by L0.
- [α|β] is the minor on sorted rows α = (a_1 < … < a_m) and sorted columns β = (b_1 < … < b_m).
- The dispersion is d(x) := x_m − x_1 − (m−1) ≥ 0, and d(x) = 0 means consecutive indices.
- The contiguous admissible minors are exactly the D^L_m(n,k) with 0 ≤ k ≤ n.

**C1 (any m).** If b_s > a_s for some s, then [α|β] = 0.

*Proof.* For p ≤ s ≤ q we have a_p ≤ a_s < b_s ≤ b_q, so L(a_p,b_q) = 0. Rows 1..s are then supported
on the s−1 columns 1..s−1, so they are dependent. ∎

**C2 (any m ≥ 2).** Let rows i < j < l lie outside ω, with |ω| = m−2, and let β′ be β with any one
column deleted. Then

  [ω il|β]·[ω j|β′] = [ω ij|β]·[ω l|β′] + [ω jl|β]·[ω i|β′].

The transposed identity, with columns i < j < l added to ω and one row deleted from α, follows by
applying C2 to L^T.
- *Proof:* MS §6.2.
- *Second proof:* GLUING Lemma 3.3, with the functions f_c(x) = L(x,c) for c ∈ β and the rows as
  points.

In both proofs, the identity is the 2×2 Plücker relation on the 2-dimensional quotient by the span of
the ω-rows, and m is only the length of the vectors.

**Monotone replacement.** Suppose one element of a finite set of integers is replaced by a larger
integer not in the set. Then the sorted sequence increases elementwise. Replacing by a smaller integer
decreases it elementwise.

**Lemma C3(r), for every r ≥ 1.** If D^L_m(n,k) > 0 for all 1 ≤ m ≤ r and all 0 ≤ k ≤ n, then every
admissible minor of L of order ≤ r is > 0.

*Proof.* Induction on the order m ≤ r. For m = 1 the claim is L(a,b) > 0 for b ≤ a. Let m ≥ 2, and
assume that every admissible minor of order m−1 is > 0. By C1, every minor of order m−1 is then ≥ 0.

*Step 1 (β consecutive; induction on d(α) over admissible α).*
- If d(α) = 0, then [α|β] = D^L_m(a_1,b_1) with b_1 ≤ a_1, which is > 0 by hypothesis.
- If d(α) > 0, choose j ∉ α with a_1 < j < a_m. Put i = a_1, l = a_m, ω = (a_2..a_{m−1}) and
  β′ = (b_1..b_{m−1}). C2 gives [α|β]·[ω j|β′] = [ω ij|β]·[ω l|β′] + [ω jl|β]·[ω i|β′].

| factor | order | rows | admissible? | sign |
|---|---|---|---|---|
| [ω j\|β′] (multiplies [α\|β]) | m−1 | (a_1..a_{m−1}) with a_1 → j > a_1, so elementwise ≥ (a_1..a_{m−1}) ≥ β′ | yes | > 0 |
| [ω jl\|β] | m | α with a_1 → j, so ≥ α ≥ β; dispersion < d(α) | yes | > 0 (inner induction) |
| [ω i\|β′] | m−1 | (a_1..a_{m−1}) | yes | > 0 |
| [ω ij\|β] | m | α with a_m → j; dispersion < d(α) | maybe | ≥ 0 (inner induction or C1) |
| [ω l\|β′] | m−1 | (a_2..a_m), with a_{s+1} > a_s ≥ b_s | yes | ≥ 0 suffices |

*Step 2 (any β; induction on d(β)).* The case d(β) = 0 is Step 1. If d(β) > 0, choose j ∉ β with
b_1 < j < b_m. Put i = b_1, l = b_m, ω = (b_2..b_{m−1}) and α′ = (a_2..a_m). The transposed C2 gives
[α|β]·[α′|ω j] = [α|ω ij]·[α′|ω l] + [α|ω jl]·[α′|ω i].

| factor | order | columns | admissible? | sign |
|---|---|---|---|---|
| [α′\|ω j] (multiplies [α\|β]) | m−1 | (b_2..b_m) with b_m → j < b_m, so elementwise ≤ (b_2..b_m) ≤ α′ | yes | > 0 |
| [α\|ω ij] | m | β with b_m → j, so ≤ β ≤ α; dispersion < d(β) | yes | > 0 (inner induction) |
| [α′\|ω l] | m−1 | (b_2..b_m) ≤ α′ | yes | > 0 |
| [α\|ω jl] | m | β with b_1 → j; dispersion < d(β) | maybe | ≥ 0 (inner induction or C1) |
| [α′\|ω i] | m−1 | (b_1..b_{m−1}), with b_s ≤ a_s < a_{s+1} | yes | ≥ 0 suffices |

In both steps:
- The right-hand side is (≥ 0)(> 0) + (> 0)(> 0) > 0, and the factor multiplying [α|β] is an admissible
  minor of order m−1, hence > 0. So [α|β] > 0.
- Dispersions are nonnegative integers, so the inner inductions terminate.
- Every auxiliary index lies strictly between two existing indices, so it is a valid index of the
  infinite matrix.
- No step uses a bound on m or r. ∎

**Corollary.** Under the hypothesis of C3(r), every minor of L of order ≤ r is ≥ 0, and it is > 0 iff
it is admissible. This uses C3(r) for the admissible minors and C1 for the others.

`assembly_checks.py` checks the bookkeeping of both tables at orders 2–9, the identities on E at
orders 7–9, and the conclusion on E at orders 7–9 (section 8). These are sanity checks.

## 6. Proof of Theorems T_7, T_8, T_9

Let (r,θ) ∈ {(7,11), (8,13), (9,15)}.

1. **Theorem K_r** (section 3). This uses GLUING Corollary 5.1 with the chain certificate for (r,θ)
   (section 3.4), GLUING Lemmas 2.2(c) and 2.3, and Lemma S. It gives K_{m,θ} ≥ 0 at ordered points and
   G\*(m,θ), for every m ≤ r.
2. **R1 and L4** (MS §2.4; L4-PROOF Remark 6.4; MS Lemma 3.1). For n ≥ θ−1, D_m(n,k) is
   ∏(n+i+1)! times the integral of a function that is ≥ 0 on ordered points.
3. **Window, MS (3.1), Lemma 3.2(i) or Lemma T, G\* at the staircase, and continuity** (section 4.1).
   D_m(n,k) > 0 for n ≥ θ−1, 0 ≤ k ≤ n and m ≤ r.
4. **S2** (section 4.2). D_m(n,k) > 0 for 0 ≤ k ≤ n ≤ θ−2 and m ≤ r. With step 3, this is
   Proposition B_r.
5. **C3(r) and C1** (section 5), applied to L = E. E satisfies the hypotheses on L by L0. So every
   minor of E of order ≤ r is ≥ 0, and it is > 0 iff it is admissible. ∎

## 7. Dependencies of each theorem

**Common to T_7, T_8 and T_9:**
- MS (sha256 `ad652fdc…`): L0–L3, R1, Lemma 3.1, (3.1), Lemma 3.2(i), Lemma T, Lemma V, C1–C3.
- L4-PROOF (`1b01e161…`): Theorem (L4-TN) and Remark 6.4.
- GLUING (`e14a5f2a…`): Lemmas 2.1–2.3, 3.1, 3.3, Corollary 3.2, Theorem 4.0, Corollary 5.1.
- This addendum: Lemma S, the ECT piece criterion, Lemma H, the window and continuity argument of §4.1,
  and the C3 derivation of §5. The C3 derivation duplicates MS §6.3.

**Order-dependent inputs:**

| theorem | (A_μ), (C_μ) certificate | programs that must be correct (any one per row suffices) | S2 |
|---|---|---|---|
| T_7 | `certs/chain_m7_a11.json` | (A): `ect.py`, `check_chain.py` or `verify/verify.py`. (C): `hermite.py`, `check_chain.py` or `verify/verify.py`. CPython integer and Fraction arithmetic | `certs/strict_r7_t11.json`, recomputed by `addendum/assembly_checks.py` |
| T_8 | `certs/chain_m8_a13.json` | as for T_7 | `certs/strict_r8_t13.json`, recomputed |
| T_9 | `certs/chain_m9_a15_leafc.json`, with `certs/leafc_m9_a15_F.json` | (A): as for T_7. (C) items other than H^(9,15)_2: `verify/verify.py` or `verify/extra_pycheck.py`, or `leafc.c`, or `verify/census.c`. **H^(9,15)_2: `leafc.c` or `verify/census.c`**, with gcc 13.3 and GMP 6.3 | `certs/strict_r9_t15.json`, recomputed |

**Not needed:** S1 (implied by Lemma S and Corollary 5.1), Theorem A, A6 and B, the Schoenberg–Whitney
criterion, and Mao's Theorem 2.5 as a citation.

## 8. Checks made for this addendum

`addendum/assembly_checks.py` (log `addendum/logs/assembly_checks.log`) ends with
`ASSEMBLY CHECKS: ALL PASS`. It ran 32 checks with 0 failures, in 20 s on one process under `nice` and
`ulimit -v 4000000`. The script:
- uses exact integer and Fraction arithmetic;
- imports nothing from this repository;
- was written without reading the code of the certifier, of `check_chain.py` or of `verify/`.

python-flint is used only in the brute-force census "C3 census".

| tag | what it checks | role |
|---|---|---|
| P0, P1, P2 | L0 against a descent count (n ≤ 7); L1 for N ≤ 40; truncated powers against Cox–de Boor (q ≤ 24) | conventions |
| S2 r=7/8/9 | 385, 624 and 945 values D_m(n,k), n ≤ θ−2: all > 0 and equal to the stored values | **second implementation of S2 (input)** |
| S2+ margin | D_m(n,k) > 0 for m ≤ 9, n ≤ 45 (9,729 values) | sanity |
| S1 r=7/8/9 | 77, 104 and 135 staircase values: all > 0, equal to the stored values, and equal to the triangular product at σ = θ−1/2 | cross-check |
| W window | about 49,000 (n,k) per θ, with θ−1 ≤ n ≤ θ+300: σ ∈ Σ_θ, h integer, 0 ≤ h ≤ p−1, and h = 0 iff k ≤ θ−1. Every staircase lies in Ω°_{m,θ} | index guard for §4.1 |
| G window | G_{p,k}(s^σ) > 0, and equal to det[μ_{h+j−l}], for m ≤ r, θ−1 ≤ n ≤ θ+21 (3,542 + 4,416 + 5,382 cases) | sanity for (3.1), Lemma 3.2(i) and Lemma T |
| T | det[μ_{h+j−l}] > 0 for m ≤ 9, p ≤ 30, 0 ≤ h ≤ p−1 (4,185 determinants). Controls: = 0 at h = −1 and h = p | Lemma T at m = 7..9 |
| L4 TN, L4 R6.4 | 900 random collocation determinants at m ∈ {7,8,9}, all ≥ 0; Remark 6.4 identity in 240 random cases | L4 at m = 7..9 |
| K Omega° | K_{m,θ} > 0 at 210, 234 and 258 random exact points of Ω°_{m,θ} (m ≤ r); the identity of Lemma S holds exactly at each | sanity for Theorem K_r and Lemma S |
| K controls | the 17 recorded negative values K_{6,a≤7} and K_{7,a≤10} are recomputed as < 0 and equal to the records | the evaluator can see negatives |
| CH chain r=7/8/9 | target, stages, and item lists equal to Corollary 5.1. Every ECT piece is recorded as a single passing leaf. Every interior-knot value W_k(j) > 0, recomputed (320, 497 and 728 values). F equals (b+i)!·U_1^{(ρ)}(b) from truncated-power derivatives. `tops` equal the cells of D, and every tree is a single leaf. H > 0 at 40, 60 and 84 sample points | structural re-check of the certificates |
| CH census r=9 F | `certs/leafc_m9_a15_F.json`: 21 items, 2,799 cells, 35,897,324,911 minors. Every cell has neg = 0 and pos > 0. The cells are D's cells, and the per-item totals and zero counts equal those of route P in the chain certificate | consistency of the r = 9 census files |
| CH controls | W_6 of ECT(6,7) < 0 at 57/32 and at 7/4; W_7 of ECT(7,10) < 0 at 9/4; W_8 of ECT(8,12) < 0 at 165/64 | controls |
| C3 bookkeeping | m = 2..9, every admissible pair of m-subsets of {0..10}: 747,020 induction steps (every admissible j) and 216 base cases. Every claim in the two tables of §5 holds | bookkeeping of §5 |
| C2 identities | 900 random Step-1 and Step-2 instances on E with m ∈ {7,8,9} and indices ≤ 40: exact, with the claimed signs | sanity |
| C3 census | every minor of order 7, 8 and 9 of (E(a,b))_{0≤a,b≤11} (920,689 minors): admissible ones > 0, the others = 0 | sanity check of T_9 on a window |
| C3 sample | 1,350 random minors of order 7–9 with indices ≤ 60: admissible ones > 0, the others = 0 | sanity |

The script did not re-run the leaf census of any (C) item. The census is the expensive part, and three
engines already ran it (section 3.4).

## 9. Status boundary

- **Review.** Nothing here has been reviewed by a different GitHub owner. All the evidence cited ran
  under one operator: the manuscript and its referees, GLUING and its referees, the certifier, the
  blind verifier, and this addendum. This addendum itself has not been reviewed. Its new parts are:
  - Lemma S;
  - the general-m audit of section 2;
  - the per-theorem trust bases of sections 3.4 and 7;
  - the restatements of Lemma H and of C3;
  - `addendum/assembly_checks.py`.
- **Formalisation.** There is no Lean formalisation.
- **Computer input.** All certificate arithmetic is exact. Only `leafc.c` route P uses floating point,
  as a filter with an exact fallback.
- **Not claimed.** Orders r ≥ 10. The (10,17) chain lacks H^(10,17)_2, which has about 4.4·10^12 leaf
  minors (`README.md` §7), and S1/S2 were not run at r = 10.
- **Notes on the inputs.** None of the input files was edited.
  - (a) `README.md` §§6 and 9 predate the blind check. For (9,15), the requirement "`leafc.c` is
    correct" can be weakened to "`leafc.c` or `verify/census.c` is correct" (section 3.4).
  - (b) `README.md` §6 lists S1 as an input. By Lemma S it is implied by the chain, which `README.md` §5
    also notes.
  - (c) The failing point quoted for W_6 of ECT(6,7) is 57/32 in `README.md` and 7/4 in `verify/`. Both
    are negative points (section 8).
  - (d) GLUING review2 lists three minor defects, D1–D3, all in wording. GLUING is unchanged at
    `e14a5f2a…`, so they are unrepaired. None affects Theorem 4.0 or Corollary 5.1.
  - (e) The (9,15) certificate runs predate some option-only code edits (`README.md` §11). The blind
    check verified those certificate files as they are.
- **Git.** Nothing was committed or pushed. The directory's last commit is the snapshot 1612482.
  Most files cited here are untracked or modified since then, including `README.md`, `SHA256SUMS`,
  `verify/`, `addendum/` and the certificates `certs/chain_m7_a11.json`, `certs/chain_m8_a13.json` and
  `certs/chain_m9_a15_leafc.json`. They are pinned only by the hashes below.

**Reproduction** (from this directory):

    nice python3 -I -B addendum/assembly_checks.py > SCRATCH/assembly_checks.log 2>&1   # about 20 s
    sha256sum -c addendum/SHA256SUMS

Redirect the log to a scratch path, so that the hashed log is not overwritten. The heavy runs are
listed in `README.md` §11 (`run_all.sh`) and `verify/README.md` §6.

**Compute used for this addendum:**
- two runs of `assembly_checks.py`, about 20 s each, one process, the second after a docstring-only
  edit;
- `sha256sum`;
- small JSON inspections.

No background process remains. There was no network use.

## 10. SHA-256 of the files this addendum depends on

The table lists every file in this directory except this file and `addendum/SHA256SUMS`, followed by
the inputs read outside it. `addendum/SHA256SUMS` holds the same rows in `sha256sum` format; run
`sha256sum -c addendum/SHA256SUMS` from this directory. The certifier's `SHA256SUMS` lists 85 of these
files, and its hashes agree with the rows here (`sha256sum -c SHA256SUMS`: 85 OK).

`leafc` is the compiled binary of `leafc.c`. It is a build product (`run_all.sh` rebuilds it with
`gcc -O2`), listed so that the binary used for the recorded runs is pinned.

| file (relative to `order7plus/`) | sha256 | role |
|---|---|---|
| `README.md` | `8dd188a4530e9f1441fa297e5c9869a4bc84ec77b124bb22214f9e8c13ed7cc8` | certifier's report: methods, results, controls, dependency lists, (10,17) costs |
| `SHA256SUMS` | `967cfb6c2728c300bb0e17ba8b8a7d90cc8329b42a49eeddecc3333aed051a33` | certifier's checksums (85 files) |
| `certs/chain_m10_a17_leafc.json` | `46579e6a9fe94f401780476e01c836376c6c6f61772382ba8ccbeaec904a18eb` | partial (10,17) run; not used |
| `certs/chain_m5_a7.json` | `b2ac1c9fd8c156fb5418f597c831e9a190390df792793abe77f188e905ef8c3a` | validation chain (certified; known K >= 0) |
| `certs/chain_m6_a7.json` | `b3c427f6eed174e8fc0b5edd50a8a4f8a855fdfa0102e3cd21fbecc66e8d80fe` | control chain (rejected at its top ECT item) |
| `certs/chain_m6_a8.json` | `f2385cdd13b8e98fae59c1c49dd080431f6403904f12dc4433bdba398dedbeb5` | validation chain (certified; known K >= 0) |
| `certs/chain_m7_a10.json` | `760be2345166c7da52d961cbfebfc877d8d849f345d3120f8e14cd9d632b5d4c` | control chain (rejected at its top ECT item) |
| `certs/chain_m7_a11.json` | `4982271e4676f792a21998cfffa68d2c683db56d424d885f94fec515ae5cc10c` | **(A_μ), (C_μ) certificate for T_7** (Python census) |
| `certs/chain_m8_a12.json` | `bd03deaef572eff167d19fe6cbbf0bf2e7de4392a243b2c136028ba205dc1db1` | control chain (rejected at its top ECT item) |
| `certs/chain_m8_a13.json` | `925be4af378e38e34d9e75d37f302be384aa0b0016fd42520a1481bb8ba59205` | **(A_μ), (C_μ) certificate for T_8** (Python census) |
| `certs/chain_m9_a15_leafc.json` | `10ac0f41c0df159383703ddd003e732f1d9be99f6405ff88a18a0abb0a9a417a` | **(A_μ), (C_μ) certificate for T_9** ((C) by leafc route P) |
| `certs/leafc_m10_a17_F_Nle5.json` | `cf21ba3d6de2b397d927bd9bf86d654701da12c91f2197f877d7242119f542b7` | partial (10,17) run; not used |
| `certs/leafc_m10_a17_P_part10-4.json` | `74a5c9c1e67b2b7cece6bd21281105f24ace2e433018281df5ee75814faaa29a` | partial (10,17) run; not used |
| `certs/leafc_m10_a17_P_part10-4_cells0of2.json` | `b31eb2301c20da493b092004d5fb1411f4cf7d909fad4387dcb4219b3ad67a3c` | partial (10,17) run; not used |
| `certs/leafc_m10_a17_P_part10-4_cells1of2.json` | `a76db253371051279cecc817940db7a3a539303d61d55d3776f7ffc5d787a7c8` | partial (10,17) run; not used |
| `certs/leafc_m10_a17_P_part9-3.json` | `ee6c6c11cb1db3abb723ce892a63ee62941af086b6705c219da4d312a6755f6c` | partial (10,17) run; not used |
| `certs/leafc_m10_a17_P_part9-3_cells0of2.json` | `044edf34a805c06fd1b0a4989035fff1b7cd2b615867633b18fbbb1d9ba921ef` | partial (10,17) run; not used |
| `certs/leafc_m10_a17_P_part9-3_cells1of2.json` | `08a158ae034eb16701aa825833b3bea7de6e7cd254cc9b4b580cadaf500a2b39` | partial (10,17) run; not used |
| `certs/leafc_m5_a7_F.json` | `2624fdade61d043671a38d68431f37866305ea78b72705faed1b0d4dc3d7e23c` | leafc validation against the Python census |
| `certs/leafc_m5_a7_P.json` | `75de9f525611686230a231647764cd84a1ba4ca4727c2f64c07ead43f99545b8` | leafc validation against the Python census |
| `certs/leafc_m6_a8_F.json` | `6b8b6ca8465f05ce4229b91dd5554fad3c5e34fbbd78e415d86cc6b67b44ef1f` | leafc validation against the Python census |
| `certs/leafc_m6_a8_P.json` | `f42e12fb6660abd72f69da4f910bb2b17ed381fe83af985d5f368f837b547c4a` | leafc validation against the Python census |
| `certs/leafc_m7_a11_F.json` | `f9b55d58efb6ffdd7ae05fe6193cf335048a09eb260c1d980972baa465c83aa7` | leafc census route F (cross-check of T_7 chain) |
| `certs/leafc_m7_a11_P.json` | `e44747b878c437ab8c860e2560685165a88e299596718a2c69c3194e136b3401` | leafc census route P (cross-check of T_7 chain) |
| `certs/leafc_m8_a13_F.json` | `5f7675edaedb60b4cb5945a2d59adf4338ca342fe41ad0cf2884b35c857617a1` | leafc census route F (cross-check of T_8 chain) |
| `certs/leafc_m8_a13_P.json` | `f8f65c8edb7d39f7bd95a25cced7e7671d35e9261cabd2788feaf7ff365564ff` | leafc census route P (cross-check of T_8 chain) |
| `certs/leafc_m9_a15_F.json` | `4fd8db68c4221d3ca3e75a301854ac2920defefea3f3b445a53454e2621ad7d6` | **route F census of the 21 (C) items of (9,15)** (T_9) |
| `certs/strict_r7_t11.json` | `0d876451491702f7d4906c8d0649eeb70a98901c5dee77cc215740e963546c3a` | **S2 for T_7** (S1 cross-check) |
| `certs/strict_r8_t13.json` | `e54040b639da4a204851bede07950139c7991572e2bce704fd03f49366819bc5` | **S2 for T_8** (S1 cross-check) |
| `certs/strict_r9_t15.json` | `1e2a109093db88499a959df0e9f651f93b82a6f03c2059656f2a8b6d986f28a6` | **S2 for T_9** (S1 cross-check) |
| `chain.py` | `ccfb1046b7f965df8549e3d089b9c820fbdf8806407278afcc7d5402d7f533b0` | certifier: Corollary 5.1 item list and runner |
| `check_chain.py` | `5434ee0c13a64fe5f5dc00c8db13550b43794a7ede90d7599c01f70da7fba372` | separate exact Python checker (certifier session): item list, ECT replay, projection-free (C) census |
| `compare_routes.py` | `560f60b168af31b8cfa2ea14f99b79b8979658d7d4df1a26ef8f4f6a3a4a3f4b` | certifier: per-item, per-cell comparison of census routes |
| `core.py` | `aee22757753b0ebe9f45a78c8373433f371c4624713de5fc8e1c4e9ab5ed94c4` | certifier: exact B-spline pieces, evaluators, Wronskian pieces, Bernstein transform, Sturm |
| `cost_estimate.py` | `6c485caf328249e3a47033400290c55cb025c3a75e2f426d89e7e01008f0d3a1` | certifier: leaf-minor counts per (C) item |
| `ect.py` | `99e16d1ad9abcb6c805c59752243c5c835dc12de17cdafa7a9d22d925e23e6e3` | certifier: (A) items, Bernstein and Sturm per piece |
| `hermite.py` | `9c14307a877b98ee86f90f387094848a4fea6223285499d6cfd7b695de3d9eee` | certifier: (C) items, projection, cells, strict leaf test, Python census |
| `leafc` | `938434f4189b53f19ff955b80fdd5807ffa43c4a456935948ed7e0b2979bf6b9` | compiled binary of leafc.c used for the recorded runs (build product) |
| `leafc.c` | `f26875f75f5700fd4c3179638b5900a2a33444c7a4226336e8c59fa68ec4cacf` | certifier: exact C sign census (long-double filter with error bound, GMP fallback) |
| `merge_cells.py` | `0ef383be5366f45c48b3639e4996cfa3d61a4d3b41e82df6da563b21c23625d1` | certifier: joins cell-parity parts (used only for (10,17)) |
| `run_all.sh` | `fbd78f5a1a0c5e4d232c68c8ae3925b0f234c66be8c21f7aec528fbf319e9b8d` | certifier: full reproduction script |
| `run_leafc.py` | `4ff6adb2109be55e6ab2c06cd8040526bc909cd8f64942dd8c56e8482b8d76f4` | certifier: leafc routes P (projected) and F (full, checker data) |
| `sanity_K.py` | `1a04c00f69fc6a445e6471c1d8c114c3c6fcbc28234e532600fbc59944afe63c` | certifier: recorded negatives and random positivity samples of K (not a proof step) |
| `strict.py` | `8f41f9b2d7a61fd24a7af19847f805aa04a7bf7119aba04122fd77e08768829c` | certifier: S1, S2, window (input S2 for T_r) |
| `test_controls.py` | `3766babc5fdd45dc7ace2446c78025a4579850050d7320c16df0cbe70d3761a7` | certifier: synthetic negative controls |
| `logs/chain_m10_a17_leafc.log` | `609898c72acda1cdac3e60d6c75c6ce1798c620f144986bad569faad11020e6a` | log, partial (10,17) run |
| `logs/chain_m5_a7.log` | `51355a1d8558f8196ac28990a46b7678a5c154eec6ef86c18ca7a2d9c948f051` | log of chain.py |
| `logs/chain_m6_a7.log` | `cb4cd8f994b27fc4cbd1e3c845ba0d24c616b2b84c716fb88b56f10688444a07` | log of chain.py |
| `logs/chain_m6_a8.log` | `08d11d1b928969c80e07403b944c5fdda08ce5f5a9aeca400f4b488072f2631d` | log of chain.py |
| `logs/chain_m7_a10.log` | `38be640c100603c36af028529825a3d597bc2df8f36d6303f3ca5151d98fff21` | log of chain.py |
| `logs/chain_m7_a11.log` | `527c0a8e7e9ed6d5016e1f8135d19be72341d850cb4ca365a5562e6bf9417719` | log of chain.py |
| `logs/chain_m8_a12.log` | `d903c362db32923d306c76b3c4499dcfa70426f1805899e1aa988cd744f939e4` | log of chain.py |
| `logs/chain_m8_a13.log` | `05eba1a02bcc7b4b78844ccb8ed0897fa1adcf173cfa5f4f52036b9488931e5d` | log of chain.py |
| `logs/chain_m9_a15_leafc.log` | `251bb04333298ac23bf338bd5431653ee0afea556f71253a58b0080a09bfb1de` | log of chain.py |
| `logs/check_chain_m10_a17_ect.log` | `a8b5a2825233cf011a59bcfc8eefa429529900bc486349c5794ff8309dd05dd3` | log, partial (10,17) run |
| `logs/check_chain_m5_a7.log` | `5c169295c155c614979e9d93bde55b2227d67f8d83122d7903e4630a6f36514a` | log of check_chain.py |
| `logs/check_chain_m6_a8.log` | `f82afb7eb0d117e2d0768df8c8e7218cfc3ebac0757c72c027b33cfbe5304a49` | log of check_chain.py |
| `logs/check_chain_m7_a11.log` | `18b36c087de81263e97a9f25ec68fa7c45597edf812f064c9614d065969845b0` | log of check_chain.py |
| `logs/check_chain_m8_a13.log` | `11b9d018ce81d2bd25d2a35cb29f0b3646745e9928b897433524ac4618dec212` | log of check_chain.py |
| `logs/check_chain_m9_a15_ect.log` | `b134d5ff170c84921d4927dac09efa06b75d8d50ee5a8fcdc270e927d0fbfef9` | log of check_chain.py |
| `logs/compare_routes_m10_a17.log` | `6bbe5f10c4f8930ee13b2682e8c7a623f982b9b32b09713c20cab941a816a45f` | log, partial (10,17) run |
| `logs/compare_routes_m5_a7.log` | `692ba599f61b459c00947691e11fe39e0ce4ca5dd0f42792c929df25b792c5ba` | log of compare_routes.py |
| `logs/compare_routes_m6_a8.log` | `ac4b0af4954617607bd02512bcae7841241a60c8f48779e5f323060da1bab761` | log of compare_routes.py |
| `logs/compare_routes_m7_a11.log` | `5d6dfacc78a63b5f003d36c4ab1e476ba9dfdfc02a810f186751ff947a35fab1` | log of compare_routes.py |
| `logs/compare_routes_m8_a13.log` | `e2b4fd4e8e66204466b7e3d8f65a26c1cf7176a2b2be2cf5c7d747a2e9712358` | log of compare_routes.py |
| `logs/compare_routes_m9_a15.log` | `a8a21757590454f95172ed9e9e9dfc3133914f3625f9dd046bd5723461f1f6ca` | log of compare_routes.py |
| `logs/leafc_m10_a17_F_Nle5.log` | `9ec980267d87e3d93f2620293ae7490e1b30c99bb88327e275de6f6445bde884` | log, partial (10,17) run |
| `logs/leafc_m10_a17_P_part10-4_cells0of2.log` | `61e32a9796e202f75a11daa652ca224e832f2148acd290b18267c10bbb3f5fe4` | log, partial (10,17) run |
| `logs/leafc_m10_a17_P_part10-4_cells1of2.log` | `36e7c1545a4d048a83a5b62518913881cd9292c8a318b09a7de643541986754e` | log, partial (10,17) run |
| `logs/leafc_m10_a17_P_part9-3_cells0of2.log` | `f4d4234c6ab03113dbd68d34eedb1e1bd8b5646723a01f9952cbd9b7b5bfa045` | log, partial (10,17) run |
| `logs/leafc_m10_a17_P_part9-3_cells1of2.log` | `5c5c7febe94ca97bb43d9a3716e764b94fb663ce4ae74eb939fbe08d78841fe4` | log, partial (10,17) run |
| `logs/leafc_m5_a7_F.log` | `26bd4969ebe6d6bce073c8a17d1be5d8aca181b80e2d6702dda823f949910c49` | log of run_leafc.py |
| `logs/leafc_m5_a7_P.log` | `e010886c3342e8ff4cfb6ed6b98204f0d5e12f3981e687947c04c1591f8daa39` | log of run_leafc.py |
| `logs/leafc_m6_a8_F.log` | `b6d629a45ef4462161f830860a8b06d8744c0534d56501c59991d7d8f6c67b4b` | log of run_leafc.py |
| `logs/leafc_m6_a8_P.log` | `15b6eb943392de393ebe591de1a1a1c5b91c89b1d61f659dfc1d1d2981303109` | log of run_leafc.py |
| `logs/leafc_m7_a11_F.log` | `e59dc8e7172c05608b16e035f5dad7b34d49c6317182ac76cffbaf7ad16cbd2d` | log of run_leafc.py |
| `logs/leafc_m7_a11_P.log` | `a8a0662095716df9f54fba764f2b4c602e5ebb826d491515e806eaee608605e7` | log of run_leafc.py |
| `logs/leafc_m8_a13_F.log` | `b3f7df04339970603bfd34d57fed1f9115e78129dbc0bed035c26c928ed69bdd` | log of run_leafc.py |
| `logs/leafc_m8_a13_P.log` | `4399265961df8022d34b228049cc39807a0ccd40747b2451ce0c64ee127082e9` | log of run_leafc.py |
| `logs/leafc_m9_a15_F.log` | `3f691e6917fd946356bdd1a624aeccf78267c75a12f53ef5078d8ced616d7680` | log of run_leafc.py |
| `logs/merge_m10_a17_P_part10-4.log` | `ef473ca96ada1351ac6085abbdad29e7509af6db7267d4358ebf4398e46bc2a5` | log, partial (10,17) run |
| `logs/merge_m10_a17_P_part9-3.log` | `73677db5cdc8f5682beb18b166bde2b1842d1bbd94e760016fcb971a2da6ea63` | log, partial (10,17) run |
| `logs/sanity_K.log` | `dbeaa96918f45a224883775e7681649f490b269c1b57c8d9700a2022f1e07f58` | log of sanity_K.py |
| `logs/strict_r7_t11.log` | `299b179aaa18d2f3162bc87646299027328c76c5380abf3ccf5163333fba6419` | log of strict.py |
| `logs/strict_r8_t13.log` | `6f22b4e046deb74391eaba5b562c5de2b67d9123a92dcf1b4abf5e818c824c75` | log of strict.py |
| `logs/strict_r9_t15.log` | `6de8249cd5121840a82926ee6d629a3c80eaa99a7c2c6613ffb879b23d08d376` | log of strict.py |
| `logs/test_controls.log` | `0e693dfade75f1bdd530dc16029516be356ac63096f197d96c808c24a7537721` | log of test_controls.py (CONTROLS: ALL BEHAVE) |
| `verify/README.md` | `9b7152203696df0cfabfaef3bc4fb91167fc52871bfb9c853433b34262bdd99f` | blind verifier: report (VERIFIED), method, trust base |
| `verify/VERIFIER.md` | `75be948ff758223cc34dbdc6fd45417ce80af8473fd3dd80f2ea7da4220c84be` | blind verifier: checklist written before code |
| `verify/census.c` | `dac58df893b3aa6bdaa0518187456b220c002e170d5092185b8465ea9bdc26b6` | blind verifier: exact GMP census (--exact) |
| `verify/extra_pycheck.py` | `27561b8eed2f98ef6b828bbcd046aad0b3e0c06016bc8553aaa22e72276240e7` | blind verifier: Python census of H^(9,15)_3 and H^(8,16)_2 |
| `verify/logs/dev_filter_mode_m9_a15.log` | `d0aeef4bf95441e0918bf3aab3ff41e0a839c008f64d790388337cb16047c0ff` | blind verifier: filter-mode development run (not part of the verdict) |
| `verify/logs/extra_pycheck.log` | `2edbcbee44b6d5c6497e875de4e4d9bc2c4c73c037cabe8606bc9397bb2ca7fc` | blind verifier: EXTRA CROSS-CHECK OK |
| `verify/logs/verify_run.log` | `259c1381642f84aceb307da750935511596926444365edeaaaf4d7eec4bce586` | blind verifier: final run, 89 checks, VERIFIED |
| `verify/logs/verify_run_prelim.log` | `b097b2db992c7a6acdfe513c72e735a82993e31ca4bebbaec44c18826f73335b` | blind verifier: earlier full run (identical check lines) |
| `verify/manifest.json` | `37053cc80d8032e579b3f971019bbd0d0db5dd2ee734b8584597b14f663a1a58` | blind verifier: claim, certificates, command |
| `verify/verify.py` | `bcaed83be50944e9664a98e3e13879b28a69049c959b369c9dffd11478bbfedc` | blind verifier: exact Python checker (K0-K4) |
| `addendum/assembly_checks.py` | `1a854589a60b9859c37ed9c8068613b0de5896f4c3544f19302b06b4dabf656f` | **this addendum: S2/S1 second implementation, certificate structure, sanity checks** |
| `addendum/logs/assembly_checks.log` | `98d1e3b3704c3215ca9003eae214438d6cd745feb4a3b71a2774f66ef5548624` | **its log: ASSEMBLY CHECKS: ALL PASS** |
| `../gluing/GLUING.md` | `e14a5f2a931165c6a4796d4a52f471495572ecad288bf89300eb1c48d032b3b9` | **Theorem G (4.0), Corollary 5.1, Lemmas 2.1–2.3, 3.1–3.3** |
| `../gluing/review2/REPORT.md` | `317755d85ef98cbaf75468776f4cdd1cc98d09ef99a868cd8d94bfe16544dafc` | review of GLUING.md e14a5f2a…: correct (same operator) |
| `../order5/order-kernel/MANUSCRIPT.md` | `ad652fdc3ade1e36be56c47a6134b8ad6bd8ccdd2153585ae822634663cc711b` | **MS: L0–L3, R1, Lemma 3.1, (3.1), Lemma 3.2, Lemma T, Lemma V, C1–C3** |
| `../order5/order-kernel/supplement/L4-PROOF.md` | `1b01e161d911935d7399b53fb4d211041190b7704dee9d144950fe62bc8f2b86` | **L4-TN and Remark 6.4** |
| `../order5/order-kernel/referee3/round2/REPORT.md` | `092c794781b07c21de9cbd3339d85eda18c5e2915a314a3a4ff92e0e55b309ac` | review of MS ad652fdc… and L4-PROOF 1b01e161…: pass (same operator) |
| `../order6-kernel/ADDENDUM.md` | `9bf4add451af5cf996de45e2aa7b59db09ffea06d1166a155c0f24a1a62b8e21` | first statement of the window (§3.1) and general-r C3 (§5); attribution |
| `../order6-kernel/referee2/round1/REPORT.md` | `c764fe4dbf728aafb84c17b89358696717512fd1f4460253883ddd9790e6fa8c` | review of the order-6 addendum 9bf4add4…: pass (same operator) |
| `../order6-kernel/STATEMENT.md` | `e78b1898a5d96bd19c7889e9b8fec10996ca6c2c8ca3267618ec5909bf7f953c` | source of the verbatim quotations in §0.1 |
| `../order5/order-kernel/literature/primary-quotes.md` | `f6969e72ca093d1f2431fb5ce3b5d742fa9e613e1a25e1ebe4cf10b115bd024b` | verbatim Conjecture 2.12, Brenti's TP definition, Mao Thm 2.5 |
| `../order5/order-kernel/hunter/witnesses_final.json` | `376565bd237ff2174516a403a8be6d406acc097d84cff13143645bf069c3070a` | recorded negatives of K (controls in assembly_checks.py) |
| `../order5/order-kernel/theory/PROOF-DRAFT.md` | `de768012a54f6827887ed4c1d551a5cf02a6be65e950963bdbc58cd2aa93f85f` | origin of Theorem G; Ω, Ω°, G* (§1, L5); thresholds w(m) (§4.2) |
| `../order5/order-kernel/theory/wronsk_table.txt` | `2524ad1669598d6effbbd43c8bd6a81b9c174d415f20f6cb5490d67a58f98459` | Wronskian thresholds w(m), m ≤ 8 (choice of θ only) |
| `../order5/order-kernel/theory/wronsk_m9_10.txt` | `7486a9936e8d2220c767e4052999375d44fd451ef27abb8e06dcf95c38c34c2c` | Wronskian thresholds w(9), w(10) (choice of θ only) |
