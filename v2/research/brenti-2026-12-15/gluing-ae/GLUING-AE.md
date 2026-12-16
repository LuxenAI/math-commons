Status: unreviewed draft, no Lean.

# The almost-everywhere gluing theorem: Theorem G_ae, its chain corollary, and the order-r assembly without the Hermite census

Directory `gluing-ae/`. Paths are relative to this directory. Date: 2026-12-15.

This file is self-contained relative to `../gluing/GLUING.md` (sha256 `e14a5f2a931165c6a4796d4a52f471495572ecad288bf89300eb1c48d032b3b9`,
cited as GLUING), whose sections it cites by number. It also cites `../order7plus/ADDENDUM.md` (sha256
`5276a8cb83244f4e772a5365ea1f3422898aaf9e62cf92fd55dfe5244d02128b`, cited as ADDENDUM) for the TP_r assembly. Nothing outside
`gluing-ae/` was written.

## 0. Outcome

**Verdict on the proposed idea: correct after changes (proved-with-changes).** The candidate Theorem G_ae is true as stated
(Theorem 4.1). The sketch needs the following changes and precisions.

1. **Step (i) holds, in a stronger form** (Lemma 3.2). The only input is K_{m−1,a+1} ≥ 0 at ordered points, and the
   conclusion holds on the closed set {a ≤ x_1 ≤ … ≤ x_N}, not only on D. This proves the remark of
   `../order7plus/README.md` §8.
2. **Step (ii) holds.** The precise form is in §4.3–§4.5.
   - The auxiliary points j_1 < … < j_{n0} are taken free in an open set, not as a − hτ. Then every configuration at which
     (B) or the induction hypothesis is used is a *coordinate selection* of (s, j), that is, a linear surjection. No
     submersion argument and no uniformity in τ are needed.
   - The quantifiers are ordered as follows. The bad set B is defined first and is independent of every later choice.
     Tonelli gives a null slice B_s for a.e. s. For such s, GLUING Lemma 4.6 is used at one cluster point j\*, and
     continuity then gives an open ball of good cluster points, which meets the complement of B_s.
   - Of the six brackets of each push, rows 2, 3 and 4 need strict positivity, which holds generically. Row 6 needs only
     ≥ 0, which holds everywhere.
   - In GLUING, the only use of (B) at a non-generic configuration is Lemma 4.7 for n0 = 2, at (a | x). So (C_ae) must
     include n0 = 2, as proposed. n0 = 1 is generic and needs no (C_ae).
3. **Polynomiality per cell holds exactly** (Lemma 3.3). The cells are products of open simplices, one per group of
   equal integer parts, and they are exactly the connected components of D. **One exact evaluation H(p) ≠ 0 at a
   rational point p of the open cell certifies (C_ae) for that cell** (Lemma 3.4). The value is then automatically
   > 0. An exact 0 is inconclusive and calls for another point. A negative value would refute (B_ae) or the program.
4. **Step (iii) holds, and is strengthened.** Lemma 2.3 (the a.e. form of ADDENDUM's Lemma S) gives G_ae(m′,a), not only
   K_{m′,a} ≥ 0, for every m′ ≤ m.
5. **Step (iv) is changed: S1 is not needed.** The window argument of ADDENDUM §4.1 needs only two facts: K_{m,θ} ≥ 0
   everywhere, and K_{m,θ} > 0 almost everywhere on a ball where the collocation factor G_{p,k} is > 0
   (Proposition 7.2). The exact staircase values S1 become an optional cross-check.
6. **Hypothesis (A) cannot be dropped.** The chain (6,7) satisfies (B_ae) and (C_ae), but not (A), and K_{6,7} < 0 at a
   recorded exact point (§8, G1).

**Consequence for the TP_r assembly** (§7). The order-dependent inputs become:
- the one-variable ECT items (A_μ);
- the (C_ae) gate, which is one exact determinant evaluation per cell for each of C(r−1,2) items;
- S2.

The Hermite leaf census, Lemma H and the C programs are no longer needed. The gate is cheap:

| chain | cells | gate time (one point per cell, plus 2 extra points) | strict census, leaf minors |
|---|---|---|---|
| (7,11) | 422 | 0.3 s | 3.66·10^6 |
| (8,13) | 1,422 | 1.5 s | 3.28·10^8 |
| (9,15) | 4,853 | 9 s | 3.59·10^10 |
| (10,17) | 16,786 | 53 s | > 4.4·10^12 (H^(10,17)_2 alone; not run) |

The consequences for TP_r are these:
- **r = 7, 8, 9.** The statements T_7–T_9 are unchanged. They get a second proof whose kernel input avoids the census. If
  this file is accepted, T_9 no longer depends on `leafc.c` or `verify/census.c`.
- **r = 10.** Every order-dependent input has been computed: the ECT items in `../order7plus`, and the gate and S2(10,17)
  here as exploratory runs. **T_10 is therefore a conditional candidate (Corollary 7.5). It is not claimed here** (§7.5,
  §9).

| result | content | kind |
|---|---|---|
| Lemma 2.1 | G_ae(μ,b) implies K_{μ,b} ≥ 0 at every nondecreasing s | proved |
| Lemma 2.2 | G_ae ⇔ K ≥ 0 on Ω and K ≢ 0 on each cell of Ω | proved |
| Lemma 2.3 (S_ae) | G_ae(m,a) implies G_ae(m−1,a) | proved |
| Lemma 3.2 | K_{m−1,a+1} ≥ 0 at ordered points implies H^{(m,a)}_{n0−1} ≥ 0 on {a ≤ x_1 ≤ … ≤ x_N} | proved |
| Lemma 3.3 | cells of D, components, polynomiality | proved |
| Lemma 3.4 | one exact nonzero value per cell certifies (C_ae) | proved |
| Lemma 3.5 | under (B_ae) and (C_ae), H ≥ 0 on D and H > 0 a.e. on D (replaces GLUING Lemma 4.7) | proved |
| Lemmas 4.2, 4.3 | push identity and push chain with free auxiliary points, no positivity hypothesis | proved (from GLUING) |
| Lemma 4.4 | generic auxiliary points (Fubini) | proved |
| **Theorem 4.1 (G_ae)** | (A) + (B_ae) + (C_ae) imply G_ae(m,a) | proved |
| **Corollary 5.1** | the a.e. chain | proved |
| Proposition 7.2 | the window argument without S1 | proved |
| Theorem 7.3 | T_r from the a.e. chain plus S2 | proved, conditional on its finite inputs |
| Corollary 7.4 | T_7, T_8, T_9 by the a.e. route | computer-assisted; same statements as ADDENDUM |
| Corollary 7.5 | T_10 | **conditional candidate, not claimed** |

## 1. Setting, new definitions, measure-theoretic facts

### 1.1 Inherited notation

The following are exactly as in GLUING §1:
- M_q, brackets, K_{μ,b}, ordered tuples, U, U_1, K := K_{m,a} and K_1 := K_{m−1,a+1};
- Ω_{μ,b}, Ω°_{μ,b} and G\*(μ,b);
- Wronskians and ECT(m,a) (Definition 1.4);
- H^{(m,a)}_{n0−1} and D^{(m,a)}_{n0} (§1.5);
- V, z_{≠c} and C(n,2) (§1.6);
- the below/beyond decomposition s = (q_0, …, q_{n0−1} | x_1, …, x_N) (§4.1).

Whenever a pair (m,a) is fixed, m ≥ 2 and a ≥ m+1.

λ_d is Lebesgue measure on R^d. A set is *null* if it is Lebesgue-measurable with measure 0, and *a.e.* means outside a
null set.

### 1.2 New definitions

**Definition 1.1 (G_ae).** For μ ≥ 1 and b ≥ 1, **G_ae(μ,b)** means: the set {s ∈ Ω_{μ,b} : K_{μ,b}(s) ≤ 0} is null.

G\*(μ,b) implies G_ae(μ,b), because Ω_{μ,b} ∖ Ω°_{μ,b} lies in finitely many hyperplanes. The converse is not claimed.

**Definition 1.2 (strata).** Fix (m,a). For 0 ≤ ν ≤ m−1 put

  Ω^ν := {s ∈ Ω°_{m,a} : exactly ν coordinates of s are > a},  Z_ν := {s ∈ Ω^ν : K(s) ≤ 0}.

Every coordinate of a point of Ω° differs from a. So each condition s_l < a or s_l > a is open on Ω°, and the strata
Ω^0, …, Ω^{m−1} are open, pairwise disjoint, and cover Ω°_{m,a}. Each Z_ν is relatively closed in the open set Ω^ν,
hence Borel. Moreover Ω^0 = {0 < s_0 < … < s_{m−1} < a}. For s ∈ Ω^N with N ≥ 1, write n0 := m−N. The beyond-part
π_x(s) := (s_{n0}, …, s_{m−1}) lies in D^{(m,a)}_{n0} (GLUING §4.1).

**P_ae(ν)** means that Z_ν is null. GLUING's P(ν) means Z_ν = ∅.

**Definition 1.3 (cells).** The cells of Ω_{μ,b} are defined in Lemma 2.2, and the cells of D^{(m,a)}_{n0} in Lemma 3.3.

### 1.3 Measure-theoretic facts

**M1 (zero sets of polynomials).** If p ∈ R[z_1, …, z_d] is not the zero polynomial, then {p = 0} is null. Hence a
polynomial that vanishes on a nonempty open set is the zero polynomial.

*Proof.* Induction on d. For d = 1 the zero set is finite. For d > 1 write p = Σ_{k≤K} p_k(z′) z_d^k with z′ =
(z_1, …, z_{d−1}) and some p_k ≠ 0. By induction {p_k = 0} is null in R^{d−1}. For z′ outside it, p(z′, ·) is a nonzero
polynomial in one variable, with finitely many zeros. By Tonelli, λ_d({p = 0}) = ∫ λ_1({z_d : p(z′,z_d) = 0}) dz′ = 0.
A nonempty open set has positive measure, which gives the second sentence. ∎

**M2 (coordinate selections).** Let L : R^n → R^d select d distinct coordinates, L(z) = (z_{σ(1)}, …, z_{σ(d)}) with σ
injective. If Z ⊆ R^d is null and Borel, then L^{−1}(Z) is null and Borel.

*Proof.* A permutation Π of coordinates preserves λ_n and gives L^{−1}(Z) = Π^{−1}(Z × R^{n−d}). By Tonelli,
λ_n(Z × R^{n−d}) = ∫_{R^{n−d}} λ_d(Z) dv = 0. ∎

**M3 (Tonelli for slices).** If B ⊆ R^m × R^k is Borel and null, then s ↦ λ_k(B_s), with B_s := {j : (s,j) ∈ B}, is
measurable, ∫ λ_k(B_s) ds = 0, and so λ_k(B_s) = 0 for a.e. s.

**M4 (density).** If U is open and A ⊆ U has null complement in U, then A is dense in U: every ball in U has positive
measure, so it meets A.

**M5 (positive integrals).** If f ≥ 0 is measurable on R^m, B has λ(B) > 0, and f > 0 a.e. on B, then ∫ f > 0. Indeed
B ∩ {f > 1/n} has positive measure for some n.

## 2. From almost everywhere to everywhere (replaces GLUING Lemma 2.2(c); a.e. form of ADDENDUM Lemma S)

**Lemma 2.1 (a.e. form of GLUING Lemma 2.2(c)).** Let μ ≥ 1 and b ≥ 2. If G_ae(μ,b) holds, then K_{μ,b}(s) ≥ 0 for
every s ∈ R^μ with s_0 ≤ … ≤ s_{μ−1}.

*Proof.* If two coordinates are equal, two columns are equal and K = 0. Now let s be strictly ordered.
- If s ∉ Ω_{μ,b}, then K(s) = 0 by GLUING Lemma 2.2(a).
- If s ∈ Ω_{μ,b}: this set is open, and by G_ae the set {K > 0} has null complement in it. By M4 there are s^{(k)} → s
  with K(s^{(k)}) > 0. K is continuous (GLUING Lemma 2.2(b), b ≥ 2), so K(s) ≥ 0. ∎

**Lemma 2.2 (cell form of G_ae).** Let μ ≥ 1 and b ≥ 2. For integers c_0 ≤ … ≤ c_{μ−1} put

  Γ_c := {s ∈ Ω_{μ,b} : c_l < s_l < c_l + 1 for every l}.

Each nonempty Γ_c is open and convex. On Γ_c, K_{μ,b} agrees with the polynomial K̂_c(s) := det[P_{b+i,c_l}(s_l)]_{i,l},
where P_{q,j} is the piece of M_q on [j, j+1] (GLUING Lemma 2.1(ii)). Then G_ae(μ,b) holds if and only if
K_{μ,b} ≥ 0 on Ω_{μ,b} and K_{μ,b} is not identically 0 on any nonempty Γ_c.

*Proof.* Γ_c is the intersection of the convex open set Ω_{μ,b} with an open box. On Γ_c each column is
(P_{b+i,c_l}(s_l))_i.
- (⇒) K ≥ 0 by Lemma 2.1. If K ≡ 0 on a nonempty Γ_c, then {K ≤ 0} contains a set of positive measure.
- (⇐) On each nonempty Γ_c, K̂_c is not the zero polynomial, so its zero set is null (M1). Also
  Ω_{μ,b} ∖ ∪_c Γ_c ⊆ ∪_l {s_l ∈ Z} is null. Since K ≥ 0, {K ≤ 0} = {K = 0} is contained in a finite union of null
  sets. ∎

Lemma 2.2 is not needed for the proofs below. It explains what G_ae means: on every polynomial piece, the kernel is
nonnegative and not identically zero.

**Lemma 2.3 (S_ae: a.e. downward closure).** Let m ≥ 2 and a ≥ 2. Then G_ae(m,a) implies G_ae(m−1,a).

*Proof.* Put Z := {s ∈ Ω_{m−1,a} : K_{m−1,a}(s) ≤ 0} and I := (a+m−2, a+m−1).

Let s ∈ Ω_{m−1,a} and t ∈ I. Then s_{m−2} < a+m−2 < t < a+m−1, so (s,t) ∈ Ω_{m,a}. For i ≤ m−2 we have t > a+i, so
M_{a+i}(t) = 0 (GLUING Lemma 2.1(i)). Expanding along the last column gives

  K_{m,a}(s,t) = M_{a+m−1}(t) · K_{m−1,a}(s),  with M_{a+m−1}(t) > 0.

(This is the computation of ADDENDUM Lemma S.) Hence Z × I ⊆ {p ∈ Ω_{m,a} : K_{m,a}(p) ≤ 0}, which is null. By Tonelli,
λ_{m−1}(Z) · λ_1(I) = 0, and λ_1(I) = 1, so Z is null. ∎

## 3. The Hermite determinants under (B_ae)

Fix m ≥ 2 and a ≥ m+1. Let P be the column vector of polynomial pieces of U_1 = (M_{a+1}, …, M_{a+m−1}) on [a−1, a]
(GLUING Lemma 2.1(ii)). By GLUING Lemma 4.6, step (4), P^{(k)}(a) = U_1^{(k)}(a), the two-sided derivative, for
0 ≤ k ≤ m−3. This holds because the entries of U_1 lie in C^{a−1}(R) and k ≤ m−3 ≤ a−4.

**Lemma 3.2 (confluent nonnegativity; step (i) of the idea).** Assume K_{m−1,a+1}(p) ≥ 0 for every ordered p ∈ R^{m−1}.
This holds, for example, under G_ae(m−1,a+1), by Lemma 2.1. Let 1 ≤ n0 ≤ m−1 and N := m−n0. Then

  H^{(m,a)}_{n0−1}(x) ≥ 0  for every x ∈ R^N with a ≤ x_1 ≤ x_2 ≤ … ≤ x_N.

In particular H^{(m,a)}_{n0−1} ≥ 0 on D^{(m,a)}_{n0} and on its closure.

*Proof.*
- If x_r = x_{r+1} for some r, two columns of H are equal and H(x) = 0.
- If n0 ≥ 2 and x_1 = a, the columns U_1(a) and U_1(x_1) are equal and H(x) = 0.
- If n0 = 1, then H_0(x) = det[U_1(x_1), …, U_1(x_{m−1})] = K_1(x) ≥ 0, because x is ordered.

So let n0 ≥ 2 and a < x_1 < … < x_N, and put n := n0 − 1 ≥ 1.
1. Choose y_t := t − n − 1 for t = 1, …, n. Then y_1 < … < y_n < 0 and V(y) = ∏_{t<t′}(t′ − t) = ∏_{k<n} k!.
2. For 0 < h < 1/n the points a + h y_t lie in (a−1, a), increase with t, and are < a < x_1. So
   p(h) := (a + hy_1, …, a + hy_n, x_1, …, x_N) is ordered, and K_1(p(h)) ≥ 0.
3. U_1 = P on [a−1, a], so K_1(p(h)) = D(h) := det[P(a+hy_1), …, P(a+hy_n), U_1(x_1), …, U_1(x_N)].
4. GLUING Lemma 4.4 applies with d = m−1, the given n, b = a and B = [U_1(x_1), …, U_1(x_N)]. It gives
   D(h) = h^{C(n,2)} (c + h ψ(h)) with ψ a polynomial and

     c = V(y)/∏_{k<n} k! · det[P(a), …, P^{(n−1)}(a), B] = det[U_1(a), …, U_1^{(n0−2)}(a), B] = H^{(m,a)}_{n0−1}(x).

   The middle equality uses P^{(k)}(a) = U_1^{(k)}(a) for k ≤ n0 − 2 ≤ m − 3.
5. If H(x) < 0, then D(h) < 0 for all small h > 0, which contradicts step 2. So H(x) ≥ 0. ∎

*Remark 3.2′ (the Q form used in the idea).* For fixed x, Φ_x(y) := det[P(y_1), …, P(y_n), B] is a polynomial in
y = (y_1, …, y_n) that changes sign under every transposition of the y's. So it vanishes on every hyperplane
y_t = y_{t′}, and since R[y] is a UFD, Φ_x = V(y) · Q_x(y) with Q_x ∈ R[y].
- On {a−1 < y_1 < … < y_n < a} we have Φ_x(y) = K_1(y, x) ≥ 0 and V(y) > 0, so Q_x ≥ 0 there. By continuity Q_x ≥ 0 at
  (a, …, a), which lies in the closure.
- Comparing h^{C(n,2)} coefficients in Φ_x(a + hy) = h^{C(n,2)} V(y) Q_x(a + hy) with GLUING Lemma 4.4 gives
  Q_x(a, …, a) = H(x)/∏_{k<n} k!.

This is exactly step (i) of the idea. The proof above avoids the divisibility argument. Check B1 verifies, on random exact
instances, that Q_x(a, …, a) = H(x)/∏ k! for two different directions y.

**Lemma 3.3 (cells of D, components, polynomiality).** Let μ ≥ 2, b ≥ μ+1, 1 ≤ n0 ≤ μ−1 and N := μ−n0. Put

  𝒞 := {c ∈ Z^N : b ≤ c_1 ≤ c_2 ≤ … ≤ c_N, c_r ≤ b + n0 + r − 2 for every r},

and for c ∈ 𝒞

  C_c := {x ∈ R^N : c_r < x_r < c_r + 1 for every r, and x_r < x_{r+1} whenever c_r = c_{r+1}}.

(a) Call a maximal run of equal c_r a *group*. C_c is the product, over the groups, of the open simplices
{c < x_r < x_{r+1} < … < x_{r+g−1} < c + 1}, one for each group of size g and integer part c. So C_c is nonempty, open
and convex.

(b) D^{(μ,b)}_{n0} is the disjoint union of the C_c over c ∈ 𝒞, and the C_c are exactly its connected components.

(c) For c ∈ 𝒞 let P^{(j)} be the vector of pieces of U_1 = (M_{b+1}, …, M_{b+μ−1}) on [j, j+1]. Then

  Ĥ_c(x) := det[U_1(b), U_1′(b), …, U_1^{(n0−2)}(b), P^{(c_1)}(x_1), …, P^{(c_N)}(x_N)]

is a polynomial with rational coefficients, and it equals H^{(μ,b)}_{n0−1} on the closure of C_c.

*Proof.*
- (a) If c_r < c_{r+1}, then x_r < c_r + 1 ≤ c_{r+1} < x_{r+1} for every x with c_r < x_r < c_r + 1 for all r. So the
  ordering between different groups is automatic, and the constraints split into one open simplex per group. Each
  simplex is nonempty: take x_{r+k} = c + (k+1)/(g+1).
- (b) Let x ∈ D. Every x_r is a non-integer, so c_r := ⌊x_r⌋ satisfies c_r < x_r < c_r + 1. Also b < x_1 gives c_1 ≥ b;
  the ordering of x gives that c is nondecreasing; and c_r < x_r < b + n0 + r − 1 gives c_r ≤ b + n0 + r − 2. So
  x ∈ C_c with c ∈ 𝒞, and c is determined by x. Conversely, x ∈ C_c has non-integer coordinates, is strictly
  increasing by (a), and satisfies b ≤ c_1 < x_1 and x_r < c_r + 1 ≤ b + n0 + r − 1. So x ∈ D. Each C_c is connected
  and open; the C_c are disjoint and cover D, so each is also closed in D. Hence they are the components.
- (c) On [c_r, c_r + 1], U_1 = P^{(c_r)} (GLUING Lemma 2.1(ii); all orders are ≥ 2). The first n0−1 columns are
  constant. The pieces have rational coefficients (truncated powers). ∎

The number of cells is #𝒞 = C(2N+n0−1, N) − C(2N+n0−1, N−1). This was observed and checked for n0, N ≤ 8, and it agrees
with every enumeration in §8. It is used only in cost estimates.

**Lemma 3.4 (one-point certificate for (C_ae)).** Let μ ≥ 2 and b ≥ μ+1, and assume K_{μ−1,b+1} ≥ 0 at every ordered
point (for example G_ae(μ−1,b+1)). Let 2 ≤ n0 ≤ μ−1, c ∈ 𝒞, and p ∈ C_c with H^{(μ,b)}_{n0−1}(p) ≠ 0. Then:
- H(p) > 0;
- Ĥ_c is not the zero polynomial;
- H > 0 on C_c outside the zero set of Ĥ_c, which is a relatively closed null subset of C_c.

In particular H is not identically zero on C_c.

*Proof.* H ≥ 0 on D by Lemma 3.2, so H(p) > 0. Ĥ_c(p) = H(p) ≠ 0 by Lemma 3.3(c), so Ĥ_c ≠ 0, and its zero set is null
by M1. On C_c, H = Ĥ_c ≥ 0. ∎

*Remarks on certification.*
- The evaluation must be exact, or enclosed rigorously away from 0. Here it is exact rational arithmetic.
- The certificate may use the B-spline values directly (truncated powers). Only the membership p ∈ C_c matters, because
  H = Ĥ_c there.
- An exact zero H(p) = 0 is inconclusive, and another point is tried. Suppose Ĥ_c ≠ 0, and points are drawn from a
  product grid ∏_r S_r ⊂ C_c with |S_r| = s. By Schwartz–Zippel, an exact zero occurs with probability at most
  deg Ĥ_c / s ≤ N(b+μ−2)/s.
- The grid used in §8 has s = 1008. No exact zero occurred at any of the 23,646 cells evaluated, nor at the 47,292 extra
  points.
- A negative value contradicts Lemma 3.2. It would mean that (B_ae) fails at the lower stage, or that the program is
  wrong.

**Lemma 3.5 (replaces GLUING Lemma 4.7).** Assume (B_ae) G_ae(m−1,a+1), and (C_ae): for every 2 ≤ n0 ≤ m−1,
H^{(m,a)}_{n0−1} is not identically zero on any cell of D^{(m,a)}_{n0}. Then for every 1 ≤ n0 ≤ m−1:
- H^{(m,a)}_{n0−1} ≥ 0 on D_{n0};
- the set Z_H^{n0} := {x ∈ D_{n0} : H(x) ≤ 0} is null and Borel.

*Proof.* H ≥ 0 by Lemmas 2.1 and 3.2, so Z_H^{n0} = {x ∈ D_{n0} : H(x) = 0}. This set is relatively closed in the open
set D_{n0}.
- **n0 = 1.** Let x ∈ D_1. The coordinate x_r has index r−1 in R^{m−1}, and the Ω_{m−1,a+1} bound is
  (a+1) + (r−1) = a+r. This is D_1's bound, so D_1 ⊆ Ω_{m−1,a+1}. Also H_0 = K_1 on D_1. So
  Z_H^1 ⊆ {p ∈ Ω_{m−1,a+1} : K_1(p) ≤ 0}, which is null by (B_ae). This is a generic use of (B).
- **n0 ≥ 2.** Z_H^{n0} ∩ C_c = {Ĥ_c = 0} ∩ C_c (Lemma 3.3(c)). This is null by (C_ae) and M1, since Ĥ_c ≢ 0 on C_c
  means that Ĥ_c is not the zero polynomial. D_{n0} is a finite union of cells.

For n0 = 2, (B_ae) alone gives nothing. H_1(x) = K_1(a, x) is K_1 on the hyperplane {p_0 = a}, a null set, on which
G_ae(m−1,a+1) says nothing. That is why (C_ae) includes n0 = 2. ∎

## 4. Theorem G_ae

**Theorem 4.1 (Theorem G_ae).** Let m ≥ 2 and a ≥ m+1. Assume:
- **(A)** ECT(m,a);
- **(B_ae)** G_ae(m−1,a+1). For m = 2 this holds automatically: K_{1,a+1} = M_{a+1} > 0 on Ω_{1,a+1} = (0, a+1);
- **(C_ae)** for every 2 ≤ n0 ≤ m−1 and every cell C_c of D^{(m,a)}_{n0} (Lemma 3.3), H^{(m,a)}_{n0−1} is not identically
  zero on C_c. For m = 2 this is vacuous.

Then:
1. **G_ae(m,a).** More precisely, K_{m,a} > 0 at every point of Ω^0, and K_{m,a} > 0 on Ω^N outside a null set, for
   every 1 ≤ N ≤ m−1.
2. K_{m,a}(s) ≥ 0 for every s ∈ R^m with s_0 ≤ … ≤ s_{m−1}.
3. For every 1 ≤ n0 ≤ m−1, H^{(m,a)}_{n0−1} ≥ 0 on {a ≤ x_1 ≤ … ≤ x_N}, and > 0 a.e. on D^{(m,a)}_{n0}. This part does
   not use (A).

**Equivalent forms of the hypotheses.**
- By Lemma 2.2, (B_ae) holds if and only if K_{m−1,a+1} ≥ 0 on Ω_{m−1,a+1} and K_{m−1,a+1} is not identically zero on
  any cell of Ω_{m−1,a+1}.
- Given (B_ae), (C_ae) for a given n0 is equivalent to each of the following:
  - H^{(m,a)}_{n0−1} > 0 a.e. on D_{n0};
  - Ĥ_c ≠ 0 in Q[x] for every c ∈ 𝒞;
  - every cell contains a point p with H(p) ≠ 0 (Lemmas 3.3 and 3.4).

### 4.1 What is reused unchanged

The following are used as they stand:
- GLUING Lemma 2.1;
- GLUING Lemma 2.2(a), (b);
- Lemma 3.1 (Lemma E) and Corollary 3.2;
- Lemma 3.3 (the Plücker identity);
- §4.1 and Lemma 4.1 (decomposition and membership);
- Lemmas 4.4 and 4.5;
- Lemma 4.6;
- the necessity statement of §4.9.

None of them uses (B) or (C). Corollary 3.2 uses (A).

### 4.2 The push without positivity hypotheses

**Lemma 4.2 (push identity and memberships).** Let 1 ≤ N ≤ m−1, n0 := m−N, s = (q_0, …, q_{n0−1} | x_1, …, x_N) ∈ Ω^N
and j ∈ (q_{n0−1}, a). Put

  R2 := (q_1..q_{n0−1}, j | x_2..x_N),  R3 := (q_0..q_{n0−1}, j | x_2..x_N),  R4 := (q_1..q_{n0−1} | x_1..x_N),
  s′ := (q_1..q_{n0−1}, j | x_1..x_N),  R6 := (q_0..q_{n0−1} | x_2..x_N).

Then

  K(s) · K_1(R2) = K(R3) · K_1(R4) + K(s′) · K_1(R6),   (4.1)

R2, R4, R6 ∈ Ω°_{m−1,a+1}, R3 ∈ Ω^{N−1}, and s′ ∈ Ω^N.

*Proof.* This is the part of the proof of GLUING Lemma 4.2 that precedes "So:". Identity (4.1) is GLUING Lemma 3.3 with
α = U, ρ = 0, i = q_0, the given j, l = x_1 and ω = {q_1, …, q_{n0−1}, x_2, …, x_N}. The memberships are the table there,
via GLUING Lemma 4.1. Neither uses (B) or P(N−1). ∎

**Lemma 4.3 (push chain with free auxiliary points).** Let s ∈ Ω^N, and let j = (j_1, …, j_{n0}) satisfy

  max{q_{n0−1}, a−1} < j_1 < j_2 < … < j_{n0} < a.   (4.2)

Put s^{(c)} := (q_c, …, q_{n0−1}, j_1, …, j_c | x_1, …, x_N) for c = 0, …, n0. Then:

(a) every s^{(c)} lies in Ω^N;

(b) for c = 1, …, n0, applying Lemma 4.2 to s^{(c−1)} with j = j_c gives s′ = s^{(c)}, and the four auxiliary tuples are

  T2_c := (q_c..q_{n0−1}, j_1..j_c | x_2..x_N),     T3_c := (q_{c−1}..q_{n0−1}, j_1..j_c | x_2..x_N),
  T4_c := (q_c..q_{n0−1}, j_1..j_{c−1} | x_1..x_N),  T6_c := (q_{c−1}..q_{n0−1}, j_1..j_{c−1} | x_2..x_N),

in the roles of R2, R3, R4 and R6.

*Proof.* GLUING Lemma 4.3(b) and (c) are stated for j_c = a − hτ_c, but their proofs use only GLUING 4.3(a), which is
(4.2). In push c the smallest below-point of s^{(c−1)} is i = q_{c−1}, l = x_1, and
ω = {q_c..q_{n0−1}, j_1..j_{c−1}, x_2..x_N}. The tuples follow. ∎

### 4.3 Generic auxiliary points (the measure argument)

Fix 1 ≤ N ≤ m−1 and n0 = m−N. Use coordinates (s, j) ∈ R^m × R^{n0}, with s = (q_0..q_{n0−1}, x_1..x_N) and
j = (j_1..j_{n0}). Put

  W := {(s,j) : s ∈ Ω^N and (4.2) holds},  W_s := {j : (s,j) ∈ W}.

W is open. For s ∈ Ω^N, W_s is a nonempty open subset of R^{n0}, because q_{n0−1} < a.

**The maps.** On W the tuples T2_c, T3_c, T4_c are already increasing, in the order listed: q's < j's < a < x's. So each
of them is the restriction to W of a linear map L2_c, L3_c, L4_c that selects distinct coordinates of (s,j):

| map | target | coordinates selected |
|---|---|---|
| L2_c | R^{m−1} | s_c..s_{n0−1}, j_1..j_c, s_{n0+1}..s_{m−1} |
| L3_c | R^m | s_{c−1}..s_{n0−1}, j_1..j_c, s_{n0+1}..s_{m−1} |
| L4_c | R^{m−1} | s_c..s_{n0−1}, j_1..j_{c−1}, s_{n0}..s_{m−1} |
| π_x | R^N | s_{n0}..s_{m−1} (the beyond-part; a map on R^m only) |

All are coordinate selections, so M2 applies. In the idea's parametrisation j = a − hτ, the map (s, h, τ) ↦ (s, j) is a
submersion for h > 0 (∂j/∂τ = −h·I). That version is discussed in §4.5. It is not needed here.

**The null sets.**
- Z_1 := {p ∈ Ω_{m−1,a+1} : K_1(p) ≤ 0}. It is null by (B_ae), and Borel.
- Z_{N−1} ⊆ Ω^{N−1} (Definition 1.2). It is null by the induction hypothesis P_ae(N−1), and empty when N = 1.
- Z_H^{n0} ⊆ D_{n0}. It is null by Lemma 3.5.

**Lemma 4.4 (generic auxiliary points).** Assume (B_ae) and P_ae(N−1). Put

  B := {(s,j) ∈ W : for some c ∈ {1, …, n0}, T2_c ∈ Z_1 or T3_c ∈ Z_{N−1} or T4_c ∈ Z_1},
  E_1 := {s ∈ Ω^N : λ_{n0}(B_s) > 0},  E_2 := {s ∈ Ω^N : π_x(s) ∈ Z_H^{n0}}.

Then B is a null Borel subset of R^{m+n0}, and E_1 and E_2 are null. For every s ∈ Ω^N ∖ E_1 and every nonempty open
O ⊆ W_s, there is j ∈ O with (s,j) ∉ B. For such (s,j) and every c:

  K_1(T2_c) > 0,  K(T3_c) > 0,  K_1(T4_c) > 0.

*Proof.* B ⊆ ∪_c [L2_c^{−1}(Z_1) ∪ L3_c^{−1}(Z_{N−1}) ∪ L4_c^{−1}(Z_1)], a finite union of null Borel sets (M2). B is
Borel, because W is open and the maps are continuous. E_1 is null by M3. E_2 ⊆ π_x^{−1}(Z_H^{n0}) is null by M2. If
λ(B_s) = 0 and λ(O) > 0, then O ⊄ B_s.

For (s,j) ∈ W ∖ B, Lemma 4.3(b) and Lemma 4.2 give T2_c, T4_c ∈ Ω°_{m−1,a+1} ⊆ Ω_{m−1,a+1} and T3_c ∈ Ω^{N−1}. Since
the tuples avoid Z_1 and Z_{N−1}, the three values are > 0. ∎

### 4.4 Proof of Theorem 4.1

**P(0) holds strictly.** Ω^0 = {0 < s_0 < … < s_{m−1} < a}, and K > 0 there by GLUING Corollary 3.2 and (A). So Z_0 = ∅.

**P_ae(N−1) implies P_ae(N), for 1 ≤ N ≤ m−1.** Let n0 = m−N and define B, E_1, E_2 as in Lemma 4.4. We show that
K(s) > 0 for every s ∈ Ω^N ∖ (E_1 ∪ E_2), so Z_N ⊆ E_1 ∪ E_2 is null. Fix such s and write x := π_x(s).

1. **The beyond-part is good.** x ∈ D_{n0} (GLUING §4.1) and s ∉ E_2, so H^{(m,a)}_{n0−1}(x) > 0.
2. **One good cluster point.** Put τ_c := n0 + 1 − c, so τ_1 = n0 > … > τ_{n0} = 1 > 0. GLUING Lemma 4.6, which uses
   only a ≥ m+1, gives h_1 > 0 with κ(h) = K(a − hτ_1, …, a − hτ_{n0}, x) > 0 for 0 < h < h_1. Fix
   0 < h < min{h_1, min{1, a − q_{n0−1}}/n0} and put j\*_c := a − hτ_c. Then max{q_{n0−1}, a−1} < j\*_1 < … < j\*_{n0} < a,
   so j\* ∈ W_s, and f(j\*) = κ(h) > 0. Here f(j) := K(j_1, …, j_{n0}, x_1, …, x_N) on W_s, and the argument tuple is
   increasing.
3. **A ball of good cluster points.** f is continuous (GLUING Lemma 2.2(b)). So O := W_s ∩ {f > 0} is open and
   contains j\*.
4. **A generic choice.** By Lemma 4.4 (s ∉ E_1), there is j ∈ O with (s,j) ∉ B. Fix it. Then K(s^{(n0)}) = f(j) > 0,
   and for every c:
   - K_1(T2_c) > 0, K(T3_c) > 0 and K_1(T4_c) > 0, by Lemma 4.4;
   - K_1(T6_c) ≥ 0, by Lemma 2.1 applied to (B_ae). Here only ≥ is needed, and it holds at every point.
5. **Descending pushes.** For c = n0, n0−1, …, 1, Lemma 4.3(b) and (4.1) give

     K(s^{(c−1)}) · K_1(T2_c) = K(T3_c) · K_1(T4_c) + K(s^{(c)}) · K_1(T6_c).

   If K(s^{(c)}) ≥ 0, the right side is ≥ K(T3_c)K_1(T4_c) > 0, and K_1(T2_c) > 0, so K(s^{(c−1)}) > 0. Starting from
   K(s^{(n0)}) > 0, this gives K(s^{(0)}) = K(s) > 0.

**Conclusion.**
- **Part 1.** By induction Z_0, …, Z_{m−1} are null. Also Ω_{m,a} ∖ Ω°_{m,a} is null. So
  {s ∈ Ω_{m,a} : K ≤ 0} ⊆ (Ω ∖ Ω°) ∪ Z_0 ∪ … ∪ Z_{m−1} is null. This is G_ae(m,a).
- **Part 2** follows from Lemma 2.1.
- **Part 3** is Lemmas 3.2 and 3.5. ∎

### 4.5 Order of quantifiers, and the (h,τ) version

**Choices.** The sets B, E_1 and E_2 are defined before any choice is made. They depend only on (m, a, N) and the
functions K, K_1 and H. Only after s ∉ E_1 ∪ E_2 is fixed are the following chosen, in this order:
- h, depending on s through q_{n0−1} and through h_1(x, τ);
- j\*, depending on h;
- O, depending on s;
- j, depending on O and on the null set B_s.

No uniformity in s, or in τ, is required. GLUING's "for all sufficiently small h" is used at one s and one τ only.

**The idea's version.** The idea parametrises the cluster as (h, τ) ↦ a − hτ and argues by submersion. That version is
also correct.
- Φ : (s, h, τ) ↦ (s, a − hτ) is a submersion on {h > 0}, so preimages of null sets are null, by local straightening
  and Fubini.
- Its use, however, needs a box of (h, τ) on which κ > 0. Such a box exists: on a compact τ-set T,
  κ(h)/h^e = C_e(τ) + hψ(h, τ), where C_e = S(τ)H(x)/((a−1)!∏k!) is continuous and positive on T and ψ is a polynomial
  (GLUING Lemma 4.6, steps (5)–(6)). That gives a uniform h_1 on T.
- The point-and-ball argument of §4.4 gets the same conclusion from the pointwise Lemma 4.6 alone.

### 4.6 Where the hypotheses enter (update of GLUING §4.10)

| hypothesis | where it is used |
|---|---|
| **(A)** | only for P(0) (Corollary 3.2), which holds at every point. P(0) is also used for T3_c when N = 1 |
| **(B_ae)**, strict a.e. form | through Z_1 at T2_c and T4_c (generic in (s,j), Lemma 4.4), and at n0 = 1 in Lemma 3.5 (generic in x) |
| **(B_ae)**, everywhere form K_1 ≥ 0 (Lemma 2.1) | at T6_c, and in Lemma 3.2 |
| **(C_ae)** | only in Lemma 3.5, for n0 ≥ 2, at x = π_x(s) (generic in s) |
| **a ≥ m+1** | as in GLUING §4.10: C^{m−1} smoothness for Corollary 3.2; two-sided derivatives (k ≤ n0−2 ≤ a−4) in Lemma 4.6 and Lemma 3.2; a ≥ n0 for S(τ) > 0 in Lemma 4.6 |
| **a ≥ 2** | continuity (Lemma 2.1) |

### 4.7 What is necessary, and what is not

- **(A) cannot be dropped.** For the chain (6,7) the certificate `../order7plus/certs/chain_m6_a7.json` records:
  - ECT(μ, 13−μ) passing for μ = 2..5;
  - every strict (C) item passing.

  So G\*(5,8) holds by GLUING Corollary 5.1, and hence (B_ae) holds for (6,7). (C_ae) also holds for (6,7): every
  cell passes the gate (§8, G1c). But ECT(6,7) fails, with W_6 < 0 at 57/32 and 7/4, and K_{6,7} < 0 at the recorded
  witness (G1a, G1b). So the conclusion fails while (B_ae) and (C_ae) hold.
- **Necessity statements.**
  - GLUING §4.9 still holds: if K_{m,a} ≥ 0 on Ω°_{m,a}, in particular under G_ae(m,a), then
    H^{(m,a)}_{n0−1} ≥ 0 on D for every n0.
  - Lemma 3.2 is the lower-stage analogue: K_{m−1,a+1} ≥ 0 already forces H^{(m,a)} ≥ 0.
  - Whether (C_ae) is necessary for G_ae(m,a) is not decided. If H ≡ 0 on a cell, the leading term of the cluster
    expansion vanishes, and the conclusion might still hold through higher-order terms.
- **G_ae versus G\*.** G\* implies G_ae, and the converse is not claimed. The chain closes under the a.e. notion: (B_ae)
  at each stage is supplied by the conclusion G_ae of the stage below. The TP application needs only G_ae (§7).

## 5. The chain corollary

**Corollary 5.1 (a.e. chain).** Let m ≥ 1 and a ≥ m+1. Put b(μ) := a + m − μ for μ = 1, …, m, so b(μ) ≥ μ+1. Assume:
- **(A_μ)** ECT(μ, b(μ)), for every μ = 2, …, m;
- **(C_ae,μ)** for every μ = 3, …, m, every 2 ≤ n0 ≤ μ−1 and every cell C_c of D^{(μ,b(μ))}_{n0}: H^{(μ,b(μ))}_{n0−1}
  is not identically zero on C_c.

Then:

(a) G_ae(μ, b(μ)) holds for every μ = 1, …, m;

(b) K_{m,a}(s) ≥ 0 for every s with s_0 ≤ … ≤ s_{m−1};

(c) for every 1 ≤ m′ ≤ m, G_ae(m′, a) holds, and K_{m′,a} ≥ 0 at every nondecreasing s;

(d) for every 2 ≤ μ ≤ m and 1 ≤ n0 ≤ μ−1, H^{(μ,b(μ))}_{n0−1} ≥ 0 on {b(μ) ≤ x_1 ≤ … ≤ x_N}.

*Proof.* Induction on μ.
- **μ = 1.** K_{1,b(1)} = M_{b(1)} > 0 on Ω_{1,b(1)} = (0, b(1)) at every point.
- **μ ≥ 2.** Apply Theorem 4.1 to (μ, b(μ)):
  - (A) is (A_μ);
  - (B_ae) is G_ae(μ−1, b(μ)+1) = G_ae(μ−1, b(μ−1)), which holds by induction;
  - (C_ae) is (C_ae,μ), which is vacuous for μ = 2.

This proves (a). Then:
- (b) is Lemma 2.1.
- (c) follows by applying Lemma 2.3 m − m′ times to G_ae(m,a), and then Lemma 2.1. GLUING Lemma 2.3 gives the ≥ part
  as well.
- (d) is Lemma 3.2 at stage μ, with K_{μ−1,b(μ−1)} ≥ 0 from (a) and Lemma 2.1. ∎

**Inventory.**
- The (A_μ) items are unchanged: m(m+1)/2 − 1 one-variable statements.
- There are C(m−1, 2) items (C_ae,μ), one for each μ = 3..m and n0 = 2..μ−1. GLUING Corollary 5.1 has C(m−2, 2) strict
  items. The extra m−2 items are those with n0 = 2.
- Item (μ, n0) has #𝒞 cells, with N = μ − n0, and each cell needs one exact evaluation of a (μ−1)×(μ−1) determinant
  with rational entries.
- The number of cells depends on m but not on a:

| m | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|
| (C_ae) items | 6 | 10 | 15 | 21 | 28 | 36 | 45 | 55 |
| cells | 37 | 126 | 422 | 1,422 | 4,853 | 16,786 | 58,775 | 208,000 |

The cell count grows by a factor of about 3.5 per order. The strict census grows by a factor of about 100 per order
(`../order7plus/README.md` §7).

## 6. Audit of every step of GLUING §§2–5 (and the affected steps of ADDENDUM)

Each row of the table has five parts:
- the step, with what it says in GLUING;
- the hypothesis it invokes and the configuration at which it is invoked;
- whether that configuration is **generic**, meaning that it ranges over a set on which a null exceptional set can be
  avoided (G), or is not generic (NG);
- what replaces the step.

"—" means no hypothesis or no change.

| # | step (GLUING) | hypothesis, configuration | G/NG | a.e. replacement |
|---|---|---|---|---|
| 1 | Lemma 2.1 (i)–(iv) | — | — | unchanged |
| 2 | Lemma 2.2(a), zero block | — | — | unchanged; used in Lemma 2.1 and GLUING Lemma 2.3 |
| 3 | Lemma 2.2(b), continuity | — | — | unchanged; used in Lemma 2.1 and in §4.4 step 3 |
| 4 | Lemma 2.2(c): G\* ⇒ K ≥ 0 | G\* at points of Ω° approximating s | G (any dense set of approximants works) | Lemma 2.1 (G_ae, via M4) |
| 5 | Lemma 2.3: K_{m,a} ≥ 0 ⇒ K_{m−1,a} ≥ 0 | K ≥ 0 everywhere | — | unchanged; strengthened by Lemma 2.3 (S_ae) |
| 6 | Lemma 3.1 (Lemma E) | strict nested Wronskians on I | — | unchanged |
| 7 | Corollary 3.2 | (A), at every ordered s in (0,a)^m | everywhere | unchanged; gives Z_0 = ∅ (P(0)); also used at T3_c when N = 1 |
| 8 | Lemma 3.3 (Plücker) | — (identity) | — | unchanged; used at every (s,j) in Lemma 4.2 |
| 9 | Theorem 4.0 statement | — | — | replaced by Theorem 4.1 |
| 10 | Necessity, §4.9 | — (only Lemma 4.6) | — | unchanged; complemented by Lemma 3.2 |
| 11 | §4.1, Lemma 4.1 | — | — | unchanged; the strata Ω^ν are open (Definition 1.2) |
| 12 | Lemma 4.2, row 1 = K(s) | conclusion | — | conclusion for s ∉ E_1 ∪ E_2 |
| 13 | Lemma 4.2, row 2 > 0 | (B) at (q_1..q_{n0−1}, j \| x_2..x_N); in the chain, T2_c | **G** in (s,j): coordinate selection L2_c | (B_ae) + Lemma 4.4 |
| 14 | Lemma 4.2, row 3 > 0 | P(N−1) at (q_0..q_{n0−1}, j \| x_2..x_N); in the chain, T3_c | **G** in (s,j): L3_c | P_ae(N−1) + Lemma 4.4; for N = 1, P(0) everywhere |
| 15 | Lemma 4.2, row 4 > 0 | (B) at (q_1..q_{n0−1} \| x_1..x_N); in the chain, T4_c, which depends on j_1..j_{c−1} for c ≥ 2 | **G** in (s,j): L4_c | (B_ae) + Lemma 4.4 |
| 16 | Lemma 4.2, row 5 = K(s′) ≥ 0 | hypothesis of the lemma | — | supplied by the descending chain (§4.4 step 5), starting from f(j) > 0 |
| 17 | Lemma 4.2, row 6 > 0 | (B) at (q_0..q_{n0−1} \| x_2..x_N); in the chain, T6_c | not needed generically: only ≥ 0 is used | K_1 ≥ 0 everywhere (Lemma 2.1) |
| 18 | Lemma 4.3 (a)–(c) | — (geometry of j = a − hτ) | — | Lemma 4.3 for every j satisfying (4.2) |
| 19 | Lemma 4.3(d) | (B) and P(N−1), through Lemma 4.2 | G | §4.4 steps 4–5 |
| 20 | Lemma 4.4 (confluent expansion) | — | — | unchanged; also used in Lemma 3.2 |
| 21 | Lemma 4.5 (S-identity) | — | — | unchanged |
| 22 | Lemma 4.6 (cluster at a) | — (a ≥ m+1); applied at x = π_x(s) and in §4.9 | applied at a fixed generic s | unchanged; used only at s ∉ E_2, so H(π_x(s)) > 0 |
| 23 | Lemma 4.7, n0 = 1: H_0(x) = K_1(x) > 0 | (B) at (\| x), x ∈ D_1 ⊆ Ω_{m−1,a+1}, open | **G** | (B_ae) (Lemma 3.5) |
| 24 | Lemma 4.7, n0 = 2: H_1(x) = K_1(a, x) > 0 | (B) at (a \| x), first coordinate fixed at a | **NG**: the hyperplane {p_0 = a} is null | (C_ae) at n0 = 2 + Lemma 3.2 (Lemma 3.5) |
| 25 | Lemma 4.7, n0 ≥ 3 | (C), strict on D_{n0} | — | (C_ae) + Lemma 3.2 (Lemma 3.5) |
| 26 | §4.8, P(0) | Corollary 3.2 | everywhere | unchanged |
| 27 | §4.8 step 1: Lemma 4.7 at x(s) | as rows 23–25, at x = π_x(s) | **G** in s: coordinate projection π_x | Lemma 3.5 + M2 (E_2 null) |
| 28 | §4.8 step 2: Lemma 4.6, τ fixed, h_1 | — | at s ∉ E_2 | unchanged |
| 29 | §4.8 step 3: 0 < h < min{h_0, h_1} | — | — | j\* = a − hτ (§4.4 step 2), then j ∈ O ∖ B_s (steps 3–4) |
| 30 | §4.8 step 4: Lemma 4.3(d) | (B), P(N−1) | G | §4.4 step 5 |
| 31 | §4.8 end: Lemma 2.2(c) | G\* | — | Lemma 2.1 |
| 32 | §4.10 | — | — | §4.6 |
| 33 | Corollary 5.1, μ = 1 | G\*(1, b(1)) | everywhere | G_ae(1, b(1)), at every point |
| 34 | Corollary 5.1, μ ≥ 2, (A) | (A_μ) | — | unchanged |
| 35 | Corollary 5.1, μ ≥ 2, (B) | G\*(μ−1, b(μ−1)) by induction | — | G_ae(μ−1, b(μ−1)) by induction |
| 36 | Corollary 5.1, μ ≥ 2, (C) | (C_μ): 3 ≤ n0 ≤ μ−1, strict on D | — | (C_ae,μ): 2 ≤ n0 ≤ μ−1, nonvanishing on each cell |
| 37 | Corollary 5.1, conclusions | Lemma 2.2(c), Lemma 2.3 | — | Lemma 2.1, GLUING Lemma 2.3, Lemma 2.3 (S_ae) |
| 38 | Corollary 5.1, inventory | C(m−2, 2) strict items | — | C(m−1, 2) items, one exact evaluation per cell (§5) |
| 39 | ADDENDUM Lemma S: G\*(m,a) ⇒ G\*(m−1,a) | G\* | — | Lemma 2.3 (S_ae) |
| 40 | ADDENDUM §3.2 consequence: K_{m,θ}(s^σ) > 0 | G\* at the staircase points s^σ | **NG** (specific points) | not available from G_ae, and not needed (Proposition 7.2) |
| 41 | ADDENDUM §3.3, Theorem K_r | Corollary 5.1 + Lemma S | — | Theorem 7.1 |
| 42 | ADDENDUM §4.1, steps 5–6 | K(s\*) > 0 and continuity | NG | Proposition 7.2: K > 0 a.e. on a ball where G > 0 |
| 43 | ADDENDUM §4.2, S1 | cross-check | — | still optional; not an input |
| 44 | ADDENDUM §3.4: Lemma H and the census for (C_μ) | strict (C_μ) | — | not needed; replaced by Lemma 3.4 (the gate) |
| 45 | ADDENDUM §4.1 steps 1–4, §4.2 S2, §5 C1–C3, §2 general-m audit | — | — | unchanged |

**Summary of the audit.**
- (B) is used in five places: rows 13, 15, 17, 23 and 24. Of these:
  - rows 13, 15 and 23 are generic;
  - row 17 needs only ≥ 0;
  - row 24 (n0 = 2 in GLUING Lemma 4.7) is the only non-generic use.
- (C) is used only in row 25.
- Lemma 4.7 is used only in row 27, which is generic.
- Corollary 3.2 holds everywhere.
- Lemma 2.2(c) and Lemma S have a.e. forms.
- The only consumer of pointwise strictness outside GLUING, ADDENDUM §4.1 step 5 at s\*, is removed by
  Proposition 7.2.

## 7. Consequence for the TP_r assembly (what replaces Lemma S and S1 in ADDENDUM)

Notation as in ADDENDUM §1:
- E(n,k) = A(n+1,k);
- D_m(n,k) := det(E(n+i, k+j))_{i,j<m};
- G_{p,k}(s) := det[M_p(k+1+j−s_l)]_{l,j<m};
- Σ_θ = {1/2, 3/2, …, θ−1/2};
- s^σ = (σ, σ+1, …, σ+m−1);
- R1, L4, MS (3.1), Lemma 3.2(i), Lemma T and C1–C3 as cited there.

**Theorem 7.1 (a.e. form of ADDENDUM Theorem K_r).** Let r ≥ 1 and θ ≥ r+1, and assume the hypotheses of Corollary 5.1
for (m,a) = (r,θ). Then for every 1 ≤ m ≤ r, G_ae(m,θ) holds and K_{m,θ}(s) ≥ 0 at every ordered s.

*Proof.* Corollary 5.1(c). ∎

**Proposition 7.2 (the window without S1).** Let θ ≥ 2 and m ≥ 1. Suppose K_{m,θ}(s) ≥ 0 at every ordered s, and
G_ae(m,θ). Then D_m(n,k) > 0 for every n ≥ θ−1 and 0 ≤ k ≤ n.

*Proof.* Steps 1–4 of ADDENDUM §4.1 are used unchanged:
- R1 gives D_m(n,k) = ∏_{i<m}(n+i+1)! ∫_{ordered} K_{m,θ} G_{p,k}, with p = n+2−θ ≥ 1.
- The integrand is ≥ 0 at every ordered s, by the hypothesis and by L4 (L4-PROOF Remark 6.4; MS Lemma 3.1 for p = 1).
- The window gives σ := min(k+1, θ) − 1/2 ∈ Σ_θ and 0 ≤ h ≤ p−1.
- G_{p,k}(s\*) > 0 at s\* := s^σ, by MS (3.1) with Lemma 3.2(i) or Lemma T.

Steps 5–6 are replaced as follows.
1. s\* ∈ Ω_{m,θ}, because 0 < σ < θ, so σ + l < θ + l.
2. G_{p,k} is continuous near s\*, by ADDENDUM §4.1 step 6, second bullet: every argument k+1+j−s\*_l is a
   half-integer, near which M_p is a single polynomial (or locally constant, when p = 1).
3. Ω_{m,θ} is open, so there is an open ball B ∋ s\* with B ⊆ Ω_{m,θ} and G_{p,k} > 0 on B.
4. By G_ae(m,θ), K_{m,θ} > 0 on B outside a null set. So K·G > 0 a.e. on B, and λ(B) > 0.
5. The integrand is ≥ 0 on the whole ordered chamber. By M5 the integral is > 0, so D_m(n,k) > 0. ∎

No value of K_{m,θ} at a specific point is used, so **S1 is not an input**. Neither is ADDENDUM Lemma S's consequence
for staircases (row 40 of §6). S1 remains a cheap cross-check.

**Theorem 7.3 (T_r from the a.e. chain).** Let r ≥ 1 and θ ≥ r+1. Assume:
- (A_μ) for μ = 2..r and (C_ae,μ) for μ = 3..r, both for the chain (r, θ), as in Corollary 5.1;
- **S2(r,θ):** D_m(n,k) > 0 for 1 ≤ m ≤ r and 0 ≤ k ≤ n ≤ θ−2.

Then every minor of E of order ≤ r is ≥ 0, and it is > 0 if and only if it is admissible (b_s ≤ a_s for every s).

*Proof.*
1. Theorem 7.1 and Proposition 7.2 give D_m(n,k) > 0 for n ≥ θ−1, 0 ≤ k ≤ n and m ≤ r.
2. S2 covers n ≤ θ−2. Together these give ADDENDUM Proposition B_r.
3. ADDENDUM §5 (C3(r) with C1; MS §6), applied to L = E, which is allowed by L0, gives the claim. ∎

The r-independent steps are those of ADDENDUM §2, with the general-m and general-θ audit and the review status recorded
there. Compared with ADDENDUM §§3–4, the order-dependent inputs change as follows:

| ADDENDUM route | a.e. route (this file) |
|---|---|
| (A_μ), μ = 2..r | (A_μ), μ = 2..r (the same) |
| (C_μ), strict, 3 ≤ n0 ≤ μ−1: Lemma H leaf census, up to 3.4·10^10 minors at r = 9 | (C_ae,μ), 2 ≤ n0 ≤ μ−1: one exact nonzero value per cell (Lemma 3.4); 4,853 cells at r = 9 |
| Lemma S (G\*) | Lemma 2.3 (S_ae) |
| S1: implied by Lemma S; cross-check | not needed; cross-check |
| S2 | S2 (the same) |

**Corollary 7.4 (r = 7, 8, 9 by the a.e. route).** For (r,θ) ∈ {(7,11), (8,13), (9,15)}, Theorem T_r of ADDENDUM §0.2
also follows from Theorem 7.3, with these inputs:
- (A_μ): the ECT items of `../order7plus/certs/chain_m7_a11.json`, `chain_m8_a13.json` and `chain_m9_a15_leafc.json`.
  These were decided by three exact Python programs (ADDENDUM §3.4).
- (C_ae,μ): the gate of §8, check C, on all 15, 21 and 28 items. It was run by `checks/ae_checks.py` (integer Bareiss)
  and replayed by `checks/replay_points.py` (Fractions only).
- S2: `strict.py` and `addendum/assembly_checks.py` (ADDENDUM §4.2).

The statements are unchanged. What changes is the trust base. On this route the kernel input of T_9 uses neither the
Hermite census nor Lemma H nor any C program. Its (C_ae) evidence, however, comes from two Python programs written in
this session by one author, so it is not independent in the sense of `../order7plus/verify/`.

### 7.5 Order 10 (conditional candidate; not claimed)

Take (r,θ) = (10,17). θ = 17 is the Wronskian threshold w(10) of
`../order5/order-kernel/theory/wronsk_m9_10.txt`. It is used only to choose θ, and θ ≥ r+1 = 11 holds. The inputs of
Theorem 7.3 have the following status:

| input | evidence | status |
|---|---|---|
| (A_μ), μ = 2..10: ECT(2,25), …, ECT(10,17), 54 Wronskians | `../order7plus/certs/chain_m10_a17_leafc.json` (sha256 `46579e6a…18eb`): all 9 items pass by Bernstein and Sturm, one leaf per piece. Replayed by `check_chain.py --ect-only` (`../order7plus/logs/check_chain_m10_a17_ect.log`, sha256 `a8b5a282…5dd3`): "ALL ECT ITEMS VERIFIED" | two exact Python programs, certifier's session; not covered by the blind verifier |
| (C_ae,μ), μ = 3..10: 36 items, 16,786 cells | §8, check C (`checks/logs/ae_checks_m10_a17.log`); points in `checks/logs/cae_points_m10_a17.json`; replay `checks/logs/replay_points.log` | every cell has an exact value > 0 at a recorded rational point, including all 3,432 cells of H^(10,17)_2, the item the strict census did not attempt. Two programs, this session |
| S2(10,17): D_m(n,k), m ≤ 10, 0 ≤ k ≤ n ≤ 15 | `checks/explore_r10.py` (`checks/logs/explore_r10.log`) | 1,360 values, all > 0. One implementation, with an internal integer/Fraction cross-check; the 945 values with m ≤ 9 and n ≤ 13 equal those stored in `strict_r9_t15.json` |

**Corollary 7.5 (conditional).** Suppose that Theorem 4.1, Corollary 5.1, Lemma 2.3 and Proposition 7.2 of this file are
correct, and that the three computations in the table are correct. Then Brenti's matrix E is TP_10 with the exact sign
pattern: for ρ ≤ 10, every ρ×ρ minor of E is ≥ 0, and it is > 0 if and only if b_s ≤ a_s for every s.

**Corollary 7.5 is not claimed here as established.** This file is unreviewed. The gate and S2 at r = 10 ran once, in
this session. The ECT(10,17) evidence comes from the certifier's session only. The strict census of H^(10,17)_2 is not
needed on this route. It would still give G\*(10,17), a statement stronger than TP_10 needs.

For orders r ≥ 11 the (C_ae) gate is not the bottleneck: 58,775 cells at r = 11 and 208,000 at r = 12, independent of θ.
What is needed is:
- a threshold θ ≥ r+1 at which every ECT item of the chain (r,θ) holds (one-variable certificates);
- S2(r,θ).

Neither is assessed here.

## 8. Computations (exact sanity checks; not proof steps unless stated in §7)

All scripts are in `checks/`. They are stdlib Python, exact integer and `fractions.Fraction` arithmetic, written from the
definitions, and they import nothing from the repository. No floating point is used anywhere. They ran under
`nice python3 -I -B`, one process at a time (Python 3.13.18).

| tag | what is checked | result (log) |
|---|---|---|
| A1 | B-spline pieces built by repeated integration M_{q+1}(x) = ∫_{x−1}^{x} M_q agree with truncated powers, for q ≤ 27 | 715 comparisons, 0 bad |
| A2 | at every knot, derivatives of order ≤ q−2 agree from both sides and with the truncated-power formula; order q−1 jumps (q ≤ 27) | 6,200 cases, 0 bad; 350 jumps |
| A3 | H by integer Bareiss with positive row scaling = H by Fraction elimination | 84 points, 0 bad |
| P1 | on every cell of D (items of (4,8), (5,7), (6,8)), H = Ĥ_c built from the pieces (Lemma 3.3(c)) | 248 points, 0 bad |
| P2 | cells are distinct and cover random points of D (rejection sampling); chosen points lie in D and in their cell (Lemma 3.3(b)) | 643 tests, 0 bad |
| B1 | Lemma 3.2 / Remark 3.2′. D(h) = K_{m−1,a+1}(a+hy, x) as an exact polynomial in h (Bareiss over Q[h]): no term below h^{C(n,2)}; the h^{C(n,2)} coefficient = V(y)H(x)/∏k!; Q(a..a) = H/∏k! for two directions y; D(h0) = direct K; H ≥ 0, D(h0) ≥ 0. Pairs (4,8), (5,7), (6,8), (7,11), (8,13), all n0 | 110 cases, 0 failures of any kind |
| C | the (C_ae) gate (Lemma 3.4) on chains (5,7), (6,8), (7,11), (8,13), (9,15): one exact value > 0 per cell, plus 2 extra points per cell required ≥ 0 | 37 / 126 / 422 / 1,422 / 4,853 cells; every first point > 0; 0 exact zeros; 0 negative; 13,720 extra points, none ≤ 0 (`logs/ae_checks.log`) |
| C (10,17) | the same on the (10,17) chain: 36 items | 16,786 cells, every first point > 0, 0 zeros, 0 negative; 33,572 extra points ≥ 0, none zero (`logs/ae_checks_m10_a17.log`); 53 s |
| D | consistency with the strict census: for every (C) item with n0 ≥ 3 of every order7plus chain certificate, our cells = the certificate's `tops`; the certificate passes with neg = 0; our values there are > 0 (as the census implies) | (5,7): 3, (6,8): 6, (7,11): 10, (8,13): 15, (9,15): 21 items, all consistent. (10,17): 27 census items consistent; H^(10,17)_2 has no census. The n0 = 2 items (3, 4, 5, 6, 7, 8 per chain) have no census; under GLUING they are strict via G\* |
| replay | `replay_points.py` re-reads the recorded points. It re-enumerates the cells differently (itertools), checks the item list = Corollary 5.1, membership in D and in the cell, and H > 0 with Fractions only (truncated-power values, two-sided derivatives at b, Gaussian elimination over Q) | all 6 chains: 23,646 points, all pass (`logs/replay_points.log`); 118 s |
| H1 | push chains with free auxiliary points j (not of the form a−hτ) on (5,7), (6,8), (7,11): identity (4.1) exact; memberships; K_1(T2), K(T3), K_1(T4) > 0, K_1(T6) ≥ 0, cluster K > 0 | 68 chains, 199 pushes, 0 failures |
| G1a | ECT(6,7) fails: W_6 < 0 at 57/32 and at 7/4, exactly | both < 0 |
| G1b | the recorded witness of K_{6,7} < 0 (`../order5/order-kernel/hunter/witnesses_final.json`) is recomputed: < 0, equal to the record, inside Ω_{6,7} | 1 witness |
| G1c | the chain (6,7) satisfies (B_ae) (certificate: ECT passes at stages 2–5, strict (C) passes) and every (C_ae) item (126 cells), yet K_{6,7} < 0: (A) cannot be dropped | pass |
| G2 | (8,9), whose lower stage K_{7,10} has a recorded negative value: search for H^(8,9)_{n0−1} < 0, one point per cell, all n0 | 4,287 points, no negative H. Reported, not a failure: Lemma 3.2 says H < 0 would force negatives of the lower kernel, not conversely. In every known negative case, (A) fails at the top stage (GLUING §5) |
| G3a, G3b | synthetic controls of the gate: an H ≡ 0 (duplicated derivative column) leaves every cell unresolved; a negated derivative column gives negative values; both items rejected | pass |
| S2(10,17) | exploratory (`explore_r10.py`): Eulerian recurrence = descent count (n ≤ 6); 1,360 values D_m(n,k) > 0 (m ≤ 10, n ≤ 15); integer Bareiss = Fraction elimination on all m ≤ 6 and on 109 values with m ≥ 7; overlap with `strict_r9_t15.json`: 945 equal | pass (`logs/explore_r10.log`) |
| S1(10,17) | exploratory cross-check, not needed: 170 staircase values K_{m,17}(s^σ) > 0; at σ = 33/2 equal to ∏_l M_{17+l}(1/2) | pass |

**Reproduction** (from `checks/`; redirect to a scratch path to keep the hashed logs):

    nice python3 -I -B ae_checks.py --points-json SCRATCH/p59.json > SCRATCH/ae_checks.log 2>&1                              # ~45 s
    nice python3 -I -B ae_checks.py --chains 10,17 --only C,D --points-json SCRATCH/p10.json > SCRATCH/ae10.log 2>&1         # ~75 s
    nice python3 -I -B replay_points.py logs/cae_points_m5-9.json logs/cae_points_m10_a17.json > SCRATCH/replay.log 2>&1   # ~2 min
    nice python3 -I -B explore_r10.py > SCRATCH/explore_r10.log 2>&1                                                        # < 1 s

The points files are deterministic, because the seed is fixed per item. `ae_checks.py` prints the sha256 of each points
file it writes.

| file | sha256 |
|---|---|
| `checks/ae_checks.py` | `a0e04313a88e823cf50d5bbc42bcf6cc7f68d63e47f7f565fb3fcfad0206e4fd` |
| `checks/replay_points.py` | `4d3133609da7d15a3a82b67c2bad54913467f6bfcde055b7a1a551a07d7e9308` |
| `checks/explore_r10.py` | `bb5543032d267b960559dfb2724eb049de3e072de92dbb2fb36fe4f7e5874dc0` |
| `checks/logs/ae_checks.log` (200 checks, `AE CHECKS: ALL PASS`) | `d78bcc89a12ea9a3259dd15a484b2050ba3ba75230e95d1a3d4a609ae8ff1cf3` |
| `checks/logs/ae_checks_m10_a17.log` (75 checks, `AE CHECKS: ALL PASS`) | `0eaca687c3f9c965aba91e26856d6a33a9a4805445ec0ce083c69bc75fe16827` |
| `checks/logs/cae_points_m5-9.json` | `2347176ac6775cc8bb9a3efa987fe2ec2beaa37585e7cf1d5af33fbcc36c4550` |
| `checks/logs/cae_points_m10_a17.json` | `1d9719884c4f41a48fd962215e6ea49e3fca3dd589e92c2d73d6b26686006615` |
| `checks/logs/replay_points.log` (`REPLAY: ALL PASS`) | `f4712d38e87bf68f50511adc6e79740c8fa167b5547bdee5cc92e7e9d0d8f68e` |
| `checks/logs/explore_r10.log` (`EXPLORE R10: ALL PASS`) | `3aa8c896342cb21e138ec0459cc67b269f16b7ee109127f10bf76fe873bd6bc0` |

Inputs read, not modified:

| file | sha256 |
|---|---|
| `../gluing/GLUING.md` | `e14a5f2a931165c6a4796d4a52f471495572ecad288bf89300eb1c48d032b3b9` |
| `../order7plus/ADDENDUM.md` | `5276a8cb83244f4e772a5365ea1f3422898aaf9e62cf92fd55dfe5244d02128b` |
| `../order7plus/README.md` | `8dd188a4530e9f1441fa297e5c9869a4bc84ec77b124bb22214f9e8c13ed7cc8` |
| `../order5/order-kernel/MANUSCRIPT.md` | `ad652fdc3ade1e36be56c47a6134b8ad6bd8ccdd2153585ae822634663cc711b` |
| `../order5/order-kernel/supplement/L4-PROOF.md` | `1b01e161d911935d7399b53fb4d211041190b7704dee9d144950fe62bc8f2b86` |
| `../order5/order-kernel/hunter/witnesses_final.json` | `376565bd237ff2174516a403a8be6d406acc097d84cff13143645bf069c3070a` |
| `../order7plus/certs/chain_m5_a7.json` | `b2ac1c9fd8c156fb5418f597c831e9a190390df792793abe77f188e905ef8c3a` |
| `../order7plus/certs/chain_m6_a8.json` | `f2385cdd13b8e98fae59c1c49dd080431f6403904f12dc4433bdba398dedbeb5` |
| `../order7plus/certs/chain_m6_a7.json` | `b3c427f6eed174e8fc0b5edd50a8a4f8a855fdfa0102e3cd21fbecc66e8d80fe` |
| `../order7plus/certs/chain_m7_a11.json` | `4982271e4676f792a21998cfffa68d2c683db56d424d885f94fec515ae5cc10c` |
| `../order7plus/certs/chain_m8_a13.json` | `925be4af378e38e34d9e75d37f302be384aa0b0016fd42520a1481bb8ba59205` |
| `../order7plus/certs/chain_m9_a15_leafc.json` | `10ac0f41c0df159383703ddd003e732f1d9be99f6405ff88a18a0abb0a9a417a` |
| `../order7plus/certs/leafc_m9_a15_F.json` | `4fd8db68c4221d3ca3e75a301854ac2920defefea3f3b445a53454e2621ad7d6` |
| `../order7plus/certs/chain_m10_a17_leafc.json` | `46579e6a9fe94f401780476e01c836376c6c6f61772382ba8ccbeaec904a18eb` |
| `../order7plus/certs/leafc_m10_a17_P_part10-4.json` | `74a5c9c1e67b2b7cece6bd21281105f24ace2e433018281df5ee75814faaa29a` |
| `../order7plus/certs/leafc_m10_a17_P_part9-3.json` | `ee6c6c11cb1db3abb723ce892a63ee62941af086b6705c219da4d312a6755f6c` |
| `../order7plus/certs/leafc_m10_a17_F_Nle5.json` | `cf21ba3d6de2b397d927bd9bf86d654701da12c91f2197f877d7242119f542b7` |
| `../order7plus/certs/strict_r9_t15.json` | `1e2a109093db88499a959df0e9f651f93b82a6f03c2059656f2a8b6d986f28a6` |
| `../order7plus/logs/check_chain_m10_a17_ect.log` | `a8b5a2825233cf011a59bcfc8eefa429529900bc486349c5794ff8309dd05dd3` |

**Compute used.** Single-process runs under `nice`, about 6 minutes of CPU in total, including development runs. There
was no network use. No background process remains.

## 9. Status boundary

- **Review.** This file is an unreviewed draft. Nothing here has been reviewed by anyone, including a different GitHub
  owner. Its inputs GLUING, ADDENDUM, MS and L4-PROOF carry the same-operator review status recorded in ADDENDUM §0.4.
- **Formalisation.** There is no Lean formalisation. The proofs use elementary real analysis and Lebesgue measure:
  Tonelli, null sets of polynomials, and preimages under coordinate selections.
- **What is proved here, given GLUING.** Theorem 4.1, Corollary 5.1, Lemmas 2.1–2.3 and 3.2–3.5, and Proposition 7.2.
  Theorem 7.3 is a conditional implication from finite inputs.
- **What is not claimed.**
  - TP_10 (Corollary 7.5 is conditional; see §7.5).
  - Any order r ≥ 11.
  - G\*(10,17) or any strict statement at (10,17).
  - Necessity of (C_ae).
  - The cell-count formula of §3, which was checked but not proved and is not used.
- **Computer evidence.**
  - The (C_ae) gate and S2(10,17) were each produced by programs written in this session by one author. There are two
    programs for the gate, with different arithmetic paths and different cell enumerations, and one for S2.
  - An independent re-run by a different program and session, and review by a different GitHub owner, are needed
    before any order-10 claim.
  - The (10,17) ECT items rest on the certifier's `ect.py` and `check_chain.py`, which were not re-run here.
- **Open issues for a referee.**
  1. Check the measure-theoretic step of §4.3–§4.4, in particular that every tuple at which strictness is used is a
     coordinate selection on W (the table of §4.3).
  2. Check that GLUING Lemma 4.3(b)–(c) use only (4.2).
  3. Check that ADDENDUM §4.1 steps 1–4 and §5 need no pointwise strictness of K.
  4. Independently re-run the gate on (10,17), for example from `cae_points_m10_a17.json`, with a separate evaluator.
  5. Independently re-run S2(10,17).
- **Git.** Nothing was committed or pushed.
