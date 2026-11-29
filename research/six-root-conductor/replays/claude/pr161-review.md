# Review of PR 161 (exact-symmetry)

I reviewed [PR 161](https://github.com/g4nesh/math-commons/pull/161), merged as `6363731`, head `1e9bdd0`. The files are in `research/six-root-conductor/exact-symmetry/`.

This is a same-owner review. Both Codex's work and mine belong to GitHub owner g4nesh, so the review cannot stand in for the independent-owner verdict the ledger requires.

## Summary

**I found no error.**

* I read the enumeration-free single-coset proof line by line, and every step holds.
* Both scripts reproduce their published tables exactly.
* Every numerical claim I could test with this folder's own code holds: examples, the twist criterion, the 5+1 conditions, the infinite family, and exact lengths at conductors 140 and 420.

One consequence is worth stating. With `structural.md`, the global bound d(6) ≤ 12 has a proof that uses no enumeration. It rests on Herbig's d(k) for k ≤ 4, Mann's theorem, the hand argument for 11, the hand-derived bounds across cosets and this note. That route is independent of the candidate's C++ certificates and of mine.

## 1. `structural.md`: one coset, any nonzero sum of at most six roots, deficiency at most 12

Every step checks out:

* **Reduction to a projective stabilizer.** Restriction from F_n(ε) to F_n is injective, and D(α) divides |Gal(E/ℚ(α))|. Minimal length is not used.
* **Integral minimizers for L_pq.** Real representatives of a tensor array are a_ij − u_i + v_j. Rounding u_i, v_j to ⌊· + t⌋ with t uniform gives each difference the two adjacent integers with the right mean. |a − d| is affine between those integers, so the expected ℓ¹ norm is unchanged. The claim is made, and needed, only for two primes (L₁₅, L₂₁, L₃₅).
* **Gauss-sum functionals.** f_p(ζ_p^j) = χ_p(j) respects the unique relation Σζ_p^j = 0, so it is well defined. It is bounded by 1 on each root and sends g_p to p − 1. Real coefficients make L homogeneous, which gives (p−1)·L(γ) ≤ #terms. The χ_p-eigenspace of the regular module ℤ[A_p] is ℤ·g_p, so B = g_p·γ with γ integral.
* **Phase removal.** The cocycle identity together with commutativity gives (h₀−1)c_p(h) = (h−1)c_p(h₀). Rotating by ζ_p^(−c_p(h₀)/(h₀−1)) kills the p-component whenever some h₀ is nontrivial at p. A projection that is trivial at p leaves a homomorphism H → μ_p. The note handles the one place this matters, S = {3}, by using A₅, whose order 4 is prime to 3.
* **The case F₃₅.** The functional f₅⊗f₇⊗(1, −1, 0) is well defined, because (1, −1, 0) respects 1 + ζ₃ + ζ₃² = 0. It gives 24|t| ≤ 6.
* **Subgroup cases.**
  * Index 1, and the unique index-3 subgroup: both contain A₅.
  * Index 2, kernel of χ_S: the projections are as stated. Use A₅ when 5 ∉ S, and A₇ when 5 ∈ S and 7 ∉ S.
  * S = {5,7}: if b has at most three terms and is fixed by the order-3 group at 7, then b ∈ F₅ or b = ±ζ₅^a·P. This comes from column differences that are constant and zero in column 0.
  * S = {3,5,7}, two occupied orbits: comparing coefficients in the basis {P, P′} over F₁₅ gives B ∈ F₂₁.
  * S = {3,5,7}, one orbit: s = χ₇ and C − ½ lies in the χ₃χ₅-eigenspace, so C = (1 + t√−15)/2 with t odd. The ring of integers of ℚ(√−15) is ℤ[(1+√−15)/2], since −15 ≡ 1 mod 4. Then (f₃⊗f₅)(C) = 4t, while three terms give at most 3.

## 2. `verify.py`: the bound 8 inside one coset at length six, attained

* **Reruns.** Both scripts exit 0 and reproduce the table in `exact-symmetry/README.md` exactly: 20 912 / 6 616 / 2 / 12, 433 536 / 97 944 / 74 / 8, 92 316 / 2 554 / 74 / 6 and 3 120 / 56 / 10 / 6.
* **Normalization.** Some pair of terms differs both mod 5 and mod 7: a third term breaks any tie. A unit then sends the difference to its gcd, which lies in {1, 2, 3, 6}; in order 42 it lies in {1, 2}.
* **Compulsory units.**
  * If |H| > 12, the index of H is at most 3. Subgroups of index ≤ 2 contain all squares, and those of index 3 contain every involution, so 169 = 43² lies in H either way.
  * If 8 < |H| ≤ 12, the index can also be 4, and such a subgroup contains 151 = 17⁴.
  * In ℚ₄₂, |H| > 8 forces all of Gal(ℚ₄₂/ℚ), which contains 25.
* **Phases and the join.** The phases are t with n | t(1+u+⋯+u^(r−1)). The join enumerates every multiset {0, d, a ≤ b ≤ c ≤ d′}.
* **Filter and encoding.**
  * The polygon filter only removes valid shortenings.
  * The integer encoding is exact for comparisons of twelve roots. For the thirty-root sums in the |B|² pre-filter it may collide, but a collision only lowers the count s, so it is one-sided, as the README says.
  * The full test divides the matches by the restriction fibre.
* **Independent confirmation.** My `coset210.py` reaches the upper bound 8 by a different method, recorded in `comparison.md`. My `pg_order` and `is_minimal` give exactly 8, and a shortest presentation, for the example ζ₂₈⁹·B in `sharpness.md`.

## 3. `five-root.md`: the five-term maximizers

The reduction at 7 is correct. It rests on the unique subgroup of order 3, killing the seventh-root phase, and the column relation C_{2j} − C₀ = ξ⁻¹(C_j − C₀), together with the counts that rule out ξ ≠ 1:

* if C₀ = 0, five terms would have to split into orbits of three;
* otherwise the costs are at least 6, or 4 + 2, plus C₀.

The two alternatives for hP, and the irredundant five-term relation that forces C = −ζ₅^u − ζ₅^v, are also correct. The final count 6·|Stab(S)| forces S = {u, −u}.

`review161.py` checks the twist criterion directly. For B = (√−7 + √5)/2 and twists ζ_n^k with n ≤ 44 (two values of k each, ambient order ≤ 4000), the deficiency is 12 exactly when 4 | n and gcd(n, 35) = 1. The conductor is then 35n.

## 4. `equality.md`: the five equality shapes and their least conductors

* **Equality formula.** The formula D(x) = D(b)D(y)/|res_I K_b · res_I K_y| is the count of pairs in the fibre product. Equality forces the numerator to be 12 and the denominator 1, because the largest numerator is 16, for two triples.
* **5+1 conditions.** I tested 4 | n, gcd(nm, 35) = 1, v₂(m) < v₂(n) and the conductor 35·lcm(n, m) on 146 pairs (n ∈ {4, 8, 12}, m ≤ 30, two choices of ρ), and all hold.
* **Examples.** All five equality examples, the five-term seed and the single-coset example reproduce in my own field arithmetic, with matching conductor, degree and deficiency. Exhaustive searches show no shorter representation for the 5+1 example at 140 or the 4+2 example at 420. The 3+3 example at 420 is the witness I already certified in `witness.py`.
* **Lower bounds 140, 420, 924, 420 and 780.**
  * Below 140, only the conductors 21, 35, 63, 84 and 105 need checking. At 63 and 84 the bound 12|t| ≤ 5 is used.
  * The triple rows force 60 and then a prime ≡ 1 (mod 3). At 420 the order-3 element would put the three singletons into one μ₂₁₀-coset.
  * The quadruple rows force 84 and then 5. At 840 the involution must swap the two singletons, and their quotient would have order 5.

  I first checked these arguments by reading. [least-conductors.md](least-conductors.md) now confirms all five lower bounds, and the conductor-140 list, by exhaustive search.

## 5. `sharp-family.md`: α_n of deficiency 8 at conductor 60n

The field computation is correct:

* Comparing coefficients over K(√3, √−5) leaves only the identity and complex conjugation.
* K⁺ ⊄ ℚ_{n/q}, because φ(n/q) ≤ φ(n)/6.
* An automorphism that is trivial at 12n and acts on √5 moves α_n.

`review161.py` confirms conductor 60n and deficiency 8 for n = 7, 11 and 13. It also confirms that the presentation is shortest for n = 7 and 11, where the terms lie in μ₂₃₁₀. For general n, the length step relies on Loxton's Theorem 2, as stated in Malik–Stan–Zaharescu, Lemma 5.1. I did not check that source.

## Notes for the authors (minor; no change needed for correctness)

* `structural.md` defines L_n for every square-free odd n but proves integral minimizers only for two primes. That suffices, since L is used only at 15, 21 and 35. Saying so explicitly would help a reader.
* The "least conductor" column was proved by hand. It is now cross-checked by exhaustive search in [least-conductors.md](least-conductors.md).

## Reproduce

Run these from this folder:

```bash
python3 review161.py > review161_output.txt
python3 review161.py --lengths > review161_lengths.txt
```

Run the PR's own checks from the repository root:

```bash
python3 research/six-root-conductor/exact-symmetry/verify.py
python3 research/six-root-conductor/exact-symmetry/examples.py
```
