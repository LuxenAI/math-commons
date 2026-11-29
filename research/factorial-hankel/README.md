# The zero of the (k!)² Hankel determinant tends to 1, logarithmically

**Question** ([MathOverflow 426204](https://mathoverflow.net/q/426204), July 2022). Let s_k = (k!)² and let H_n(a) be the (n+1)×(n+1) Hankel matrix (s_{i+j})_{i,j=0..n} with its (0,0) entry s_0 = 1 replaced by a. Let ã(n) be the value of a for which det H_n(a) = 0. Is lim_{n→∞} ã(n) = 1? The question has no answer; a comment suggests the limit may not exist.

**Answer: yes.** The convergence is logarithmic. That explains why it is hard to see numerically: ã(150) = 0.7354…

**Theorem.** Let g_j = C(2j, j)/4^j and G_n = Σ_{j=0}^n g_j², and let

S_n = Σ_{j=0}^n 4G_j² / (π (2j+1)² g_j²).

For every n ≥ 0,

c₀/S_n ≤ 1 − ã(n) ≤ C₁π²/G_n,

with C₁ = 1/√(2πe) = 0.24197… and c₀ = 0.80158… (Lemma 5). In explicit form, for every n ≥ 0,

(4π²/5) / ((4 + log(4n+1))² (2 + log(2n+1))) ≤ 1 − ã(n) ≤ π³ / (√(2πe) log(2n+3)) < 7.51 / log(2n+3).

**Asymptotics.** As n → ∞, G_n ~ (log n)/π and S_n ~ (log n)³/(3π²). Hence

* 1 − ã(n) ≤ (π³/√(2πe) + o(1)) / log n, where π³/√(2πe) = 7.5026…;
* 1 − ã(n) ≥ (23.7 + o(1)) / (log n)³;
* in particular ã(n) → 1.

The lower bound shows the convergence cannot be faster than a power of 1/log n.

The note also gives an exact formula for ã(n) (§1), which the question asks for at fixed n.

## 1. Exact formula

det H_n(a) is affine in a, with slope D_{n−1} = det(s_{i+j+2})_{i,j=0..n−1}. Hence

1 − ã(n) = det H_n(1) / D_{n−1},

as Peter Taylor notes in a comment. H_n(1) is positive definite by §2, so this Schur complement ratio is also

1 − ã(n) = Λ_n := min { L(p²) : deg p ≤ n, p(0) = 1 },  where L(x^k) = (k!)².

Let c₁, c₂, … be the Stieltjes continued fraction coefficients in the following identity of formal power series.

Σ_m (m!)² z^m = 1/(1 − c₁z/(1 − c₂z/(1 − ⋯))), with c = 1, 3, 20/3, 164/15, 3537/205, ….

The monic orthogonal polynomials P_k of L satisfy P_k(0) = (−1)^k c₁c₃⋯c_{2k−1} and L(P_k²) = c₁c₂⋯c_{2k}. These are the standard relations between the S-fraction and the J-fraction, whose initial coefficient is α₀ = c₁ and whose coefficients for k ≥ 1 are α_k = c_{2k} + c_{2k+1} and β_k = c_{2k−1}c_{2k} (Chihara, *An Introduction to Orthogonal Polynomials*, Ch. III). Together with Λ_n = 1/Σ_{k≤n} P_k(0)²/L(P_k²), they give

1 − ã(n) = 1 / Σ_{k=0}^n Π_{j=1}^k (c_{2j−1}/c_{2j}).

For example ã(1) = 1/4, ã(2) = 22/63 and ã(3) = 1943/4784. Decimal values:

| n | 5 | 10 | 20 | 50 | 100 | 150 | 200 |
|---|---|---|---|---|---|---|---|
| ã(n) | 0.47255 | 0.55007 | 0.61309 | 0.67793 | 0.71628 | 0.73540 | 0.74773 |

These are exact rational computations. For n ≤ 20 they are cross-checked against the determinants. The bounds of the Theorem do not use this formula.

## 2. Reduction to a symmetric weight on the line

Let K₀(z) = ∫_0^∞ e^{−z cosh u} du. The substitution y = √x e^u gives 2K₀(2√x) = ∫_0^∞ e^{−y−x/y} dy/y. Hence

∫_0^∞ x^k · 2K₀(2√x) dx = ∫_0^∞ e^{−y} y^{−1} · k! y^{k+1} dy = (k!)².

Substituting x = t², with

w(t) = 2|t| K₀(2|t|)  (t ∈ ℝ),

gives L(p) = ∫_ℝ p(t²) w(t) dt. For a positive weight σ on ℝ, define

Λ_m(σ) = min { ∫ q² σ : deg q ≤ m, q(0) = 1 }.

Every even q of degree ≤ 2n is p(t²) with deg p ≤ n. Replacing any q by its even part (q(t) + q(−t))/2 keeps q(0) = 1 and, by convexity and the symmetry of w, does not increase ∫q²w. Therefore

1 − ã(n) = Λ_{2n}(w).

Two facts are used:

* **Comparison:** if σ₁ ≤ Cσ₂ pointwise, then Λ_m(σ₁) ≤ CΛ_m(σ₂).
* **Scaling:** Λ_m(σ(·/β)) = βΛ_m(σ).

Note that w(t) ~ 2|t| log(1/|t|) as t → 0 and w(t) ~ √π |t|^{1/2} e^{−2|t|} as |t| → ∞. The decay e^{−|t|} is the borderline Freud case α = 1, where the Hamburger problem is still determinate. That is why the convergence is so slow.

## 3. Christoffel functions of a symmetric weight

Let σ be symmetric with mass m₀ and monic recurrence P_{k+1} = tP_k − b_k²P_{k−1}. Let p_k = P_k/√h_k be the orthonormal polynomials, where h_k = m₀ b₁²⋯b_k².

Expanding q in the p_k and using Cauchy–Schwarz gives Λ_m(σ) = 1/Σ_{k≤m} p_k(0)².

**Derivative version.** The polynomials q of degree ≤ m with q(0) = 1 correspond, via r = tq, to the polynomials r of degree ≤ m+1 with r(0) = 0 and r′(0) = 1. Hence

Λ_m(t²σ) = min { ∫ r²σ : deg r ≤ m+1, r(0) = 0, r′(0) = 1 }.

By symmetry, p_k(0) = 0 for odd k and p_k′(0) = 0 for even k. So in the coordinates r = Σ a_k p_k the two constraints involve orthogonal vectors. The minimum is

Λ_m(t²σ) = 1 / Σ_{k≤m+1} p_k′(0)².

From the recurrence:

* P_{2j}(0) = (−1)^j b₁²b₃²⋯b_{2j−1}².
* D_j := (−1)^j P′_{2j+1}(0) satisfies D_j = b₁²b₃²⋯b_{2j−1}² + b_{2j}² D_{j−1}, with D₀ = 1.

## 4. The model weight π/cosh(πt)

Let v(t) = π/cosh(πt) = |Γ(½ + it)|². This is the Meixner–Pollaczek weight with λ = ½ and φ = π/2 (Koekoek–Lesky–Swarttouw, §9.7). Its mass is π, its moments are π|E_{2k}|/4^k with E the Euler numbers, and b_k² = k²/4. The last fact is equivalent to the classical continued fraction of the Euler numbers. The script checks it exactly for k ≤ 60.

**Lemma 4.** With g_j, G_j as in the Theorem:

(a) p_{2j}(0)² = g_j²/π, hence Λ_{2n}(v) = π/G_n;

(b) p′_{2j+1}(0)² = 4G_j²/(π(2j+1)²g_j²), hence Λ_{2n}(t²v) = 1/S_n.

*Proof.* With b_k² = k²/4,

Π_{i≤j} b_{2i−1}²/b_{2i}² = Π_{i≤j} ((2i−1)/(2i))² = g_j².

This gives (a) at once. For (b), let B_j = b₂²b₄²⋯b_{2j}². The recurrence for D_j becomes D_j/B_j = g_j² + D_{j−1}/B_{j−1}, so D_j/B_j = G_j. Then

p′_{2j+1}(0)² = D_j²/h_{2j+1} = G_j² / (π g_j² b_{2j+1}²),

which is (b). The sums over k ≤ 2n and k ≤ 2n+1 use §3. ∎

The classical Wallis bounds 1/(π(j+½)) ≤ g_j² ≤ 1/(π(j+¼)) for j ≥ 0 then give G_n ≥ (1/π) log(2n+3) and

S_n ≤ (2/π²)(4 + log(4n+1))² (1 + ½ log(2n+1)).

These two bounds are the explicit forms in the Theorem.

## 5. Comparing w with the model

**Lemma 5.** For z > 0,

√(2π/(4z+1)) e^{−z} ≤ K₀(z) ≤ √(π/(2z)) e^{−z}.

For all t:

(i) w(t) ≤ C₁ · π/cosh(t), with C₁ = 1/√(2πe);

(ii) w(t) ≥ c₀ t² v(t), with c₀ = min_{t>0} f(t) = f(t*) = 0.801585…, where

f(t) = √(2π) e^{(π−2)t} / (π t √(8t+1))

and t* = 1.27484… is the positive root of 8(π−2)t² − (14−π)t − 1 = 0.

*Proof.* Put s = 2 sinh(u/2). Then cosh u = 1 + s²/2 and du = ds/√(1+s²/4). Hence

K₀(z) = e^{−z} ∫_0^∞ e^{−zs²/2} (1+s²/4)^{−1/2} ds.

The factor (1+s²/4)^{−1/2} lies between e^{−s²/8} and 1. Integrating the two Gaussians gives both bounds.

(i) By the upper bound, w(t) ≤ √π |t|^{1/2} e^{−2|t|}. Since cosh t ≤ e^{|t|},

w(t) cosh(t)/π ≤ |t|^{1/2} e^{−|t|}/√π ≤ (2e)^{−1/2}/√π.

(ii) By the lower bound, w(t) ≥ 2|t| √(2π/(8|t|+1)) e^{−2|t|}. Since v(t) ≤ 2π e^{−π|t|}, this gives w(t)/(t²v(t)) ≥ f(|t|).

log f has derivative (π−2) − 1/t − 4/(8t+1). This vanishes only at t*, and f → ∞ at 0 and at ∞. ∎

*Proof of the Theorem.* By §2 and Lemma 5(i), comparison and scaling by β = π give

1 − ã(n) = Λ_{2n}(w) ≤ C₁ Λ_{2n}(v(·/π)) = C₁ π Λ_{2n}(v) = C₁ π²/G_n.

By Lemma 5(ii), 1 − ã(n) ≥ c₀ Λ_{2n}(t²v) = c₀/S_n. Lemma 4 evaluates both sides. ∎

## 6. Computations

[`check.py`](check.py) uses the standard library only. `python3 check.py` (n ≤ 150) takes about 80 seconds. [`check.txt`](check.txt) is the output of `python3 check.py 200`, which takes about 7 minutes. The verifier uses exact rational arithmetic for determinant ratios, continued-fraction coefficients and polynomial recurrences. It uses floating point for quadrature, Wallis comparisons and inequalities involving π, exponentials or logarithms. Its checks cover

1. the formula of §1 against the determinant ratio for n ≤ 20, and positive definiteness of H_n(1) there;
2. the Euler-number moments of v, by quadrature for k ≤ 5, and b_k² = k²/4 for k ≤ 60;
3. the closed forms of Lemma 4 from the recurrence for j ≤ 40, and the Wallis bounds;
4. the K₀ bounds and both weight inequalities on a grid 0 < t ≤ 20, with K₀ by quadrature, and the value of c₀;
5. the Theorem's two-sided bound and its explicit log form for n ≤ N (default 150; check.txt has N = 200).

The computed checks are confirmation only; the proof does not depend on them.

## 7. Remarks

* **Sharp order.** The upper and lower comparisons above give inverse powers one and three of log n. The local behavior w(t) ~ 2|t| log(1/|t|) suggested the intermediate rate 1 − ã(n) ≍ (log log n)/(log n)². A follow-up proof obtains matching upper and lower bounds of this order. Its leading constant remains open, and the follow-up awaits independent-owner review. [Sharp-order proof](sharp-rate/README.md)
* **Qualitative limit.** The limit alone also follows from classical theory. The symmetric measure in §2 has moments m₂ₖ = (k!)² and m₂ₖ₊₁ = 0. Its Carleman sum diverges because $m_{2k}^{-1/(2k)}=(k!)^{-1/k}\ge 1/k$ for k ≥ 1, so its Hamburger problem is determinate. For a determinate problem, lim_n 1/K_n(0,0) is the mass of the measure at 0 (Riesz; see Akhiezer, *The Classical Moment Problem*, Ch. 2). Here that mass is 0.
* **Prior art.** The MathOverflow question has comments but no answer. One comment reports ã(10) ≈ 0.833. With the matrix as stated, the exact value is ã(10) = 0.55006…, so that comment presumably used a different matrix or precision. Levin and Lubinsky studied Christoffel functions for exp(−|x|^α) with α ≤ 1. We have not checked whether their estimates cover this weight, which vanishes at 0.
* **Review.** The referee rederived the fixed-degree formula, the limit, and both bounds against the original submission. This version incorporates the referee's three minor corrections. [Pinned submission](https://github.com/g4nesh/math-commons/blob/9a9e703b5c438dee1698959addd85a8103a6d39d/research/factorial-hankel/README.md) · [Referee report and exact checks](reviews/codex/README.md)
