# Least conductors of six-root maximizers: exhaustive search

This note tests the least-conductor table in [`exact-symmetry/equality.md`](../../exact-symmetry/equality.md) (PR 161) by exhaustive computation instead of by reading. A *maximizer* is a cyclotomic integer of minimal length six with deficiency [ℚ_c : ℚ(α)] = 12.

The claims under test:

* The least conductor for each coset shape modulo μ₂₁₀ is: 5+1 → 140, 4+2 → 420, 4+1+1 → 924, 3+3 → 420, 3+1+1+1 → 780.
* No maximizer has conductor below 140.
* At conductor 140, every maximizer is ±1 plus a Galois conjugate of i(√−7 + √5)/2.

## Method

The search starts from this folder's structure theorem (`README.md`, Lemmas 4–5 and the certificate), not from PR 161's hand arguments. Let α be a maximizer with shortest presentation X. Then 12 = D(α) ≤ |PG(X)| ≤ 12. The class bound of `bound.py` reaches 12 only in five class structures. Each one needs every class to attain its own maximum, and `core.py` identified those maxima:

* five terms with PG = 12: the halves of (R₇:R₅);
* four terms with PG = 6: the halves of (R₇:R₃);
* three terms with PG = 4: the halves of (R₅:R₃).

Each family is a single Galois orbit of four rotation classes; the script checks this at startup. Two facts follow from Lemma 5 and Herbig's argument for length two. The stabilizer of α fixes the sum b of the large class. It also fixes, swaps or cycles the remaining terms. A triple that is itself a half of (R₅:R₃) cannot occur, because the two-triple refinement caps that case at 4. So, up to Galois conjugation, every maximizer has one of three forms:

| Type | Presentation | Constraint on the stabilizer H |
| --- | --- | --- |
| I | ε·D₅ + ρ | H fixes b and ρ |
| II | ε·D₄ + ρ + ρ^s | H fixes b and preserves {ρ, ρ^s} |
| III | ε·D₃ + δ + δ^s + δ^(s²) | H fixes b and permutes the triple |

Here D₅, D₄ and D₃ are fixed representatives, and ε, ρ and δ are arbitrary roots of unity. The search enumerates:

* every canonical conductor c up to the limit: 420 for type I, 924 for type II and 780 for type III. It skips c only when D cannot lie in μ_lcm(2,c);
* every ε ∈ μ_N, where N = lcm(2, c), together with Stab(b) in (ℤ/N)^*, computed exactly from the cocycle of PG(D);
* every root ρ or δ of μ_N whose fixing group in Stab(b) is large enough for |H| ≥ 12, and every pair or triple orbit under Stab(b).

The filter is necessary for a maximizer, because H embeds in the set-stabilizer of the class data. Since Stab(b) is abelian, that set-stabilizer has order exactly 2|Fix(ρ)| for a pair and 3|Fix(δ)| for a triple.

Every survivor is then decided exactly in ℤ[x]/(Φ_N): its stabilizer, conductor and deficiency. Its length is decided by the shortness test of `core.py`, extended to arbitrary roots of unity through ratios. The coset shape is the partition of the terms by ratio^210 = 1. Results are recorded up to Galois conjugation.

The helpers were validated first. All five PR 161 equality examples come back with deficiency 12, shortest, with the stated shapes. The non-shortest control 1 + ζ₃ + ζ₃² + ζ₇ + ζ₇² + ζ₇⁴ is rejected.

## Results: every claim confirmed

The run took about 9 minutes (`least_conductors_output.txt`). 2,708 rotations ε passed the stabilizer test, and the 32,648 filter survivors were all decided exactly. Within the limits, 26 maximizers remain up to Galois conjugation:

| Coset shape | Claimed least conductor | Least conductor found | All conductors found (count up to Galois) | Type |
| --- | ---: | ---: | --- | --- |
| 5+1 | 140 | **140** | 140 (2), 280 (4), 420 (8) | I |
| 4+2 | 420 | **420** | 420 (2), 840 (4) | II |
| 3+3 | 420 | **420** | 420 (2) | III |
| 3+1+1+1 | 780 | **780** | 780 (2) | III |
| 4+1+1 | 924 | **924** | 924 (2) | II |

* **No maximizer below 140.** All three type limits are at least 420, so every type was searched below 140.
* **Conductor 140.** There are exactly two maximizers, (0, 15, 21, 49, 95, 135) and (15, 21, 49, 70, 95, 135), written as exponents of ζ₁₄₀. In exact arithmetic they are the Galois conjugates of 1 + s and −1 + s, where s is PR 161's seed Σ ζ₁₄₀^j over j ∈ {5, 7, 45, 63, 125}. So "±1 plus a Galois conjugate of i(√−7 + √5)/2" is the complete list.
* **No other shapes occur.** Every maximizer up to these limits has one of the five listed shapes. Type I gives only 5+1, type II gives 4+2 and 4+1+1, and type III gives 3+3 and 3+1+1+1.

## Scope

* **What the search is exhaustive relative to.** It covers every conductor up to the limits above, but it relies on this folder's structure theorem. That theorem is computer-assisted and same-owner, so the search is independent of PR 161's hand proofs of the lower bounds, not of my own reduction.
* **What it adds beyond the table.** Within those limits it also lists every maximizer up to Galois conjugation, so it shows which shapes occur at each conductor (stored in `least_conductors.json`).

Reproduce from this folder (about nine minutes in pure Python):

```bash
python3 least_conductors.py > least_conductors_output.txt
```
