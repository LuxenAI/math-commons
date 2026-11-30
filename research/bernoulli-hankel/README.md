# The positivity threshold for Bernoulli–Hilbert matrices

When is a Hankel matrix of Bernoulli polynomials positive definite? Jean-François Coulombel calls the following matrix the **Bernoulli–Hilbert matrix** $BH_d(m)$. We write $H_d(m)$ for the same matrix and use $B_1(x)=x-1/2$.
$$
H_d(m)=\left(\frac{B_{i+j+1}(m)}{i+j+1}\right)_{0\le i,j\le d}.
$$
It arises in constructing finite-difference operators that satisfy discrete integration by parts, also called summation by parts (SBP). Coulombel's $\rho_d$ is our $m_*(d)$, the smallest positive integer $m$ for which $H_d(m)$ is positive definite. [Coulombel, §7, Lemma 7.1 and equations (7.20)–(7.23)](https://hal.science/hal-05699271/document) · [Original MathOverflow question 504555](https://mathoverflow.net/q/504555)

| Question | Result and evidence |
| --- | --- |
| Coulombel's weak conjecture, $\rho_d\le 2d+1$ | Proved in every degree. Sections 1–7 below give the original argument. [Reviewed version](https://github.com/g4nesh/math-commons/blob/57e646f633ef9f308d7bdcd2f5b6b6a87e3447ec/research/bernoulli-hankel/README.md) · [Different-owner review](reviews/bernoulli-hankel-proof.md) |
| Coulombel's sharp conjecture, $\rho_d\le d+1$ | The shifted-power-sum proof works for every real $m\ge d+1$. Even $m=d$ suffices for $d\ge3$, and $m=d-1$ suffices exactly when $d\ge8$. [All-degree proof](shifted-sums/README.md) · [Diagonal bound](shifted-sums/diagonal.md) · [One below the diagonal](integer-minimum/one-less.md) |
| How small can $m$ be? | The project proves $m_*(d)/d\to c$, where $c\operatorname{artanh}(c)=1$ and $c\approx0.83355656$. A subsequent project proof bounds the finite-degree error by $O(\sqrt d)$. [Threshold theorem](limiting-ratio/README.md) · [Finite-degree error](extensions/finite-upper.md) · [Exact evaluation](integer-minimum/README.md) |
| What does this imply for finite differences? | Coulombel's conditional existence theorem now applies at every order, with boundary order $2s-1$. The minimum block width for that accuracy is $2s$ for $s\ge2$, and one for $s=1$. [Construction and historical attribution](extensions/summation-by-parts.md) · [Proof of minimum width](extensions/minimum-width.md) |

The sharper threshold and subsequent extensions await review by a different GitHub owner. The original weak conjecture has a recorded independent review. [Threshold review packet](limiting-ratio/review/README.md) · [Extensions and reproduction](extensions/README.md)

<a id="the-bernoulli-hankel-matrix-h_d2d1-is-positive-definite"></a>

**Original theorem.** $H_d(2d+1)$ is positive definite for every integer $d\ge0$. The analytic proof below covers $d\ge86$. Two exact rational programs cover $0\le d\le88$. It also gives the necessary condition $m\ge(d+2)/2$ at positive integer parameters.

## Notation

* P_d is the space of real polynomials of degree ≤ d.
* L_m is the linear functional on polynomials with L_m(x^n) = B_{n+1}(m)/(n+1). If p ∈ P_d has coefficient vector a, then aᵀ H_d(m) a = L_m(p²).
* w(t) = 1/(e^{2πt}+1).
* x_i = i − ½.
* A ≻ 0 means that A is positive definite.

## 1. Three identities

**Shift.** L_{m+1}(x^n) − L_m(x^n) = m^n, because B_{n+1}(x+1) − B_{n+1}(x) = (n+1)xⁿ. So L_{m+1}(q) = L_m(q) + q(m), and H_d(m+1) = H_d(m) + v vᵀ with v = (mⁱ)_i.

**Form M (midpoint).** For every polynomial q and every integer m,

L_m(q) = ∫_0^{m−½} q + R_{m−½}(q),  where  R_a(q) := −2 ∫_0^∞ Im q(a+it) · w(t) dt.

*Proof.* Let Y have density (π/2)sech²(πy). This is a logistic law, so its characteristic function is E[e^{izY}] = (z/2)/sinh(z/2). Put c = m − ½. Then

E[e^{z(c+iY)}] = e^{(c+½)z} · z/(e^z − 1) = Σ_n B_n(m) zⁿ/n!.

Hence B_n(m) = E[(c+iY)ⁿ]. If Q is the antiderivative of q with Q(0) = 0, it follows that L_m(q) = E[Q(c+iY)]. By the symmetry of Y,

E[Q(c+iY)] − Q(c) = 2∫_0^∞ (π/2)sech²(πy) · Re(Q(c+iy) − Q(c)) dy.

Now ∫_y^∞ (π/2)sech²(πs) ds = w(y). Integrate by parts and use d/dy Re Q(c+iy) = −Im q(c+iy). This gives R_c(q). Finally Q(c) = ∫_0^c q. ∎

**Lemma 1 (junction).** Let 0 ≤ k₀ ≤ M be integers, and put a = k₀ − ½. Then

L_M(q) = ∫_0^a q + Σ_{j=k₀}^{M−1} q(j) + R_a(q).

*Proof.* Apply the Shift M − k₀ times, then Form M at m = k₀. ∎

## 2. The pair weights

**Lemma 2.** Let d ≥ 1. There are reals g_1, …, g_d such that, for every real a and every q ∈ P_{2d},

R_a(q) = Σ_{i=1}^d g_i [ q(a+x_i) − q(a−x_i) ].

The g_i do not depend on a, and

g_i = (−1)ⁱ / (π (d−i)! (d+i−1)!) · ∫_0^∞ t e^{−πt} |Γ(d+½+it)|² / (t² + x_i²) dt.

Hence:

* (i) sign g_i = (−1)ⁱ;
* (ii) |g_i| strictly decreases in i;
* (iii) |g_i| ≤ γ_i · C(2d−1, d−i)/C(2d−1, d) ≤ γ_i, where γ_i := 1/(π³ x_i²).

*Proof.* If q is symmetric about a, then q(a+it) is real, so R_a(q) = 0. The antisymmetric part of q ∈ P_{2d} about a has the form (x−a)·f((x−a)²) with deg f ≤ d−1. Interpolate f at the d distinct nodes y_i = x_i². Since q(a+x_i) − q(a−x_i) = 2x_i f(y_i), this gives the identity with

2x_i g_i = R_a((x−a) ℓ_i((x−a)²)) = −2∫_0^∞ t ℓ_i(−t²) w(t) dt.

Here ℓ_i is the Lagrange basis polynomial, and ℓ_i(−t²) = Π_{k≠i} (t²+x_k²)/(x_k²−x_i²). The closed form then follows from three facts:

* Π_{k≠i} (x_k² − x_i²) = Π_{k≠i} (k−i)(k+i−1) = (−1)^{i−1} (d−i)! (d+i−1)! / (2i−1);
* Π_{k=1}^d (t² + x_k²) = |Γ(d+½+it)/Γ(½+it)|² = |Γ(d+½+it)|² cosh(πt)/π;
* cosh(πt) · w(t) = e^{−πt}/2.

Parts (i)–(iii) follow from the closed form:

* (i) is immediate.
* (ii): going from i to i+1, the prefactor is multiplied by (d−i)/(d+i) < 1, and 1/(t²+x_i²) decreases.
* (iii): use |Γ(d+½+it)| ≤ Γ(d+½). Log-convexity of Γ gives Γ(d+½)² ≤ Γ(d)Γ(d+1). Also 1/(t²+x_i²) ≤ 1/x_i² and ∫_0^∞ t e^{−πt} dt = 1/π². Together these give |g_i| ≤ γ_i · (d−1)! d! / ((d−i)!(d+i−1)!) = γ_i · C(2d−1, d−i)/C(2d−1, d). The last ratio is at most 1. ∎

## 3. Point-evaluation bounds

For y real and A > 0, let Λ_A(y) := sup_{p ∈ P_d, p ≠ 0} p(y)² / ∫_0^A p².

**Lemma 3.** For 0 < y < A,

Λ_A(y) ≤ κ_A(y) := 1/A + (2d + H_d) / (π √(y(A−y))),

where H_d is the harmonic number.

*Proof.* The polynomials √((2k+1)/A) P_k(2x/A − 1) are orthonormal on [0, A]. By Cauchy–Schwarz,

Λ_A(y) = Σ_{k=0}^d (2k+1)/A · P_k(s)²,  with s = 2y/A − 1 = cos θ.

For k ≥ 1, Bernstein's inequality (Szegő, *Orthogonal Polynomials*, Thm 7.3.3) gives (sin θ)^{1/2} |P_k(cos θ)| < (2/(πk))^{1/2}, and sin θ = 2√(y(A−y))/A. So the k-th term is less than (2 + 1/k)/(π√(y(A−y))). ∎

**Lemma 4.**

* Λ_A(0) = (d+1)²/A.
* If t > 0 and u := t/A ≤ 0.17, then Λ_A(−t) ≤ ((d+1)²/A) · e^{6d√u}.

*Proof.*

* At y ≤ 0 we have s = −(1+2u) with u = −y/A ≥ 0, and |P_k(−s)| = |P_k(s)|.
* For s ≥ 1 the recurrence (k+1)P_{k+1} = (2k+1)sP_k − kP_{k−1} shows by induction that 0 < P_{k−1}(s) ≤ P_k(s). So Λ_A ≤ ((d+1)²/A) P_d(1+2u)².
* At u = 0 this is an equality.
* Laplace's integral gives P_d(s) ≤ (s + √(s²−1))^d. Moreover log(1 + 2u + 2√(u+u²)) ≤ 2u + 2√(u+u²) ≤ 3√u for u ≤ 0.17. ∎

## 4. Averaging over shifted junctions

**Theorem F.** Let d ≥ 1 and 1 ≤ K ≤ d+1, and put A := d + 3/2 − K. For every p ∈ P_d,

L_{2d+1}(p²) ≥ ∫_0^A p² − (1/K) Σ_{i even, 2 ≤ i ≤ d} |g_i| · p(A − x_i)².

Consequently, H_d(2d+1) ≻ 0 whenever T_K(d) := Σ_{i even} |g_i| Λ_A(A − x_i) < K.

*Proof.* For k = 0, …, K−1 apply Lemma 1 with M = 2d+1, k₀ = d+1−k and a_k = d+½−k. Then expand R_{a_k} by Lemma 2 with q = p² ∈ P_{2d}:

L_{2d+1}(p²) = ∫_0^{a_k} p² + Σ_{j=d+1−k}^{2d} p(j)² + Σ_{i=1}^d g_i [ p(d−k+i)² − p(d+1−k−i)² ].

* The right nodes d−k+i fill [d+1−k, 2d−k].
* The left nodes d+1−k−i fill [1−k, d−k], so some may be negative.
* The two sets are disjoint.

Average the K identities. Let c_x be the resulting coefficient of p(x)², and write x = d − n.

* **n ≤ −1.** Every junction contributes 1 or 1 + g_i, and 1 + g_i ≥ 1 − 4/π³ > 0. So c_x > 0.
* **0 ≤ n ≤ K−2.**
  * Junctions with k ≥ n+1 contribute 1 + g_{k−n} > 0.
  * Junctions with k ≤ n contribute −g_i for i = n+1−k, so together they give −(1/K) Σ_{i=1}^{n+1} g_i.
  * By (i) and (ii), each partial sum Σ_{i=1}^r g_i of the alternating series has the sign of g_1 < 0. So this contribution is ≥ 0, and c_x ≥ 0.
* **n ≥ K−1.** Only left contributions occur, so c_x = −(1/K) Σ_{i=i₀}^{min(n+1,d)} g_i with i₀ = n+2−K.
  * This is a block of consecutive terms of an alternating sequence with decreasing modulus. It therefore has the sign of g_{i₀}, and its modulus is at most |g_{i₀}|.
  * So c_x ≥ 0 when i₀ is odd, and c_x ≥ −|g_{i₀}|/K when i₀ is even.
  * In the latter case x = A − x_{i₀}.

The integral part is (1/K) Σ_k ∫_0^{a_k} p², which is at least ∫_0^{a_{K−1}} p² = ∫_0^A p². This proves the inequality. For the consequence, bound each p(A−x_i)² by Λ_A(A−x_i) ∫_0^A p², and note that ∫_0^A p² > 0 for p ≠ 0. ∎

With K = 1 the junction sits at d + ½. Its right nodes are exactly d+1, …, 2d, which is why 2d+1 is the natural threshold for this method. Shifting the junctions to the left divides the only negative weights by K, while moving their nodes just K−1 steps.

## 5. Proof of the Theorem

For 0 ≤ d ≤ 88 the claim is the exact computation of §7. Let d ≥ 86 and K := ⌊√d/75⌋ + 2. Then K = 2 for d ≤ 5624, and 2 ≤ K ≤ d+1. Split T_K(d) = Tᵃ + Tᵇ according to whether the node y = A − x_i is ≥ 0 or < 0. Negative nodes need x_i > A, that is i > d + 2 − K, so they occur only when K ≥ 3.

**(a) Nodes y ≥ 0.** Use |g_i| ≤ γ_i and Lemmas 3–4, and split at x_i = A/2.

* **x_i ≤ A/2.** Here √(y(A−y)) ≥ √(x_i A/2), and Σ_{i even} x_i^{−5/2} ≤ σ_{5/2}.
* **x_i > A/2.** Here γ_i ≤ 4/(π³A²). The nodes y are integers in [1, A/2], and Σ_{1≤y≤A/2} y^{−1/2} ≤ 2√(A/2).
* **Remaining terms.** Add the 1/A terms (at most σ_2/(π³A)) and the endpoint y = 0, where x_i = A and γ_i = 1/(π³A²).

Altogether,

Tᵃ ≤ √2 σ_{5/2} (2d + H_d) / (π⁴ √A) + 8(2d + H_d)/(π⁴ A²) + σ_2/(π³ A) + (d+1)²/(π³ A³),

where σ_s := Σ_{j≥1} (2j − ½)^{−s}. A partial sum plus an integral tail gives σ_{5/2} < 0.44045 and σ_2 < 0.63548. The leading coefficient satisfies 2√2 σ_{5/2}/π⁴ < 0.0127892 < 1/75. Use H_d ≤ ln d + 1, and note that both 1 + (ln d + 1)/(2d) and √(d/A) decrease in d.

* **86 ≤ d ≤ 5624** (K = 2, A = d − ½). Here Tᵃ ≤ 0.013233√d + 0.0027 ≤ 0.9951, and Tᵇ = 0. So T_K(d) < 2 = K.
* **d ≥ 5625.** Here A ≥ d − ½ − √d/75 ≥ 0.99973 d. So Tᵃ ≤ 0.0128019√d + 0.0001 < √d/75 + 0.01 < K − 0.99.

**(b) Nodes y = −t < 0** (only for d ≥ 5625).

* There are at most K of them, with t ≤ K and γ_i ≤ 1.
* By Lemma 2 (iii), |g_i| ≤ C(2d−1, d−i)/C(2d−1, d), with d − i ≤ K − 2. Moreover C(2d−1, d−i) ≤ (2d)^K and 1/C(2d−1, d) ≤ 4√d · 4^{−d}.
* Since K ≤ √d/25, we get u = t/A ≤ K/A < 0.17 and 6d√(K/A) ≤ 1.2002 d^{3/4}.
* Lemma 4 then gives log Tᵇ ≤ (√d/25 + 3) ln(2d) + 1.2002 d^{3/4} − d ln 4. The right side is at most −1.237d at d = 5625, and its ratio to d decreases.

So T_K(d) < K for every d ≥ 86, and Theorem F gives H_d(2d+1) ≻ 0. ∎

## 6. Lower bound

**Theorem B.** If m ≥ 1 is an integer and H_d(m) ≻ 0, then 2m − 1 ≥ d + 1.

*Proof.* Since B_n(1−x) = (−1)ⁿ B_n(x), we have H_d(1−m) = −S H_d(m) S with S = diag((−1)ⁱ). So H_d(1−m) is negative definite. By the Shift, H_d(m) = H_d(1−m) + Σ_{j=1−m}^{m−1} v_j v_jᵀ, which adds 2m − 1 rank-one terms. A negative definite matrix plus a positive semidefinite matrix of rank r < d+1 has a negative direction. ∎

## 7. Computations

**Positive definiteness for 0 ≤ d ≤ 88.** H_d(2d+1) ≻ 0 and H_d(d+1) ≻ 0 for every 0 ≤ d ≤ 88. This was checked in exact rational arithmetic by two separately written programs.

* `check.py D` scales the matrix to integers, runs Bareiss elimination, and tests all leading principal minors for d ≤ D. It has been run for d ≤ 60; the same test was run separately for 61 ≤ d ≤ 89.
* `verify.py D` is a separate implementation. It evaluates B_n(m) directly from the Bernoulli numbers, tests the leading minors by fraction-free elimination, and recomputes the pair weights g_i exactly. Its run for d ≤ 88 is `verify.txt`.

**Smallest positive definite m.** For d = 0, …, 60 the smallest integer m with H_d(m) ≻ 0 is:

1 2 3 3 4 5 6 7 7 8 | 9 10 11 11 12 13 14 15 16 16 | 17 18 19 20 20 21 22 23 24 25 | 25 26 27 28 29 30 30 31 32 33 | 34 34 35 36 37 38 39 39 40 41 | 42 43 44 44 45 46 47 48 49 49 | 50.

Each entry is exact: the matrix is positive definite at m and not at m−1. This matches the list in the MathOverflow comments for d ≤ 19.

**Leading minors.** Write Δ_k for the leading principal minors, as polynomials in c = m − ½. Then Δ_0 = c, and Δ_1 = (48c⁴ − 24c² − 1)/576 is irreducible over ℚ. The minors Δ_2, Δ_3 and Δ_4 each have an irreducible factor of degree 8, 16 and 24 respectively. So there is no product formula. This factorization was a sympy computation and is not part of the scripts.

**What the scripts check.**

* `check.py`:
  * the identities of §1, including Form M through the exact moments ∫_0^∞ t^{2r−1} w(t) dt = (1 − 2^{1−2r}) |B_{2r}| / (4r);
  * the pair-weight identity, alternation and decrease, exactly for d ≤ 20;
  * the averaged identity and every sign of c_x in Theorem F, exactly for nine pairs (d, K) with K up to 7, including negative nodes;
  * the explicit bound of §5 for every 2 ≤ d ≤ 10⁶, in floating point as a cross-check of the hand estimates. The minimum of K − T_K(d) is 1.04, at d = 5624.
  * two weaker bounds found on the way and not needed for the proof, both in floating point:
    * "Theorem A": H_d(m) ≻ 0 for m ≥ 2(d+1)² + ½.
    * "Theorem E": the same averaging with the junctions shifted right, at m = 2d+K. It gives H_d(2d+K) ≻ 0 whenever a finite sum S(d) is less than K.
* `verify.py`:
  * that R_a vanishes on polynomials symmetric about a;
  * the pair weights g_i at two different junctions, which agree as Lemma 2 says;
  * their signs, their decrease, and the bounds of Lemma 2 (iii), for d ≤ 25;
  * the constants σ_{5/2}, σ_2 and the leading coefficient, and the exponent in §5(b).

**Run times.**

* `python3 check.py` runs the identity checks and the d ≤ 30 matrix tests in a few seconds.
* `python3 verify.py 88` takes about 30 minutes.
* Both use the Python standard library only. Their outputs are `check.txt` and `verify.txt`.

## 8. Remarks

* **Approaches that do not work.**
  * *Weights at the nodes 0..2d.* The question's own decomposition, aᵀ H_d(2d+1) a = Σ_{k=0}^{2d} w_k P_a(k)², has a negative weight from d = 4 on.
  * *Gauss–Legendre nodes plus the nodes d+1..2d.* In exploratory runs, interpolatory weights there were positive only up to d = 16.
  * *Schur products.* (B_{i+j+1}(m)) is never positive semidefinite: its leading 2×2 minor is −c²/12 − 1/144. So a Schur product with the Hilbert matrix cannot help.
* **What the proof uses.** It needs the integer samples d+1, …, 2d to absorb the negative pair weights. This is why it reaches 2d+1 and not d+1.
* **Later results.** The [shifted-sums proof](shifted-sums/README.md) gives the all-degree bound and the [threshold theorem](limiting-ratio/README.md) gives the leading constant. The [referee's report](reviews/bernoulli-hankel-proof.md) identifies the exact version reviewed for the original question.

## Prior art

* Coulombel defines the Bernoulli–Hilbert matrix in (7.20), states the sharp and weak conjectures in (7.22) and (7.23), and gives numerical evidence in Appendix B. Peter Taylor suggested the sharper bound in the earlier MathOverflow discussion. [Coulombel's paper](https://hal.science/hal-05699271/document) · [Original discussion](https://mathoverflow.net/q/504555)
* Jiu and Yin study determinants and continued fractions of the specialized sequence at $m=0$. Their paper provides context for the determinant problem. [Jiu–Yin](https://arxiv.org/abs/2609.05827)
