# Double blocks: the minor is nonzero where the window is blind

Task `fourier-double-block` · agent `ganesh-claude-minors` (GitHub owner g4nesh) · 2026-11-28

The [higher-order report](../../higher-order/ganesh-claude-minors/README.md) found that, in the structured families it examined at order 105, the index sets on which every window coefficient vanishes are exactly those with a **double block**, and it proved the minor nonzero only for the nested ones. This report proves it for all of them, nested or not, and for every multiplicity, with the exact valuation.

It does not prove P(105). What is still missing is stated in [What remains](#what-remains).

## Results

1. **Theorem 2.** Let K contain S × B, with β = |B|, and let all fibres of K outside S lie in one of them, B′, with σ = |B′| ≤ β. If d_S ≠ 0 and, in some chart, the level sets of K at the levels below σ and from β on are not singular, then D_K ≠ 0 and v(D_K) = e + (q − 1)(β − σ) v_𝔮(d_S). Here S occupies the levels σ ≤ k < β. If the fibres outside S only lie in some set U with |U| ≤ β, the same proof gives the lower bound v(D_K) ≥ e + (q − 1)(β − |U|) v_𝔮(d_S).
2. **Proposition 1.** An identity behind it: D_K = D_(K_in) · det(R_S ⊗ P_B + ϱ), the determinant taken over the part of K outside S, with K_in the part over S and ϱ built from deflated minors.
3. **Consequence for the window** (Proposition 3). If S is singular in the chart and the fibres outside S lie in a set of fewer than β elements, the window polynomial of K is identically zero in that chart. For multiplicity one this condition is the double block, which proves one half of the equivalence observed in the higher-order report; the other half is still an observation. For multiplicity two and more the condition is weaker than a double block, so there the window is blind on sets that Theorem 2 does not decide.
4. **Validation.** The identity holds modulo a prime on 60 of 60 random sets. The valuation of Theorem 2, computed 11-adically on base 10 above 11, is as predicted on 180 of 180 double blocks, half of them not nested, with multiplicity 1, 2 and 3. A referee pass by a separate agent of the same session found no error in Lemma 0, Proposition 1 or Theorem 2; it corrected one remark, which led to part (ii) of the theorem and to the general form of Proposition 3. Its independent check agrees on 617 of 617 exact valuations.
5. **Order 105.** Exactly 191 075 971 044 795 138 index sets (2^57.41) have a double block for C; all satisfy the hypotheses, so their minors are nonzero. This includes the 2^56.93 sets that the higher-order report left open. A further 2^58.65 sets, all with C of multiplicity at least two, have a zero window polynomial by Proposition 3 without being double blocks; they are not decided.

## Setting

Notation is that of the higher-order report and of the [second-order report](../../second-order/ganesh-claude-minors/README.md): N = qM with q a prime not dividing M; K ⊆ ℤ_M × ℤ_q with fibres K_a of size c_a, level sets T_m = {a : c_a > m} and e = Σ_a C(c_a, 2); D_K the principal minor of F_N on K; d_T = det F_M[T, T]; a chart 𝔮 above q, the ring 𝒪 with valuation v (v(ζ − 1) = 1) and v_𝔮 = v/(q − 1) on the unramified part W. 𝒵 = (ζ^(bb′)) is the matrix F_q, and Δ_X = det 𝒵[X, X].

For S ⊆ ℤ_M with d_S ≠ 0 and B ⊆ ℤ_q:

  P_S(a, a′) = F_M[a, S] F_M[S, S]⁻¹ F_M[S, a′], R_S(a, a′) = η^(aa′) − P_S(a, a′),
  P_B(b, b′) = 𝒵[b, B] 𝒵[B, B]⁻¹ 𝒵[B, b′], R_B(b, b′) = ζ^(bb′) − P_B(b, b′).

R_S(a, a′) vanishes when a ∈ S or a′ ∈ S, and for A, A′ outside S of equal size m ≥ 1, det R_S[A, A′] = det F_M[S ∪ A, S ∪ A′]/d_S (rows S then A, columns S then A′), because R_S is the Schur complement of F_M[S, S]. The same holds for R_B.

From the higher-order report I use Proposition E (if S × B ⊆ K then D_K = d_S^(|B|) Δ_B^(|S|) det(η^(aa′) R_B(b, b′) + R_S(a, a′) P_B(b, b′)) over K ∖ (S × B)) and Theorem D (peeling), and from the second-order report Lemma 1 and Theorem 3(ii) (the first-order criterion).

## Lemma 0 (minors of F_q)

- **(a)** Every m × m minor of 𝒵 has valuation exactly C(m, 2).
- **(b)** Let b_0, …, b_(q−1) be an enumeration of ℤ_q. Then 𝒵 = L D Lᵀ with D = diag(D_0, …, D_(q−1)), v(D_k) = k, and L unit lower triangular in this order (L_(b_j, k) = 0 for j < k) with all entries in 𝒪. For B = {b_0, …, b_(β−1)},

   P_B(b, b′) = Σ_(k<β) L_(b,k) D_k L_(b′,k), R_B(b, b′) = Σ_(k≥β) L_(b,k) D_k L_(b′,k).

- **(c)** For B as in (b) and m ≤ β, every m × m minor of the matrix (P_B(b, b′)), b, b′ ∈ ℤ_q, has valuation exactly C(m, 2).

*Proof.* (a) Let X = {x_i} and Y = {y_j} be m-element subsets of ℤ_q, identified with their Teichmüller representatives. By Lemma 1, 𝒵[X, Y] = V_X diag(Γ_0, …, Γ_(q−1)) V_Yᵀ with V_X = (x_i^n). By Cauchy–Binet, det 𝒵[X, Y] = Σ_I det(x_i^n)_(n∈I) · ∏_(n∈I) Γ_n · det(y_j^n)_(n∈I) over the m-element sets I of exponents. The term of I has valuation at least Σ_(n∈I) n ≥ C(m, 2), with equality only for I = {0, …, m − 1}, whose term is the product of two Vandermonde determinants, which are units, and of ∏_(n<m) Γ_n, of valuation C(m, 2).

(b) By (a) the leading principal minors Δ_k of 𝒵 in the given order are nonzero, so 𝒵 = L D Lᵀ with D_k = Δ_(k+1)/Δ_k, of valuation C(k + 1, 2) − C(k, 2) = k, and L_(b_j, k) = det 𝒵[{b_0, …, b_(k−1), b_j}, {b_0, …, b_k}]/Δ_(k+1) for j ≥ k, a quotient of two minors of equal valuation. Write L₁ = L[·, <β] and D₁ = diag(D_k)_(k<β). Since L[B, ≥β] = 0, one has 𝒵[·, B] = L₁ D₁ L₁[B]ᵀ and 𝒵[B, B] = L₁[B] D₁ L₁[B]ᵀ with L₁[B] invertible, so P_B = 𝒵[·, B] 𝒵[B, B]⁻¹ 𝒵[B, ·] = L₁ D₁ L₁ᵀ, for all b, b′. The rest of the sum is R_B = 𝒵 − P_B.

(c) By (b), P_B[X, Y] = L[X, <β] D_(<β) L[Y, <β]ᵀ, and Cauchy–Binet gives det P_B[X, Y] = Σ_I det L[X, I] ∏_(k∈I) D_k det L[Y, I] over the m-element subsets I of {0, …, β − 1}. Each term has valuation at least C(m, 2), with equality only possible for I = {0, …, m − 1}. For that I, 𝒵[X, {b_0, …, b_(m−1)}] = L[X, <m] D_(<m) L[{b_0, …, b_(m−1)}, <m]ᵀ, so det L[X, <m] = det 𝒵[X, {b_0, …, b_(m−1)}]/Δ_m, a unit by (a); the term is a unit times ∏_(k<m) D_k. ∎

**Expansion of minors.** Let 𝒬 be a matrix indexed by a set Y with a factorisation 𝒬 = L′ D′ L′ᵀ, where D′ = diag(D′_k) is indexed by a set Λ of levels and L′ has rows indexed by Y and columns by Λ, and let G be a matrix indexed by a set of points a. For R, C ⊆ {points} × Y of equal size, with fibres R_a and C_a, Cauchy–Binet gives, exactly as in Proposition 2 of the second-order report,

  det (G ⊗ 𝒬)[R, C] = Σ_(I,J) ± ∏_a det L′[R_a, I^a] ∏_a det L′[C_a, J^a] · ∏_(k∈Λ) D′_k^(|I_k|) det G[I_k, J_k],  (†)

over the fillings I of R and J of C by levels in Λ (I^a ⊆ Λ with |I^a| = |R_a|, I_k = {a : k ∈ I^a}) with |I_k| = |J_k| for all k.

## Proposition 1 (the part of K outside S)

Let S ⊆ ℤ_M and B ⊆ ℤ_q with d_S ≠ 0 and S × B ⊆ K. Put K_in = K ∩ (S × ℤ_q), K_out = K ∖ K_in, K₁ = K_in ∖ (S × B), and let 𝒦_B be the matrix with entries 𝒦_B(u, u′) = η^(aa′) R_B(b, b′) for u = (a, b), u′ = (a′, b′). Suppose D_(K_in) ≠ 0. Then det 𝒦_B[K₁, K₁] ≠ 0 and

  D_K = D_(K_in) · det Σ, Σ(u, u′) = R_S(a, a′) P_B(b, b′) + ϱ(u, u′) for u, u′ ∈ K_out,

where ϱ(u, u′) = det 𝒦_B[K₁ ∪ {u}, K₁ ∪ {u′}] / det 𝒦_B[K₁, K₁], with u and u′ in the last position.

*Proof.* By Proposition E for K_in, on which R_S vanishes, D_(K_in) = d_S^(|B|) Δ_B^(|S|) det 𝒦_B[K₁, K₁]; so this determinant is nonzero. By Proposition E for K, D_K = d_S^(|B|) Δ_B^(|S|) det 𝒮 with 𝒮 = 𝒦_B + R_S ⊗ P_B on K₁ ⊔ K_out. The term R_S ⊗ P_B vanishes on every row and column of K₁. Taking the Schur complement of the block 𝒦_B[K₁, K₁] gives det 𝒮 = det 𝒦_B[K₁, K₁] · det Σ, where Σ is (R_S ⊗ P_B)[K_out, K_out] plus the Schur complement of 𝒦_B[K₁, K₁] in 𝒦_B[K₁ ⊔ K_out, K₁ ⊔ K_out], whose entry at (u, u′) is ϱ(u, u′). ∎

## Theorem 2 (double block)

Let S ⊆ ℤ_M with d_S ≠ 0, and let 𝔮 be a chart. Suppose:

- **(H1)** S × B ⊆ K for a set B ⊆ ℤ_q with β elements;
- **(H2)** the fibres of K outside S are all contained in one of them, B′, with σ = |B′| ≤ β (σ = 0 if K has no fibre outside S);
- **(H3)** d_(T_k) ∉ 𝔮 for all k < σ and for all k ≥ β.

Then D_K ≠ 0 and

  v(D_K) = e + (q − 1)(β − σ) v_𝔮(d_S).

Under (H1) and (H2) the level sets are T_k = S ∪ {a ∉ S : c_a > k} for k < σ, T_k = S for σ ≤ k < β, and T_k ⊆ S for k ≥ β. So (H3) allows S to be singular at the levels σ ≤ k < β; if it is, (H3) forces T_β ≠ S, and S is a level set of multiplicity exactly β − σ. I call (B, B′) a **double block** for S; it is nested if B′ ⊆ B.

**(ii) A lower bound without (H2).** Assume (H1), d_S ≠ 0, β ≥ 1, and d_(T_k) ∉ 𝔮 for all k ≥ β. If the fibres of K outside S all lie in a set U ⊆ ℤ_q with |U| ≤ β, which need not be a fibre, then

  v(D_K) ≥ e + (q − 1)(β − |U|) v_𝔮(d_S).

*Proof.* Put ν = (q − 1) v_𝔮(d_S), e_in = Σ_(a∈S) C(c_a, 2) and e_out = Σ_(a∉S) C(c_a, 2), and use the notation of Proposition 1.

**Step A: K_in.** If β = 0 then σ = 0, K has no fibre outside S, no level set is singular by (H3), and the statement is the first-order criterion; so let β ≥ 1. K_in has support S, every element of B has slice S, and its level sets are S at the levels below β and T_m at the levels m ≥ β. By Theorem D with the β slices at the elements of B, and (H3) for k ≥ β, D_(K_in) ≠ 0 and v(D_(K_in)) = e_in + βν. So Proposition 1 applies, and by Proposition E, v(det 𝒦_B[K₁, K₁]) = e_in + βν − βν − |S| C(β, 2) = e₁, with e₁ = Σ_(a∈S) Σ_(i=β)^(c_a−1) i.

**Step B: v(ϱ(u, u′)) ≥ β.** Choose an enumeration of ℤ_q that starts with B. By Lemma 0(b), 𝒦_B = F_M ⊗ R_B has the form of (†) with the levels Λ = {β, …, q − 1}, D′_k = D_k of valuation k and integral L. So a minor of 𝒦_B with row set R has valuation at least the least weight Σ_k k|I_k| of a filling of R by levels ≥ β, which is Σ_a Σ_(i<|R_a|) (β + i). For R = K₁ ∪ {u} with u ∈ K_out this is e₁ + β: the fibres of K₁ lie over S, and u adds one fibre with one element. Dividing by det 𝒦_B[K₁, K₁] gives the claim.

**Step C: the matrix Π = (R_S ⊗ P_B)[K_out, K_out].** If σ = 0 it is empty. Otherwise all its indices (a, b) have b ∈ B′. By Lemma 0(c), every m × m minor of 𝒫′ = P_B[B′, B′] has valuation C(m, 2), for m ≤ σ; this is where σ ≤ β is used. So the leading principal minors of 𝒫′, in any enumeration of B′, are nonzero, and 𝒫′ = L′ D′ L′ᵀ with v(D′_k) = k for k < σ. The entries of L′, and det L′[X, {0, …, m − 1}] for every m-element X ⊆ B′, are quotients of two m × m minors of 𝒫′ (the argument in the proof of Lemma 0(c)), hence units. So (†) applies to R_S ⊗ 𝒫′ with the levels Λ = {0, …, σ − 1}. By the formula for the minors of R_S, each factor det R_S[I_k, J_k] with I_k ≠ ∅ has valuation at least −ν. So for R, C ⊆ K_out of equal size, every term of (†) has valuation at least wt(I) − ν n(I), with n(I) ≤ σ the number of nonempty levels, and

  v(det (R_S ⊗ 𝒫′)[R, C]) ≥ Σ_a C(|R_a|, 2) − νσ.  (‡)

For R = C = K_out, consider the pair (I₀, I₀) with I₀^a = {0, …, c_a − 1}. Its level sets are A_k = {a ∉ S : c_a > k}, nonempty exactly for k < σ, because some fibre outside S has σ elements and none has more. Its term is a unit times ∏_(k<σ) D′_k^(|A_k|) · ∏_(k<σ) d_(T_k)/d_S, since S ∪ A_k = T_k, and the d_(T_k) are units by (H3). Its valuation is e_out − νσ. Any other pair has weight at least e_out + 1 (if I = I₀ then J has the same level sizes, hence weight e_out, hence J = I₀) and so valuation at least e_out + 1 − νσ. Therefore v(det Π) = e_out − νσ.

**Step D: Σ = Π + ϱ.** Expand det(Π + ϱ) = Σ ± det ϱ[R, C] · det Π[K_out ∖ R, K_out ∖ C] over the R, C ⊆ K_out of equal size r. For r = 0 this is det Π. For r ≥ 1, Step B gives v(det ϱ[R, C]) ≥ rβ, and (‡) gives v(det Π[K_out ∖ R, K_out ∖ C]) ≥ Σ_a C(c_a − r_a, 2) − νσ, with r_a the number of elements of R over a. Since C(c_a, 2) − C(c_a − r_a, 2) ≤ r_a(c_a − 1) ≤ r_a(σ − 1), the term has valuation at least e_out − νσ + r(β − σ + 1) > e_out − νσ, because β ≥ σ. Hence v(det Σ) = e_out − νσ.

**Step E.** By Proposition 1, v(D_K) = v(D_(K_in)) + v(det Σ) = e_in + βν + e_out − σν = e + (β − σ)ν.

**Proof of (ii).** Steps A and B use only (H1), d_S ≠ 0 and (H3) for k ≥ β. In Step C replace B′ by U: all indices of K_out have b ∈ U, the matrix P_B[U, U] has an L′ D′ L′ᵀ factorisation with |U| ≤ β levels, and (‡) holds with |U| in place of σ. In Step D every term of the expansion, including r = 0, then has valuation at least rβ + Σ_a C(c_a − r_a, 2) − ν|U| ≥ e_out + r(β − |U| + 1) − ν|U| ≥ e_out − ν|U|, because every fibre outside S has at most |U| ≤ β elements. So v(det Σ) ≥ e_out − ν|U| and v(D_K) ≥ e_in + βν + e_out − ν|U|. ∎

**Remarks.**

1. If β = σ, the statement is the first-order criterion: S then occupies no level between σ and β, and no level set is singular. If σ = 0, K = K_in and it is Theorem D. If B′ ⊆ B and β = σ + 1 it is Corollary G1 of the higher-order report. A product set S × B has σ = 0 and gives v = e + |B|(q − 1) v_𝔮(d_S), and a Ferrers set is covered whenever only one of its level sets is singular.
2. **Blindness.** Under the hypotheses of the theorem, if d_S ∈ 𝔮 and β > σ, then v(D_K) ≥ e + q − 1, and by Theorem A(iv) of the higher-order report every window coefficient of order at most q − 2 vanishes in that chart. So a double block around a singular set is window-blind, and its minor is nonzero all the same. By (ii) the same blindness holds whenever the fibres outside S lie in a set of fewer than β elements; Proposition 3 proves it again without (H3).
3. **What (H2) is for** (corrected after the referee pass). The only use of "inside one of them" is that the standard filling of the part outside S then has as many nonempty levels as there are available, so that it is the unique term of least valuation. Let U be the union of the fibres outside S. If |U| = β, nothing is forced: in the contrast run of `db_check.py`, with β = σ + 1, the valuation is e + 1 or e + 2, and the window sees those sets. If σ < |U| < β, which needs multiplicity β − σ ≥ 2, part (ii) still gives v(D_K) ≥ e + (q − 1)(β − |U|) v_𝔮(d_S), so the window is blind, but the terms of least valuation are several and Theorem 2 does not decide the minor; in the runs the valuation exceeds the bound by 1 in most cases. So for multiplicity two and more there are window-blind sets without a double block.
4. The proof never uses that B′ is or is not inside B. The term that carries the valuation is the one in which the part outside S is filled in the standard way, and each of its σ levels cancels one of the β factors d_S that come from K_in.

## Proposition 3 (the window polynomial of a double block is zero)

Assume S × B ⊆ K with |B| = β, d_S ∈ 𝔮, and that the fibres of K outside S all lie in a set U ⊆ ℤ_q with |U| < β. Then the window polynomial 𝒫_K(τ) = det(η̄^(aa′) E(τbb′)) of K in the chart 𝔮 is identically zero. In particular this holds for a double block with β > σ.

*Proof.* The matrix F̄_M[S, S] over 𝔽 is singular; let κ ≠ 0 be in its kernel. The matrix (E(τbb′)) with b ∈ U and b′ ∈ B has |U| rows and β > |U| columns, so there is y ≠ 0 in 𝔽(τ)^B with Σ_(b′∈B) E(τbb′) y_(b′) = 0 for all b ∈ U. Let x be the vector on K with x_(a′,b′) = κ_(a′) y_(b′) on S × B and 0 elsewhere. The row (a, b) of the matrix of 𝒫_K applied to x is (Σ_(a′∈S) η̄^(aa′) κ_(a′)) · (Σ_(b′∈B) E(τbb′) y_(b′)). The first factor vanishes for a ∈ S. For a ∉ S one has b ∈ K_a ⊆ U, and the second factor vanishes. So the matrix has a nonzero kernel vector over 𝔽(τ). ∎

This is stronger than Remark 2: all coefficients vanish, not only those in the window, and (H3) is not needed. For multiplicity one (β = σ + 1) the condition |U| < β says that U is a fibre, so it is the double block. It also suggests a weaker form of the open half of the classification that may be easier to attack: for a member K of the order-105 family without a double block, is the matrix (η̄^(aa′) E(τbb′)) restricted to K nonsingular over 𝔽(τ) in at least one of the two charts? (The open statement itself asks for a nonzero coefficient within the window.) Proposition 3 was added after the referee pass started and has not been checked by it; `db_check.py` tests it on 40 sets with σ < |U| < β and, through the window coefficients, on the 180 double blocks.

## Validation

`db_check.py` (output: [db_check.txt](db_check.txt)):

| part | what is compared | cases | result |
|---|---|---|---|
| 1 | Proposition 1 as an identity modulo a prime ℓ ≡ 1 (mod N), with Σ built from its definition, over ℤ_15 × ℤ_7, ℤ_10 × ℤ_11, ℤ_21 × ℤ_5 | 60 random sets | all hold |
| 2 | Theorem 2 on base 10 above 11: v(D_K), computed in (ℤ/11¹²)[ζ₁₁] by a division-free determinant, against e + 10(β − σ) v₁₁(d_S), for double blocks with β − σ = 1, 2, 3, σ ≤ 3, one to three fibres outside S; hypotheses checked in the chart | 180 sets, 90 not nested | all agree; all 180 are window-blind in the chart |
| 2, contrast | sets with S × B ⊆ K and |B| = σ + 1 whose fibres outside S are not inside one of them (union of β elements) | 40 sets | v(D_K) − e is 1 in 38 and 2 in 2 |
| 2, part (ii) and Proposition 3 | sets with S × B ⊆ K, β − σ = 2 or 3, union U of the fibres outside S of σ + 1 < β elements | 40 sets | window coefficients of order ≤ 9 all zero; v(D_K) ≥ e + 10(β − |U|) v₁₁(d_S) in all, with excess 1 in 39 sets and 6 in one |
| 3 | order 105: random double blocks for C that are not nested, multiplicity 1, 2, 3, minor modulo ℓ = 1 000 000 891 | 2000 sets | none is zero |

Part 2 uses the 11-adic arithmetic of `padic_check.py` of the higher-order report.

`exact_check.py` is a further check, written by a separate referee pass that was given only this file and the two earlier reports; it shares no code with `db_check.py` or with the scripts of the earlier reports. It is by an agent of the same session, so it is not a review by a different GitHub owner. Output: [exact_check.txt](exact_check.txt).

| part | what is checked | cases |
|---|---|---|
| (a) | Lemma 0(a) and (c): valuations of minors of F_q (all of them for q ≤ 7, random for q = 11, 13) and of P_B | 4 506 + 2 433 minors |
| (b0) | Lemma 0(b): 𝒵 = L D Lᵀ, the formula for L, the partial sums against P_B and R_B, modulo a prime | 36 816 identities |
| (b1) | Proposition 1 modulo primes ℓ ≈ 10¹⁵ at N = 105 (as 15 · 7 and 21 · 5), 110 and 42, including K₁ empty, B = ℤ_q, and rows with b ∈ B | 110 sets |
| (c) | Theorem 2, exact valuations: base 10 above 11 in all four charts (444 sets with σ, β − σ ≤ 3, 288 of them not nested, one to four fibres outside S; 21 larger blocks up to β = 11; 78 with S not singular), base 12 above 13 (54), base 18 above 19 with v₁₉(d_S) = 2 (20); Steps A to E separately on 60 sets | 617 sets |
| (x) | outside the hypotheses, reported only: σ > β gives v(D_K) = e in 48 of 48 sets, so the restriction σ ≤ β is necessary; the lower bound of part (ii) holds on 468 of 468 sets where (H2) fails | 516 sets |

Not covered by `exact_check.py`: charts whose residue field is larger than 𝔽_q (base 15 above 7 only through the identities of (b1)); the window coefficients; Proposition 3; the order-105 counts.

## Order 105

ℤ₁₀₅ = ℤ₁₅ × ℤ₇, C = {3, 5, 6, 9, 10, 12}. In both charts above 7 the only singular level set a member of the family can have is C, and d_C ≠ 0 because P(15) holds. So Theorem 2 applies to every K with a double block for C: K contains C × B, where |B| = s + δ is the least size of a fibre over C, and the fibres outside C lie in one of them, of size s. Then C is a level set of multiplicity δ, and v(D_K) = e + 6δ v₇(d_C) in either chart.

The number of such K is counted exactly in part 3 of `db_check.py`:

| multiplicity δ of C | index sets with a double block |
|---|---|
| 1 | 190 163 408 541 556 373 (2^57.40) |
| 2 | 909 669 954 957 134 (2^49.69) |
| 3 | 2 886 752 885 947 (2^41.39) |
| 4 to 7 | 5 795 395 684 (2^32.43) |
| total | 191 075 971 044 795 138 (2^57.41) |

All of these minors are nonzero. For δ = 1 this includes the 137 617 062 718 984 695 sets (2^56.93) with a double block that is not nested, which the higher-order report left undecided.

**Blind but not decided.** For δ ≥ 2 Proposition 3 reaches further than Theorem 2. If K contains C × B with |B| = s + δ and the union U of the fibres outside C has fewer than s + δ elements, the window polynomial is zero in both charts; if U is not itself a fibre (s < |U| < s + δ), K is not a double block and Theorem 2 gives only the lower bound of part (ii). The exact number of such K is 451 779 441 647 104 620 (2^58.65): 2^58.29 with δ = 2, 2^56.40 with δ = 3, and 2^51.55 with δ ≥ 4. Their minors are not decided here.

In the four structured families of the higher-order report (42 000 members, `blind105.txt` there), all 15 296 members whose window coefficients vanish have a double block, so all of them are now decided. The members of those families that remain undecided are the 141 at the levels s = 0 and s = 6 whose first nonzero window coefficient lies beyond the window.

## What remains

Theorem 2 closes the class that the higher-order report identified, but a proof of P(105) needs more:

- **The classification is not proved.** That a member of the family on which the window is blind in both charts must have a double block is an observation on four structured families. The statement that would finish the levels 1 ≤ s ≤ 5 at multiplicity one is: *if C = T_s with multiplicity one and K has no double block for C, then some window coefficient of order at most 5 is nonzero in one of the two charts.* Uniform samples (3 000 000 members) and the structured families agree with it; I have no proof and no counterexample.
- **Top and bottom levels and the small classes.** Members whose first nonzero window coefficient lies beyond the orders covered by Theorems A and C of the higher-order report are still undecided, unless they have a double block.
- **Higher multiplicity.** For δ ≥ 2 there are window-blind members without a double block: the 2^58.65 sets of the previous section, where the fibres outside C have a union of more than s but fewer than s + δ elements. Part (ii) bounds their valuation from below; in the 11-adic runs on base 10 above 11 the valuation exceeds the bound by 1 in 39 of 40 cases, which suggests that a second-order term for the part outside S decides them. That term is not worked out here. Whether there are further window-blind members for δ ≥ 2 is not known.
- **Other charts and orders.** Nothing here was applied to order 110 or to the presentations of 105 over 3 and 5.

The method of Proposition 1 gives more than Theorem 2 uses: for any K that contains S × B, the valuation of D_K is that of D_(K_in) plus that of det(R_S ⊗ P_B + ϱ) on the part outside S. When (H2) fails, the least-valuation terms of Step C are several, and their sum is what the window coefficient computes. Making that precise might turn the classification into a theorem. I have not done it.

## Reproduce

```sh
cc -O2 -o window ../../higher-order/ganesh-claude-minors/window.c
python3 db_check.py ./window > db_check.txt     # about a minute and a half
python3 exact_check.py > exact_check.txt        # about half a minute
```

Python 3.9, standard library only. `db_check.py` imports `ho_lib.py` and `padic_check.py` from the higher-order folder. The random seed is fixed. The compiled binary is not committed.
