# Prior coverage: every earlier numerical search at n = 5, and what it left open

- **Task:** `mdo-n5-high-contact-search` (objective `marcus-de-oliveira`). Operator IshaanAyaan. 16 December 2026.
- **What this is:** a read-only survey of the repository at commit `73b3585` (branch `ishaan/mdo-n5-high-contact-search`). Nothing was re-run for it. Every number below is copied from the cited README, log or JSON file. Where I opened a JSON file to count or extract a value, I say so.
- **Evidence level:** the surveyed searches are numerical evidence only, and their reviews cover only what the review table in section 3 says. No n = 5 search in the repository produced a candidate that survived a high-precision recheck, so no exact certificate of an outside point has ever been attempted at n = 5.
- **Main finding:** no earlier lane targeted the strata the contact reduction points to. These are spectra with at least 8 permutation products on a separating supporting line and **nondegenerate** spectra. Every high-contact configuration seen so far was degenerate:
  - segment hulls, with all 120 products on one line;
  - zero-factor contacts, with 24 products at 0 plus 12 or 24 more on the line;
  - free fixed-U optima whose eigenvalue separations were collapsing.

## 0. Conventions: what "smallest value" means in each lane

Write d = det(D_a + U D_b U*), z_σ = ∏ᵢ(aᵢ + b_σ(i)) and H = conv{z_σ}. For a unit direction θ, the **support gap** is

  G_θ = Re(θ d) − min_σ Re(θ z_σ).

Minimizing over θ gives G* = min_θ G_θ. G* is minus the signed distance from d to H: it is ≥ 0 inside H and < 0 exactly at a violation. The lanes normalize G* in different ways, so only the **signs** of their values are directly comparable:

| Symbol | Used by | Definition | Violation when |
| --- | --- | --- | --- |
| m | `optimizer-search`, `fixed-spectra-search`, `structured-unitary-search` | signed distance(d, H) / diam H = −G*/diam H | m > 0 |
| J | `minors/moc` (`bsearch.py`, `badn.py`) | (Re e^{−iθ}d − max_σ Re e^{−iθ}z_σ) / (max_σ − min_σ of Re e^{−iθ}z_σ); a sign-flipped convention, normalized by the width in direction θ | J > 0 |
| ℓ∞ margin | `rational-stress` | min over edges of cross(p,q,d)/((\|Δx\|+\|Δy\|)·L), where L is the larger coordinate extent of the hull | margin < 0 |
| relative exact slack | `reviews/check_search_exact.py` | inward slack / max(1, max\|z\|) | negative slack |
| LP depth | `orthogonal-hull-five/stress.py` | largest s with d = Σ wᵢ zᵢ, Σ wᵢ = 1, all wᵢ ≥ s | depth < 0 |
| L | contact reduction, Theorem A(b) | Σ_σ μ_σ(U) Re g_σ, with the normalization Σ_σ Re g_σ = 1 | L < 0 |

The **target quantity of this task is L** (Remark 4 of [`../contact-reduction/README.md`](../contact-reduction/README.md)). No earlier lane reports L. To compare with `optimizer-search`, a new search should report both L and m.

## 1. Summary table: n = 5 searches

"Opt. over" says what the optimizer varied: U only (spectra fixed), spectra only (U fixed), or both jointly. "Best value" is the value closest to a violation after the lane's own recheck, in the lane's normalization (section 0). "High contact?" asks whether ≥ 8 products on a supporting line with nondegenerate spectra were targeted.

| Lane (path under `research/marcus-de-oliveira/`) | Opt. over | Starts and evaluations at n = 5 | Unitary families | Spectral families | High contact? | Best value at n = 5 | Where the near-contacts went |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `optimizer-search/joint5`, unconstrained (seed 501) | joint (a, b, U, θ) | 4,000 restarts (8 families × 500), 1.97e6 evaluations | Haar; O*⊕1 rotated by expm(εK), ε ∈ [0.05, 0.8]; nearly Hermitian; mixed | gaussian, circle, line, cluster, roots of unity, herm, mixed | no | float m ≤ 2.4e-11, excluding one fake at 9.13e-5. Rechecked values lie in [−1.6e-11, −4e-17] at 60 digits | 3,970 runs at generalized permutations (C1), 27 at repeated eigenvalues (C4), 3 interior |
| `optimizer-search/joint5`, constrained (seeds 502–504) | joint, with sep/dperm/dblock ≤ 0.5 and dv ≤ 0.2 | 369 restarts, 1.35e6 evaluations | mixed, ostar | mixed | no | m ≈ −1e-16 (contact) at every bound tried | 148 saved nontrivial contacts: 87 sliver or segment hulls (C3), 61 zero-factor edge contacts (C5). Products on the edge line: 120 (87 cases), 48 (32), 36 (22), 68 (3), 54 (2), 46 (1), 38 (1), from `joint5/summary.json` |
| `optimizer-search/lifted` | joint (direct ascent from lifts); spectra only (second-variation adversary) | 550 direct ascents, 272,615 evaluations; 36,808 analysed lifts, 3,366 + 26 on ∂H; Nelder–Mead 1,500 evaluations | U₄ ⊕ 1 with U₄ = R_ij(φ)P_σ (transposition-edge contacts) and the collision contact of `lib/contact_n4.json` | random n = 4 spectra plus random (a₅, b₅) | no | direct: −1.9e-21, at a generalized permutation. Second variation: λ_max/diam ≤ −7.0e-11 at 50 digits | all direct ascents reach generalized permutations. λ_max → 0 only at the "walls" of C2 |
| `optimizer-search/hermitian` (seeds 501–532) | joint within a spectral class | 1,508 restarts, 1.91e6 evaluations | Haar starts | herm (a real, b with k = 4 or 5 nonreal entries), linecirc, circles, unitary pairs, a3r and a3c (three-valued a), outa/b/c (one outlier, R = 10) | no | trivial contacts only. Fakes +9.84e-6 and +9.00e-6 flip sign at 60 digits. Constrained optima ≈ −1e-5 are the log-sum-exp smoothing floor, shrinking linearly in τ to −3.1e-9 | C4 (gaps 6e-8 to 7e-5), C3 (unitary class concyclic to 3.6e-8), nearly Hermitian (max\|Im b\| 1.7e-6), C5 (min\|aᵢ+bⱼ\| 2e-6 to 1e-3), per `synthesis/degeneracy_check.json` |
| `optimizer-search/structured` | spectra only (U fixed) | 234 starts at n = 5, summed from `runs/r{1,2,3}*.json`: F₅ 30+30 and 2+6; 4 circulants × 20; 7 cycle_big × 2–16; ostar_I and ostar_cplx 2 × 3 each | F₅, circulants F diag(φ) F*, plane-rotation cycles, O*⊕1 (real and complex phases) | free, or guarded (gap ≥ 0.1, a and b non-collinear, z-cloud fatness) | no | guarded, float: F₅ −2.0e-3, cycle −6.1e-6, O*⊕I −3.4e-4. r1 values ≈ −1e-5 are the smoothing floor | free runs converge to segment hulls (collinear to 1e-9). In guarded runs the guard is active at every optimum |
| `fixed-spectra-search` | U only, one hull edge at a time | 60 spectra (101 tried), 613 edges, 4 starts per edge (≈ 2,450 L-BFGS runs), 112 s; DELTA = 0.15: 2 spectra, 18 edges | Haar starts, and starts at perturbed endpoint permutations | gaussian, mixed, circleA; filters min\|aᵢ+bⱼ\| ≥ 0.1, gaps ≥ 0.1, area/diam² ≥ 0.01 | no: 2 contacts at every optimum | float max 8.7e-14 (at a generalized permutation; −2.6e-15 at 50 digits). The best top-5 50-digit value is −4.4e-17. DELTA = 0.15: −7.9e-3 | all 60 optima block-diagonal to 1e-6: 18 generalized permutations, the rest 2×2 rotations onto a transposition edge (C2) |
| `structured-unitary-search` | spectra and θ only (U fixed) | F₅: 8 restarts; O*⊕1: 4; V: 4 (n = 5, 40 s per family) | F₅; O*⊕1; V of `orthogonal-hull-five` | random gaussian, circle or mixed; odd restarts separated (\|aᵢ−aⱼ\|, \|bᵢ−bⱼ\|, \|aᵢ+bⱼ\| ≥ 0.1ρ) | no | free: F₅ −1.15e-5, O*⊕1 −1.37e-6, V −5.52e-6. Separated: −5.44e-6, −1.76e-6, −1.61e-5. Nothing reached the 50-digit stage | free: a separation collapses (to 7.7e-6, 9.5e-6, 9.3e-4). Separated: the 0.1 bound binds. Active contacts: 1–2 |
| `minors/moc/badn.py` (`minors/report.md` §6) | spectra and θ (U fixed) | 5 seeds × 40 "bad" U × 400 starts = 80,000 ascents | Haar U whose compound vector lies outside conv{p_σ} (LP gap > 1e-7; about 16% of Haar U(5)) | complex Gaussian, normalized | no | max J = −3.06e-4 (seeds give −3.06e-4 to −5.63e-4). Not re-optimized: at n = 4 the analogous fixed-U search (`bad4.py`) moved from −2.6e-4 to −3.6e-5 when re-optimized, at eigenvalue coalescence | not classified at n = 5. The n = 4 analogue goes to eigenvalue coalescence (C4) |
| `minors/moc/bsearch.py` | joint | 15,000 batched starts (3 seeds × 5,000, 1,400 steps) | Haar | complex Gaussian | no | float J ≤ 5.3e-12; ≤ 0 at 50 digits (`verify_best.py`) | all within 1e-13 of a permutation matrix (C1) |
| `search` (reviewed) | none (sampling) | 40 samples (8 per family) | complex Gaussian QR; near-monomial; generic QR on clustered and repeated spectra; controls | uniform complex, clustered (spread 1e-2 to 1e-8), two-valued, scalar, real, singular | no | no outside candidate. 10 stored-float exclusions are all inside exactly (review). Smallest exact polygon slack 2.2e-17 (`n5-clustered-03`), from `reviews/search-exact-recheck.json` | thin clustered hulls (C4 limit) |
| `rational-stress` (reviewed) | none (exact screen) | 360 cases (6 spectral × 3 mixing × 20) | rational two-row gate chains; near-vertex (t = 1/16 to 1/1024); O*-centered | generic and thin complex (fixed real parts, see the review), clustered, singular, two-valued b, Hermitian | no | smallest general complex ℓ∞ margin +4.336e-11 (`n5-thin-complex-near-vertex-17`), inside exactly | margins scale like t²ε by construction (review finding 2). The 3 boundary cases are singular controls; the 60 segment hulls are Hermitian controls |
| `orthogonal-hull-five/stress.py` | spectra only, at U = V | 400 random + 40 Nelder–Mead over (a, b). Internal re-check: 20,000 random + 300 optimized | V only | complex Gaussian | no | LP depth ≥ 1.79e-3 (Nelder–Mead), 4.83e-3 (random) | no near contact |
| `orthogonal-hull-five-check` (write-up spot check; script not committed) | none | 300 Gaussian, 300 unit-circle, 300 real spectra | V | as listed | no | relative signed distance −5.1e-2 (Gaussian). Circle and real spectra give segment hulls, with the point on the segment to 2e-16 | — |
| `zheng-n4-audit/generalization-n5.md` §1.4 | U only | 6 realizable functionals Re(θ d), multistart L-BFGS-B in X₀·exp(iH) | Haar X₀ | random Gaussian (a, b, θ) | no | min over U(5) equals the σ-point minimum | at permutation points |
| `hermitian-lifting/falsify.py` | none / Nelder–Mead | 1,500 random + 12 Nelder–Mead runs | random | A Hermitian, B with exactly 4 nonreal eigenvalues | no | no violation. Nelder–Mead runs stopped at positive depth without converging | — |

**PMSH(5): related, but not the MOC margin.** Here U ranges over U(5) and c is a fixed real spectrum. The target is the principal-minor hull P₅(c), not the determinant hull. By Theorem H1 of `minors/pmsh.md`, it gives MOC only when one matrix is Hermitian.
- `pmsh-5` N1: 4 spectra × 6,000 rays found 516 hard facets and 2,191 hard inequalities. Each was maximized over U from 12 starts with an exact Cayley gradient. The result: max − 1 ≤ 1.2e-10, so every hard facet is touched and none is crossed.
- Where they are touched: for 1,044 inequalities some maximizer found is irreducible; for 1,147 every maximizer found is block-reducible.
- N2: 12 special n = 5 spectra, 633 to 1,478 inequalities each, 6 starts each. Apart from a near-repeated spectrum, max − 1 ≤ 1.1e-10.
- `facets/family_min.py`: 34 orbits × 25 spectra (791 facet–spectrum pairs) × 24 starts. Max − 1 = 2.9e-10.
- `facets/envelope_min.py`: (E20) and (E21), 60 starts each. Minima +9e-12 and +5e-11.
- `facets/unitary_valid.py`: 16 non-minor Q₅ facet orbits × 40 BFGS starts in the QR chart. Results are in section 2.4.
- `minors/pmsh.md`: 40 random + 2 × 10 adversarial restarts. Minimum depth 1.000000.

**Out of scope (n = 6), listed because the task brief named one of them:**
- `double-paired-five-term/probe.py`: the five-term inequality y(U) on U(6). 12 complex Gaussian QR starts, ≤ 120 manifold-gradient steps each. Smallest value ≈ −7e-16, at rounding scale.
- `split-physical-ray-search`: 35 dual-ray classes × 4 starts on U(6). Smallest exact reconstructed value +2.664e-14.

Neither is an MOC margin at n = 5.

## 2. Details that matter for a high-contact search

### 2.1 The degeneracy taxonomy (`optimizer-search/README.md` §6)

Every zero-margin configuration found at n = 5 falls into one of five classes:

- **C1:** U a generalized permutation.
- **C2:** U block-reducible. This includes transposition-edge contacts U = R_ij(φ)P_σ.
- **C3:** segment hulls. Here a and −b are concyclic or collinear: a Möbius image of the Hermitian case.
- **C4:** eigenvalue collisions or nearly constant spectra.
- **C5:** zero-factor contacts. Some aᵢ + bⱼ = 0, so 24 products sit at 0, and a complementary sub-configuration is concyclic. joint5 has 29 contacts of 1×1 type (24 nonzero products on the line), 22 of 2×2 type (12 nonzero), 1 unexplained single-pair contact (14 nonzero) and 9 two-pair contacts (2 of 2×2 type, 7 unexplained).
  - The 1×1 type is proved to reduce to n = 4 (the zero-factor lemma, §6.2).
  - The 2×2 type is a numerical pattern only.

The **only** n = 5 configurations with ≥ 8 products on a supporting line ever recorded are C3 (all 120 products) and C5 (36 to 68 products on the line, 24 of them at 0). Both are degenerate, and MDO holds there for known reasons (C5 of 2×2 type only numerically). The `optimizer-search` README lists "high-contact strata" and the "walls of C2" as the two uncovered places (§6.4, §8), and proposes the present task as next step 2 (§9).

### 2.2 Why constrained optima near −1e-5 are not a gap

Log-sum-exp smoothing at τ = 1e-4·s stops the smoothed optimum at m ≈ −τ·log 2·s/diam, which is of order 1e-5. Continuation to τ = 1e-6 shrinks the value linearly in τ (§6.3). Any new search that smooths the minimum over σ must either polish with the constraints kept, or report the τ → 0 limit.

### 2.3 With fixed nondegenerate spectra, the gap grows linearly away from trivial U

| n | Source | Spectra | Distance bound δ from trivial U | Best m |
| --- | --- | --- | --- | --- |
| 4 | `lifted/n4_contacts.py` | 155 | 0.05 | −6.7e-4 |
| 4 | `lifted/n4_contacts.py` | 160 | 0.15 | −1.6e-3 |
| 5 | `fixed-spectra-search` | 2 | 0.15 | −7.9e-3 |

In every case the block-distance constraint is active. So with fixed nondegenerate spectra, the margin returns to 0 only as U approaches generalized-permutation or block form.

### 2.4 Facets of the minor polytope Q₅ that fail on U(5) (`pmsh-5/facets/README.md` R3–R5; `strata/README.md`)

Q₅ has at least 16 orbits of non-minor facets: A–G (`strata`) and N1–N9 (`pmsh-5/facets`). Their minima over U(5), from 40 BFGS starts each in `facets/logs/unitary_valid_*.txt`:

| Facet orbits | Minimum over U(5) | Status |
| --- | --- | --- |
| A | +4.0e-11 | proved ≥ 0 on U(5): Lemma A of `pmsh-5/facets` and `strata/physical-a` |
| N8 | +3.1e-11 | numerical only |
| B, E, F, G, N3–N7, N9 | −0.06744 | equals the n = 4 exotic constant, so probably lifted n = 4 obstructions |
| C | −0.0894 | fails on U(5) |
| D | −0.0759 | fails on U(5) |
| N1 | −0.1349 | fails on U(5) |
| N2 | −0.0523 | fails on U(5) |

An 8-contact set T can host a violation only if its gap cone contains a facet that fails on U(5). The census:
- tested 9 eight-sets exactly, and all 9 are non-automatic;
- found all 200,000 random 8-sets to lie on an orbit-A facet.

Orbit A is now harmless on U(5). The contact cones were not otherwise classified.

### 2.5 The n = 4 alignment obstruction (`minors/report.md` §5.4)

At n = 4, over all (a, b, θ), the centred MOC vertex-value vectors Re(e^{−iθ}z_σ) have a largest correlation of 0.95197 with the exotic-facet normal (1,000 restarts, two optimizers). Alignment would need 13 of the 24 products on one supporting line. **No analogous computation exists at n = 5** for the failing facets of section 2.4.

## 3. Reviews: which results have been checked by a different GitHub owner

| Artifact | Review | Verdict and scope |
| --- | --- | --- |
| `search` | `reviews/mdo-search.md` (vignesh-nagarajan-vn) | pass. Exact Q(i) reconstruction of all 200 samples via `check_search_exact.py`; all inside |
| `rational-stress` | `reviews/mdo-rational-stress.md` (IshaanAyaan) | pass. Own exact re-check of all 924 cases. Notes: the real parts of the "general" spectra are fixed, and near-vertex margins scale like t²ε |
| `certificates/verify.py` | `reviews/mdo-certificates.md` (vignesh-nagarajan-vn) | pass |
| contact reduction (Theorem A, Corollary A1) | `contact-reduction-review/README.md` (g4nesh) | pass for the written theorem. The numerical deformation was never run |
| `orthogonal-hull-five-check` | `reviews/mdo-orthogonal-hull-five-check.md` (g4nesh) | pass for Theorem 1. MOC spot checks at V not reviewed |
| `minors` | `reviews/mdo-minors.md`, `mdo-minors-rereview.md` (IshaanAyaan) | the n = 5–7 search numbers and the long searches were **not** re-run or checked |
| `optimizer-search`, `fixed-spectra-search`, `structured-unitary-search`, `pmsh-5` (including `facets/` and `envelopes/`), `strata`, `strata/physical-a`, `double-paired-five-term`, `split-physical-ray-search` | none | same-owner or internal re-checks only |

## 4. Reusable code: exact paths and functions

Paths are relative to `research/marcus-de-oliveira/`.

### 4.1 Unitary parametrizations

**Correction to the task brief.** `optimizer-search/lib/moc_param.py` does **not** parametrize unitaries by QR. It uses QR only to *sample* Haar unitaries (`random_unitary`). Its optimization charts are Cayley and exponential. QR *charts* that are actually optimized over are in `pmsh-5`; they are listed in the QR row below.

| Chart | Path :: function | Notes |
| --- | --- | --- |
| QR of a complex Gaussian, with phase fix (Haar sampling) | `optimizer-search/lib/moc_param.py :: random_unitary(n, rng)`; `minors/moc/moclib.py :: haar_unitary`; `search/search.py :: complex_qr` (two-pass MGS; refuses rank deficiency); `orthogonal-hull-five/haar_fraction.py` | Q·diag(R_ii/\|R_ii\|) gives Haar measure. |
| QR chart for optimization: x ∈ ℝ^{2n²} ↦ Q(X + iY) | `pmsh-5/facets/unitary_valid.py :: unitary(x)`, used with `dvec(U)` and `affine_coeffs(gap)`; `pmsh-5/facet_search.py :: PM.unitary(x)` | Surjective, but has 2n² parameters for an n²-dimensional group, so the chart is redundant. No analytic gradient: BFGS uses finite differences. No exact analogue. `unitary_valid.py` evaluates any Q₅ facet on D(U) and is directly reusable for "minimize a gap vector over U(5)". |
| Cayley, recentred: U = U₀·cayley(K), K = skew_from_real(X) | `optimizer-search/lib/moc_param.py :: skew_from_real, real_from_skew, cayley, inverse_cayley, cayley_coords(U)` (chooses diagonal phases so that eigenvalues avoid −1), `canonical_spectra(a, b)`, `embed`, `perm_matrix`, `polar_unitary` | Used by every `optimizer-search` lane. |
| Cayley with exact analytic gradient, U only | `fixed-spectra-search/fixed_spectra.py :: edge_fg(x, U0, a, Db, e, c, diam)` (gradient asserted against finite differences in `self_check`), `climb`, `penalty`, `hull_edges`, `contacts`; `pmsh-5/facet_search.py :: cayley_objective(P, U0, cs, l), maximize_over_U(P, cs, l, g, nstarts, rng)` | The edge objective g_e(U) = (Re(ν̄ d) − c)/diam is smooth: a template for "fixed spectra, fixed supporting line, minimize over U". |
| Joint (a, b, U, θ) with log-sum-exp and analytic gradient | `optimizer-search/lib/moc_opt.py :: Problem.fg, smooth_maximize, polish, run_restarts, describe`; `optimizer-search/joint5/joint5.py :: ProblemV, smooth_maximize_v, start(family, rng), spectrum(kind, rng), classify, vertex_info` | `polish` ignores the penalties: re-check constraints afterwards. |
| Exponential | `moc_param.py :: expm_unitary, log_unitary`; `lifted/lift_lib.py :: K_off, w_quad, W_matrix, W_matrix_mp, lift_curvature, normals_at` (exact second variation off a block) | The `zheng-n4-audit` test used X₀·exp(iH) (script not in the repository). |
| Hermitian Cayley U(H) = (I − iH)(I + iH)^{−1}V, analytic gradient | `split-physical-ray-search/optimize.py :: hermitian, unitary(theta, base), objective, gradient_check`; exact version `check.py :: rational_unitary(vectors, theta)` | Written for n = 6 but generic in n. |
| Structured unitaries | `optimizer-search/structured/unitaries.py :: fourier, circulant, twisted_hadamard, givens, block, ostar_sum, ostar_kron, cycle_rotations, sq_minors`; `structured-unitary-search/structured_search.py :: _vmat (V), F, dsum, R2, dita`; `orthogonal-hull-five/exact_ustar.py` (V exact in Q(√6, i√15)) | |
| Exact Gaussian-rational unitaries | `reviews/check_search_exact.py :: exact_unitary_near(U)` (global phase, then the binary64 Cayley parameter made exactly skew over Q(i), then exact Cayley; about 1e-15 from U); `optimizer-search/lib/moc_exact.py :: exact_unitary_from_float(U, den), is_unitary`; `n5-contact-program/contact-reduction/check_identities.py :: cayley_unitary(n, rng), G, gdet`; `strata/physical-a/check.py :: householder, embed, fixtures`; `rational-stress/screen.py :: rotate_rows, make_witness` (rational two-row gates) | |

### 4.2 Gap evaluators

- **Float:** `optimizer-search/lib/moc_core.py :: perms, z_all, det_d, margin, margin_points (refuses fewer than n! points), dist_genperm, dist_blockdiag, min_separation`.
  - **Known defect:** `moc_core.hull_indices` and `margin` return wrong hulls or wrong signs when many z_σ nearly coincide. Two fakes came from this (+5.2e-5, and the sign flips at ±9.8e-6).
- **Robust hulls (use these):** `optimizer-search/lifted/lift_lib.py :: hull_indices(z, merge, coll), check_convex, robust_margin(d, z)`; `optimizer-search/hermitian/robust.py :: robust_margin(a, b, U), robust_margin_hp(a, b, U, theta_list, dps)`.
- **Smoothed or fixed-U evaluators:** `minors/moc/bsearch.py :: Problem.evaluate` (batched, analytic gradients, width-normalized J); `minors/moc/moclib.py :: signed_hull_distance, cauchy_binet, compound_vector, compound_perm_vectors, compound_birkhoff_lp` (the "bad U" LP); `optimizer-search/structured/fixedu.py :: SpecProblem, maximize_spectra, polish_fixed, hull_width_ratio, zcloud_ratio`.
- **High precision:** `optimizer-search/lib/moc_hp.py :: hp_margin(a, b, U, dps=60), hp_config` (exactly unitary Cayley at `dps` digits, all n! points); `optimizer-search/joint5/hpcheck.py`, `refine_hp.py` (80-digit Newton in U at fixed spectra).
- **Degeneracy diagnostics:** `optimizer-search/synthesis/degeneracy_check.py :: width_ratio, circ_res, diag, label`. These measure segment-hull width, concyclicity residuals, collisions and zero factors. Run them on every new near-contact.

### 4.3 Exact verifiers

- `certificates/verify.py :: verify_witness, certify_hull, check_hull_certificate, determinant, permutation_points, QComplex` (reviewed).
  - The CLI accepts n ≤ 6 and integers of at most 64 digits.
  - For Cayley denominators beyond that, call the core functions directly, as `check_search_exact.py` does.
- `optimizer-search/lib/moc_exact.py :: d_exact, z_exact, membership, build_certificate(a, b, U, theta, den, dir_den, out_json, U_exact), witness_json`. It produces an outside certificate with a rational direction and an exact gap. Its accept branch has never fired on a real candidate.
- `optimizer-search/lib/check_cert.py :: check, bareiss_det, all_perms`: an independent standard-library checker sharing no code with the library.

### 4.4 Contact, strata and facet tools

- `n5-contact-program/strata`:
  - `minor_polytope.py :: setup, facets, group_gens, orbits_of_ksets`;
  - `facet_search.py :: group, canon, certify`;
  - `automatic_certificate.py :: nullspace_rows, main`;
  - `census.py :: exact_test`;
  - `resolve.py`;
  - `facets_n5.json`: zero sets of orbits A–G;
  - `census_n5.json`: the 9 tested 8-sets, given as permutation words and lexicographic indices.
- `pmsh-5/facets/decompose.py :: group, gap_from_zero_set(Z), canon, peel`, and `decompose.json`, which holds the new orbits N1–N9 with their zero sets.
- `contact-induction/replay_exact.py :: attempt(T), verify(name, a, b, theta), rank, nullspace_real`.
  - `attempt(T)` builds an exact n = 3 configuration with a prescribed contact set by solving a linear system. At n = 5 the contact equations are no longer linear in a single free eigenvalue, so they need a Newton solve.
  - `verify` checks infinitesimal rigidity: rank dΦ = 2n − 2, and the Λ-conditions have the same rank. Generalizing it to n = 5 needs only the permutation list.
- **Hexagon relation** (`contact-induction/README.md` Theorem 3(a); proved in writing, not independently reviewed). For every 3-sets K, J and bijection ρ of their complements, Σ_τ sgn(τ) Re g_{τ∪ρ} = 0 over the six permutations τ: K → J extended by ρ. So a realizable contact set T must leave, in every such hexagon, either no permutation or permutations of both signs outside T. This is a cheap necessary filter on candidate 8-sets.

## 5. Gaps this high-contact search should target

1. **Nondegenerate rigid 8-contact spectra.** No lane ever sampled them: all ≥ 8-contact configurations recorded are C3 or C5 (section 2.1). A search should constrain separations, |aᵢ + bⱼ|, hull width and concyclicity residuals *before* asking for contacts. Without that, the C3/C5 sinks reappear.
   - **Dimension count.** {θz(a, b)} has real dimension 15 after positive scaling (dim_ℂ X₅ = 8). Eight contacts impose 7 real equations, leaving an 8-dimensional real stratum per contact set. Λ imposes 8 complex conditions on the 8-dimensional X, so points of the stratum are expected to be isolated in X ∩ Λ (rigid), but this has to be checked pointwise, for example with the rank test of `contact-induction/replay_exact.py :: verify`. Add 16 real parameters for U(5) modulo diagonal phases.
   - This is my count from Theorem A and its dimension lemma (dim X = 2n − 2 there), not a result in the repository.
2. **Which 8-sets are realizable.** This is open (`strata/README.md`, "Realizability"). Neither the 9 census 8-sets, nor the 200,000 random 8-sets, nor the 120 choose 8 sets in general have been tested for realizability as supporting contact sets.
   - Filters available now: the hexagon relation (section 4.4), all other products strictly behind the line, and nondegeneracy.
3. **Gap vectors aligned with failing Q₅ facets.** A violation needs the gap vector's non-minor part to sit on facets that fail on U(5): B–G, N1–N7, N9 (section 2.4). The n = 4 analogue gave a correlation of 0.952 (section 2.5). At n = 5 the maximum over (a, b, θ) of the correlation, or of the LP weight on failing facets in a decomposition of the realizable gap vector, has never been computed. The MOC symmetries realize the full order-28,800 group, so one representative per orbit suffices: 14 failing orbits.
4. **Adversarial U at the failing-facet minimizers, combined with high-contact spectra.** joint5 started from O*⊕1, but the ascent always fell to permutations. No search seeded U at the U(5) minimizers of C (−0.0894), D (−0.0759), N1 (−0.1349) or N2 (−0.0523). These values differ from the n = 4 constant, so these minimizers may be genuinely five-dimensional. Nor were they seeded at V (Φ(V) = 37/25) together with contact-constrained spectra. `unitary_valid.py` regenerates these minimizers.
5. **The walls of C2.** Three or more products lie on an edge and the second variation off the block vanishes (λ_max = 0). The third- and fourth-order terms have never been computed (`optimizer-search` §9.3).
6. **Hard nondegeneracy constraints at τ → 0.** The best m (or L) as a function of (width w, concyclicity ρ, zero-factor ζ, gap δ) was proposed (`optimizer-search` §9.1) and never implemented. The fixed-spectra filters (area/diam² ≥ 0.01, gaps and |aᵢ + bⱼ| ≥ 0.1) leave the near-threshold regime untested.
7. **The contact deformation itself.** No one has followed Lemma E numerically: the planned run stalled on positive-dimensional level sets (`contact-reduction/README.md`, Deviations). The relevant measurement is the descent of L from the joint5 / fixed-spectra optima to rigid contacts.
8. **Unexplained degenerate contacts.** The 2×2-type C5 contacts (22 + 2) and the 8 unexplained zero-factor contacts are degenerate, so they are not a counterexample route. Still, they are the only recorded 36- to 68-contact configurations with U far from block form (dist_genperm up to 0.49). The configurations are stored in `optimizer-search/joint5/runs/cA_*.json` and `cB_*.json`, and classified in `joint5/contacts/classification.json`.

**Bookkeeping for the new search.**
- Report L and m, the contact count, and the degeneracy labels of `degeneracy_check.py` for every best point.
- Use the robust hull, never `moc_core.hull_indices`.
- Recheck with `hp_margin` at 60 digits.
- Certify through `exact_unitary_near` / `build_certificate`, then `check_cert.py` and the core of `verify.py`.
