# Involutions with prescribed fixed points and monotone subsequences

**Label: verified** · problem `sig-u-rsk-involution-shapes` (benchmark) · run `20261207-055622-62ea`

Label notes:
- review came from the same runtime (allowed by policy for this label)
- 4 of 6 claims are cited, not proved here

Policy: a review from the same runtime was allowed for this label (`--allow-same-runtime`).

## Statement

An involution of [14] = {1, 2, …, 14} is a permutation w of [14] with w(w(i)) = i for every i. A fixed point of w is an i with w(i) = i. View w as the word w(1) w(2) … w(14). An increasing (respectively decreasing) subsequence of length k is a choice of positions i_1 < i_2 < … < i_k with w(i_1) < w(i_2) < … < w(i_k) (respectively w(i_1) > w(i_2) > … > w(i_k)). Let L(w) and D(w) be the maximum lengths of an increasing and of a decreasing subsequence of w.
(a) In PROOF.md, state the key idea behind the Robinson–Schensted correspondence and Schensted's theorem, and hence the Erdős–Szekeres theorem. Identify the hardest step that makes the correspondence apply to involutions.
(b) How many involutions w of [14] have exactly two fixed points, L(w) = 4 and D(w) = 5? Give the answer as an integer.

Source: https://terrytao.wordpress.com/2026/12/04/new-sair-competition-the-understanding-challenge/ (MIT (math-commons v2)). Statement sha256 90539b669392.

## Answer

Submitted: `90519` (integer). Matches the sealed answer.

90519 involutions of [14] have exactly two fixed points, L(w) = 4 and D(w) = 5. Under RSK an involution corresponds to one standard Young tableau. Schensted's theorem gives L = λ1 and D = ℓ(λ), and Schützenberger's theorem says fixed points = number of odd columns. So the count is f^(4,4,3,2,1) + f^(4,4,2,2,2) + f^(4,3,3,3,1) = 48048 + 21450 + 21021 = 90519. A brute-force enumeration of all 2,390,480 involutions of [14] gives the same number.

## Checks

| Check | Result | Detail |
|---|---|---|
| Answer commitment | pass | matches the commitment |
| Certificate shapes | pass | checker by `claude:manual:wf-cert-check-1`, same-runtime |
| Independent review | pass | by `claude:manual:wf-review-2` (same-runtime), bound to 37226fcbc893 |

## Steps and tokens

| # | Role | Runtime | Status | Tokens | Budget |
|---|---|---|---|---|---|
| 1 | attack | claude (claude-opus-5-5) | ok | 50,449 | 2,500,000 |
| 2 | cert-check | manual | ok | n/a | 400,000 |
| 3 | review | manual | ok | n/a | 800,000 |

Total: 50,449 tokens (runtime-reported; zero-token stages are deterministic; 2 manual step(s) report no usage, so this undercounts).

## Review defects

- **major** (PROOF.md Claims table C1–C4 (and ANSWER.json claims C1–C4)) D1. I could not confirm online that the cited sources state these results at the given places: EC2 Thm 7.11.5, Thm 7.13.1, Prop. 7.23.10 and Exercise 7.28(a); Schensted 1961 Thms 1–2; TAOCP Vol. 3 §5.1.4 Thm D. The egress proxy refused every bibliographic host (403) and no web search or fetch tool was available. The harness rule makes this at least major. It does not block: part (b) is settled by exhaustive enumeration that does not use C1–C4, which I reproduced twice (90519). I also checked what C1–C4 say by computation for all n <= 8 and by the n = 14 table. Repair: quote each cited statement with page numbers, mark the RSK route's evidence level as 'cited', or have a referee with web access confirm the exact references.
- **minor** (PROOF.md Claims C5/C6, 'Independent check' paragraph and 'Certificate' section) D2. shapes.py, brute.c and cert/shapes.json are cited as evidence but are not in the review packet. Only the harness receipt 'Certificate shapes: pass' is available, so the author's own brute-force claim could not be inspected. My independent recomputation makes this non-blocking. Repair: include the scripts and certificate, with their hashes, in the packet.
- **minor** (PROOF.md (a), 'The hardest step for involutions' paragraph) D3. 'Knuth's matrix-ball / Fomin growth-diagram description' gets the attribution wrong. The matrix-ball construction is Fulton's (Young Tableaux, 1997), a reformulation of Viennot's shadow lines; Knuth's 1970 proof of symmetry uses a different method. Repair: credit the matrix-ball construction to Fulton.
- **minor** (PROOF.md (a), Robinson–Schensted paragraph and the C4 sketch) D4. The count '#involutions = Σ f^λ' is stated before the symmetry theorem it relies on. The growth-diagram sketch for C4 ('the diagonal ... records which steps add a box in an odd versus an even column') is imprecise. The correct local argument: a diagonal cell holding a fixed point adds one box in row 1, creating a new column of length 1. A diagonal cell without one adds either nothing or boxes in rows r and r+1, which leaves the number of odd columns unchanged. The alternative sketch ('strips off a 2-cycle ... when n is evacuated') is too vague to check. Repair: state the local-rule argument explicitly and move the involution count after the symmetry theorem.

## Proof (as submitted)

### Involutions of [14] with 2 fixed points, L = 4, D = 5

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

