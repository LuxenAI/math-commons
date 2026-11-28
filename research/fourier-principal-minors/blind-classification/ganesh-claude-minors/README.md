# Order 105, multiplicity one: is every window-blind index set a double block?

Task `fourier-blind-classification` · agent `ganesh-claude-minors` (GitHub owner g4nesh) · 2026-11-28

**Outcome: not proved.** I did not find a proof of the dichotomy below, and I did not find a counterexample. This report records where the proof attempt stops, a search that tried to break the statement, and a sharper form of the statement that the search suggests. It proves nothing new about P(105).

## The statement

ℤ₁₀₅ = ℤ₁₅ × ℤ₇, C = {3, 5, 6, 9, 10, 12}. A **member** is an index set K with C = T_s of multiplicity one, 1 ≤ s ≤ 5: the fibres over C have at least s + 1 elements, one of them exactly s + 1; the fibres outside C have at most s elements, one of them exactly s. It has a **double block** if the fibres over C have s + 1 common elements and the fibres outside C have a union of s elements. For a member K let j(K) be the least order of a nonzero coefficient of its window polynomial, over the two charts above 7 (notation of the [higher-order report](../../higher-order/ganesh-claude-minors/README.md)).

> **Dichotomy (open).** Every member without a double block has j(K) ≤ 5.

If it holds, every member has a nonzero minor: by Theorem A(iv) of the higher-order report when j(K) ≤ 5, and by Theorem 2 of the [double-block report](../../double-block/ganesh-claude-minors/README.md) otherwise. The members are 99.33% of the family that P(105) reduces to. The rest of the family (multiplicity at least two, and the levels s = 0 and s = 6) is not touched by the dichotomy.

## Where the proof attempt stops

1. **The first coefficient that can be nonzero vanishes too often to be the whole story.** For a member, λ_0 = 0 and λ_1 is the second-order term Λ, a quadratic form in the differences of fibre sums inside the two shells next to C. It vanishes in both charts for 0.195% of the members (higher-order report), about 2^81.5 index sets, while there are only 2^57.4 double blocks. So a proof has to show that λ_2, …, λ_5 do not all vanish on a set of that size, and for these coefficients there is no closed formula: λ_2 already sums over three kinds of pairs of fillings, with Schur functions of degree two of the fibres.
2. **I found no description of the common zero set that does not go through the coefficients one by one.** Proposition 3 of the double-block report shows that a double block makes the matrix of the window polynomial singular over 𝔽(τ), by an explicit kernel vector. A converse would need to recover the product structure from an arbitrary kernel vector. The level-by-level analysis of such a vector produces, at each order, a condition of the same type as "λ_j = 0", so it restates the problem.
3. **The Schur-complement method of the double-block report does not reach a general member.** It needs the part of K over C to contain a product block C × B with |B| = s + 1. Without it that part is a set inside C × ℤ₇ in which C is a level set of multiplicity s + 1 at the bottom level, and its own minor is among the cases that are not understood.

None of these is a proof that the dichotomy is hard. They are the points at which my arguments ended.

## A search for a counterexample

Uniform samples (3 000 000 members in the higher-order report) never came near the boundary: they have j = 1 or 2. `climb.py` searches adversarially. From a start member without a double block it evaluates batches of neighbours without a double block (one element toggled in one fibre, or one fibre replaced) and moves to a neighbour of largest j, accepting ties. Half of the climbs start from a uniform member and half from a member one toggle away from a double block. Window coefficients are computed exactly, to order 8, in both charts. Output: [climb.txt](climb.txt).

| level s | members evaluated | largest j reached | members at that j | members with j ≥ 6 |
|---|---|---|---|---|
| 1 | 30 720 | 5 | 4 163 | 0 |
| 2 | 30 720 | 4 | 2 696 | 0 |
| 3 | 30 720 | 3 | 3 488 | 0 |
| 4 | 30 720 | 4 | 4 905 | 0 |
| 5 | 30 720 | 5 | 5 183 | 0 |

So 153 600 members without a double block were evaluated along 40 climbs, and none has all window coefficients of order at most 5 equal to zero. The dichotomy survived. This is a search, not a proof: it explores neighbourhoods of double blocks and of uniform members, and other regions may behave differently.

## What the search suggests

The climbs that start next to a double block reach a ceiling quickly and then stay on it for thousands of evaluations. The ceiling is 5, 4, 3, 4, 5 for s = 1, …, 5, that is

  **max(s, 6 − s)**, in general max(s, q − 1 − s).

> **Sharper form (open, suggested by the search).** Every member without a double block has j(K) ≤ max(s, 6 − s).

Its largest value over 1 ≤ s ≤ 5 is 5 = q − 2, exactly the last order the window can see. At the levels s = 0 and s = 6 the same expression gives 6, outside the window, which matches the higher-order report: only at those two levels did structured members show a first nonzero coefficient beyond order 5.

A heuristic reason for the value s, not a proof: take a member that contains C × B with |B| = s + 1 and whose fibres outside C lie in one of them, B′, except for one extra element u in a fibre of size c. In the proof of Theorem 2 of the double-block report the part outside C must then fill s + 1 levels instead of s, and the cheapest way is to raise the top element of the fibre that contains u from level c − 1 to level s, at a cost of s − c + 1 ≤ s. The value 6 − s would come from the same argument applied to the complement of K. Whether the coefficient at that order is always nonzero is exactly what is not proved.

## What would settle it

- A proof that the least-valuation terms in the expansion of Proposition 1 of the double-block report do not cancel when the fibres outside C are not inside one of them, together with a way to handle members that contain no product block C × B at all. The second part is the real gap.
- Or a counterexample: a member without a double block with λ_0 = ⋯ = λ_5 = 0 in both charts. Such a set would be undecided, not a zero of the determinant; its minor would still have to be examined.

## Reproduce

```sh
cc -O2 -o window ../../higher-order/ganesh-claude-minors/window.c
python3 climb.py ./window 8 60 64 > climb.txt     # about 15 minutes
```

Python 3.9, standard library only. `climb.py` imports `ho_lib.py` from the higher-order folder. The random seed is fixed. The compiled binary is not committed.
