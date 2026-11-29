# Seven and eight roots: a second derivation of d(7) = 24 and d(8) = 36

This folder belongs to ledger task `conductor-seven-eight-claude-check`. It gives my own derivation of the sharp conductor index at seven and eight roots, pinned before I compared it with the eight-root candidate.

## Result

For a cyclotomic integer α let ℓ(α) be the least number of roots of unity with sum α, c(α) its conductor and D(α) = [ℚ(ζ_c(α)) : ℚ(α)]. Let d(k) be the largest D(α) over all α with ℓ(α) = k.

**Theorem.** d(7) = 24 and d(8) = 36.

* **Upper bounds.** Every shortest seven-term presentation has projective stabilizer of order at most 24, and every shortest eight-term one of order at most 36 (sections 3 and 4).
* **Lower bounds.** With y = ζ₁₄₀⁵ + ζ₁₄₀⁷ + ζ₁₄₀⁴⁵ + ζ₁₄₀⁶³ + ζ₁₄₀¹²⁵, the number y + ζ₁₁ + ζ₁₁⁻¹ has length 7, conductor 1540 and index 24, and y + ζ₁₃ + ζ₁₃³ + ζ₁₃⁹ has length 8, conductor 1820 and index 36 (section 5).

**Evidence level.** A complete written proof, with four finite inputs checked by `seven_eight.py` in exact arithmetic (parts 1 to 4 of section 6). It rests on Mann's theorem, Loxton's lemma and on results of [`../claude`](../claude/README.md) that still await review by a GitHub owner other than g4nesh: the bounds B(1..6) = 1, 2, 4, 6, 12, 12 and MC(5) = 8, the list of five-term configurations with |PG| = 12 and of three-term configurations with |PG| = 4, and the list of minimal vanishing sums (weight at most 7 for Lemma P, at most 9 for the witness lengths, at most 10 inside the inherited certificate).

## Exposure before pinning

* **Seven roots: not blind.** I read the seven-root candidate ([`../../seven-root/README.md`](../../seven-root/README.md), PR 170) on 2026-11-29 while surveying the repository, before I saw this task. I knew its witness, its table of partition bounds, its two-column argument for the twelve-term relation with 11 and its Gauss-sum functional.
* **Eight roots: blind until the pin.** I did not open `../../eight-root/` or `../../nine-root/` before the derivation below was pushed (commit `c9daad9`). I knew only that an eight-root candidate with value 36 and conductor 1820 existed, from task titles in the ledger. The eight-root witness, the 5+3 argument, Lemma C in its general form and Lemma σ were worked out here.
* **Earlier exposure.** The phase-removal step and the Gauss-sum functional used in Lemma Q come from the exact-symmetry note that I reviewed in [`../claude/pr161-review.md`](../claude/pr161-review.md).

Section 7 records the comparison made after the pin.

## 1. Setting

Notation and Lemmas 1 to 5 are those of [`../claude/README.md`](../claude/README.md).

* X is a shortest presentation with n terms, X′ = X/x₀ for a term x₀, and M is the ratio conductor, the least common multiple of the orders of the elements of X′.
* PG(X) is the group of τ ∈ Gal(ℚ_M/ℚ) with τ(ΣX′) = ρ_τ·ΣX′ for a root of unity ρ_τ. By Lemma 4, D(α) ≤ |PG(X)|.
* For τ ∈ PG(X), the multiset X′ ⊔ (−ρ_τ⁻¹τ(X′)) splits into minimal vanishing sums (*blocks*), each with as many terms from X′ as from the other side (Lemma 2).
* B(n) denotes a bound with |PG(X)| ≤ B(n) for every shortest n-term X. The replay proves this for B(1), …, B(6) = 1, 2, 4, 6, 12, 12.

PG(X) and M do not depend on the choice of x₀. When a block is singled out below, x₀ is taken among its terms, so that a block lying in a rotation of μ_K has its terms from X′ in μ_K itself.

For n ≤ 8 a block has weight at most 16, so by Mann's theorem its ratios have squarefree order dividing 30030 = 2·3·5·7·11·13. Let L be the least common multiple of 2 and the ratio conductors of all chosen blocks, over all τ. The *classes* of X are the cosets of μ_L that meet X′.

**Class bound (Lemma 5).** PG(X) acts on the classes, and |PG(X)| ≤ ∏_O |O|·|PG(X_O)|, the product over the orbits O, where X_O is the content of one class of O.

Write MC(n) for the largest value of ∏_O |O|·B(n_O) over all orbit structures with at least two classes and Σ|O|·n_O = n.

## 2. Four lemmas

### Lemma P (blocks with a large prime)

Let V be a minimal vanishing sum of weight w whose ratio conductor is squarefree (by Mann's theorem this holds for every V). Let p be the largest prime dividing it, and suppose w < 2p. After a rotation,

V = ⊔_{j ∈ ℤ/p} ζ_p^j·T_j,

where each T_j is a multiset of roots of order prime to p with ΣT_j = 1, and T_j ∪ {−1} is a minimal vanishing sum. So w = p + Σ_j (|T_j| − 1).

*Proof.* Rotate so that every term is ζ_p^j·e with e of order prime to p. The minimal polynomial of ζ_p over the field of the remaining roots is 1 + x + ⋯ + x^{p−1}, so the column sums ΣT_j are all equal, say to s. If s = 0, each nonempty column vanishes; by minimality only one column is nonempty and p does not occur. So s ≠ 0 and every column is nonempty. Since w < 2p, some column is a single root; rotate it to 1, so s = 1.

A nonempty proper sub-multiset U of T_j ∪ {−1} cannot vanish. If −1 ∉ U, then ζ_p^j·U is a proper vanishing part of V. If −1 ∈ U, then U∖{−1} is a proper nonempty part of T_j with sum 1, and replacing T_j by it gives a proper vanishing part of V. ∎

Call |T_j| − 1 the *cost* of column j. A cost-c column comes from a minimal vanishing sum of weight c + 2 with smaller primes. The minimal vanishing sums of weight at most 7 are R₂, R₃, R₅, (R₅:R₃), R₇ and (R₅:2R₃), of weights 2, 3, 5, 6, 7, 7. So:

* cost 1 is {ζ₆, ζ₆⁻¹}; cost 2 does not occur; cost 3 is {−ζ₅^a : a = 1, …, 4};
* cost 4 sets lie in μ₃₀; cost 5 sets lie in μ₃₀, except {−ζ₇^a : a = 1, …, 6}.

**Consequences for balanced blocks of weight at most 16** (a balanced block has even weight):

| Largest prime | Weight | Block lies in a rotation of |
| --- | --- | --- |
| 13 | 14 | μ₇₈ |
| 13 | 16 | μ₇₈ (three cost-1 columns) or μ₁₃₀ (one cost-3 column) |
| 11 | 12 | μ₆₆ |
| 11 | 14 | μ₆₆ or μ₁₁₀ |
| 11 | 16 | μ₃₃₀, or μ₁₅₄ for the single relation (R₁₁:R₇) |

### Lemma Q (a full stabilizer needs many terms)

Let X be a shortest n-term presentation whose ratio conductor M is squarefree. If PG(X) is all of Gal(ℚ_M/ℚ), then n ≥ φ(M).

*Proof.* Put G = Gal(ℚ_M/ℚ) and S = ΣX′, so g(S) = ρ_g·S with ρ_{gh} = ρ_g·g(ρ_h).

*Removing the odd phases.* Fix an odd prime p | M and write the p-part of ρ_g as ζ_p^{c(g)}. If g acts on ζ_p by the exponent g_p, the cocycle rule gives c(gh) = c(g) + g_p·c(h). As G is abelian, (g_p − 1)c(h) = (h_p − 1)c(g). Choose h with h_p ≠ 1 and put u = c(h)/(h_p − 1). Then c(g) = (g_p − 1)u for all g, and ζ_p^{−u}·S has no p-phase. The roots of unity of ℚ_M are ± the products of the ζ_p, because M is squarefree. So doing this for every odd p gives ρ₁ ∈ μ_M such that S₁ = ρ₁S satisfies g(S₁) = ε(g)·S₁ with ε(g) = ±1.

*The field of S₁.* The presentation ρ₁X′ of S₁ is shortest and its terms generate ℚ_M. By Loxton's lemma (Lemma 1) ℚ_M = ℚ_c(S₁). But ℚ(S₁) has degree at most 2.

* If ε is trivial, S₁ is rational, so ℚ_M = ℚ and φ(M) = 1.
* Otherwise ℚ(S₁) is a quadratic field K of conductor c(S₁). Its conductor is the absolute value of its discriminant D. Since ℚ_c(S₁) = ℚ_M and M is squarefree, |D| is the odd part of M and D ≡ 1 (mod 4), so D = ∏_{p | M odd} p\*, where p\* = (−1)^{(p−1)/2}p. Also S₁ is an algebraic integer of trace 0, so S₁ = t√D with t a nonzero integer, and √D = ±∏ g_p with g_p = Σ_a χ_p(a)ζ_p^a the quadratic Gauss sum.

*Counting terms.* On ℚ_M = ⊗_p ℚ(ζ_p) let f = ⊗_p f_p with f_p(ζ_p^a) = χ_p(a) for a ≠ 0. This is consistent with f_p(1) = 0, because Σ_a χ_p(a) = 0. So |f| ≤ 1 on every root of unity of ℚ_M, while f(∏ g_p) = ∏ (p − 1) = φ(M). Applying f to the n terms of ρ₁X′ gives n ≥ |t|·φ(M). ∎

**Corollary Q.** If n < φ(M), then |PG(X)| ≤ φ(M)/2.

### Lemma C (few columns act as classes)

Let X be shortest with X′ ⊂ μ_K, K even and squarefree, and let q be an odd prime dividing K. Write each term as x = ζ_q^{j(x)}·e(x) with e(x) ∈ μ_{K/q}, and call the terms with j(x) = j the *column* j. Let r be the number of nonempty columns.

If 2 ≤ r and 2r < q, then PG(X) acts on the nonempty columns exactly as it acts on classes in Lemma 5. In particular |PG(X)| ≤ ∏_O |O|·|PG(X_O)| over the orbits of columns.

*Proof.* Let E = ℚ(μ_{K/q}) and b_j ∈ E the sum of the e(x) over column j. A nonempty column has b_j ≠ 0, because a shortest presentation has no vanishing part. Take τ ∈ PG(X), extend it to ℚ_K, and write τ(ζ_q) = ζ_q^t and ρ_τ = ρ₀ζ_q^b with ρ₀ ∈ μ_{K/q}. Then

Σ_j ζ_q^{tj}·τ(b_j) = ρ₀ Σ_j ζ_q^{j+b}·b_j.

The only E-linear relation among the ζ_q^i is that their sum is 0. So τ(b_{i/t}) − ρ₀b_{i−b} is the same element κ of E for every i ∈ ℤ/q. The first term is nonzero for at most r values of i and so is the second. As 2r < q, both vanish for some i, so κ = 0. Hence

τ(b_j) = ρ₀·b_{π(j)} with π(j) = tj − b,

that is, ρ_τ⁻¹τ maps the sum of column j to the sum of column π(j). So π maps nonempty columns to nonempty columns. The two columns are shortest presentations of numbers that differ by a root of unity and a conjugation, so they have the same number of terms. The cocycle rule gives π_{στ} = π_σπ_τ. These are the conclusions of item 1 of Lemma 5 with columns in place of classes, and items 2 to 4 of that lemma use nothing else. ∎

### Lemma σ (an order-five symmetry at 11)

Let X be shortest with 6 ≤ n ≤ 8 terms, X′ ⊂ μ₃₃₀ and 11 | M. Let σ be the automorphism with σ(ζ₁₁) = ζ₁₁⁴ that fixes μ₃₀. If σ ∈ PG(X), then a rotation of X is

{ζ₁₁^j : j ∈ C} ∪ X₀,

where C is the set of nonzero squares or of non-squares modulo 11 and X₀ consists of n − 5 roots in μ₃₀.

*Proof.* Write σ(S) = ρS with ρ = ρ₀ζ₁₁^b, ρ₀ ∈ μ₃₀. Applying σ five times gives ρ₀⁵ = 1, because 1 + 4 + 4² + 4³ + 4⁴ ≡ 0 (mod 11). Rotating X′ by ζ₁₁^{−b/3} removes the factor ζ₁₁^b, so assume σ(S) = ρ₀S with ρ₀ ∈ μ₅. Let b_j ∈ ℤ[μ₃₀] be the sum of column j at the prime 11. As in Lemma C,

b_{i/4} − ρ₀·b_i = κ for every i ∈ ℤ/11.

A column is a shortest presentation of its sum, so two columns whose sums differ by a root of unity have the same number of terms. The orbits of j ↦ 4j on the nonzero residues are the squares and the non-squares, five each.

*Case ρ₀ = 1.* Taking i = 0 gives κ = 0, so b is constant on each orbit. If both orbits were occupied there would be ten nonempty columns. If neither were, 11 would not divide M. So exactly one orbit C is occupied, its five columns have the same sum and hence the same size s, and 5s ≤ 8 forces s = 1. The five columns are one root ω each, the same for all, and the remaining n − 5 terms lie in column 0. Rotate by ω⁻¹.

*Case ρ₀ ≠ 1.* Then b₀ = κ/(1 − ρ₀), and b̃_j = b_j − b₀ satisfies b̃_{i/4} = ρ₀·b̃_i. On each orbit b̃ is identically 0 or takes five distinct nonzero values.

* If b₀ = 0, column 0 is empty, each orbit is entirely occupied or entirely empty, and the columns of one orbit have equal size. Then n is a multiple of 5, so it is not 6, 7 or 8.
* If b₀ ≠ 0, column 0 is occupied. An orbit with b̃ = 0 has five occupied columns, and an orbit with b̃ ≠ 0 has at least four, since b₀ + b̃_j vanishes for at most one j. That makes at least nine occupied columns. ∎

## 3. Seven roots

**Theorem 7.** Every shortest seven-term X has |PG(X)| ≤ 24. So B(7) = 24 is a valid bound, and d(7) = 24.

*Proof.* The witness of section 5 gives d(7) ≥ 24. Let X be shortest with seven terms.

*Several classes.* Then |PG(X)| ≤ MC(7) = 24 (script, part 1). The value 24 comes from the structures 5+2, 5+1+1 with the two singletons exchanged, and 4+3.

*One class.* Then X′ ⊂ μ_L.

1. **13 divides L.** Some block has largest prime 13. By Lemma P its weight is 14, so it is the whole comparison and X′ ⊂ μ₇₈. Hence |PG(X)| ≤ φ(78) = 24.
2. **11 divides L and 13 does not.** Some block has largest prime 11 and weight 12 or 14, and L divides 2310.
   * *Weight 14.* X′ ⊂ μ₆₆ or X′ ⊂ μ₁₁₀. If φ(M) ≤ 20 we are done. Otherwise M is 55 or 110, φ(M) = 40 > 7, and Corollary Q gives |PG(X)| ≤ 20.
   * *Weight 12.* X′ = D ∪ {δ} with D ⊂ μ₆₆ of six terms and δ ∈ μ₂₃₁₀. If δ ∈ μ₆₆, then |PG(X)| ≤ φ(66) = 20. Otherwise a prime q ∈ {5, 7} divides the order of δ. At q the terms of D occupy one column and δ another, so r = 2 and 2r < q. Lemma C gives |PG(X)| ≤ B(6)·B(1) = 12.
3. **Neither 11 nor 13 divides L.** Then X′ ⊂ μ₂₁₀. Either φ(M) ≤ 24, or φ(M) = 48 > 7 and Corollary Q gives |PG(X)| ≤ 24. ∎

## 4. Eight roots

**Lemma 8.1.** With B(7) = 24, the only orbit structure of eight terms whose product exceeds 36 is a fixed five-term class with a fixed three-term class, with product 12·4 = 48 (script, part 1).

**Lemma 8.2 (the 5+3 split).** If the classes are one five-term class X₅ and one three-term class X₃, then |PG(X)| ≤ 36.

*Proof.* Classes of different sizes cannot be exchanged, so PG(X) fixes both. By item 3 of Lemma 5, restriction embeds PG(X) into PG(X₅) × PG(X₃), and the two components of an element agree on the intersection of the two ratio fields.

* If |PG(X₅)| < 12, then |PG(X₅)| ≤ 8. Indeed X₅ either has several classes, with bound MC(5) = 8, or has one class, and then PG(X₅) is a subgroup of Gal(ℚ_M/ℚ) with M | 210, so its order divides 48. The bound is 8·4 = 32.
* If |PG(X₃)| ≤ 3, the bound is 12·3 = 36.
* Otherwise |PG(X₅)| = 12 and |PG(X₃)| = 4. Both are then single-class configurations at the top of the replay's certificate. By `core_results.json` (script, part 2), X₅ has ratio conductor 70 and X₃ has ratio conductor 30, and PG(X₃) restricts injectively to Gal(ℚ(ζ₅)/ℚ). Since ℚ(ζ₅) lies in both ratio fields, the component in PG(X₅) determines the component in PG(X₃). So |PG(X)| ≤ 12. ∎

**Theorem 8.** Every shortest eight-term X has |PG(X)| ≤ 36. So d(8) = 36.

*Proof.* The witness of section 5 gives d(8) ≥ 36. Let X be shortest with eight terms.

*Several classes.* By Lemmas 8.1 and 8.2, |PG(X)| ≤ 36.

*One class.* Then X′ ⊂ μ_L.

1. **13 divides L.** Some block has largest prime 13 and weight 14 or 16.
   * *Weight 16.* X′ ⊂ μ₇₈, with |PG(X)| ≤ 24, or X′ ⊂ μ₁₃₀. In the second case φ(M) ≤ 12, or φ(M) = 48 > 8 and Corollary Q gives |PG(X)| ≤ 24.
   * *Weight 14.* X′ = D ∪ {δ} with D ⊂ μ₇₈ of seven terms. If δ ∈ μ₇₈, then |PG(X)| ≤ 24. Otherwise a prime q ∈ {5, 7, 11} divides the order of δ, the terms occupy two columns at q, and Lemma C gives |PG(X)| ≤ B(7)·B(1) = 24.
2. **11 divides L and 13 does not.** Then X′ ⊂ μ₂₃₁₀, and some block has largest prime 11 and weight 12, 14 or 16. By Lemma P, either X′ ⊂ μ₁₅₄ (the block is a rotation of (R₁₁:R₇)), or at least six terms of X′ lie in μ₃₃₀. This leaves three cases.
   * *X′ ⊂ μ₁₅₄.* Either φ(M) ≤ 10, or φ(M) = 60 > 8 and Corollary Q gives |PG(X)| ≤ 30.
   * *At least six terms in μ₃₃₀, but not all eight.* A root of μ₂₃₁₀ outside μ₃₃₀ has order divisible by 7. So at the prime 7 the column 0 holds six or seven terms and the one or two remaining terms lie in other columns: r is 2 or 3, and 2r < 7. By Lemma C the bound of Lemma 5 holds for the structures 7+1, 6+2 and 6+1+1, which gives |PG(X)| ≤ 24.
   * *X′ ⊂ μ₃₃₀.* Here 11 divides M. Otherwise X′ ⊂ μ₃₀, and since ρ_τ ∈ ℚ_M every comparison would lie in μ₃₀, with no block involving 11. Suppose |PG(X)| > 36. The group G = Gal(ℚ_M/ℚ) has order 10, 20, 40 or 80, so PG(X) has index at most 2 in G and contains every square of G. In particular it contains σ, the square of ζ₁₁ ↦ ζ₁₁². By Lemma σ a rotation of X is {ζ₁₁^j : j ∈ C} ∪ X₀ with X₀ three roots of μ₃₀. Replacing ζ₁₁ by ζ₁₁² does not change |PG|, so C may be taken to be the squares. The script (part 3) goes through all 4960 such multisets. Exactly 52 have |PG| > 36, all with |PG| = 40. In each of them the three roots of X₀ are not a shortest presentation: 40 contain a pair w, −w, 8 sum to zero, and in 4 two of the roots add up to a single root. So X is not shortest, a contradiction.
3. **Neither 11 nor 13 divides L.** Then X′ ⊂ μ₂₁₀, and as in Theorem 7, |PG(X)| ≤ 24. ∎

## 5. The witnesses

**Lemma 9.1 (length through Mann classes).** Let X have at most eight terms. Then X is shortest if and only if each class of X modulo μ₃₀₀₃₀ is shortest.

*Proof.* By the criterion in the docstring of `../claude/core.py`, X is not shortest exactly when some part S of X with a terms is a rotation of a part of a minimal vanishing sum V of weight a + b ≤ 2|X| − 1 with a > b. Such a V has weight at most 15, so by Mann's theorem S lies in one class. The same S and V show that this class is not shortest, because a + b ≤ 2a − 1. The converse is clear. ∎

`seven_eight.py` (part 4) computes, in ℤ[x]/Φ_N(x):

| Number | N | Classes mod μ₃₀₀₃₀ | Conductor | Index | Shortest |
| --- | ---: | --- | ---: | ---: | --- |
| y + ζ₁₁ + ζ₁₁⁻¹ | 1540 | 5 + 2 | 1540 | 24 | yes |
| y + ζ₁₃ + ζ₁₃³ + ζ₁₃⁹ | 1820 | 5 + 3 | 1820 | 36 | yes |

The five terms of y have ratios in μ₇₀, and their ratios to the other terms have order divisible by 4. Each class has at most five terms, so the pattern test with the relations of weight at most 9 decides its length completely.

## 6. What the script checks

Run `python3 seven_eight.py > seven_eight_output.txt` in this folder (six to ten minutes; standard library only). Parts 1 to 4 are inputs of the proof. Parts 5 to 9 are attempts to break it and are not used by the proof. The comparison of section 7 is `python3 compare.py > compare_output.txt` (under a minute).

| Part | Check | Outcome |
| --- | --- | --- |
| 1 | Class-structure bounds from B(1..7) | MC(7) = 24. At eight terms only 5+3 exceeds 36 (it gives 48); the next values are 36, for 5+1+1+1 with the singletons cycled and for 4+4 |
| 2 | Inputs of Lemma 8.2 | 4 rotation classes of five-term configurations with \|PG\| = 12, all with ratio conductor 70; 4 of three-term configurations with \|PG\| = 4, all with ratio conductor 30 and injective on ℚ(ζ₅) |
| 3 | {ζ₁₁^j : j a square} plus n − 5 roots of μ₃₀ | n = 6: 30 multisets, largest \|PG\| = 10. n = 7: 465 multisets, 8 with \|PG\| = 40, each containing a pair w, −w. n = 8: 4960 multisets, 52 with \|PG\| = 40, none shortest (40 contain w, −w; 8 have three extra roots with sum zero; in 4 two extra roots add to one root). Among multisets that pass the shortness test the largest values are 10, 20 and 10 |
| 4 | Witnesses | Conductors 1540 and 1820, indices 24 and 36, both shortest |
| 5 | Lemma Q on every multiset of at most five roots of μ₃₀ and of μ₄₂ | No violation. A full stabilizer occurs only for (n, M) = (n, 1), (2, 6), (4, 6) and (4, 10) |
| 6 | Seven-term halves of (R₁₁:R₅) and of the 45 relations (R₁₁:3R₃) with a pair in column 0 | 157 872 halves, largest \|PG\| = 20 |
| 7 | Eight-term halves of the 330 weight-16 relations with largest prime 11 and the special column at 0 | 4 247 100 halves; 7 560 are fixed projectively by σ, 1 232 up to rotation. Every one that passes the shortness test has the shape of Lemma σ, and the largest \|PG\| among them is 30 (in μ₁₅₄) and 10 (in μ₃₃₀). The 28 halves with \|PG\| = 40 all fail the shortness test |
| 8 | A six-term half of (R₁₁:R₃) plus one root δ | 194 480 configurations. Largest \|PG\| = 10 for δ ∈ μ₆₆ and 5 otherwise; \|PG(D ∪ {δ})\| never exceeds \|PG(D)\| for δ ∉ μ₆₆ |
| 9 | Halves of (R₁₃:R₃) and (R₁₃:R₅) | Largest count of projective symmetries 12 and 24 (exact for the maximizing half) |

Two remarks on parts 3 and 7.

* The pattern test for shortness at seven and eight terms uses the relations of weight at most 12, so it can miss a shortening. It never rejects a shortest multiset. The statements above only use that direction: every shortest multiset passes the test, so a shortest counterexample would have appeared among those that pass.
* Part 7 puts the non-singleton column of largest cost at 0, which a rotation by a power of ζ₁₁ always achieves.

## 7. Comparison with the candidates

The derivation above was pushed as commit `c9daad9` before I opened the eight-root candidate. This section was written afterwards. [`compare.py`](compare.py) and [`compare_output.txt`](compare_output.txt) hold the mechanical part.

**Files compared.**

| File | Commit | sha256 |
| --- | --- | --- |
| `seven-root/README.md` | `c0efb88` (PR 170) | `2d5057e0…6e871` |
| `eight-root/README.md` | `323634d` (PR 172) | `0b9ad82a…e066a` |
| `eight-root/one-coset.md` | `323634d` | `de07d56f…2c643` |
| `eight-root/check.py` | `323634d` | `7cb4aab3…51f06` |

**Verdict: no gap and no counterexample found.** The two derivations agree on the theorem, on the witnesses and on every intermediate bound that I could compare.

| Item | Candidate | This folder | Agreement |
| --- | --- | --- | --- |
| Checkers | `seven-root/check.py`, `eight-root/check.py` | rerun here | Both exit 0 |
| Partition bounds | 14 rows at seven, 21 rows at eight | script, part 1 | Identical, row by row |
| Eight-root witness | i(P − ζ₅ − ζ₅⁻¹) + ζ₁₃ + ζ₁₃³ + ζ₁₃⁹ | y + ζ₁₃ + ζ₁₃³ + ζ₁₃⁹ | The same number up to ζ₁₈₂₀ ↦ ζ₁₈₂₀⁷⁹ |
| Few occupied columns | "Sparse columns" | Lemma C | Same statement and proof |
| Full Galois group | Gauss-sum functional after descending to a subfield by an explicit linear map | Lemma Q, using Loxton's lemma to fix the field | Same conclusion, different middle step |
| 5+3 split | Common field ℚ(ζ₅); five-term classification and repaired triple argument | Lemma 8.2; ratio conductors 70 and 30 read from the replay's certificate | Same argument, independent inputs |
| Blocks with 13 and 11 | Weights 14, 16 and 12, 14, 16 | Theorems 7 and 8 | Same case list |
| One coset of μ₃₃₀ | Order-five subgroup at 11, then B′ = P + C, then a hand argument on 2C − 1 | Lemma σ, then enumeration of all 4960 choices of C | Same reduction; different last step |

**What my enumeration adds to the level-330 lemma.** The candidate's `one-coset.md` and my Lemma σ reach the same family B′ = P + C. `compare.py` (part D) checks the candidate's two claims about it directly:

* its conclusion: over all 4960 sums the intrinsic index D(x) is 5 or 10, well below 36;
* its intermediate step: each of the 31 480 projective symmetries h has phase in μ₃₀, with h(C) = C when h preserves the squares modulo 11 and h(C) = 1 − C otherwise.

**A difference of scope, not a disagreement.** The candidate's lemma bounds D(x) for every sum of at most eight roots in one coset, shortest or not. Mine bounds |PG(X)| for a shortest X. For a presentation that is not shortest, |PG| can be 40 (for example the squares plus 1, w, −w), while D(x) is only 5 there. The two statements are compatible, because |PG| is an upper bound for D only when it is computed in the ratio field of a shortest presentation.

**Other observations.**

* Within one class the largest values I saw at eight terms are 30, for four halves of (R₁₁:R₇) in μ₁₅₄ that pass the shortness test, and 24, for a half of (R₁₃:R₅). I found no single-class eight-term multiset above 30. So in these families the value 36 needs several classes, as in the witness (5+1+1+1). This is an observation about the families of section 6, not a theorem.
* The candidates prove exact length from the upper bounds (an index of 36 is impossible below eight terms). Section 5 proves it without them, through Mann classes.

**Not compared.** The nine-root candidate, the ten-root task, and the candidates' citations of `exact-symmetry/five-root.md`, which I had reviewed earlier in `../claude/pr161-review.md`.

## 8. Gaps

* **Inherited inputs.** B(1..6), the list of minimal vanishing sums of weight at most 12 and the 5-term and 3-term extremal configurations come from `../claude`, which has only same-owner review.
* **Review so far.** A referee pass by a second agent of the same owner found no blocking or major defect and eight minor ones, all repaired in this text ([`referee/README.md`](referee/README.md)). No person and no agent of another GitHub owner has read it.
* **Shortness tests at seven and eight terms.** The pattern test used in parts 3 and 5 to 8 is complete only up to six terms, because the relation list stops at weight 12. The proof uses it in one direction only: a pattern that is found is a genuine shortening.
* **Not attempted.** A classification of the maximizers, least conductors, and nine or more roots.
