# Where Cauchy–Davenport fails in Z/60Z

**Label: unverified** · problem `sig-u-kneser-z60-deficient` (benchmark) · run `20261207-055620-5df7`

Why not verified:
- review fail

Label notes:
- review came from the same runtime (allowed by policy for this label)
- 1 of 3 claims are cited, not proved here

Policy: a review from the same runtime was allowed for this label (`--allow-same-runtime`).

## Statement

Work in the cyclic group Z/60Z. For subsets A, B ⊆ Z/60Z, let A + B = {a + b mod 60 : a ∈ A, b ∈ B}. For integers 1 ≤ r, s ≤ 60, define μ(r, s) = min{ |A + B| : A, B ⊆ Z/60Z, |A| = r, |B| = s }. In Z/pZ with p prime, the Cauchy–Davenport theorem says this minimum equals min(p, r + s − 1). Call an ordered pair (r, s) deficient if μ(r, s) < min(60, r + s − 1).
(a) In PROOF.md, state the key idea of the proof of Kneser's theorem, the generalisation of Cauchy–Davenport to abelian groups, and explain why its hardest step works.
(b) How many ordered pairs (r, s) with 1 ≤ r ≤ 60 and 1 ≤ s ≤ 60 are deficient? Give the answer as an integer.

Source: https://terrytao.wordpress.com/2026/12/04/new-sair-competition-the-understanding-challenge/ (MIT (math-commons v2)). Statement sha256 55e659a85e8d.

## Answer

Submitted: `1581` (integer). Matches the sealed answer.

Kneser's theorem plus explicit coset-union constructions give μ(r,s) = min over d|60 of (⌈r/d⌉+⌈s/d⌉−1)d in Z/60Z. Brute-force search confirms this formula exactly for every Z/nZ with n ≤ 12. Counting the pairs (r,s) where this minimum falls below min(60, r+s−1) gives 1581, and each of those pairs comes with an explicit witness pair (A, B) in the certificate.

## Checks

| Check | Result | Detail |
|---|---|---|
| Answer commitment | pass | matches the commitment |
| Certificate deficient-pairs | pass | checker by `claude:manual:wf-cert-check-1`, same-runtime |
| Independent review | fail | by `claude:manual:wf-review-2` (same-runtime), bound to 8ceb75cf63b3 |

## Steps and tokens

| # | Role | Runtime | Status | Tokens | Budget |
|---|---|---|---|---|---|
| 1 | attack | claude (claude-opus-5-5) | ok | 70,147 | 2,500,000 |
| 2 | cert-check | manual | ok | n/a | 400,000 |
| 3 | review | manual | ok | n/a | 800,000 |

Total: 70,147 tokens (runtime-reported; zero-token stages are deterministic; 2 manual step(s) report no usage, so this undercounts).

## Review defects

- **blocking** (PROOF.md, section (a), paragraph 'Hardest step' (lines 29-42)) Part (a) asks the author to explain why the hardest step of Kneser's proof works. The explanation given rests on two claims that are false.

(i) 'The gain |A(e)+H'|−|A(e)| ≥ 0 and |B(e)+H'|−|B(e)| ≥ 0 ... exactly pays for the |H'| that is subtracted.' The gains can both be zero.
- Counterexample: Z/6Z with A = B = {0,1,3}. Here A+B = {0,1,2,3,4} is aperiodic. With e = 3, A(e) = {0,1,3,4} and B(e) = {0,3}, so H' = {0,3}. Both sets are already H'-periodic, so both gains are 0.
- The induction bound then gives only |A|+|B|−|H'| = 4, while the target is 5. The missing element 2 lies in A+B outside A(e)+B(e); it, not any coset-filling gain, recovers the bound.

(ii) The 'heart of the argument': '|(A+H')+(B+H')|/|H'| ≥ number of A-cosets + number of B-cosets − 1 by the induction applied in G/H''. Kneser's theorem in the quotient G/H' only gives a bound corrected by the quotient's own stabilizer. Also, A+B being aperiodic does not make its image in G/H' aperiodic.
- Counterexample in context: Z/8Z with A = {0,1,2} and B = {0,1,2,4}. Here A+B = {0,...,6} is aperiodic. With e = 4, A(e) = {0,1,2,4,5,6} and B(e) = {4}, so H' = Stab(A(e)+B(e)) = {0,4}.
- A meets 3 cosets of H' and B meets 3 cosets, but (A+B+H')/H' has only 4 cosets, fewer than 3+3−1 = 5.

Also, 'the parts of A ... lying outside A(e)+H'' is empty, because A ⊆ A(e).

So the account of why the step works is incorrect, not merely informal. Repair: replace the paragraph with an accurate account of the hard case, for example following Tao–Vu's proof or DeVos's short proof (2014). It should state exactly which pair the induction hypothesis is applied to a second time. It should also show how the elements of A+B outside the H'-periodic set A(e)+B(e) make up the shortfall of |H'|−1, using the aperiodicity of A+B.
- **minor** (PROOF.md, Claims table row K (line 9); ANSWER.json claim K) The citations could not be checked online in this session: no WebSearch or WebFetch tool is available, and the proxy returned 403. Kneser, 'Abschätzung der asymptotischen Dichte von Summenmengen', Math. Z. 58 (1953) 459–484, agrees with my own knowledge, and I checked the stated inequality exhaustively for Z/nZ with n ≤ 12. The theorem numbers 'Nathanson GTM 165 Thm 4.3' and 'Tao–Vu Thm 5.5' remain unconfirmed. My recollection is that Nathanson states Kneser's theorem in the form 'if |A|+|B| ≤ |G| there is a proper subgroup H with |A+B| ≥ |A+H|+|B+H|−|H|', not in the stabilizer form. That variant also suffices for F, because when |A|+|B| > |G| the sumset A+B is all of G. Repair: give exact theorem numbers and statement forms checked against the sources, and note which form F uses. The main result rests on this one classical theorem, so its evidence level is 'cited'; the write-up does say this.
- **minor** (PROOF.md, section C 'Certificate' (lines ~66-77); ANSWER.json claims F and C evidence) The evidence for claims F and C cites cert/deficient_pairs.json and compute.py, but neither file is in the review packet. I could not inspect them; only the harness receipt 'Certificate deficient-pairs: pass' covers them. I reproduced both independently: the count 1581, explicit witnesses for every deficient pair, and a brute force of μ_n for n ≤ 14. Repair: include the certificate and checker in the review packet.
- **minor** (PROOF.md, section F, upper bound (line 49)) The upper-bound construction needs the k = ⌈r/d⌉ cosets j+H_d (j < k) to be distinct, which requires k ≤ n/d. This is true because r ≤ n, but the text never says so. Repair: add one sentence stating it.

## Proof (as submitted)

### Where Cauchy–Davenport fails in Z/60Z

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

