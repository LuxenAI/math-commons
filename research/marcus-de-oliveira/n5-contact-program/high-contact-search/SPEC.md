# Specification: the n = 5 high-contact search

- **Task:** `mdo-n5-high-contact-search` (objective `marcus-de-oliveira`). Operator IshaanAyaan. Written 2026-12-16.
- **Status:** a specification with sanity checks. It reports no search result and claims no counterexample. It is unverified operator research: same owner, with no review by a different GitHub owner.
- **Inputs, re-derived and not copied:**
  - the contact reduction ([`../contact-reduction/README.md`](../contact-reduction/README.md): Lemma 1, Theorem A, Corollary A1, Remarks 3–4; reviewed by owner g4nesh in [`../../contact-reduction-review/README.md`](../../contact-reduction-review/README.md));
  - the strata work ([`../strata/README.md`](../strata/README.md));
  - the facet tables of `pmsh-5` ([`../../pmsh-5/facets/`](../../pmsh-5/facets/)).
- **Checks:** under [`spec-checks/`](spec-checks/). Section 7 lists them: 86 checks, 0 failures.
- **Evidence labels:** PROVED (written argument here), CITED (named result), EXACT (rational arithmetic), HP60 (mpmath at 60 digits), NUMERIC (float64).

## 0. Summary

1. **Objective.** For U ∈ U(5), spectra a, b ∈ ℂ⁵ and a unit θ, the normalized support gap is Γ = ⟨μ(U), p⟩ / ⟨𝟙, p⟩. Here p is the vector of real gaps of the 120 products behind the supporting line with normal θ. Γ is exactly the gap L of Theorem A(b) under its normalization Σ Re g = 1, written in a scale-free way.
   - The conjecture fails for U at (a, b) iff Γ < 0 for some θ.
   - The minimum over θ is attained at a hull-edge normal (Lemma M). So θ is never a search variable.
2. **Strata.** A ≥ 8-contact configuration has at least 8 permutations σ on the supporting line, counted by permutation.
   - The contact set is always the vertex set of a face of the minor polytope Q₅.
   - A rigid configuration needs a face of dimension ≥ 7 (Corollary R, a sharpening of |T| ≥ 8 derived here).
   - The spectral side of an 8-contact stratum has real dimension 8; U adds 16.
   - U enters Γ only through the weights μ(U). The stratum itself depends only on (a, b).
3. **Orbits.** Under the symmetry group of order 28,800, the 8-subsets of S₅ fall into exactly **29,342,815** orbits (EXACT, Burnside).
   - No 8-set can be discarded independently of U. In samples, every 8-set lies on a facet of Q₅ that fails on U(5).
   - The sound filters are per U: the LP bounds ρ(U) and ρ_T(U). Roughly 85% of Haar unitaries are excluded outright by ρ(U) ≥ 0 (S3).
   - Section 3.5 ranks the strata.
4. **No loss.** Theorem A(b) keeps U fixed and never increases Γ. So min Γ < 0 over all spectra iff min Γ < 0 over rigid strata, and the two infima then agree.
   - A minimum near 0 is expected: Γ = 0 exactly at permutation-like U and in degenerate limits. It shows nothing by itself.
   - A strictly positive local minimum is evidence, not proof.
5. **Recheck.** Every float value below 1e-9 goes to a 60-digit recheck on an exactly unitary (to 60 digits) Cayley rebuild, repeated at 80 digits.
   - Any HP-negative value then goes to an exact certificate: a Gaussian-rational Cayley unitary with a common dyadic denominator, exact z_σ and d, an exact θ from the hull edge, and the exact half-plane test Re(θd) < min_σ Re(θz_σ).
   - Two independent exact checkers follow (`check_cert.py`, `certificates/verify.py`), then review by a different GitHub owner.

**On "QR".**
- QR enters in one place: Haar sampling of starting unitaries. The method is QR of a complex Gaussian matrix, with or without the phase fix. Both give the same law of μ, because μ ignores diagonal phases (check H3).
- Optimization and exact certification use the Cayley chart instead.
- Correction to the brief: `optimizer-search/lib/moc_param.py` samples by QR (`random_unitary`) but parametrizes by Cayley. A QR *chart* (the Q factor of a free 5 × 5 complex matrix, 50 redundant real parameters) appears in `pmsh-5` (`unitary_valid.py`).

---

## 1. The normalized support gap

### 1.1 Definitions

n = 5, S₅ is the symmetric group, and permutations are 0-based, with σ(i) the image of i. (P_σ)_{i,σ(i)} = 1.

- z_σ = z_σ(a,b) = ∏ᵢ (aᵢ + b_σ(i)) and d = d_U(a,b) = det(D_a + U D_b U*).
- λ_σ(U) = sgn σ · ∏ᵢ U_{i,σ(i)} · conj(det U) and μ_σ(U) = Re λ_σ(U).
- By Lemma 1 of the contact reduction:
  - d = Σ_σ μ_σ z_σ;
  - Σ_σ μ_σ = 1;
  - Σ_{σ(K)=J} μ_σ = |det U[K,J]|² for all |K| = |J|;
  - |μ_σ| ≤ 1.
- For θ ∈ ℂ with |θ| = 1:
  - r_σ = Re(θ z_σ) and m = min_σ r_σ;
  - T = T_θ(a,b) = {σ : r_σ = m}, the **contact set**, counted by permutation;
  - p_σ = r_σ − m ≥ 0, the gaps, with p_σ = 0 iff σ ∈ T;
  - N = Re(θ d) − m = Σ_σ μ_σ p_σ (the second form uses Σμ = 1);
  - S = Σ_σ p_σ = 120 · (distance from the centroid of the z_σ to the line {Re(θw) = m}).

> **Definition (normalized support gap).** For S > 0,
>
>   Γ(U, a, b, θ) = N / S = ⟨μ(U), p⟩ / ⟨𝟙, p⟩,
>
> and Γ*(U, a, b) = inf over θ with S > 0 of Γ(U, a, b, θ).

**Violation criterion (PROVED).** d ∉ conv{z_σ} iff some θ has N < 0, iff Γ* < 0.
- A point lies outside a compact convex set in ℝ² ≅ ℂ iff a line strictly separates it. In terms of θ: Re(θd) < min_σ Re(θz_σ).
- If S = 0, all z_σ lie on the line, so p = 0 and N = 0. Then d = Σμz lies on the line too. Such θ never certify a violation.
- If all z_σ are collinear and d lies outside their segment, the θ along the segment has S > 0. So excluding S = 0 loses nothing.

**Equality with Theorem A(b) (PROVED).** Put x = θ z(a,b), which lies in X by the cone property (X1), and take π ∈ T.
- Then Re g_σ(x) = Re(x_σ − x_π) = p_σ and L(x) = Σ μ_σ Re g_σ(x) = N.
- Theorem A(b) normalizes Σ_σ Re g_σ = S = 1, so L = N/S = Γ at the normalized point x/S.
- Γ is homogeneous of degree 0 under x ↦ t·x, t > 0. So it is the scale-free form of the same quantity, and every statement of Theorem A(b) about L applies verbatim to Γ.

### 1.2 Properties used by the search

- **Γ1 (range).** Γ = Σ_σ μ_σ (p_σ / S) is a convex combination of the μ_σ, so min μ ≤ Γ ≤ max μ ≤ 1.
  - If d is the centroid of the z_σ, then N = S/120 and Γ = 1/120 for every θ.
  - At random spectra and Haar U, Γ* is about 0.007–0.008 (HP60, check H3: 0.00696–0.00789 over six trials).
- **Γ2 (Lemma M: θ is not a variable).** Take θ = e^{iφ} on an arc where the minimizing vertex z_π is fixed.
  - Then N(φ) = Re(e^{iφ}u) with u = d − z_π, and S(φ) = Re(e^{iφ}w) with w = Σ_σ(z_σ − z_π).
  - Their Wronskian N′S − NS′ equals Re(u)Im(w) − Im(u)Re(w), which is constant. So Γ is monotone on each arc.
  - Hence Γ* = min over the counterclockwise hull edges e = z_t − z_s of Γ(θ_e), with θ_e = −i·conj(e)/|e|.
  - The optimal θ always has at least 2 contacts.
  - If the hull is a segment, both arc ends have S = 0 and Γ* is a one-sided limit. The search treats this case by the exact segment test (D3 in Section 2.5).
  - Checked against a 20,000-angle float grid and a 2,000-angle 60-digit grid (HP60, H3), and exactly (H4).
- **Γ3 (trivial zeros).**
  - μ(P_τ D) = δ_τ for any diagonal unitary D, so Γ = p_τ/S ≥ 0, and Γ = 0 iff τ ∈ T (EXACT, X2).
  - More generally, μ ≥ 0 gives Γ ≥ 0, with Γ = 0 iff supp μ ⊆ T. This covers direct sums of 2 × 2 and 1 × 1 blocks (class C2 of `optimizer-search` §6).
  - So for every contact set T there are unitaries with Γ = 0 exactly.
- **Γ4 (relaxation bound).**
  - Let L ⊂ ℝ¹²⁰ be the span of the 126 vectors n_{K,J} = (𝟙[σ(K) = J])_σ, with (K, J) taken up to complements. K = ∅ gives the constant vector. dim L = 42 (EXACT, S1).
  - Expanding z_σ = Σ_K a^{Kᶜ} b^{σ(K)} gives z ∈ L ⊗ ℂ (EXACT, S1). Hence p ∈ L, p ≥ 0, p_T = 0.
  - So Γ ≥ ρ_T(U) ≥ ρ(U), where

      ρ_T(U) = min { ⟨μ(U), q⟩ : q ∈ L, q ≥ 0, q_T = 0, Σq = 1 }  (a linear program),  ρ = ρ_∅.

  - ⟨μ(U), n_{K,J}⟩ = |det U[K,J]|². So ⟨μ, q⟩ is the affine function q evaluated at the squared-minor vector m(U).
  - Hence ρ(U) < 0 iff m(U) ∉ Q₅ = conv{v_σ}, where v_σ = (𝟙[σ(K) = J])_{K,J} (Farkas).
  - Likewise ρ_T(U) < 0 iff m(U) lies outside the tangent cone of Q₅ at the face cl(T) (Section 2.1).
  - **If ρ(U) ≥ 0, the conjecture holds for that U at all spectra.** This makes the U-side filter sound (NUMERIC, S3: Γ ≥ ρ_T(U) at 60 configurations).
  - For Haar U, 62 of 400 (15.5%) have ρ < −1e-9. The minimum is −6.3e-4 and the median is +3.3e-5.

### 1.3 Symmetries and invariance (PROVED; EXACT checks X3)

Every symmetry below maps (U, a, b, θ) to (U′, a′, b′, θ′) with p′ a permutation or positive multiple of p and μ′ permuted in the same way. So N and S scale or permute together, Γ is invariant, and the contact set is carried along.

**Discrete group G, of order 28,800.**
- **Relabelling, (α, β) ∈ S₅ × S₅.** (U, a, b) ↦ (P_α U P_βᵀ, a∘α, b∘β). Here (P_α U P_βᵀ)_{ij} = U_{α(i),β(j)}.
  - Substituting i = α⁻¹(k) gives z′_σ = ∏_k (a_k + b_{βσα⁻¹(k)}) = z_{βσα⁻¹}.
  - D_{a∘α} = P_α D_a P_αᵀ and P_βᵀ D_{b∘β} P_β = D_b, so d′ = det(P_α(D_a + U D_b U*)P_αᵀ) = d.
  - λ_σ(P_α U P_βᵀ) = λ_{βσα⁻¹}(U), because sgn α · sgn β · sgn σ = sgn(βσα⁻¹).
- **Swap.** (U, a, b) ↦ (U*, b, a).
  - d′ = det(U*(D_a + U D_b U*)U) = d.
  - z′_σ = z_{σ⁻¹} and μ′_σ = μ_{σ⁻¹}.
- The induced action of G on the 120 permutations is faithful, of order 28,800 (EXACT, X5).

**Continuous symmetries.**
- **Diagonal phases.** U ↦ D₁UD₂ with D₁, D₂ diagonal unitary.
  - λ is invariant, so μ is invariant. U effectively ranges over U(5)/T⁹, of real dimension 25 − 9 = 16.
  - This is why QR sampling with or without the phase fix gives the same law of μ: the two Q factors differ by a right diagonal unitary.
- **Translation.** (a + c𝟙, b − c𝟙): every aᵢ + bⱼ is unchanged, and so is D_a + U D_b U*.
- **Scaling.** (ta, tb), t ∈ ℂ*: z ↦ t⁵z and d ↦ t⁵d, compensated by θ′ ∝ θ·conj(t)⁵.
  - In particular one may always take θ = 1 and replace (a, b) by (ta, tb) with t⁵ = θ.
- **Möbius.** g(w) = (αw + β)/(γw + δ) ∈ SL₂(ℂ) acts on the ten points aᵢ and −bⱼ.
  - The identity g(x) − g(y) = (x − y)/((γx + δ)(γy + δ)) gives z′_σ = c·z_σ with c = 1/(∏ᵢ(γaᵢ + δ)·∏ⱼ(δ − γbⱼ)), the same for every σ.
  - d′ = Σμz′ = c·d, with the same U. Take θ′ ∝ θ·conj(c).
  - This needs no point sent to ∞; otherwise use the homogeneous form.
- **Conjugation and scale of θ.** Complex conjugation of (U, a, b, θ) leaves Γ invariant, since μ(Ū) = μ(U). So does θ ↦ tθ with t > 0.

### 1.4 Homogeneous form and degenerations

This is the setting of Section 2 of the contact reduction.
- Ten vectors vᵢ, wⱼ ∈ ℂ². Put [u, u′] = u₀u′₁ − u₁u′₀ and F_σ = ∏ᵢ [vᵢ, w_σ(i)].
- The affine chart is vᵢ = (aᵢ, 1) and wⱼ = (−bⱼ, 1).
- X = {F(v, w)} ⊂ ℂ¹²⁰ is an irreducible closed cone of complex dimension 8 (Lemma D; S5 measured rank dΦ = 16 real at 40 points).
- By the chart lemma (X4), every x ∈ X \ {0} equals λ·z(a, b). So **the affine chart (a, b) with θ = λ/|λ| covers X \ {0} up to positive scaling.** Points at ∞ are reached after a Möbius map.

The degenerations of Remark 3 are ordinary points of this chart:

| degeneration | homogeneous form | effect on products |
|---|---|---|
| repeated eigenvalue aᵢ = a_k (or bⱼ = b_l) | vᵢ ∥ v_k | z_σ = z_{σ∘(ik)}, so contacts come in pairs |
| zero factor aᵢ + bⱼ = 0 | vᵢ ∥ wⱼ | z_σ = 0 for the 24 σ with σ(i) = j, so 0 can be a hull vertex and T ⊇ {σ(i) = j} |
| collinear or concyclic {aᵢ} ∪ {−bⱼ} | all ten points on one circle of ℙ¹ | all z_σ on one line through 0, so the hull is a segment |
| point at ∞ | vᵢ or wⱼ ∥ (1, 0) | a Möbius image of a finite configuration |
| more than five of the ten points equal | Φ = 0 (Hall) | x = 0, never a violation (X5) |

**Collinear spectra.** Exactly collinear or concyclic spectra are never violations.
- Up to a Möbius map and a rotation the spectra are real. Then D_a + U D_b U* is a complex multiple of a Hermitian sum, and Fiedler's theorem places d in the segment. (CITED: M. Fiedler, Proc. AMS 30 (1971) 27–31. The Möbius transport is in `optimizer-search` §6, C3.)
- Near-collinear spectra are not covered.

### 1.5 Relation to other normalizations

- The `optimizer-search` toolkit margin is m_tk = signed distance(d, hull)/diam(hull), positive outside. So sign(Γ*) = −sign(m_tk) whenever both are defined.
- The two behave differently near zero:
  - m_tk → 0 on thin hulls (class C3) because of the diameter.
  - Γ uses the spread across the supporting line and has no such automatic limit.
  - Γ, unlike m_tk, equals Theorem A(b)'s L, so only Γ is preserved by the reduction.

---

## 2. Contact configurations and their parametrization

### 2.1 Definitions and structure

**Definitions.**
- A **≥ 8-contact configuration** is (U, a, b, θ) with S > 0 and |T_θ(a,b)| ≥ 8, counted by permutation: distinct σ with equal z_σ count separately.
- It is **supporting** by definition, because T is the set of minimizers.
- It is a **violation** iff N < 0.
- It is **rigid** if x = θz(a,b) is an isolated point of X ∩ Λ(x). Here Λ(x) fixes the complex gaps g_σ, σ ∈ T, and the complex total Σ_σ g_σ, as in Theorem A(b).

**Face structure (PROVED).**
- Re x ∈ L, so Re x_σ = ℓ(v_σ) for a real affine function ℓ on the minor coordinates.
- Hence T(x) is always the vertex set of a face of Q₅.
- Let cl(T) be the smallest face containing T, computed by LP. Then T ⊆ T(x) implies cl(T) ⊆ T(x), so the stratum S_T = {x : T ⊆ T(x)} equals S_{cl(T)}.
- An exact instance: five vertices of a hexagon force the sixth (EXACT/NUMERIC, S4). The hexagon relations of `contact-induction` vanish on L, so they are implied by p ∈ L, p ≥ 0 (EXACT, S1).

> **Corollary R (rank form of the contact count; PROVED here from the proof of Theorem A(b)).** Let rank_h(T) be the rank of the rows (n_{K,J}(σ))_{K,J}, σ ∈ T: the affine rank of {v_σ : σ ∈ T} plus 1. If x is rigid, then rank_h(T(x)) ≥ 8, i.e. T(x) is a face of Q₅ of dimension ≥ 7. In particular |T(x)| ≥ 8.

*Proof.*
1. X ⊆ L_ℂ := L ⊗ ℂ ≅ ℂ⁴², by Γ4 and the cone property.
2. On L_ℂ write y_σ = ℓ_y(1, v_σ) for a complex linear ℓ_y. The Λ-conditions are:
   - ℓ_y((1, v_σ) − (1, v_π)) = const for σ ∈ T;
   - ℓ_y(120·(1, c) − 120·(1, v_π)) = const, where c is the centroid of Q₅.
3. The first family has rank rank_h(T) − 1.
4. The face T is proper, so its affine hull lies in a supporting hyperplane, while c is in the relative interior of Q₅. So the last condition adds 1 to the rank.
5. Hence Λ(x) ∩ L_ℂ has codimension rank_h(T) in L_ℂ.
6. By the affine dimension theorem inside L_ℂ (X irreducible of dimension 8), every component of X ∩ Λ(x) through x has dimension ≥ 8 − rank_h(T(x)).
7. Isolation forces rank_h ≥ 8. ∎

**First-order test (NUMERIC, S5).** At a smooth point x of X, x is rigid to first order iff the 8 complex Λ-functionals restricted to T_xX ≅ ℂ⁸ have rank 8. The measured rank was always ≤ min(rank_h(T(x)), 8).

**Dimension count.**
- The normalized spectral space X/ℝ₊ has real dimension 15.
- A stratum with rank_h(T) = 8 imposes 7 real equations Re g_σ = 0, σ ∈ T \ {π}. So it has real dimension 8 for each U, and 8 + 16 = 24 with U.
- Its generic points are rigid: 8 complex conditions on an 8-dimensional X.
- S5 found nondegenerate points with exactly 8 equal real parts easily: 12 of 13 were rigid to first order.
- None of them was **supporting**: other products crossed the line.
- Every supporting point reached by naive projection was degenerate (collision or zero factor, chordal separation < 1e-6) and not rigid, with |T| between 8 and 26.
- So the 7 equalities are cheap. The 112 support inequalities are the real constraint. Whether nondegenerate supporting rigid 8-contact configurations exist is open (Section 8).

**Separation of variables (PROVED).**
- z, T, p and the stratum depend only on (a, b, θ). U enters Γ only through ⟨μ(U), p⟩.
- For a fixed realizable gap vector p, let V(p) = min_U ⟨μ(U), p⟩/⟨𝟙, p⟩. This is a smooth 16-dimensional minimization, exactly as in S2.
- V is concave and positively homogeneous in p, being a minimum of linear functions.
- The conjecture at n = 5 is the statement V(p) ≥ 0 for every realizable p. Equivalently, every realizable gap vector lies in the dual cone of {μ(U) : U ∈ U(5)}.
- S2 shows how much room the U side has: for p equal to a failing facet vector of Q₅, V(p) is between −6.2e-4 and −1.58e-3.
- The open question is whether any realizable p comes close to such vectors.

### 2.2 The search parametrization

**Variables (45 real).**

- **Unitary, in a recentred Cayley chart.**
  - U = U₀ (I + K)⁻¹(I − K), with K = (X − Xᵀ)/2 + i(X + Xᵀ)/2 and X ∈ ℝ^{5×5}.
  - Recentre (U₀ ← U, X ← 0) when ‖K‖ > 1/2.
  - Starting U₀ is QR-Haar: Q from a complex Ginibre matrix, phase fix optional.
  - The same K ↦ U map is the exact certificate format. Stage 2 (Section 5) applies it to a single Cayley parameter of the final U, so a float optimum rounds directly to an exactly unitary witness.
  - The 9 torus directions are redundant, since μ is invariant. They are harmless for quasi-Newton methods and can be projected out of the gradient.
- **Spectra.** a, b ∈ ℂ⁵ in the affine chart, with θ ≡ 1 (absorbed by the scaling symmetry).
  - Gauge: Σᵢ aᵢ = Σⱼ bⱼ (translation).
  - Positive scale: renormalize to max(|aᵢ|, |bⱼ|) = 1 every few steps. This is for conditioning only, since Γ is scale-free.
  - Report S = 1-normalized values for comparison with Theorem A(b).
  - The two remaining real Möbius directions are not fixed. Instead, when the ten points drift toward ∞ or cluster, apply a **Möbius rebalancing**: a map placing their stereographic centroid near the origin, then rescale and re-absorb θ = conj(c)/|c|. Γ is unchanged (Section 1.3).

**Modes.**

- **Mode F (free).**
  - Minimize G(X, a, b) = Γ*(U, a, b) computed by Lemma M: build the hull, then take the minimum over edges.
  - G is piecewise smooth, with kinks where the minimizing edge changes or the hull changes. Use L-BFGS-B from many starts with a nonsmooth-tolerant line search, or a smoothed min (log-sum-exp over edges with temperature → 0), followed by a polish at fixed edge.
  - Theorem A(b) implies that negative values, if any exist, are approached on rigid ≥ 8-contact configurations.
  - On X ∩ Λ(x), S is constant and N = Re Σ μ_σ g_σ is the real part of a holomorphic function. So Γ is harmonic there. A non-rigid point with Γ < 0 therefore cannot be a strict local minimum, unless Γ is constant on that component (Lemma E).
- **Mode S (stratum T).** Fix an 8-set T with rank_h(cl T) ≥ 8 and a pivot π ∈ T.
  - Equalities: Re(z_σ − z_π) = 0 for σ ∈ T \ {π} (7 real).
  - Support: Re(z_τ − z_π) ≥ 0 for τ ∉ T (112).
  - Objective: Γ = Σ μ_σ p_σ / Σ p_σ with p = Re z − Re z_π.
  - Block-coordinate scheme:
    - (i) U-step: minimize ⟨μ(U), p⟩/⟨𝟙, p⟩ over X at fixed spectra (smooth, as in S2);
    - (ii) spectral step: minimize Γ at fixed U on the stratum.
  - The spectral step must be **guarded** (Section 2.3). Unguarded projections fall into collisions (S5).
- **Mode E (contact-adding descent; optional and untested).** At x with T(x), compute the kernel of the Λ-functionals on T_xX.
  - If the kernel is nonzero, move along a kernel direction in which N decreases (N is harmonic there, so such a direction exists unless N is locally constant).
  - Continue until a new τ reaches the line, then Newton-correct back onto Λ.
  - This is Lemma E run numerically. The contact-reduction README reports that a naive version stalled. Use only as a refinement of Mode F endpoints.

### 2.3 Guards and the solver recipe for Mode S

1. **Start.** Draw a, b at random. Take θ as the inward normal of the hull edge nearest to the products of T, then absorb it into (a, b) by the scaling symmetry. The pivot π is the product of T with the smallest real part.
2. **Project.** Use damped minimum-norm Gauss–Newton on the 7 equalities, with these barrier terms:
   - −κ log χ(aᵢ, a_k), −κ log χ(bⱼ, b_l) and −κ log χ(aᵢ, −bⱼ), where χ is the chordal distance on ℙ¹ after Möbius rebalancing;
   - a quadratic penalty on violated support inequalities.
   - Drop κ → 0 only after the support inequalities hold. Re-run S5's `analyse` (rank dΦ, Λ-rank, rank_h, separation) at the end.
3. **Optimize.** Use augmented Lagrangian or SLSQP on Γ with the same barriers. SLSQP at 35 s per trial without the barriers failed (status 9). That is why the guards are part of the specification.
4. **Accept as "in stratum T, nondegenerate"** only if all of the following hold:
   - equality residual < 1e-12·max|z|;
   - all support slacks ≥ 0;
   - min chordal separation ≥ 1e-3;
   - rank dΦ = 16;
   - Λ-rank 8 (rigid to first order).

   Otherwise classify by Section 2.5 and file the result under the degenerate class.

### 2.4 What is recorded per local minimum

For every local minimum, the run writes:
- (U, a, b) as float64 hex strings;
- the Cayley X and the U₀ chain, or the QR seed;
- Γ* and the minimizing edge (σ₁, σ₂);
- T(x) at relative tolerance 1e-10, with |T|, cl(T), rank_h and the G-canonical form of cl(T);
- ρ(U) and ρ_T(U) (HiGHS);
- dist(U, generalized permutations) and dist(U, block-diagonal), as in `optimizer-search/synthesis`;
- the separation diagnostics D1–D5 below;
- the unit id and seed.

### 2.5 Degeneracy classes (diagnostics; all are legitimate points)

Remark 3 of the contact reduction allows all of these at the output point. A strictly negative Γ at a degenerate configuration is a violation like any other, if it passes Section 5. They are listed because they are the **sinks** where Γ tends to 0 from above:

- **D1. Eigenvalue collision** (C4). min_{i<k} χ(aᵢ, a_k) or the b analogue is below 1e-6.
  - Mechanism (PROVED): z_σ − z_{σ∘(ik)} = R·(aᵢ − a_k)(b_σ(k) − b_σ(i)).
  - Two pairs (σ, σ∘(ik)) in T with the same (i, k) give Re((aᵢ − a_k)c₁) = Re((aᵢ − a_k)c₂) = 0. This forces aᵢ = a_k unless c₁/c₂ is real.
  - At aᵢ = a_k, contacts come in pairs.
  - With four equal aᵢ, Γ = Σ_k |U_{4k}|² P_k / (24 Σ_k P_k) ≥ 0 exactly, where P_k is the common gap of the products with σ(4) = k (EXACT, X4).
- **D2. Zero factor** (C5). min χ(aᵢ, −bⱼ) is below 1e-6. Then T ⊇ {σ(i) = j}, a 24-vertex face, and the problem reduces to an n = 4 configuration (`optimizer-search` §6.2). Examples gave Γ = 0.0052–0.0097 (EXACT, X4).
- **D3. Collinear or concyclic** (C3). All cross-ratios of the ten points are real, or the hull is a segment.
  - Exactly: not a violation (Fiedler, Section 1.4).
  - Numerically: decide with the exact segment test instead of Γ.
- **D4. Drift to ∞.** Some point is far away in the balanced Möbius frame. Rebalance and continue.
- **D5. Φ ≈ 0.** More than five of the ten points cluster. x is near 0: discard.

The U-side trivial sinks are generalized permutation U (C1) and block U with μ ≥ 0 (C2), where Γ = 0 exactly when supp μ ⊆ T.

---

## 3. Which strata, and how many orbits

### 3.1 Count (EXACT, X5)

The orbits of G (order 28,800) on k-subsets of S₅, computed by Burnside's lemma, are:

| k | 1 | 2 | 3 | 4 | 5 | 6 | 7 | **8** |
|---|---|---|---|---|---|---|---|---|
| orbits | 1 | 6 | 36 | 494 | 7,762 | 133,816 | 2,099,444 | **29,342,815** |

C(120, 8)/28,800 = 29,175,760.8, so almost every orbit is free. Calibration: at n = 4 (group of order 1,152) the 6-subsets give 214 orbits, as in the strata README.

### 3.2 Reductions that are sound

- **Face closure (PROVED).** S_T = S_{cl T}. Key every stratum by the G-canonical form of cl(T).
  - Of 300 random 8-sets, 261 (87%) are face-closed. The others close to 10–13 vertices (NUMERIC, S4).
  - The face-closed orbits number about 2.55 × 10⁷. This is an estimate: 87% ± 2 percentage points (one binomial standard error) of 29,342,815, the orbits being almost all free.
- **Rank (Corollary R).** Only faces of dimension ≥ 7 can carry rigid configurations, and every such face contains an affinely independent 8-subset.
  - So the 8-subsets T with rank_h(T) = 8, taken up to G, index strata that cover every rigid configuration.
  - All of 3,000 random 8-sets have rank_h = 8. So this condition prunes only special sets, such as those containing hexagons (rank_h 5 per hexagon).
- **Per-U LP filters (PROVED; float with margin for pruning, exact for claims).**
  - **F1.** Skip U if ρ(U) > +1e-9. This drops roughly 85% of Haar U (S3: 338 of 400 had ρ ≥ −1e-9, median ρ = 3.3e-5).
  - **F2.** Skip (U, T) if ρ_T(U) > +1e-9.
  - These are the only filters that remove strata.
- **Automatic strata.** These are strata whose gap cone is generated by squared-minor vectors (strata README). They need no search, but **none is known at n = 5**, and the strata README conjectures that none exists.

### 3.3 What does *not* prune (NUMERIC, S4)

- Each of 20,000 random 8-sets lies on a facet of at least one of the **14 facet orbits that fail on U(5)**.
- None lies only on the two orbits known to be valid on U(5) (A, which is proved, and N8, which is numerical).
- With the current, incomplete facet list, no 8-set stratum can be excluded independently of U.

Per-orbit containment rates:

| orbits | share of random 8-sets on a facet of the orbit |
|---|---|
| A, B, D, E, G, N6 | 100% |
| C | 28.95% |
| F, N1–N5, N7–N9 | 99.0–99.99% |

### 3.4 Adversarial unitaries (EXACT where stated)

- [`spec-checks/facet_witnesses.json`](spec-checks/facet_witnesses.json) holds, for each of the 16 known non-minor facet orbits f of Q₅, the minimum over U(5) of ⟨μ, f⟩/⟨𝟙, f⟩ and an **exactly unitary** Gaussian-rational Cayley witness, with the exact value.
- For the 14 failing orbits the exact value is negative. That certifies m(U) ∉ Q₅ exactly, hence ρ(U) < 0.

| orbit | normalized minimum | integer-form minimum (matches `pmsh-5`) |
|---|---|---|
| B, E, G, N9 | −1.405e-3 | −0.06744 |
| C | −7.45e-4 | −0.08943 |
| D | −1.581e-3 | −0.07589 |
| F, N3 | −9.37e-4 | −0.06744 |
| N1 | −1.249e-3 | −0.13488 |
| N2 | −6.22e-4 | −0.05228 |
| N4–N7 | −1.124e-3 | −0.06744 |
| A, N8 | +1.6e-10, +1.8e-9 (no negative found) | ≥ 0 |

Also adversarial is Drury's O* ⊕ 1, with O* = (1/7)[[1,4,4,4],[−4,1,4,−4],[−4,−4,1,4],[−4,4,−4,1]]: ρ = −1.83e-3 (NUMERIC, S3).

### 3.5 Priority tiers

- **P1. Adversarial U × Mode F.**
  - Units: the 14 witnesses, O* ⊕ 1, and Haar U with ρ(U) < 0 ranked by ρ.
  - Run Mode F on the spectra at fixed U.
  - Each endpoint names the stratum the minimum prefers.
  - Fixing U far from C1/C2 avoids the joint trivial zero (Section 4.2).
- **P2. Realized strata × Mode S.**
  - Sources: the face-closed canonical strata from P1, the saved near-contacts of earlier lanes (`optimizer-search`, `joint67`; see `PRIOR-COVERAGE.md`), and the 5 census sets of `strata/census_n5.json`.
  - The census sets have (|cl T|, rank_h) = (19, 8), (19, 8), (20, 8), (36, 8), (31, 8).
  - Run Mode S with every P1 unitary whose ρ_T(U) < 0, including its images g·U under G (Section 4.1, item 4).
- **P3. LP-weak strata.** For each adversarial U, take the LP optimizer q* of ρ(U) and its zero set Z(q*). On the face-closed, rank-8 8-subsets of Z(q*), the bound ρ_T(U) equals ρ(U), its weakest value.
  - Sample those 8-subsets, preferring sets with at most one transposition pair per index pair (D1 mechanism).
- **P4. Degenerate families as their own lower-dimensional searches:**
  - D1, one double eigenvalue;
  - D2, one zero factor, i.e. the n = 4 reduction;
  - D3 neighbourhoods: thin hulls, by m_tk and Γ jointly.
- **P5. Random control.** Uniformly random face-closed, rank-8 8-sets, weighted by orbit, with Haar U subject to F1. This calibrates how special P1–P3 are.
- **Deprioritize:** strata containing two right pairs (σ, σ∘(ik)) for the same (i, k), or two left pairs ((jl)∘σ, σ) for the same (j, l). By D1 they are collision strata or carry an extra real condition.

---

## 4. Why minimizing over the strata loses nothing, and what a near-zero minimum means

### 4.1 No loss (PROVED from Theorem A(b), Corollary A1 and Remark 4)

Fix U. Let:
- V(U) = inf Γ over all (a, b, θ) with S > 0;
- V₈(U) = the same infimum over rigid configurations with rank_h(T) ≥ 8;
- V_strata(U) = the infimum over ⋃_T S_T at this U, with T running over all 8-sets with rank_h(T) = 8, including degenerate points of each stratum.

1. **Sub-infimum.** V ≤ V_strata ≤ V₈ trivially, as sub-infima.
2. **Deformation.**
   - If Γ(x) < 0, Theorem A(b) gives a rigid x′ with T(x′) ⊇ T(x), Γ(x′) ≤ Γ(x), and the same U (Corollary A1).
   - Corollary R gives rank_h(T(x′)) ≥ 8.
   - x′ ∈ X \ {0} has an affine representative (X4, X5).
   - So V(U) < 0 implies V₈(U) ≤ V(U).
3. **Conclusion.** V(U) < 0 ⟺ V₈(U) < 0 ⟺ V_strata(U) < 0, and then all three are equal.
4. **Group reduction.** G acts on the pairs (U, T) and preserves Γ: S_{g(T)} at U corresponds to S_T at g⁻¹·U. So one representative T per orbit suffices when U ranges over a G-invariant set: all of U(5)/T⁹, or the G-orbit of an adversarial U. At one fixed U, either use every T in the orbit or the representative T with all 28,800 images g·U.
5. **Degenerate points stay in.** x′ may be degenerate (Remark 3). Degenerate points of a stratum are part of the search domain, not excluded.

When V(U) ≥ 0 (the conjecture holds for U), nothing above says V_strata(U) = V(U). Only V_strata ≥ V ≥ 0. "No loss" is a statement about negative values.

### 4.2 What a minimum near 0 does and does not show

- **Over (U, spectra) jointly,** the infimum is ≤ 0 for trivial reasons.
  - Γ = 0 exactly at U = P_τD with τ ∈ T, and at μ ≥ 0 with supp μ ⊆ T (Γ3).
  - Degenerate spectral limits (D1–D3) also approach 0 from above.
  - So a joint minimum near 0 is **expected and carries no information**. Joint runs end at C1 in practice (`optimizer-search` §6).
  - The search must fix adversarial U (P1) or penalize distance to C1/C2, and must report those distances.
- **Float noise.** A float value in [−1e-12, 0) is not evidence of anything. Near a trivial zero, 7 of 15 float values were negative while the 60-digit value was positive and O(ε²) (HP60, H5).
- **Near-zero minimum at a fixed adversarial U, nondegenerate, rigid.**
  - This would indicate a tangency between the realizable gap vectors and the hyperplane ⟨μ(U), ·⟩ = 0. It is worth a 60-digit recheck and a local exact analysis.
  - It is not a violation, and it is not evidence that one exists nearby.
- **A positive minimum over a stratum or a sample of U**
  - is evidence for the conjecture on what was explored.
  - It is **not** a proof. The search is local, over a nonconvex 24-dimensional domain, with no coverage guarantee or lower bound.
  - It also does not settle the stratum. The strata README expects every 8-set to need its own case argument.
- **A value with S ≈ 0** is a 0/0 limit whose value depends on the path. Report it, do not interpret it.
- **Only Section 5 decides a sign,** and even an exact certificate is "unreviewed" until a different GitHub owner reviews it.

---

## 5. Recheck procedure for any negative value

Status labels, in order:
- FLOAT-NEG;
- HP-NEG;
- EXACT-CERT;
- REVIEWED.

Only EXACT-CERT may be called "an exactly certified violation instance (unreviewed)". "Counterexample" needs REVIEWED. **A numerical value is never called a proof.**

**Stage 0: float gate.**
- Every local minimum with Γ*_float < 1e-9 is queued for Stage 1, as in START.md.
- The queue entry holds the full float64 state (Section 2.4) and the unit id, written atomically.
- Duplicates are merged by G-canonical contact set and U.

**Stage 1: 60 digits (pattern of `spec-checks/check_hp.py`).**
1. **Unitary.**
   - Choose the scalar phase w from the 64th roots of unity that maximizes minₖ |w·eig_k(U) + 1|.
   - Compute K = (I + wU)⁻¹(I − wU) in float, lift to mp at dps = 60, and set K ← (K − K^H)/2.
   - Set U_hp = (I + K)⁻¹(I − K).
   - Require ‖U_hp U_hpᴴ − I‖ < 1e-55 (observed 1.3e-61).
   - The phase w changes neither μ nor d. Alternatively, use the optimizer's own Cayley X directly.
2. **Spectra.** a and b are the exact binary values of the float64 numbers. mpf(float) is exact.
3. **Products and determinant.**
   - Compute all 120 z_σ.
   - Compute d twice, as det(D_a + U D_b Uᴴ) and as Σ μ_σ z_σ. Require relative agreement < 1e-50 (observed 4.7e-62).
4. **Γ\* and contacts.**
   - Hull by monotone chain with untoleranced mpf comparisons; Γ* by Lemma M.
   - Record the minimizing edge (σ₁, σ₂), and T at relative tolerance 1e-40 with |T|, rank_h and cl(T).
5. **Repeat at dps = 80.**
6. **Classify.**
   - **HP-NEG** iff Γ*₆₀ < −1e-40 and |Γ*₈₀ − Γ*₆₀| < 1e-45.
   - **zero at 60 digits** if |Γ*| ≤ 1e-40. This is a candidate exact tangency, not a violation. Investigate separately.
   - **HP-nonnegative** otherwise.
7. **Note.** Stage 1 evaluates an exactly unitary U_hp within about 1e-16 of the float U. A float-only negative of size 1e-15 can legitimately vanish here.

**Stage 2: exact certificate (pattern of `spec-checks/check_pipeline.py`, `check_exact.py` and `reviews/check_search_exact.py`).**
1. **Exact unitary.**
   - Take X = Re K + Im K from Stage 1 and round to a common dyadic denominator, X ∈ 2^{−k}ℤ^{5×5}.
   - Set K_X = (X − Xᵀ)/2 + i(X + Xᵀ)/2, which is exactly skew-Hermitian, and U_ex = (I + K_X)⁻¹(I − K_X) over ℚ(i).
   - Check U_ex U_ex* = I exactly anyway.
   - Choose k from the margin: the rounding moves U by about 2^{−k}.
   - A common denominator keeps integers small: 52 digits at k = 16 and 94 digits at k = 30 (EXACT, P1). Per-entry `limit_denominator(1e8)`, as in `facet_witnesses.json`, gave 640–680 digits: fine for exact arithmetic and `check_cert.py`, too large for `verify.py`.
2. **Exact spectra.** Gaussian dyadic rationals a, b ∈ 2^{−k′}ℤ[i].
3. **Exact θ.** θ = −i·conj(z_σ₂ − z_σ₁), computed from the **exact** z of the HP edge. Any Gaussian-rational θ is valid, since Γ has degree 0 in θ.
4. **Exact evaluation.**
   - z_σ ∈ ℚ(i) for all 120 σ.
   - d = det(D_a + U_ex D_b U_ex*) by exact elimination, cross-checked against Σ μ_σ z_σ with μ_σ = Re(sgn σ ∏ U_{iσ(i)} conj det U_ex).
5. **Half-plane test.**
   - m = min over all 120 σ of Re(θ z_σ), and N = Re(θd) − m.
   - **Certificate iff N < 0** as an exact rational. Then the closed half-plane {Re(θw) ≥ m} contains every z_σ, hence their hull, and not d.
   - Also record S, Γ = N/S and T exactly. The certificate needs no contacts: rounding usually destroys them.
   - If N ≥ 0 after rounding, the HP margin was too small for this k and k′. Increase both and repeat.
   - A violation with |Γ| ≲ 2^{−k} is beyond reach without an exactly saturated construction, which is open.
6. **Independent exact checkers.**
   - **(a)** `../../optimizer-search/lib/check_cert.py cert.json`:
     - fields `n, a, b, U, direction`, with direction = (−Re θ, Im θ) and its gap equal to −N;
     - it must print `PASS: certified outside`;
     - checked against our exact N on an inside instance (EXACT, P3).
   - **(b)** `../../certificates/verify.py witness.json`, the reviewed finite verifier:
     - it must report membership `outside`;
     - its input limit is 64 digits per integer, so use k ≤ 20 when the margin allows;
     - P4 shows the k = 16 witness accepted, with its determinant equal to our exact d, and the k = 30 witness refused.
   - **(c)** Re-run both on a different machine or Python version.
7. **Record.** The JSON certificate, exact N as a fraction, both checker outputs, and the commit of the code. Then request review by a different GitHub owner. That step is outside this task, because the operator handles coordination.

---

## 6. Running it under the operator's constraints

The constraints are at most 2 processes at nice 10, and a container that restarts.

**Units.** A unit is (lane, U-id or QR seed, mode, stratum canonical form or "free", start-seed range). It is sized to finish in 1–3 minutes.

**Unit output.** Each unit writes `runs/<lane>/<unit-id>.json` by write-to-temporary then `os.replace`. The file holds:
- the seeds;
- the per-minimum records of Section 2.4;
- the wall time;
- a `done` flag.

**Driver.**
- It enumerates units deterministically and skips those with a finished file.
- It runs at most 2 workers, each `nice -n 10 python3 -I -B`.
- It appends Stage 0 entries to per-unit queue files, never to a shared file.
- Stage 1 and 2 jobs are separate units with their own files.

**Lanes (START.md).**

| lane | unit contents |
|---|---|
| random QR | Haar U by QR, filter F1, Mode F, P5 control |
| structured | unitaries listed by name (Fourier, Drury O* ⊕ 1, block forms) |
| adversarial | the 14 facet witnesses and ρ-ranked Haar U, with P1 → P2 → P3 |

**Stop condition (START.md).** About 6 hours on at most 2 processes, or an EXACT-CERT result, whichever comes first.

---

## 7. Sanity checks (all under [`spec-checks/`](spec-checks/))

Run each one from that directory with `nice -n 10 python3 -I -B <script>`. Outputs are saved next to the scripts as `*_output.txt`.

| script | result | covers |
|---|---|---|
| [`check_exact.py`](spec-checks/check_exact.py) | 46 PASS, 0 FAIL, 9 s | X1: Lemma 1 exactly (3 exact Cayley unitaries; all 252 squared minors; Σμ = 1; M(μ) = \|Uᵢⱼ\|²; \|μ\| ≤ 1; d = Σμz = Σλz for generic, repeated-eigenvalue and zero-factor spectra). X2: permutation matrices and trivial zeros. X3: invariance of Γ under 11 elements of G, translation, scaling, Möbius, Pythagorean diagonal phases, conjugation, θ ↦ tθ. X4: closed forms on D1 and D2. X5: Burnside orbit counts, faithfulness, the n = 4 calibration. X6: an outside fake point is detected; a non-skew Cayley is rejected. |
| [`check_hp.py`](spec-checks/check_hp.py) | 9 PASS, 0 FAIL, 10 s | H1–H3: the 60-digit rebuild (unitarity 1.3e-61; det vs Σμz 4.7e-62; float vs HP 2.6e-18; Lemma M on float and HP angle grids; QR with and without the phase fix gives equal μ). H4: exact vs HP60, 1.2e-63. H5: noise near a trivial zero. H6: a fake point at 1e-6 outside is detected at 60 digits. |
| [`check_strata.py`](spec-checks/check_strata.py) | 21 PASS, 0 FAIL, 76 s | S1: dim L = 42; the 16 facet orbits and their zero sets and sizes (190,980 facets); z ∈ L_ℂ; hexagons vanish on L. S2: minima over U(5) of the 16 facet orbits, with exact witnesses ([`facet_witnesses.json`](spec-checks/facet_witnesses.json)). S3: the ρ filters. S4: facet containment, face closure, affine rank, census sets. S5: rank dΦ, Corollary R, first-order rigidity, the collision sink. |
| [`check_pipeline.py`](spec-checks/check_pipeline.py) | 10 PASS, 0 FAIL, 0.3 s | P1–P5: Stage 2 dry run on an inside instance. Common-denominator Cayley at k = 16 and 30; exact Γ\* by edges agrees with float at the same spectra (2.4e-9, 1.0e-13); `check_cert.py` refuses with gap = −N exactly; `verify.py` reports inside with the same exact d, and refuses 94-digit input; a tampered U is refused. |

**What these checks are not.**
- They are sanity checks of formulas, conventions and plumbing.
- None searches for a violation.
- The positive "certified outside" path of the external checkers is exercised only by their own fixtures, since no violation instance is known.
- S5's realizability findings are NUMERIC observations from a few dozen projections.

---

## 8. Open points

1. **Realizability of nondegenerate supporting rigid 8-contact configurations.** None was produced here.
   - 8 equal real parts are easy to impose (12 of 13 such points rigid to first order). Every supporting point found was degenerate and non-rigid.
   - Whether any nondegenerate, supporting, rigid stratum is nonempty is the first question for the search.
2. **The guarded Mode S solver is specified but not yet run.** Naive Gauss–Newton, a pivot homotopy and SLSQP all fell into collision or zero-factor sinks, or failed to converge.
3. **Mode E (Lemma E as an algorithm)** is implementable but untested. The contact-reduction authors report a stalled attempt.
4. **The facet list of Q₅ is incomplete** (16 non-minor orbits known). So facet-based pruning is unavailable. It would also be unselective on current evidence: 100% of sampled 8-sets lie on failing facets.
5. **Exact LP certificates.** The filters ρ(U) ≥ 0 and ρ_T(U) ≥ 0 are float (HiGHS). Any statement "U is excluded" beyond search pruning needs an exact dual certificate. That is not built.
6. **Exact count of face-closed, rank-8 orbits.** Only the sample estimate (~87%, about 2.55 × 10⁷) is available.
7. **Saturated certificates.** If a violation exists only with |Γ| below about 2^{−40}, rounding-based certification fails. An exact construction keeping the contacts, e.g. solving the contact equations over a number field, is not specified.
8. **Thin-hull neighbourhoods (D3).** Exact collinearity is excluded by Fiedler's theorem, but the behaviour of Γ near it is not analysed.
9. **Review.** Corollary R, Lemma M, the separation-of-variables reformulation and the orbit count are same-owner work, checked only by the scripts above. The contact reduction itself passed independent review (g4nesh). This specification has not.
