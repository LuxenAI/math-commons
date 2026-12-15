Status: unverified, not reviewed by a different GitHub owner.

# The gluing theorem for cardinal B-spline kernels: Lemma E, the Plücker identity and Theorem G

All paths in this file are relative to this directory (`gluing/`).

## 0. Scope, sources and repairs

**Source.** The results restated here come from `../order5/order-kernel/theory/PROOF-DRAFT.md`, sha256
`de768012a54f6827887ed4c1d551a5cf02a6be65e950963bdbc58cd2aa93f85f` (commit `34ba4a8`): §1, L5, §5.1–5.3 and
§7 Theorem 1.

**Prior checking.**
- `review/REPORT.md` (sha256 `9b88cd1c…a036`) is a referee report on that text. Its verdict is `correct`.
  It lists six minor defects, D1–D6, and gives a corrected statement.
- `stress/` is a separate stress test, with logs in `stress/logs/`. It found no counterexample to
  Theorem G.
- Both were run under one operator. Neither is review by a different GitHub owner, and neither has
  reviewed this file.

**What this file does.** It restates every definition and proves every step from first principles.
The only tools are linear algebra and elementary real analysis (one-variable calculus, and Fubini's
theorem for continuous functions on a box). Theorem G itself uses no computer input.
Computer input enters only in §6, the application to K_{5,7}.

| defect | where it is repaired here |
|---|---|
| D1 (range of h; order of the pushes) | Lemma 4.3. It fixes 0 < h < min{1, a − q_{n0−1}}/τ_1 and states which point each push removes and inserts. |
| D2 (leading-term expansion asserted; V undefined; one-sided vs two-sided derivatives) | V is defined in §1.6. Lemma 4.4 proves the confluent expansion. Lemma 4.6, step (4), reconciles left Taylor coefficients with two-sided derivatives. The exact checks used are in §7. |
| D3 (ECT needs W_k to be defined at the knots) | Definition 1.4 defines ECT(m,a) only for a ≥ m+1. |
| D4 (quantifiers in Ω°; which points are kept) | Definition 1.3 states the quantifiers and lists the kept points. Lemma 4.1 is the membership criterion. |
| D5 ("disjoint" intervals in Lemma E) | Lemma 3.1, step 4, uses non-overlapping intervals, a continuous integrand and positivity on the open box. |
| D6 (no stage table for Theorem 1; no single runner) | §6 gives the stage table with every (C) instance and its domain. The runner is `verify.py`. |

**Results.**

| result | content | kind |
|---|---|---|
| Lemma 2.1 | basic facts about M_q | classical; proved |
| Lemma 2.2 | zero block, continuity, and passage from Ω° to all ordered points | proved |
| Lemma 2.3 | closure (i): K_{m,a} ≥ 0 implies K_{m−1,a} ≥ 0 | proved |
| Lemma 3.1 (Lemma E) | ECT implies strictly positive collocation determinants | classical; proved |
| Lemma 3.3 | three-term Plücker identity | classical; proved |
| Theorem 4.0 (Theorem G) | (A) + (B) + (C) imply G\*(m,a); (C) with ≥ is necessary | proved |
| Corollary 5.1 | the chain (m,a) ← (m−1,a+1) ← … ← (1,a+m−1) gives K_{m,a} ≥ 0 on all ordered s | proved |
| Theorem 6.1 | K_{5,7} ≥ 0, hence K_{m,7} ≥ 0 for m ≤ 5 | computer-assisted |

## 1. Definitions and conventions

Throughout, m, a, q, μ, b, j, k, n are integers.

### 1.1 Cardinal B-splines

Set M_1 := 1_{[0,1)}, and for q ≥ 1 set

  M_{q+1}(x) := ∫_{x−1}^{x} M_q(t) dt,  that is, M_{q+1} = M_q * M_1.

### 1.2 Kernels and brackets

**Brackets.** Let f_0, …, f_{r−1} be functions and P a set of r distinct reals, listed increasingly as
p_0 < … < p_{r−1}. Then

  [f_0, …, f_{r−1} | P] := det[f_i(p_l)]_{i,l=0}^{r−1}.

Rows are functions and columns are points, and the columns are always sorted increasingly.

**Kernel.** For s ∈ R^m, K_{m,a}(s) := det[M_{a+i}(s_l)]_{i,l=0}^{m−1}. A tuple s is **ordered** if
s_0 < s_1 < … < s_{m−1}. For ordered s,

  K_{m,a}(s) = [M_a, …, M_{a+m−1} | {s_0, …, s_{m−1}}].

**Fixed notation for a pair (m,a).**
- U := (M_a, …, M_{a+m−1}) and U_1 := (M_{a+1}, …, M_{a+m−1}). U_1 is the system U of the pair (m−1, a+1).
- U(p) and U_1(p) are the column vectors of values at p.
- K := K_{m,a} and K_1 := K_{m−1,a+1}.

### 1.3 Regions (repair of D4)

For μ ≥ 1 and b ≥ 1 define

  Ω_{μ,b} := { s ∈ R^μ : 0 < s_0 < s_1 < … < s_{μ−1}, and s_l < b + l for every l = 0, …, μ−1 },

  Ω°_{μ,b} := { s ∈ Ω_{μ,b} : s_l ∉ {b, b+1, …, b+μ−1} for every l = 0, …, μ−1 }.

So Ω°_{μ,b} is Ω_{μ,b} with the μ² hyperplanes {s_l = b+t} removed, for every 0 ≤ l ≤ μ−1 and every
0 ≤ t ≤ μ−1. Nothing else is removed. In particular:
- a coordinate may be an integer in (0,b), for example one of the knots 1, …, b−1;
- for (μ,b) = (m−1, a+1) the removed values are a+1, …, a+m−1. So the value a is an admissible
  coordinate of a point of Ω°_{m−1,a+1}.

Ω_{μ,b} is a finite intersection of open half-spaces, so it is open and convex. A finite union of
hyperplanes is closed with empty interior, so Ω°_{μ,b} is open and dense in Ω_{μ,b}.

**G\*(μ,b)** means: K_{μ,b}(s) > 0 for every s ∈ Ω°_{μ,b}.

### 1.4 Wronskians and ECT (repair of D3)

For u_0, …, u_{k−1} ∈ C^{k−1}(I) on an interval I, the Wronskian is

  W(u_0, …, u_{k−1})(x) := det[u_i^{(r)}(x)]_{r,i=0}^{k−1}.

Row r is the derivative order and column i is the function. The empty Wronskian is W() := 1.

**Definition 1.4.** Let m ≥ 1 and **a ≥ m+1**. Then **ECT(m,a)** means: for every k = 1, …, m,

  W_k := W(M_a, …, M_{a+k−1}) > 0 at every point of the open interval (0,a).

This is well defined. By Lemma 2.1(iii), M_{a+i} ∈ C^{a+i−2}(R) ⊆ C^{m−1}(R) because a+i−2 ≥ m−1. The
derivatives in W_k have order at most k−1 ≤ m−1. So W_k is a continuous function on all of R,
including at the knots 1, …, a−1. ECT(m,a) is not defined for a ≤ m, and nothing below uses it there.

### 1.5 Boundary Hermite determinants

Let m ≥ 2, a ≥ m+1 and 1 ≤ n0 ≤ m−1, and put N := m − n0 ≥ 1. For x = (x_1, …, x_N) ∈ R^N define

  H^{(m,a)}_{n0−1}(x) := det[ U_1(a), U_1'(a), …, U_1^{(n0−2)}(a), U_1(x_1), …, U_1(x_N) ].

This is an (m−1) × (m−1) determinant. Its first n0−1 columns are the derivatives of U_1 at a of
orders 0, …, n0−2. Its last N columns are values.

The derivatives are ordinary two-sided derivatives. The entries of U_1 are M_{a+1+i} ∈ C^{a−1+i}(R) ⊆
C^{a−1}(R), and n0−2 ≤ m−3 ≤ a−4.

Special cases:
- H_0(x) = det[U_1(x_1), …, U_1(x_{m−1})];
- H_1(x) = det[U_1(a), U_1(x_1), …, U_1(x_{m−2})].

**Domain of (C).**

  D^{(m,a)}_{n0} := { x ∈ R^N : a < x_1 < … < x_N, and for r = 1, …, N: x_r ∉ Z and x_r < a + n0 + r − 1 }.

Since n0 + N − 1 = m − 1, every x ∈ D_{n0} satisfies x_N < a+m−1. The superscript (m,a) is dropped when
the pair is clear.

### 1.6 Further notation

- **Vandermonde.** V(y_1, …, y_n) := ∏_{1≤t<t'≤n} (y_{t'} − y_t), with V := 1 when n ≤ 1. It equals
  det[y_t^{k}]_{t=1..n; k=0..n−1}.
- For z = (z_1, …, z_n), z_{≠c} is the (n−1)-tuple obtained by deleting z_c, in the original order.
- **Complete homogeneous symmetric polynomial.** h_r(τ_1, …, τ_n) := Σ_{β∈N^n, |β|=r} τ^β, with h_0 := 1.
- C(n,2) := n(n−1)/2.

## 2. B-spline facts and the passage from Ω° to all ordered points

**Lemma 2.1.** Let q ≥ 1.

(i) M_q ≥ 0 everywhere and M_q > 0 on (0,q). For q ≥ 2, M_q(x) = 0 for every x ∉ (0,q). (M_1 vanishes
off [0,1).)

(ii) For every integer j there is a polynomial P_{q,j} of degree ≤ q−1 with M_q = P_{q,j} on [j, j+1]
(on [j, j+1) when q = 1).

(iii) For q ≥ 2, M_q ∈ C^{q−2}(R). In particular M_q is continuous.

(iv) For q ≥ 2, M_q(x) = x^{q−1}/(q−1)! on [0,1] and M_q(x) = (q−x)^{q−1}/(q−1)! on [q−1, q].

*Proof.* Induction on q. The case q = 1 holds by definition, using (1−x)^0 = 1 on [0,1) for (iv)'s
pattern. Assume the statements for q; we prove them for q+1.

(i) If x ≤ 0, then M_q vanishes almost everywhere on (x−1, x), so M_{q+1}(x) = 0. If x ≥ q+1, then
[x−1, x] ⊆ [q, ∞), where M_q vanishes almost everywhere, so M_{q+1}(x) = 0. If 0 < x < q+1, then
(x−1, x) ∩ (0, q) is a nonempty open interval. On it M_q > 0, and M_q ≥ 0 everywhere, so M_{q+1}(x) > 0.

(ii) For x ∈ [j, j+1],

  M_{q+1}(x) = ∫_{x−1}^{j} P_{q,j−1}(t) dt + ∫_{j}^{x} P_{q,j}(t) dt,

because the integrands agree with M_q almost everywhere. This is a polynomial in x of degree ≤ q.

(iii) M_2 is continuous, since |M_2(x) − M_2(y)| ≤ 2|x − y|. For q ≥ 2, M_q is continuous, so the
fundamental theorem of calculus gives M_{q+1}' = M_q − M_q(· − 1). If M_q ∈ C^{q−2}, then
M_{q+1}' ∈ C^{q−2}, that is, M_{q+1} ∈ C^{q−1}.

(iv) For x ∈ [0,1], M_{q+1}(x) = ∫_0^x M_q = ∫_0^x t^{q−1}/(q−1)! dt = x^q/q!. For x ∈ [q, q+1],
M_{q+1}(x) = ∫_{x−1}^{q} M_q = ∫_{x−1}^{q} (q−t)^{q−1}/(q−1)! dt = (q+1−x)^q/q!. For q = 1 read
t^0 = (1−t)^0 = 1. ∎

**Lemma 2.2 (zero block; passage to all ordered points).** Let μ ≥ 1 and b ≥ 2.

(a) If s ∈ R^μ is ordered and s ∉ Ω_{μ,b}, then K_{μ,b}(s) = 0.

(b) K_{μ,b} is continuous on R^μ.

(c) If G\*(μ,b) holds, then K_{μ,b}(s) ≥ 0 for every ordered s ∈ R^μ. The same holds for every s with
s_0 ≤ … ≤ s_{μ−1}, since two equal columns give K = 0.

*Proof.*

(a) If s_0 ≤ 0, then by Lemma 2.1(i) every M_{b+i}(s_0) = 0 (b+i ≥ 2). So column 0 vanishes.

Otherwise s_l ≥ b+l for some l. For i ≤ l and l' ≥ l we have s_{l'} ≥ s_l ≥ b+l ≥ b+i, so
M_{b+i}(s_{l'}) = 0. Rows 0, …, l are therefore supported in the l columns 0, …, l−1. That makes them
l+1 vectors in an l-dimensional coordinate subspace, so they are linearly dependent and K = 0. (For
l = 0, row 0 is zero.)

(b) Each M_{b+i} is continuous by Lemma 2.1(iii).

(c) Let s be ordered. If s ∉ Ω_{μ,b}, use (a). If s ∈ Ω_{μ,b}, then by §1.3 there are s^{(k)} ∈ Ω°_{μ,b}
with s^{(k)} → s. Then K(s^{(k)}) > 0, and (b) gives K(s) ≥ 0. ∎

**Lemma 2.3 (closure (i)).** Let m ≥ 2 and a ≥ 2. If K_{m,a}(s) ≥ 0 for every ordered s ∈ R^m, then
K_{m−1,a}(s) ≥ 0 for every ordered s ∈ R^{m−1}.

*Proof.* Let s_0 < … < s_{m−2}.

- If s_{m−2} ≥ a+m−2, then K_{m−1,a}(s) = 0 by Lemma 2.2(a), applied with l = m−2.
- Otherwise pick s_{m−1} ∈ (max{s_{m−2}, a+m−2}, a+m−1). For i ≤ m−2 we have s_{m−1} > a+i, so
  M_{a+i}(s_{m−1}) = 0. Expanding along the last column gives

    K_{m,a}(s_0..s_{m−1}) = M_{a+m−1}(s_{m−1}) · K_{m−1,a}(s_0..s_{m−2}).

  The first factor is > 0 by Lemma 2.1(i), so K_{m−1,a}(s) ≥ 0. ∎

## 3. Lemma E and the Plücker identity

**Lemma 3.1 (Lemma E).** Let I be an open interval, m ≥ 1 and u_0, …, u_{m−1} ∈ C^{m−1}(I). Suppose
W(u_0, …, u_{k−1}) > 0 on I for every k = 1, …, m. Then det[u_i(s_l)]_{i,l=0}^{m−1} > 0 for all
s_0 < … < s_{m−1} in I.

*Proof.* Induction on m. For m = 1, det = u_0(s_0) = W(u_0)(s_0) > 0. Let m ≥ 2.

*Step 1.* u_0 = W(u_0) > 0 on I. Put w_i := u_i/u_0 ∈ C^{m−1}(I), so w_0 = 1, and put
v_i := w_i' ∈ C^{m−2}(I) for i = 1, …, m−1.

*Step 2 (Wronskian rules).*
- Let φ, f_0, …, f_{k−1} ∈ C^{k−1}. By Leibniz, (φf_i)^{(r)} = Σ_{ρ≤r} C(r,ρ) φ^{(r−ρ)} f_i^{(ρ)}. So the
  Wronskian matrix of (φf_i) is L·F. Here F is the Wronskian matrix of (f_i), and L is lower triangular
  with diagonal entries φ. Hence W(φf_0, …, φf_{k−1}) = φ^k W(f_0, …, f_{k−1}).
- Column 0 of the Wronskian matrix of (1, w_1, …, w_k) is (1, 0, …, 0)^T. Expanding along it gives
  W(1, w_1, …, w_k) = det[w_i^{(r)}]_{r,i=1}^{k} = det[v_i^{(r−1)}]_{r,i=1}^{k} = W(v_1, …, v_k).

Together, for k = 1, …, m−1:

  W(v_1, …, v_k) = W(u_0, …, u_k)/u_0^{k+1} > 0 on I.

So v_1, …, v_{m−1} are m−1 functions in C^{m−2}(I) that satisfy the hypothesis. By induction,
det[v_i(y_l)]_{i,l=1}^{m−1} > 0 for all y_1 < … < y_{m−1} in I.

*Step 3 (column differences).*
1. Factor u_0(s_l) out of column l: det[u_i(s_l)] = ∏_l u_0(s_l) · det[w_i(s_l)].
2. Replace column l by (column l) − (column l−1), for l = m−1, m−2, …, 1 in this order. Each step uses
   an unmodified column l−1, and the determinant does not change.
3. Column 0 is now (w_i(s_0))_i. Column l ≥ 1 is (w_i(s_l) − w_i(s_{l−1}))_i, whose row-0 entry is
   1 − 1 = 0.
4. Expanding along row 0 gives det[w_i(s_l) − w_i(s_{l−1})]_{i,l=1}^{m−1}.
5. The entries are ∫_{s_{l−1}}^{s_l} v_i(y_l) dy_l. Expand by Leibniz and apply Fubini to the continuous
   integrand on the compact box B := ∏_{l=1}^{m−1} [s_{l−1}, s_l] ⊂ I^{m−1}. This gives

     det[u_i(s_l)] = ∏_l u_0(s_l) · ∫_B det[v_i(y_l)]_{i,l=1}^{m−1} dy.

*Step 4 (positivity; repair of D5).* The intervals [s_{l−1}, s_l] are non-overlapping: consecutive ones
share only an endpoint.
- On the open box B° = ∏ (s_{l−1}, s_l) we have y_1 < s_1 < y_2 < s_2 < … < y_{m−1}. So the y_l are
  strictly increasing, and by Step 2 the integrand is > 0 there.
- The integrand is continuous on B. B° is nonempty and open, and B ∖ B° has measure zero.
- Hence the integral is > 0. Since ∏ u_0(s_l) > 0, det[u_i(s_l)] > 0. ∎

This is the classical fact that an extended complete Chebyshev system is a Chebyshev system (Karlin–Studden,
*Tchebycheff Systems*, 1966; the citation is from memory and the proof above does not depend on it).

**Corollary 3.2 (Lemma E for B-splines).** Let m ≥ 1, a ≥ m+1, and assume ECT(m,a). Then
K_{m,a}(s) > 0 for all 0 < s_0 < … < s_{m−1} < a.

*Proof.* Take I = (0,a) and u_i = M_{a+i}|_I. Each u_i is in C^{a+i−2} ⊆ C^{m−1}. The hypotheses of
Lemma 3.1 are exactly ECT(m,a). ∎

**Lemma 3.3 (three-term Plücker identity).** Let m ≥ 2, let f_0, …, f_{m−1} be real functions on a set
X ⊆ R, and let 0 ≤ ρ ≤ m−1. Put α := (f_0, …, f_{m−1}) and α' := α with f_ρ removed (any single row).
Let ω ⊂ X be a set of m−2 points, and let i < j < l be points of X ∖ ω. With columns always sorted
(§1.2),

  [α | ω∪{i,l}] · [α' | ω∪{j}] = [α | ω∪{i,j}] · [α' | ω∪{l}] + [α | ω∪{j,l}] · [α' | ω∪{i}].   (3.1)

*Proof.* Write c(p) := (f_0(p), …, f_{m−1}(p))^T ∈ R^m, and list ω increasingly as w_1 < … < w_{m−2}. For
x, y, z ∈ R^m put

  f(x,y) := det[c(w_1), …, c(w_{m−2}), x, y],
  g(z)   := det of the (m−1)×(m−1) matrix [c(w_1), …, c(w_{m−2}), z] with row ρ deleted.

Both are multilinear, and f is alternating. Let S := span{c(w_1), …, c(w_{m−2})}.

1. *Dependent case.* If dim S < m−2, then f ≡ 0. The vectors c(w) with row ρ deleted are also
   dependent, so g ≡ 0. Then (3.1) reads 0 = 0 after the sorting step 4.
2. *Descent to the quotient.* Otherwise Q := R^m/S has dimension 2. Adding an element of S to x, y or z
   adds a combination of the other columns, so f and g descend to an alternating bilinear form and a
   linear form on Q.
3. *The 3-form vanishes.* Put Φ(x,y,z) := f(x,y)g(z) − f(x,z)g(y) + f(y,z)g(x). This is trilinear on Q,
   and it vanishes whenever two arguments are equal:
   - Φ(x,x,z) = 0 − f(x,z)g(x) + f(x,z)g(x) = 0;
   - Φ(x,y,y) = f(x,y)g(y) − f(x,y)g(y) + 0 = 0;
   - Φ(x,y,x) = f(x,y)g(x) − 0 + f(y,x)g(x) = 0.

   So Φ is alternating. Any three vectors in the 2-dimensional space Q are linearly dependent, so Φ ≡ 0.
   With x = c(i), y = c(j), z = c(l) this gives

     f(i,l)g(j) = f(i,j)g(l) + f(j,l)g(i),   writing f(u,v) := f(c(u),c(v)) and g(u) := g(c(u)).

4. *Sorting.* Let π(t) := #{w ∈ ω : w > t}.
   - Start from the column order (ω, u, v) with u < v. Move u left past the π(u) elements of ω above it,
     then move v left past the π(v) elements of ω above it. So [α | ω∪{u,v}] = (−1)^{π(u)+π(v)} f(u,v).
   - Likewise [α' | ω∪{u}] = (−1)^{π(u)} g(u).

   Each of the three products in (3.1) therefore equals (−1)^{π(i)+π(j)+π(l)} times the corresponding
   product in step 3. ∎

## 4. Theorem G (gluing)

**Theorem 4.0 (Theorem G; the referee's corrected statement).** Let m ≥ 2 and a ≥ m+1. Assume:

- **(A)** ECT(m,a), that is, W(M_a, …, M_{a+k−1}) > 0 on (0,a) for k = 1, …, m.
- **(B)** G\*(m−1, a+1), that is, K_{m−1,a+1} > 0 on Ω°_{m−1,a+1}. For m = 2 this holds automatically:
  Ω°_{1,a+1} = (0, a+1) and K_{1,a+1} = M_{a+1} > 0 there by Lemma 2.1(i).
- **(C)** For every n0 with 3 ≤ n0 ≤ m−1, H^{(m,a)}_{n0−1} > 0 on D^{(m,a)}_{n0}. Here N = m−n0, and
  D_{n0} is the set of non-integer a < x_1 < … < x_N with x_r < a+n0+r−1.

Then G\*(m,a) holds: K_{m,a} > 0 on Ω°_{m,a}. Hence, by Lemma 2.2(c), K_{m,a}(s) ≥ 0 for every ordered s.

**Necessity.** Let m ≥ 2 and a ≥ m+1, and do not assume (A), (B) or (C). If K_{m,a} ≥ 0 on Ω°_{m,a},
then H^{(m,a)}_{n0−1} ≥ 0 on D^{(m,a)}_{n0} for every 1 ≤ n0 ≤ m−1. In particular, (C) with ≥ in place
of > is necessary for K_{m,a} ≥ 0.

The proof occupies §4.1–4.9. Fix m ≥ 2 and a ≥ m+1 for the rest of §4.

### 4.1 Decomposition of a configuration and the membership criterion

Let s ∈ Ω°_{m,a}. Each coordinate satisfies 0 < s_l < a+l ≤ a+m−1 and s_l ≠ a. If s_l > a, then
s_l ∈ (a, a+m−1); it cannot be an integer, because the integers in that interval are a+1, …, a+m−2, and
these are removed. So every coordinate lies in (0,a) ∪ ((a, a+m−1) ∖ Z).

Let n0 := #{l : s_l < a} and N := m − n0. Since s_0 < a, n0 ≥ 1. We write

  s = (q_0, …, q_{n0−1} | x_1, …, x_N),   q_c = s_c ∈ (0,a),   x_r = s_{n0+r−1} ∈ (a, a+m−1) ∖ Z.

The q's are the **below-points** and the x's the **beyond-points**. The point x_r has index n0+r−1, so
the Ω bound reads x_r < a+n0+r−1. In particular x ∈ D^{(m,a)}_{n0} whenever N ≥ 1.

**Lemma 4.1 (membership criterion).** Let (μ,b) be (m,a) or (m−1,a+1). Let p ∈ R^μ be strictly
increasing, made of λ ≥ 0 **low** entries followed by μ−λ non-integer entries greater than a. The low
entries lie in (0,a), or in (0,a] when (μ,b) = (m−1,a+1). Then p ∈ Ω°_{μ,b} if and only if every
non-integer entry p_ι (ι ≥ λ) satisfies p_ι < b + ι.

*Proof.* All entries are positive. A low entry p_ι (ι < λ) satisfies p_ι ≤ a ≤ b+ι. Equality would need
p_ι = a and b = a, which is excluded, so p_ι < b+ι.

Now consider the removed values {b, …, b+μ−1} ⊆ {a, a+1, …}. They contain no number < a and no
non-integer, and they contain a only when b = a. So no entry is removed. The only remaining conditions of
Definition 1.3 are p_ι < b+ι for ι ≥ λ. ∎

### 4.2 One push

For ν = 0, …, m−1 let **P(ν)** be the statement: K_{m,a}(s) > 0 for every s ∈ Ω°_{m,a} with exactly ν
beyond-points.

**Lemma 4.2 (push).** Let N ≥ 1 and assume P(N−1) and (B). Let s = (q_0..q_{n0−1} | x_1..x_N) ∈ Ω°_{m,a},
and let j ∈ (q_{n0−1}, a). Put

  s' := (q_1, …, q_{n0−1}, j | x_1, …, x_N).

Then s' ∈ Ω°_{m,a} with the same N beyond-points. If K(s') ≥ 0, then K(s) > 0.

*Proof.* Apply Lemma 3.3 with α = U, ρ = 0 (so α' = U_1), i := q_0, the given j, l := x_1, and
ω := {q_1, …, q_{n0−1}, x_2, …, x_N}. Check the hypotheses:
- |ω| = (n0−1) + (N−1) = m−2.
- q_0 ≤ q_{n0−1} < j < a < x_1, so i < j < l.
- j ∉ ω, because (q_{n0−1}, a) contains no q and no x.

The six brackets of (3.1) are the six configurations in the table below. Every tuple listed is strictly
increasing, since q_0 < … < q_{n0−1} < j < a < x_1 < … < x_N. Its low entries are the q's and j, all in
(0,a). By Lemma 4.1, membership needs only the bound on each x_r at its index ι, and the given bound is
x_r < a+n0+r−1.

| # | bracket in (3.1) | configuration (low \| beyond) | system (μ,b) | λ | index ι of x_r | required x_r < b+ι | holds? |
|---|---|---|---|---|---|---|---|
| 1 | [α\|ω∪{i,l}] = K(s) | (q_0..q_{n0−1} \| x_1..x_N) | (m,a) | n0 | n0+r−1 | a+n0+r−1 | given |
| 2 | [α'\|ω∪{j}] | (q_1..q_{n0−1}, j \| x_2..x_N) | (m−1,a+1) | n0 | n0+r−2 (r ≥ 2) | (a+1)+(n0+r−2) = a+n0+r−1 | = given |
| 3 | [α\|ω∪{i,j}] | (q_0..q_{n0−1}, j \| x_2..x_N) | (m,a) | n0+1 | n0+r−1 (r ≥ 2) | a+n0+r−1 | = given; N−1 beyond-points |
| 4 | [α'\|ω∪{l}] | (q_1..q_{n0−1} \| x_1..x_N) | (m−1,a+1) | n0−1 | n0+r−2 (r ≥ 1) | a+n0+r−1 | = given |
| 5 | [α\|ω∪{j,l}] = K(s') | (q_1..q_{n0−1}, j \| x_1..x_N) | (m,a) | n0 | n0+r−1 (r ≥ 1) | a+n0+r−1 | = given; N beyond-points |
| 6 | [α'\|ω∪{i}] | (q_0..q_{n0−1} \| x_2..x_N) | (m−1,a+1) | n0 | n0+r−2 (r ≥ 2) | a+n0+r−1 | = given |

In every row the required bound equals the given bound a+n0+r−1. So:
- rows 2, 4 and 6 lie in Ω°_{m−1,a+1}, and their brackets are > 0 by (B);
- row 3 lies in Ω°_{m,a} with N−1 beyond-points, and is > 0 by P(N−1);
- row 5 shows s' ∈ Ω°_{m,a} with N beyond-points.

Identity (3.1) now reads

  K(s) · (> 0) = (> 0)(> 0) + K(s') · (> 0).

If K(s') ≥ 0, the right side is > 0, so K(s) > 0. ∎

### 4.3 The push chain (repair of D1)

**Lemma 4.3.** Let N ≥ 1 and assume P(N−1) and (B). Let s = (q_0..q_{n0−1} | x) ∈ Ω°_{m,a}. Fix
τ_1 > τ_2 > … > τ_{n0} > 0, and fix h with

  0 < h < h_0 := min{1, a − q_{n0−1}} / τ_1.

Put j_c := a − hτ_c for c = 1, …, n0, and

  s^{(c)} := (q_c, …, q_{n0−1}, j_1, …, j_c | x_1, …, x_N),  c = 0, …, n0.

So s^{(0)} = s and s^{(n0)} = (a − hτ_1, …, a − hτ_{n0} | x). Then:

(a) max{q_{n0−1}, a−1} < j_1 < j_2 < … < j_{n0} < a.

(b) Every s^{(c)} lies in Ω°_{m,a} and has the N beyond-points x.

(c) s^{(c)} is obtained from s^{(c−1)} by the push of Lemma 4.2 with j = j_c. Push c removes the current
smallest below-point q_{c−1} and inserts j_c, which exceeds every current below-point.

(d) If K(s^{(n0)}) ≥ 0, then K(s) > 0.

*Proof.*
(a) We have 0 < hτ_c ≤ hτ_1 < min{1, a − q_{n0−1}}, so a−1 < j_c < a and j_c > q_{n0−1}. Since τ is
strictly decreasing, j is strictly increasing.

(b) The low entries are q_c < … < q_{n0−1} < j_1 < … < j_c. There are n0 of them, all in (0,a), in
increasing order by (a). Each x_r keeps index n0+r−1, so Lemma 4.1 applies with the given bounds.

(c) The below-points of s^{(c−1)} are q_{c−1} < … < q_{n0−1} < j_1 < … < j_{c−1}. The smallest is q_{c−1}.
The largest is j_{c−1} if c ≥ 2 and q_{n0−1} if c = 1. By (a), j_c lies strictly between that largest
point and a. Lemma 4.2 with j = j_c replaces q_{c−1} by j_c, which gives s^{(c)}.

(d) Apply Lemma 4.2 for c = n0, n0−1, …, 1. Each step shows that K(s^{(c)}) ≥ 0 implies K(s^{(c−1)}) > 0.

There is no circularity. One h is fixed throughout. The final configuration s^{(n0)} is treated directly
in §4.6–4.8, and each implication uses only the next configuration in the chain and P(N−1). ∎

### 4.4 Confluent expansion (repair of D2, part 1)

**Lemma 4.4.** Let d ≥ 1 and 0 ≤ n ≤ d. Let P : R → R^d be a vector of polynomials, B ∈ R^{d×(d−n)},
b ∈ R and y_1, …, y_n ∈ R. Then

  D(h) := det[ P(b + hy_1), …, P(b + hy_n), B ]

is a polynomial in h. Its coefficients of h^k vanish for k < C(n,2), and its coefficient of h^{C(n,2)} is

  V(y_1, …, y_n) / ∏_{k=0}^{n−1} k!  ·  det[ P(b), P'(b), …, P^{(n−1)}(b), B ].

*Proof.* Exact Taylor expansion of a polynomial gives P(b + hy) = Σ_{k=0}^{δ} (hy)^k/k! · P^{(k)}(b),
where δ bounds the degrees of the entries of P. Multilinearity in the first n columns gives

  D(h) = Σ_{k_1,…,k_n ≥ 0} h^{k_1+…+k_n} ∏_t (y_t^{k_t}/k_t!) · det[ P^{(k_1)}(b), …, P^{(k_n)}(b), B ].

1. If k_t = k_{t'} for some t ≠ t', two columns are equal and the term vanishes.
2. Pairwise distinct k_1, …, k_n ≥ 0, sorted increasingly, satisfy k_(t) ≥ t−1. So Σ k_t ≥ C(n,2), with
   equality if and only if {k_1, …, k_n} = {0, …, n−1}.

So nothing below h^{C(n,2)} survives. The h^{C(n,2)} coefficient is a sum over the bijections
σ : {1..n} → {0..n−1}, k_t = σ(t). For each σ:
- ∏_t 1/σ(t)! = 1/∏_{k<n} k!;
- det[P^{(σ(1))}(b), …, P^{(σ(n))}(b), B] = sgn(σ) · det[P(b), …, P^{(n−1)}(b), B], by permuting columns.

So the coefficient is det[P(b), …, P^{(n−1)}(b), B]/∏_{k<n} k! times Σ_σ sgn(σ) ∏_t y_t^{σ(t)}. By the
Leibniz formula, that sum is det[y_t^{k}]_{t; k=0..n−1} = V(y). For n = 0 the statement is D = det B. ∎

### 4.5 The S-identity

**Lemma 4.5.** Let n ≥ 1, τ_1 > … > τ_n > 0, z_c := −τ_c (so z_1 < … < z_n), and let A ≥ n. Then

  S(τ) := Σ_{c=1}^{n} (−1)^{c−1} τ_c^{A−1} V(z_{≠c})
        = det[ (τ_c^{A−1})_c ; (z_c^0)_c ; (z_c^1)_c ; … ; (z_c^{n−2})_c ]
        = V(z) · Σ_{c=1}^{n} τ_c^{A−1} / ∏_{t≠c}(τ_c − τ_t)
        = V(z) · h_{A−n}(τ)  >  0.

*Proof.*

*First equality.* Expand the n×n determinant along its first row. The entry in column c is τ_c^{A−1},
the sign is (−1)^{c−1}, and the complementary minor is det[z_{c'}^{k}]_{k=0..n−2; c'≠c} = V(z_{≠c}).

*Second equality.* The factors of V(z) that involve z_c are ∏_{t<c}(z_c − z_t) · ∏_{t>c}(z_t − z_c)
= (−1)^{n−c} ∏_{t≠c}(z_c − z_t). Also z_c − z_t = τ_t − τ_c, so ∏_{t≠c}(z_c − z_t) =
(−1)^{n−1} ∏_{t≠c}(τ_c − τ_t). Hence

  V(z_{≠c}) = V(z) (−1)^{c−1} / ∏_{t≠c}(τ_c − τ_t),

and substituting into S gives the second line.

*Third equality (partial fractions).* For distinct nonzero τ_1, …, τ_n and r ≥ 0, we claim

  Σ_c τ_c^{n−1+r} / ∏_{t≠c}(τ_c − τ_t) = h_r(τ).

Put R(u) := ∏_c (1 − τ_c u)^{−1} and A_c := τ_c^{n−1}/∏_{t≠c}(τ_c − τ_t) = ∏_{t≠c}(1 − τ_t/τ_c)^{−1}.
- R(u) − Σ_c A_c/(1 − τ_c u) is rational, and its only possible poles 1/τ_c are removable by the choice
  of A_c. So it is a polynomial.
- It tends to 0 as u → ∞ (n ≥ 1). So it is identically 0.
- Compare coefficients of u^r in the power series at u = 0: on the left h_r(τ), from the product of
  geometric series; on the right Σ_c A_c τ_c^r.

Take r = A − n ≥ 0.

*Positivity.* V(z) = ∏_{t<t'}(τ_t − τ_{t'}) > 0, and h_{A−n}(τ) ≥ τ_1^{A−n} > 0. ∎

(For n = 1: S = τ_1^{A−1}, V = 1 and h_{A−1}(τ_1) = τ_1^{A−1}.)

### 4.6 The cluster at the knot a (repair of D2, part 2)

**Lemma 4.6.** Let 1 ≤ n0 ≤ m−1, N = m−n0, a < x_1 < … < x_N, and τ_1 > … > τ_{n0} > 0. For
0 < h < 1/τ_1 put

  κ(h) := K_{m,a}(a − hτ_1, …, a − hτ_{n0}, x_1, …, x_N).

The arguments are increasing in the order listed. Then κ is the restriction of a polynomial in h, and

  κ(h) = h^e · S(τ) · H^{(m,a)}_{n0−1}(x) / ( (a−1)! · ∏_{k=0}^{n0−2} k! ) + O(h^{e+1}),
  e := a − 1 + C(n0−1, 2),

where S(τ) = V(z) h_{a−n0}(τ) > 0 with z = −τ (Lemma 4.5 with n = n0, A = a; a ≥ m+1 > n0). Hence:
- if H(x) > 0, then κ(h) > 0 for all sufficiently small h > 0;
- if H(x) < 0, then κ(h) < 0 for all sufficiently small h > 0.

*Proof.*

(1) *Row 0.* Put j_c := a − hτ_c ∈ (a−1, a). By Lemma 2.1(iv), M_a(j_c) = (a − j_c)^{a−1}/(a−1)! =
(hτ_c)^{a−1}/(a−1)!. By Lemma 2.1(i), M_a(x_r) = 0 because x_r > a.

(2) *Laplace expansion along row 0.* The columns are j_1, …, j_{n0}, x_1, …, x_N, and the row-0 entry in
column c (1-based) has cofactor sign (−1)^{c−1}. So

  κ(h) = Σ_{c=1}^{n0} (−1)^{c−1} (hτ_c)^{a−1}/(a−1)! · Γ_c(h),
  Γ_c(h) := det[ U_1(j_{c'}) for c' ≠ c in increasing order, U_1(x_1), …, U_1(x_N) ].

(3) *Confluent expansion of the cofactors.* Let P := (P_{a+1,a−1}, …, P_{a+m−1,a−1}) be the polynomial
pieces of U_1 on [a−1, a] (Lemma 2.1(ii)). Then U_1(j_{c'}) = P(a + hz_{c'}). Apply Lemma 4.4 with
- d = m−1 and n = n0−1, so d−n = N,
- b = a,
- y = z_{≠c}, increasing,
- B = [U_1(x_1), …, U_1(x_N)].

Each Γ_c is a polynomial in h with no term below h^{C(n0−1,2)}. Its h^{C(n0−1,2)} coefficient is
V(z_{≠c})/∏_{k=0}^{n0−2} k! · det[P(a), …, P^{(n0−2)}(a), B]. The x-columns do not depend on h, so κ is
a polynomial in h.

(4) *One-sided versus two-sided derivatives.* Take 0 ≤ k ≤ n0−2. Then k ≤ m−3 ≤ a−4 < a−1, and every
entry of U_1 lies in C^{a−1}(R).
- If f ∈ C^k(R) agrees with a polynomial P on [a−1, a], then f^{(k)} = P^{(k)} on (a−1, a). By continuity
  of f^{(k)}, f^{(k)}(a) = lim_{y→a−} P^{(k)}(y) = P^{(k)}(a).
- Hence P^{(k)}(a) = U_1^{(k)}(a), the two-sided derivative, and det[P(a), …, P^{(n0−2)}(a), B] =
  H^{(m,a)}_{n0−1}(x).
- For k ≥ a the left Taylor coefficient P^{(k)}(a) can differ from the corresponding right derivative,
  since M_{a+1}^{(a)} jumps at the knot a. By Lemma 4.4 these coefficients do not enter the
  h^{C(n0−1,2)} coefficient of any Γ_c, so they affect only powers above h^e in κ.

(5) *Collecting terms.* The factor h^{a−1} from row 0 multiplies the h^{C(n0−1,2)} term of Γ_c. So κ has
no term below h^e, and its h^e coefficient is

  Σ_c (−1)^{c−1} τ_c^{a−1} V(z_{≠c}) · H(x) / ((a−1)! ∏_{k=0}^{n0−2} k!) = S(τ) H(x) / ((a−1)! ∏ k!).

(6) *Sign.* Write κ(h) = h^e (C_e + hψ(h)) with ψ a polynomial. Then κ(h)/h^e → C_e as h → 0+, and C_e
has the sign of H(x) because S(τ) > 0. ∎

For n0 = 1 the lemma reads κ(h) = (hτ_1)^{a−1}/(a−1)! · H_0(x) exactly, since Γ_1 = H_0(x) is constant.

### 4.7 Positivity of the boundary determinants

**Lemma 4.7.** Assume (B) and (C). Then H^{(m,a)}_{n0−1}(x) > 0 for every 1 ≤ n0 ≤ m−1 and every
x ∈ D^{(m,a)}_{n0}.

*Proof.* The memberships use Lemma 4.1 with (μ,b) = (m−1, a+1).

| n0 | H_{n0−1}(x) equals | configuration | λ | index ι of x_r | required x_r < (a+1)+ι | given x_r < a+n0+r−1 |
|---|---|---|---|---|---|---|
| 1 | K_{m−1,a+1}(x_1, …, x_{m−1}) | (\| x_1..x_{m−1}) | 0 | r−1 | a+r | a+r |
| 2 | K_{m−1,a+1}(a, x_1, …, x_{m−2}) | (a \| x_1..x_{m−2}) | 1 (the value a, allowed for (m−1,a+1)) | r | a+r+1 | a+r+1 |

- **n0 = 1.** H_0(x) = det[U_1(x_1), …, U_1(x_{m−1})] = K_{m−1,a+1}(x). The table row shows
  x ∈ Ω°_{m−1,a+1}, so H_0(x) > 0 by (B).
- **n0 = 2.** The columns (a, x_1, …, x_{m−2}) are increasing, so H_1(x) = K_{m−1,a+1}(a, x). The table
  row shows (a, x) ∈ Ω°_{m−1,a+1}, so H_1(x) > 0 by (B).
- **3 ≤ n0 ≤ m−1.** This is (C). ∎

### 4.8 Proof of Theorem G

We prove P(0), …, P(m−1) by induction on ν. Every s ∈ Ω°_{m,a} has some number ν ∈ {0, …, m−1} of
beyond-points, so this proves G\*(m,a). Lemma 2.2(c) then gives K_{m,a} ≥ 0 at all ordered s.

**P(0).** All coordinates lie in (0,a). Use Corollary 3.2 with (A).

**P(N) for N ≥ 1, assuming P(N−1).** Let s = (q | x) ∈ Ω°_{m,a} with N beyond-points and n0 = m−N
below-points, so 1 ≤ n0 ≤ m−1.

1. By §4.1, x ∈ D^{(m,a)}_{n0}. So H^{(m,a)}_{n0−1}(x) > 0 by Lemma 4.7.
2. Fix τ, for example τ_c := n0+1−c. Lemma 4.6 gives h_1 ∈ (0, 1/τ_1] with κ(h) > 0 for 0 < h < h_1.
3. Choose h with 0 < h < min{h_0, h_1}, where h_0 is as in Lemma 4.3.
4. Then K(s^{(n0)}) = κ(h) > 0, and Lemma 4.3(d) gives K(s) > 0. This proves P(N). ∎

### 4.9 Proof of the necessity statement

Let 1 ≤ n0 ≤ m−1 and x ∈ D^{(m,a)}_{n0}, and suppose H^{(m,a)}_{n0−1}(x) < 0. Fix τ_1 > … > τ_{n0} > 0.

- By Lemma 4.6, which uses neither (A), (B) nor (C), κ(h) < 0 for all small h ∈ (0, 1/τ_1).
- The configuration (a − hτ_1, …, a − hτ_{n0} | x) is ordered. Its low entries lie in (a−1, a) ⊂ (0,a),
  and x_r at index n0+r−1 satisfies x_r < a+n0+r−1. So by Lemma 4.1 it lies in Ω°_{m,a}.

So K_{m,a} < 0 at a point of Ω°_{m,a}. ∎

### 4.10 Where the hypotheses enter

**a ≥ m+1** is used in three places:
- Corollary 3.2 (P(0)) needs M_{a+i} ∈ C^{m−1}, which is a−2 ≥ m−1. This is also what makes ECT(m,a)
  well defined (Definition 1.4).
- Lemma 4.6 needs n0−2 ≤ a−1, so that H uses two-sided derivatives and step (4) applies.
- Lemma 4.6 needs a ≥ n0, so that h_{a−n0} is defined and S > 0.

The other hypotheses:
- **a ≥ 2** gives continuity for Lemma 2.2.
- **(B)** is used for rows 2, 4 and 6 of Lemma 4.2 and for n0 ∈ {1, 2} in Lemma 4.7.
- **(C)** is used only in Lemma 4.7, for n0 ≥ 3.
- **(A)** is used only for P(0).

## 5. The chain corollary

**Corollary 5.1.** Let m ≥ 1 and a ≥ m+1. For μ = 1, …, m put b(μ) := a + m − μ. The chain of pairs is

  (m, a) = (m, b(m)) ← (m−1, a+1) ← … ← (2, a+m−2) ← (1, a+m−1) = (1, b(1)),

and b(μ) ≥ 2m+1−μ ≥ μ+1 for every μ ≤ m. Assume, for every μ = 2, …, m:

- **(A_μ)** ECT(μ, b(μ));
- **(C_μ)** for every 3 ≤ n0 ≤ μ−1, H^{(μ,b(μ))}_{n0−1} > 0 on D^{(μ,b(μ))}_{n0}.

Then G\*(μ, b(μ)) holds for every μ = 1, …, m. In particular:
- K_{m,a} > 0 on Ω°_{m,a};
- **K_{m,a}(s) ≥ 0 for every ordered s ∈ R^m**, and for every s with s_0 ≤ … ≤ s_{m−1};
- K_{m',a}(s) ≥ 0 for every ordered s ∈ R^{m'} and every 1 ≤ m' ≤ m.

*Proof.* Induction on μ.
- **μ = 1.** Ω°_{1,b(1)} = (0, b(1)), and K_{1,b(1)} = M_{b(1)} > 0 there by Lemma 2.1(i).
- **μ ≥ 2.** Apply Theorem 4.0 to the pair (μ, b(μ)), which is allowed since b(μ) ≥ μ+1:
  - (A) is (A_μ);
  - (B) is G\*(μ−1, b(μ)+1) = G\*(μ−1, b(μ−1)), which holds by induction;
  - (C) is (C_μ).

  The conclusion is G\*(μ, b(μ)).

At μ = m this is G\*(m,a). Lemma 2.2(c) gives K_{m,a} ≥ 0 on ordered s. Applying Lemma 2.3 m−m' times
gives the statement for m'. ∎

**Inventory of the hypotheses.**
- The (A_μ) items are Σ_{μ=2}^{m} μ = m(m+1)/2 − 1 one-variable statements W_k > 0 on (0, b(μ)).
- The (C_μ) items are Σ_{μ=4}^{m} (μ−3) = C(m−2, 2) Hermite statements. The item (μ, n0) has
  N = μ − n0 ∈ {1, …, μ−3} variables, so the largest has m−3 variables (μ = m, n0 = 3).
- Stages μ = 2 and μ = 3 need no (C).

The corollary gives sufficient conditions only. By §4.9, a strictly negative Hermite value at the top
stage forces K_{m,a} < 0. Lemma E needs (A) strictly, and the stress test found that (A) fails at the
top stage in every known negative case with a ≥ m+1 (§7, item N).

## 6. Application: Theorem 6.1 = draft Theorem 1 (computer-assisted; repair of D6)

**Theorem 6.1.** K_{5,7}(s) ≥ 0 for every ordered s ∈ R^5. Hence K_{m,7}(s) ≥ 0 for every ordered s and
every m ≤ 5. Moreover G\*(2,10), G\*(3,9), G\*(4,8) and G\*(5,7) hold.

*Proof.* Apply Corollary 5.1 with (m,a) = (5,7), so b(μ) = 12 − μ. Each (C) domain is computed from
D^{(μ,b)}_{n0} = {b < x_1 < … < x_N, x_r ∉ Z, x_r < b+n0+r−1}.

| stage (μ,b) | b ≥ μ+1 | (A_μ) | (B) supplied by | (C_μ) instances: (n0, N), function, exact domain |
|---|---|---|---|---|
| (1,11) | (base) | none | none | none. G\*(1,11): M_11 > 0 on (0,11) |
| (2,10) | 10 ≥ 3 | ECT(2,10): W_1, W_2 > 0 on (0,10) | G\*(1,11) (automatic) | none |
| (3,9) | 9 ≥ 4 | ECT(3,9): W_1..W_3 > 0 on (0,9) | G\*(2,10) | none (3 ≤ n0 ≤ 2 is empty) |
| (4,8) | 8 ≥ 5 | ECT(4,8): W_1..W_4 > 0 on (0,8) | G\*(3,9) | (3,1): H_2^{(4,8)}(x) = det[U_1(8), U_1'(8), U_1(x)] with U_1 = (M_9, M_10, M_11), on x ∈ (8,11) ∖ {9,10} |
| (5,7) | 7 ≥ 6 | ECT(5,7): W_1..W_5 > 0 on (0,7) | G\*(4,8) | (3,2): H_2^{(5,7)}(x_1,x_2) = det[U_1(7), U_1'(7), U_1(x_1), U_1(x_2)] with U_1 = (M_8..M_11), on {7 < x_1 < x_2, x_1 < 10, x_2 < 11, x_1, x_2 ∉ Z}; (4,1): H_3^{(5,7)}(x) = det[U_1(7), U_1'(7), U_1''(7), U_1(x)], on x ∈ (7,11) ∖ {8,9,10} |

Domain arithmetic:
- (4,8), n0 = 3: x_1 < 8+3+1−1 = 11.
- (5,7), n0 = 3: x_1 < 7+3+1−1 = 10 and x_2 < 7+3+2−1 = 11.
- (5,7), n0 = 4: x_1 < 7+4+1−1 = 11.

So the finite inputs are 14 one-variable Wronskian statements and three Hermite statements. They are
established by the exact certificates below, and the theorem follows from Corollary 5.1. ∎

**How the certificates cover the domains.** Each statement is reduced to finitely many open unit pieces
(j, j+1), or open cells, on each of which the function is a single polynomial (Lemma 2.1(ii)).
- The ECT items also need positivity at the interior knots 1, …, b−1, which is checked by exact
  evaluation. W_k is continuous there (Definition 1.4), so either adjacent piece gives the knot value.
- On an open piece, positivity is certified by one of: exact Bernstein coefficients that are ≥ 0 and not
  all 0; exact Sturm root counts; or exact VCA root isolation together with the sign at one point.
- The (C) domains exclude integers, so the open pieces (8,9), (9,10), (10,11), and respectively (7,8),
  …, (10,11), cover them exactly.
- For H_2^{(5,7)}, the domain is the union of the 9 sets (c_1, c_1+1) × (c_2, c_2+1) ∩ {x_1 < x_2}, with
  c_1 ∈ {7, 8, 9} and c_1 ≤ c_2 ≤ 10. On a diagonal cell (c_1 = c_2), H_2 is a polynomial vanishing on
  {x_1 = x_2} (two equal columns), so H_2 = (x_2 − x_1)·Q with Q a polynomial, and Q is certified
  instead.
- `hermite_cert.py` computes U_1^{(k)}(a) from the left piece. By Lemma 4.6, step (4), this equals the
  two-sided derivative for k ≤ n0−2.

**Certificates and runner.** Run `python3 -I -B verify.py` from this directory. It runs the scripts below
one at a time, under nice and a 4 GB address-space limit. Its output is in `logs/verify.log`, which ends
with `GLUING VERIFY: ALL PASS`. The author's scripts are only read and executed in place; they write
nothing.

| input | primary certificate (author) | independent re-checks | `logs/verify.log` |
|---|---|---|---|
| ECT(5,7), ECT(4,8), ECT(3,9), ECT(2,10) | `../order5/order-kernel/theory/ect_strict.py` (exact Bernstein per unit piece, plus knot values), sha256 `288153d6…` | `indep_verify.py` (sympy Bernstein, `6f8fecc0…`); `indep_sturm.py` (Sturm, `64bd7a11…`); `review/checks/check_certs.py` (referee: own splines, VCA root isolation, knot continuity from both sides, `1059ad00…`); `stress/chain.py` (python-flint Sturm, `stress/logs/chain_main.json`) and `stress/t5_bernstein.py` (Bernstein, `stress/logs/t5_bernstein_57_68.json`) | `[PASS] ECT(5,7) [author, Bernstein]`, the same for (4,8), (3,9) and (2,10), and `[PASS] four ECTs [author, independent Sturm]` |
| H_2^{(4,8)} on (8,11) ∖ Z | `hermite_cert.py 4 8`, `9a936874…` | `indep_verify.py`; `check_certs.py` (VCA) | `[PASS] H_2^(4,8) [author, Bernstein]` |
| H_3^{(5,7)} on (7,11) ∖ Z | `hermite_cert.py 5 7` | `indep_verify.py`; `check_certs.py` (VCA) | `[PASS] H_3^(5,7), H_2^(5,7) [author, Bernstein]` |
| H_2^{(5,7)} on its 9 cells | `hermite_cert.py 5 7` (tensor Bernstein; diagonal cells divided by x_2 − x_1) | `indep_verify.py`; `check_certs.py` (referee's own tensor Bernstein with subdivision; all 9 cells closed without subdivision) | as above, plus `[PASS] all Theorem-1 inputs [referee, independent code]` |

The expected certificate lines are those of `../order5/order-kernel/theory/CERT_LOG_K57.txt` and
`review/checks/check_certs.log` (`ALL THEOREM-1 CERTIFICATES: OK`). The referee re-ran the author's
scripts and logged the results in `review/rerun/`.

## 7. Computational support for the identities

None of the following is needed for the proofs in §2–§5, which are complete as written. They are exact
(rational-arithmetic) checks that guard against sign and index errors. Each line gives the script, then
the log line that records its result.

| item | identity or claim in this file | supporting checks (script → log line) |
|---|---|---|
| B | Lemma 2.1 (pieces, smoothness, end pieces) | `review/checks/mybs.py`: splines built by repeated integration agree with truncated powers at 400 rationals; C^{q−2} exactly, with a jump in order q−1, for q ≤ 13 (`review/checks/verify.log`: `[PASS] mybs.py`). `stress/t0_selftest.py`: truncated powers vs Cox–de Boor vs pieces, E(N,k) = (N+1)! M_{N+2}(k+1) for N < 14, and 30 exact witnesses (`stress/logs/t0_selftest.log`: `SELFTEST PASS`). `checks/check_writeup.py` B1: M_q(q−y) = y^{q−1}/(q−1)! = M_q(y) on [0,1], q ≤ 16. |
| E | Lemma 3.1, steps 2 and 3 | `checks/check_writeup.py` E1 (both Wronskian rules, 16 cases) and E2 (column differences equal the iterated integral, exactly, 9 cases). Consistency with known negatives: `review/checks/check_consistency.py` → `ECT(6,7) fails (Lemma E consistent): True first negative W_k at [(6, 13/8)]` and `ECT(5,6) fails (Lemma E consistent): True first negative W_k at [(5, 59/40)]`. |
| P | Lemma 3.3 for any deleted row and any position of i < j < l relative to ω; sorting signs | `review/checks/check_gluing.py` Part C → `Plucker identity exact on 300 random integer matrices (random deleted row, random positions): OK`. `stress/t1_plucker.py` on B-spline rows (5,7), (6,8), (7,11), every one of the C(m+1,3) positions, every deleted row in a quarter of trials → `PLUCKER seed=1215 checks=10350 nonzero_lhs=9701 fails=0`. `checks/check_writeup.py` P1: unsorted form, the signs (−1)^{π(u)+π(v)} and (−1)^{π(u)}, and the sorted form (200 cases). |
| T | Lemmas 4.1–4.3: the table of §4.2, region memberships, push chain, h range | `review/checks/check_gluing.py` Part A → `Part A: 1920 pushing chains, 2<=m<=9, m+1<=a<=m+6: all region memberships OK`. Part B, exact values on (3,9), (4,8), (5,7), 200 chains each → `... OK`. `stress/t2_step2.py` (identity, regions, signs and full push chain, exact, on (4,5), (5,7), (6,8), (7,11)) → `STEP2 seed 7 {'samples': 530, 'id_fail': 0, 'region_fail': 0, 'sign_fail': 0, 'chain_fail': 0, 'Kneg': 0}`. |
| L | Lemmas 4.4–4.6: confluent expansion, S-identity, leading term | `review/checks/check_leadterm.py` → `S(tau) = V(z) h_{a-n0}(tau) symbolically for n0<=5, n0<=a<=n0+6: OK` and `Step-3 leading-term identity: 50 exact cases OK`, over (4,8), (5,7), (5,6), (6,7), (6,8), (3,4), (4,5) and every n0. `stress/t3_leadterm.py` (exact Bareiss over Q[h]; e, coefficient, S-forms, S > 0, polynomial vs direct K; up to (8,13)) → `LEADTERM seed 3 cases 59 fails 0`. `checks/check_writeup.py` C1 (Lemma 4.4 for random polynomial vectors, 30 cases) and S1 (every line of Lemma 4.5, including the V(z_{≠c}) relation and the partial-fraction sum, 108 cases). |
| H | Lemma 4.7: H_0 = K_{m−1,a+1}(x), H_1 = K_{m−1,a+1}(a,x), memberships, (C)-domain | `stress/t9_step4.py` (up to (8,13)) → `STEP4 seed 5 {'samples': 1304, ..., 'id_fail': 0, 'region_fail': 0, 'sign_fail': 0, 'C_region_fail': 0}`. `review/checks/check_gluing.py` Part A. |
| G | the conclusion G\*(m,a) where it is proved (Theorem 6.1) | `review/checks/check_stress.py` → `G*(5,7) stress: 4000 configurations in Omega°, K<=0 in 0` (also 2000 for (4,8) and 1000 for (3,9)). Author's `omega_strict.py` re-run → `review/rerun/omega_strict.log`: `Omega° Part-B configurations tested: 15936, K<=0 found: 0`. `stress/t7_direct.py` → `stress/logs/t7_direct.log` and `t7_direct_seed777.log`: about 63,000 exact Ω° points for each of (5,7), (6,8), (7,11), (8,13), with `K<=0: 0` in every line. |
| N | negative controls (consistency, not proof) | `stress/neg_controls.py` → `stress/logs/neg_controls.log`: `ALL NEGATIVE CONTROLS CONSISTENT: True`. For each of the 20 pairs with a ≥ m+1 and an exact negative K_{m,a} ((5,6), (6,7), (7,8), (7,9), (7,10), (8,9)–(8,12), (9,10)–(9,14), (10,11)–(10,16)), (A) = ECT(m,a) fails at an exact rational point, e.g. `(6,7) ... ECT fails at k=[6] e.g. x=27/16`. sympy cross-check: `stress/logs/sympy_xcheck.log`. |

`checks/check_writeup.py` (sha256 `15d0471d7d4348d35cac7debd205232d109163c2976c2cbc2c14ed9ac394f16e`) is new
with this file. It checks the formulas exactly as written here, sign conventions included. Its run in
`logs/verify.log` prints `[PASS] GLUING.md formula checks`.

`verify.py` has sha256 `21c7f3dcd769303bca8551568cdad3f23b46dc14ff3967d51f50bede377a8568`.

## 8. Status boundary

- **Review.** This file is unverified and has not been reviewed by a different GitHub owner. The
  referee report `review/REPORT.md` reviewed the source draft at sha256 `de768012…`, not this rewrite. All
  checking so far ran under one operator.
- **Formalisation.** There is no Lean formalisation. The proofs use real analysis (B-splines, integrals,
  Taylor expansions).
- **What Theorem G gives.** Theorem G and Corollary 5.1 are conditional reductions. They prove nothing at
  order m ≥ 6 by themselves. For a new (m,a), Corollary 5.1 needs:
  - strict ECT certificates at every stage (μ, a+m−μ), μ = 2..m;
  - C(m−2,2) Hermite certificates in up to m−3 variables. On diagonal cells these need division by
    Vandermonde-type factors in several variables.

  Those certificates may fail. By §4.9, a negative Hermite value at the top stage forces a negative
  kernel value.
- **Unreviewed stress evidence for higher orders** (`stress/logs/summary.json`, `chains_1d_exact`,
  `bernstein_1d_crosscheck`):
  - For (6,8), (7,11) and (8,13), every ECT item and every N = 1 Hermite item along the chain passes
    exact Sturm and Bernstein checks.
  - The Hermite items with N ≥ 2 were sampled only, with no failure. These are 3 of C(4,2) = 6 items for
    (6,8), 6 of 10 for (7,11) and 10 of 15 for (8,13).
  - So Corollary 5.1 would give K_{6,8} ≥ 0, K_{7,11} ≥ 0 and K_{8,13} ≥ 0 once those N ≥ 2 items are
    certified and the 1-D checks are independently reviewed. This has not been done here. (K_{6,8} ≥ 0
    is claimed by a different route in the order-6 addendum, which is out of scope.)
  - Whether orders ≥ 7 are "cheap" is not assessed here.
- **Out of scope.** Not covered by this file: R1, L1–L4, Schoenberg–Whitney, strictness, C3 (Mao,
  arXiv:2608.29224, Thm 2.5), the draft's Theorems 2–3, `small_D.py`, and the order-6 addendum
  `../order6-kernel/ADDENDUM.md`.
- **Computer input.** Theorem 6.1 relies on exact rational-arithmetic Python certificates. These were
  re-run (`logs/verify.log`) and independently re-certified by the referee (`review/checks/check_certs.py`),
  but they are not formally verified.
