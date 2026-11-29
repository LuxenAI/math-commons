# Sharper thresholds for the Bernoulli Hankel matrix: data, a reduction, and a conjectured constant

**Update to this historical note.** The $m=d+1$ conjecture stated below now has an all-degree proof using shifted power sums. The integer-minimum proof gives exact evaluation in every degree, a growing logarithmic saving and a linear lower bound. A subsequent proof confirms the constant predicted in §5. Both $m_*(d)/d$ and $\tau_d/d$ converge to the unique $c\in(0,1)$ satisfying $c\operatorname{artanh}(c)=1$, approximately $0.8335565596$. The sampling inequality proposed in §3 remains open. [Limiting-ratio proof](../limiting-ratio/README.md) · [Integer-minimum proof](../integer-minimum/README.md) · [All-degree proof](../shifted-sums/README.md) · [Sharper diagonal result](../shifted-sums/diagonal.md)

The [parent note](../README.md) proves that H_d(2d+1) is positive definite. The [real-threshold note](../real-threshold/README.md) (PR 171, written independently of this one) improves this to all real m ≥ 2d + 1 − ⌊d/10⌋ and shows that H_d(m) is positive definite exactly for m above the largest real root τ_d of det H_d. Whether H_d(d+1) is positive definite for every d, and what the true threshold is, remain open. This note does not settle either question. It records what I could establish and what I could not.

**November 29, 2026 follow-up.** The exact minimum m*(d) is tabulated here through d = 220. A subsequent certificate establishes positivity at the particular value m = d + 1 for every 0 ≤ d ≤ 1024. The uniform centered correction bound proves the first estimate in §3 for d ≥ 14. The remaining sampling inequality is open in arbitrary degree. [Finite certificates](../centered-bound/finite-certificates.md) · [Correction bound and sampling inequality (1)](../centered-bound/README.md)

Notation is that of the parent note: L_m(xⁿ) = B_{n+1}(m)/(n+1), Q(p) := L_m(p²) for p ∈ P_d, and m*(d) is the smallest integer m with H_d(m) ≻ 0. So m*(d) = ⌊τ_d⌋ + 1.

## Results at a glance

| Statement | Evidence level |
| --- | --- |
| m*(d) for every d ≤ 220, and H_d(d+1) ≻ 0 for every d ≤ 220 | Exact computation (extends the parent's range d ≤ 88) |
| m*(d) − c\*·d ∈ [−0.72, 1.34] for 1 ≤ d ≤ 220, with c\* = 0.8335565596…; the real threshold τ_d at six degrees up to 160 | Exact data against a conjectured constant |
| c\* is the root of c·artanh(c) = 1, and τ_d/d → c\* | Heuristic (constrained equilibrium), not a proof |
| For m = d+1 and a junction a between 0.3d and 0.6d: 0.92·N_a ≤ Q ≤ 1.09·N_a | Numerical (d = 20, 30, 40, 50) |
| Positivity at m = d+1 follows from one inequality of Marcinkiewicz–Zygmund type | Proved reduction (Lemma R); the inequality itself is open |
| The pair-node method of the parent note cannot go below m ≈ 17d/9 | Analysis of that method, not a theorem about H_d(m) |
| H_d(d+1) ≻ 0 for all d | **Open** |

## 1. Exact thresholds for d ≤ 220

**Lemma S (staircase).** Put m*(−1) := 1. Then m*(d) = min{ m ≥ m*(d−1) : det H_d(m) > 0 }.

*Proof.* H_{d−1}(m) is the leading block of H_d(m), and H_d(m+1) = H_d(m) + v vᵀ. So the set of pairs (d, m) with H_d(m) ≻ 0 is closed under d → d−1 and m → m+1. For m ≥ m*(d−1) the leading block is positive definite, so H_d(m) ≻ 0 exactly when det H_d(m) > 0. For m < m*(d−1) it is not positive definite. ∎

So one exact determinant per step decides m*(d). [`staircase_220.txt`](staircase_220.txt) lists d, m*(d) and the signs of the determinants examined. It was produced by [`../reviews/staircase.py`](../reviews/staircase.py) (exact integer determinants, python-flint).

* **m = d+1.** m*(d) ≤ d+1 for every d ≤ 220, with equality only for d ≤ 2. Hence H_d(m) ≻ 0 for all d ≤ 220 and all m ≥ d+1.
* **Shape.** m*(d) = m*(d−1) for one d in about every six. For example m*(60) = 50, m*(120) = 100 and m*(180) = 150.

**The real threshold.** By the real-threshold note, H_d(m) ≻ 0 exactly for real m > τ_d. [`real_threshold.py`](real_threshold.py) locates τ_d by bisection with exact determinants at rational m:

| d | τ_d | τ_d/d | τ_d − c\*·d |
| ---: | ---: | ---: | ---: |
| 5 | 4.3924 | 0.8785 | +0.225 |
| 10 | 8.4474 | 0.8447 | +0.112 |
| 20 | 16.6451 | 0.8323 | −0.026 |
| 40 | 33.1512 | 0.8288 | −0.191 |
| 80 | 66.2985 | 0.8287 | −0.386 |
| 160 | 132.755 | 0.8297 | −0.615 |

Here c\* = 0.8335565596… is the constant of section 5. The values are accurate to 0.0003 (0.002 for d = 160).

**Inertia.** [`inertia_36.txt`](inertia_36.txt) gives the number n₋ of negative eigenvalues of H_d(m) for d ≤ 36 and −6 ≤ m ≤ 32, from the signs of the leading minors. For fixed d it falls from ⌊d/2⌋ + 1 at m = 0 to zero at m*(d). Each new sample therefore removes about 0.6 of a negative eigenvalue: n₋ ≈ (d − m/c\*)/2.

## 2. The form is close to a mixed norm

For a half-integer junction a = k₀ − ½ the parent's Lemma 1 reads

Q(p) = N_a(p) + R_a(p²),  N_a(p) := ∫_0^a p² + Σ_{j=k₀}^{m−1} p(j)².

N_a is a norm on P_d: an integral to the left of the junction and samples to the right. [`norm_equivalence.py`](norm_equivalence.py) computes the extreme generalized eigenvalues lo ≤ hi of Q relative to N_a, so that lo·N_a ≤ Q ≤ hi·N_a. The forms are assembled exactly and the eigenvalues are computed with 200 digits. For m = d+1:

| k₀/d | d = 20 | d = 30 | d = 40 | d = 50 |
| ---: | --- | --- | --- | --- |
| 0.1 | 0.698, 1.44 | 0.710, 1.51 | 0.724, 1.67 | 0.723, 1.77 |
| 0.3 | 0.938, 1.09 | 0.940, 1.08 | 0.940, 1.07 | 0.940, 1.07 |
| 0.5 | 0.950, 1.07 | 0.943, 1.06 | 0.948, 1.06 | 0.948, 1.06 |
| 0.6 | 0.929, 1.06 | 0.934, 1.06 | 0.939, 1.07 | 0.941, 1.08 |
| 0.7 | 0.931, 1.14 | 0.923, 1.16 | 0.916, 1.18 | 0.910, 1.20 |
| 0.8 | 0.720, 1.17 | 0.421, 1.21 | 0.182, 1.33 | 0.060, 1.53 |
| 0.9 | 0.056, 1.52 | 1.1·10⁻³, 2.07 | 1.3·10⁻⁵, 2.15 | 1.4·10⁻⁷, 2.16 |

Each cell is (lo, hi); the full output is in [`norm_equivalence_output.txt`](norm_equivalence_output.txt).

* **In the middle the correction is small.** For 0.3 ≤ k₀/d ≤ 0.6 the term R_a changes N_a by at most 9 percent, with no visible dependence on d. So in this range H_d(d+1) is not barely positive: Q is comparable to a natural norm, with constants that do not move with d.
* **Near the right end it is not.** Between k₀ = 0.7d and 0.8d the lower constant collapses. There a polynomial can vanish at the samples and be large between them.
* **The extreme direction.** Relative to the sample norm Σ_{j ≤ d} p(j)², the smallest eigenvalue of Q is 0.065 at d = 12 and 0.035 at d = 24, about 0.8/d ([`extreme_direction_output.txt`](extreme_direction_output.txt)). Its eigenvector is concentrated on the sample j = 0. The zeros of that polynomial are integers at the right end (20, …, 24 for d = 24) and crowd toward 0 at the left end.

## 3. A reduction of the case m = d+1

**Lemma R.** Let a′ < a ≤ m − ½ be half-integers with k′ = a′ + ½ ≥ 1, and put

Θ := sup over p ∈ P_d, p ≠ 0, of |R_{a′}(p²)| / ∫_0^a p².

Then for every p ∈ P_d,

Q(p) ≥ (1 − Θ) ∫_0^{a′} p² + Σ_{j=k′}^{m−1} p(j)² − Θ ∫_{a′}^{a} p².

*Proof.* Q = N_{a′} + R_{a′}(p²) and R_{a′}(p²) ≥ −Θ ∫_0^a p². Split the last integral at a′. ∎

**Corollary.** If Θ < 1 and, for all p ∈ P_d,

Θ ∫_{a′}^{a} p² < (1 − Θ) ∫_0^{a′} p² + Σ_{j=k′}^{m−1} p(j)²,  (MZ)

then H_d(m) ≻ 0.

The two ingredients are of different kinds.

* **Θ involves only the integral norm.** Since R_{a′}(p²) = −2∫_0^∞ Im p(a′+it)² w(t) dt, we have Θ ≤ 2∫_0^∞ K(t) w(t) dt, where K(t) = Σ_{k ≤ d} ((2k+1)/a)·|P_k((2a′ − a + 2it)/a)|² is the reproducing kernel of ∫_0^a on the vertical line through a′. This is classical territory. K grows like e^{2dt/√(a′(a−a′))} while w decays like e^{−2πt}. So the bound stays of moderate size only when d < π√(a′(a−a′)), which needs a > 2d/π ≈ 0.637d; otherwise it grows exponentially with d.
* **(MZ) compares an integral with samples.** It says that on [a′, a] the samples control the integral up to the factor 1/Θ. This is the open part.

Numerically, with a′ ≈ 0.35d and a ≈ 0.7d and m = d+1:

| d | Θ | Least constant C in ∫_{a′}^{a} p² ≤ C·((1−Θ)∫_0^{a′} p² + Σ_{j ≥ k′} p(j)²) | Θ·C |
| ---: | ---: | ---: | ---: |
| 20 | 0.206 | 1.003 | 0.207 |
| 30 | 0.177 | 1.007 | 0.178 |
| 40 | 0.160 | 1.011 | 0.162 |
| 50 | 0.152 | 1.016 | 0.155 |

So (MZ) holds with a factor of about five to spare in this range. A proof of (MZ) with any constant below 1/Θ, together with an explicit bound for Θ, would prove H_d(d+1) ≻ 0.

**The window is narrow.** Moving a to 0.8d makes C grow quickly (1.3, 2.2, 5.4 and 16.7 at d = 20, 30, 40 and 50), and the pair a′ = 0.3d, a = 0.6d makes Θ exceed 1. Section 5 explains both limits.

## 4. Why the parent note's method stops near 17d/9

The parent proof writes R_a(p²) = Σ_i g_i [p(a+x_i)² − p(a−x_i)²] and bounds each node separately. A right node a + x_i is harmless only if it is a sample, which forces k₀ + d − 1 ≤ m − 1, that is k₀ ≤ m − d. The left nodes k₀ − i with i > k₀ are then negative numbers, outside the interval [0, a] of the integral.

* The node furthest left, i = d, has weight at most γ_d/C(2d−1, d), which is 4^{−d} up to a power of d.
* The only available bound for p at that node is the Legendre one, p(−t)² ≤ ((d+1)²/a)·e^{2d·arccosh(1 + 2t/a)}·∫_0^a p², with t = d − k₀.
* The product decays only if arccosh(1 + 2(d − k₀)/k₀) < ln 2, that is k₀ > 8d/9.

So bounding nodes one at a time cannot reach below m = d + k₀ ≈ 17d/9. The real-threshold note carries the method out with k₀ ≥ 0.9d, which gives m ≥ 2d + 1 − ⌊d/10⌋. The computation above says that this method cannot go below 17/9, so its constant 19/10 is already close to the limit.

The far nodes are an artefact of the representation, not of the problem. Section 2 shows that their total is small at m = d+1. It is small through cancellation between nodes of alternating sign, which a node-by-node estimate cannot see.

## 5. A heuristic for the threshold constant

This section is a heuristic. It explains the numbers above and predicts a constant; it proves nothing.

Scale lengths by d and let ν be the limiting distribution of the zeros of an extremal polynomial, a measure of mass 1 on [0, μ] with μ = m/d. Model:

* near the right end the zeros sit on the samples, so ν is Lebesgue measure on a saturated interval [x\*, μ];
* on [0, x\*] the measure is free, as for an integral norm.

With ω the equilibrium measure of [0, x\*], the free part is ω minus the balayage of the saturated part onto [0, x\*]. Its density is

f(x) = B(x) / (π√(x(x\* − x))),  B(x) = 1 − ∫_{x\*}^{μ} √(t(t − x\*)) / (t − x) dt.

The density is bounded at x\* only if B(x\*) = 0, which is the equation

√(μ(μ − x\*)) + x\*·arsinh √((μ − x\*)/x\*) = 1.  (E)

For fixed μ the left side is largest when (μ − x\*)/x\* = sinh²θ₀, where θ₀ tanh θ₀ = 1, and its largest value is μ/tanh θ₀. So (E) has a solution exactly when

μ ≥ c\* := tanh θ₀ = 1/θ₀ = 0.8335565596…,  equivalently c\*·artanh(c\*) = 1.

[`equilibrium.py`](equilibrium.py) evaluates the model; its output is [`equilibrium_output.txt`](equilibrium_output.txt).

**Predictions and how they compare.**

| Prediction of the model | Observation |
| --- | --- |
| Positivity fails for m below about c\*·d | m*(d) − c\*·d ∈ [−0.72, 1.34] for all 1 ≤ d ≤ 220 |
| At m = d+1 the zeros are saturated from x\* = 0.6815d | N_a stops controlling Q between k₀ = 0.7d and 0.8d (section 2) |
| At m = d+1 the zero density is below 1 only on (0.133d, 0.6815d), least value 0.716 at 0.436d | The best junctions are 0.3d to 0.6d; the constants worsen below 0.2d |
| The window closes as m/d decreases to c\* | Not tested |

**Limits of the comparison.**

* The data cannot separate c\* from 5/6: the two differ by 0.05 at d = 220.
* The correction τ_d − c\*·d is not bounded on this range. It falls by 0.113, 0.138, 0.165, 0.195 and 0.229 over the successive doublings from d = 5 to d = 160 (table in section 1). That is faster than a multiple of log d and far slower than a multiple of d. The model predicts only the leading constant.
* If the correction stays sublinear, the data put the limit of τ_d/d within about 0.004 of c\*: the ratio is 0.8287 at d = 80 and 0.8297 at d = 160, and rising.

**Conjectures.**

1. H_d(d+1) ≻ 0 for every d. (Exact for d ≤ 220.)
2. τ_d/d → c\*. Consequently H_d(⌈cd⌉) ≻ 0 for every fixed c > c\* and all large d, and it fails for every fixed c < c\* and all large d.

## 6. What did not work

* **Node-by-node bounds with the junction in the middle.** Both overhangs appear, and the far nodes fail for every junction (section 4).
* **Averaging over junctions.** It divides the weights of near nodes by the number of junctions, as in the parent's Theorem F, but each far node is reached by few junctions and keeps its weight.
* **Bounding |Im p²| by |p|² with a reproducing kernel made from samples only.** For d+1 equally spaced nodes and the junction at the centre, the kernel on the vertical line is about sinh(2πt)/(2πt)·e^{−4t²/d}. Against w(t) this gives a bound of about (ln d)/(4π) + 0.23. That exceeds 1 for large d, and any loss in the constant makes it fail much earlier.
* **A closed form.** det H_d(0) = ±(square)/(product of small primes), but the square roots have large prime factors (79, 241, 52489, …). They are the Hankel determinants of B_{2n+2}/(2n+2). I found no product formula at m = 0, ½ or 1.

## 7. Reproduce

```bash
python ../reviews/staircase.py 220 > staircase_220.txt      # exact; python-flint; about an hour
python inertia.py 36 -6 32 > inertia_36.txt                  # exact; python-flint
python norm_equivalence.py 40                                # mpmath, 200 digits; d = 50 takes a few minutes
python3 equilibrium.py staircase_220.txt > equilibrium_output.txt
python real_threshold.py staircase_220.txt 12 5 10 20 40 80  # exact; d = 160 with 9 bits takes about ten minutes
```

## 8. Next steps

1. Prove an explicit bound Θ(a′, a) ≤ θ₀ < 1 for a′ ≈ a/2 and a ≈ 0.68d, from the complex Legendre kernel.
2. Prove (MZ) with a constant below 1/θ₀ on the band. This is a statement about polynomials of degree d sampled at about d integers, in the region where their zeros are sparser than the samples. A result of Rakhmanov type for a mixed integral-and-sample norm is what is needed.
3. Test the last row of the table in section 5: compute the junction window for m/d between 0.84 and 1.
