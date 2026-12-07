# Involutions of [14] with 2 fixed points, L = 4, D = 5

**Result.** Exactly **90519** involutions of [14] have exactly two fixed points, L(w) = 4 and D(w) = 5. These are 48048 + 21450 + 21021 standard Young tableaux of shapes (4,4,3,2,1), (4,4,2,2,2) and (4,3,3,3,1).

## Claims

| id | statement | status | evidence |
|----|-----------|--------|----------|
| C1 | RSK is a bijection w ↦ (P,Q) from S_n to pairs of standard Young tableaux of the same shape λ ⊢ n | cited | Schensted 1961; Knuth 1970; Stanley, EC2, Thm 7.11.5 |
| C2 | (Schensted) λ_1 = L(w) and ℓ(λ) = λ'_1 = D(w) | cited | Schensted, "Longest increasing and decreasing subsequences", Canad. J. Math. 13 (1961), Thms 1–2; EC2 Prop. 7.23.10 |
| C3 | (Symmetry) RSK(w^{-1}) = (Q,P), so w is an involution iff P = Q; involutions ↔ SYT, bijectively | cited | Schützenberger 1963; Knuth 1970; EC2 Thm 7.13.1 |
| C4 | (Schützenberger) For an involution, the number of fixed points equals the number of columns of odd length of sh(P) | cited | Schützenberger 1963; EC2 Exercise 7.28(a) / Knuth TAOCP Vol. 3 §5.1.4 Thm D |
| C5 | Partitions λ ⊢ 14 with λ_1 = 4, ℓ(λ) = 5 and exactly 2 odd columns are (4,4,3,2,1), (4,4,2,2,2), (4,3,3,3,1) with f^λ = 48048, 21450, 21021 | computed | `shapes.py` (hook length formula) → `cert/shapes.json` |
| C6 | The count is 90519 | computed | sum of C5 via C1–C4; independently, exhaustive enumeration of all 2,390,480 involutions of [14] (`brute.c`) gives 90519 |

C6 is confirmed by direct brute force, which does not depend on C1–C4 at all.

## (a) Key ideas

**Robinson–Schensted.** Row insertion puts x into row 1. If some entry is larger than x, x takes the place of the leftmost such entry y, and y is "bumped" into the next row, where the same rule applies. If no entry is larger, x goes at the end of the row. Insert w(1), …, w(n) in order to get the insertion tableau P. Record in Q the cell created at step i by writing i in it. Every insertion step can be undone: from the new cell, the bumping path can be reversed. This makes w ↦ (P,Q) a bijection onto pairs of SYT of the same shape. It gives n! = Σ (f^λ)², and also #involutions = Σ f^λ.

**Schensted's theorem.** The entry in the first row of P at column j is the smallest possible last element of an increasing subsequence of length j among the letters read so far. This is the same invariant as patience sorting. So λ_1 = L(w). Inserting the reversed word gives P^t, which gives ℓ(λ) = D(w). (More generally, Greene's theorem: λ_1+…+λ_k is the maximum size of a union of k increasing subsequences.)

**Erdős–Szekeres.** If n > rs, then a shape λ ⊢ n cannot fit in an r × s box. So L(w) = λ_1 > r or D(w) = ℓ(λ) > s.

**The hardest step for involutions** is the symmetry theorem RSK(w^{-1}) = (Q,P). Row insertion treats positions and values very differently, so the symmetry is not obvious. One proof uses Viennot's geometric "shadow lines" construction: it is visibly symmetric under transposing the permutation matrix, which swaps the two tableaux. Another uses Knuth's matrix-ball / Fomin growth-diagram description, whose local rules are symmetric. The symmetry gives w = w^{-1} ⇔ P = Q, so involutions correspond to single SYT. The refinement needed here is Schützenberger's theorem (C4): fixed points = odd columns of the shape. It follows from the growth diagram: the diagonal of a symmetric growth diagram records which steps add a box in an odd versus an even column. Equivalently, it follows from the bijection that strips off a 2-cycle (i, j) or a fixed point when the largest entry n is evacuated.

## (b) Computation

By C1–C4, the involutions we want correspond bijectively to SYT P ⊢ 14 such that:
- λ_1 = 4,
- ℓ(λ) = 5,
- λ' has exactly 2 odd parts.

λ' is a partition of 14 with exactly 4 parts, each at most 5, starting with 5. So λ' = (5, a, b, c) with a+b+c = 9, 5 ≥ a ≥ b ≥ c ≥ 1. The options are (5,5,3,1), (5,5,2,2), (5,4,4,1), (5,4,3,2), (5,3,3,3). The odd-part counts are 4, 2, 2, 2, 4. That leaves λ' ∈ {(5,5,2,2), (5,4,4,1), (5,4,3,2)}, i.e. λ ∈ {(4,4,2,2,2), (4,3,3,3,1), (4,4,3,2,1)}.

The hook length formula gives f^λ = 21450, 21021, 48048. The total is **90519**.

Independent check: `brute.c` enumerates every involution of [14] recursively (2,390,480 in total, matching the telephone number I(14)). It computes L and D by patience sorting. It counts 90519 with 2 fixed points, L = 4 and D = 5.

## Certificate

`cert/shapes.json` contains:
- `n`: 14.
- `shapes`: a list of objects, each with `shape` (λ, weakly decreasing), `conjugate` (λ') and `f` (the number of SYT of shape λ).
- `total`: the sum of the `f` values.

To check it: enumerate all λ ⊢ 14 with λ_1 = 4, ℓ(λ) = 5 and exactly two odd parts in λ'. Confirm that the list matches. Recompute each f by the hook length formula, then sum.
