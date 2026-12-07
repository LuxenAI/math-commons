# Where Cauchy–Davenport fails in Z/60Z

**Result.** In Z/60Z, μ(r,s) = min over divisors d | 60 of (⌈r/d⌉+⌈s/d⌉−1)·d, and exactly **1581** ordered pairs (r,s) ∈ [1,60]² are deficient.

## Claims

| id | statement | status | evidence |
|----|-----------|--------|----------|
| K | Kneser's theorem: for finite abelian G and nonempty A,B ⊆ G with H = Stab(A+B) = {g : g+A+B = A+B}, \|A+B\| ≥ \|A+H\| + \|B+H\| − \|H\|. | cited | M. Kneser, "Abschätzung der asymptotischen Dichte von Summenmengen", Math. Z. 58 (1953) 459–484; M. B. Nathanson, *Additive Number Theory: Inverse Problems and the Geometry of Sumsets*, GTM 165, Thm 4.3; T. Tao, V. Vu, *Additive Combinatorics*, Thm 5.5. Proof sketch below. |
| F | For every n ≥ 1 and 1 ≤ r,s ≤ n, μ_n(r,s) in Z/nZ equals f_n(r,s) := min_{d\|n} (⌈r/d⌉+⌈s/d⌉−1)d. | proved (from K) | Section F; also brute-force verified for all n ≤ 12 by `compute.py`. |
| C | The number of (r,s) ∈ [1,60]² with f_60(r,s) < min(60, r+s−1) is 1581. | computed | `compute.py`; certificate `cert/deficient_pairs.json` with explicit witnesses A,B. |

The answer to (b) rests on K, which is a classical published theorem (cited), plus F (proved from K) and C (computed, with certificate).

## (a) Kneser's theorem: key idea and its hardest step

**Statement.** If H is the stabilizer (period group) of A+B, then |A+B| ≥ |A+H|+|B+H|−|H|. In Z/pZ the only subgroups are 0 and the whole group, giving Cauchy–Davenport.

**Key idea: the Dyson e-transform plus induction on |B|.** For e ∈ G set
A(e) = A ∪ (B+e), B(e) = B ∩ (A−e).
Then |A(e)|+|B(e)| = |A|+|B| (inclusion–exclusion: |A ∪ (B+e)| + |A ∩ (B+e)| = |A|+|B|) and A(e)+B(e) ⊆ A+B
(if b ∈ B(e) then b+e ∈ A; an element of (B+e)+B(e) is b'+e+b = (b+e)+b' ∈ A+B). So the transform keeps the total
size, does not increase the sumset, and moves mass from B to A. First reduce: replacing A,B by A+H, B+H does not change A+B,
and passing to G/H we may assume A+B is *aperiodic* (trivial stabilizer); the goal becomes |A+B| ≥ |A|+|B|−1.
Induct on |B|. If B−b+a ⊆ A for all a∈A, b∈B, then A+(B−B) ⊆ A, so A is periodic by ⟨B−B⟩ and A+B = A+b is periodic
with a nontrivial period when |B| ≥ 2 — contradiction. So some e = a−b gives a proper nonempty B(e) ⊊ B, and induction applies
to (A(e), B(e)).

**Hardest step: the transformed sumset may acquire a nontrivial period.** Induction gives, with H' = Stab(A(e)+B(e)),
|A+B| ≥ |A(e)+B(e)| ≥ |A(e)+H'|+|B(e)+H'|−|H'|. If H' = 0 we are done. If H' ≠ 0 the bound is in terms of H'-cosets
and does not transfer directly, because A+B itself is aperiodic. Why it still works: C = A(e)+B(e) is a union of H'-cosets
lying inside A+B, and the sets A(e)+H', B(e)+H' are "full" coset-unions. One counts A+B coset by coset of H': the part of A+B
outside C contains the sums of the parts of A and B lying outside A(e)+H' and B(e)+H' with suitable elements on the other side,
and these leftover pieces are strictly smaller instances (fewer elements of B, or a proper quotient/coset) to which the
induction hypothesis (applied in the minimal-counterexample form, over all groups and all pairs with smaller |B|) can be applied
again. The gain |A(e)+H'| − |A(e)| ≥ 0 and |B(e)+H'| − |B(e)| ≥ 0 coming from "filling up" cosets exactly pays for the |H'| that
is subtracted, so the bound for (A,B) is recovered. The reason this bookkeeping closes is the special additive structure of the
e-transform: the stabilizer of a subset of A+B can only increase the lower bound coset-wise, and an aperiodic A+B cannot be
contained in a union of H'-cosets of size smaller than the count forced by the cosets that A and B meet
(|(A+H')+(B+H')|/|H'| ≥ number of A-cosets + number of B-cosets − 1 by the induction applied in G/H'). This last inequality,
applied in the quotient G/H' where the problem is strictly smaller, is the heart of the argument.
(This section is an explanatory sketch; the theorem itself is used as a cited result, claim K.)

## F. Formula for μ in Z/nZ

Subgroups of Z/nZ are H_d = (n/d)Z/nZ of order d, for each d | n, and Z/nZ / H_d ≅ Z/(n/d)Z.

*Upper bound.* Fix d | n, q = n/d, k = ⌈r/d⌉, l = ⌈s/d⌉. The cosets j + H_d (0 ≤ j < q) each have d elements.
Let A be any r elements of ⋃_{j<k} (j+H_d) (possible as r ≤ kd) and B any s elements of ⋃_{j<l}(j+H_d).
Then A+B ⊆ ⋃_{j<k+l−1} (j+H_d), which has at most min(n, (k+l−1)d) elements. Hence μ(r,s) ≤ f_n(r,s)
(note d = n gives the value n, so the min with n is automatic).

*Lower bound.* For any A,B with |A|=r, |B|=s let H = Stab(A+B), |H| = d. A+H is a union of cosets of H containing r
elements, so |A+H| ≥ ⌈r/d⌉d; likewise |B+H| ≥ ⌈s/d⌉d. By Kneser (K), |A+B| ≥ (⌈r/d⌉+⌈s/d⌉−1)d ≥ f_n(r,s).

So μ(r,s) = f_n(r,s). As a check independent of K, `compute.py` computes μ_n by exhaustive search (translating so that 0 ∈ A, 0 ∈ B)
for every n = 2,…,12 and confirms μ_n = f_n for all r,s.

Since d = 1 gives r+s−1 and d = n gives n, f_60(r,s) ≤ min(60, r+s−1) always; (r,s) is deficient iff some divisor
d ∈ {2,3,4,5,6,10,12,15,20,30} gives (⌈r/d⌉+⌈s/d⌉−1)d < min(60, r+s−1).

## C. The count

Enumerating all 3600 pairs gives exactly **1581** deficient pairs.

### Certificate `cert/deficient_pairs.json`
JSON object: `N` = 60, `count` = 1581, `pairs` = list of objects, one per deficient pair, with fields
- `r`, `s`: the pair;
- `mu`: μ(r,s) = f_60(r,s);
- `cd_bound`: min(60, r+s−1);
- `d`: the smallest divisor of 60 attaining the minimum in f_60;
- `A`, `B`: explicit lists of distinct residues in [0,59] with |A| = r, |B| = s and |A+B mod 60| = `mu` (< `cd_bound`),
  witnessing deficiency directly (the upper-bound half needs no theorem).

A checker should: (1) verify each witness (sizes, distinctness, |A+B| = mu < cd_bound), which proves every listed pair is
deficient; (2) verify that for every pair *not* listed, f_60(r,s) = min(60, r+s−1) (non-deficiency then follows from K/F
lower bound); (3) verify the list has 1581 distinct pairs.
