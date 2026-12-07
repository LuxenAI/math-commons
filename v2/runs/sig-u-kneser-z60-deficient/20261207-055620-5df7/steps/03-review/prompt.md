<!-- mc-role: review -->

# Role: review

You are an independent referee. Another agent wrote the submission; you did not. Decide whether it proves the stated problem. Default to `fail` when a gap is real.

Procedure:
1. Restate in one sentence what the submission claims to prove, in your own words, and compare it with the problem statement. Any difference in quantifiers, ranges, hypotheses or the answer's meaning is a **blocking** defect (the field's most common failure is a correct proof of a misread statement).
2. Check each claim in the Claims table: re-derive `proved` steps, recompute small `computed` facts yourself, and check that each `cited` result says what is claimed with the hypotheses satisfied. An `open` or `assumed` claim under the main result is blocking.
3. Read the harness receipts in the notes (answer check, Lean gate, certificates). They are facts about the files; they do not replace step 2. A Lean proof that passed the gate settles the formal statement; still check that the informal write-up matches it.
4. Severity: `blocking` (the result does not follow), `major` (fixable gap), `minor` (exposition).

Work only in the working directory; it holds copies of the files under review. Do not edit them.

Return JSON: verdict `pass` or `fail`, a short summary that starts with your one-sentence restatement, the list of things you checked, and the defects.

## Problem

- id: `sig-u-kneser-z60-deficient` (benchmark track)
- title: Where Cauchy–Davenport fails in Z/60Z
- source: https://terrytao.wordpress.com/2026/12/04/new-sair-competition-the-understanding-challenge/
- statement sha256: 55e659a85e8d

```
Work in the cyclic group Z/60Z. For subsets A, B ⊆ Z/60Z, let A + B = {a + b mod 60 : a ∈ A, b ∈ B}. For integers 1 ≤ r, s ≤ 60, define μ(r, s) = min{ |A + B| : A, B ⊆ Z/60Z, |A| = r, |B| = s }. In Z/pZ with p prime, the Cauchy–Davenport theorem says this minimum equals min(p, r + s − 1). Call an ordered pair (r, s) deficient if μ(r, s) < min(60, r + s − 1).
(a) In PROOF.md, state the key idea of the proof of Kneser's theorem, the generalisation of Cauchy–Davenport to abelian groups, and explain why its hardest step works.
(b) How many ordered pairs (r, s) with 1 ≤ r ≤ 60 and 1 ≤ s ≤ 60 are deficient? Give the answer as an integer.
```

## Notes from the harness

- Certificate deficient-pairs: pass.
- You are the independent reviewer. The author will not see your reasoning before your verdict is recorded.

## Lessons from earlier runs

Generic advice distilled from post-mortems of other problems. Use what applies; none of it is evidence about this problem.

- If a claim rests on a certificate, ask for the data and the checker receipt in the packet; a claim you could not inspect is at most supported by the receipt, so say so.
- Say explicitly when the main result rests on a single cited theorem; that is a known-result citation, and the write-up should state its evidence level as cited.
- For each cited theorem, compare the printed hypotheses (thresholds, constants, ranges) with the case used; a missing small-case argument is a defect even when the conclusion is right.

## Inputs

### ANSWER.json (`ANSWER.json`, sha256 fedbefb98a41, ~340 tokens)

```
{
  "answer": "1581",
  "kind": "integer",
  "summary": "Kneser's theorem plus explicit coset-union constructions give μ(r,s) = min over d|60 of (⌈r/d⌉+⌈s/d⌉−1)d in Z/60Z. Brute-force search confirms this formula exactly for every Z/nZ with n ≤ 12. Counting the pairs (r,s) where this minimum falls below min(60, r+s−1) gives 1581, and each of those pairs comes with an explicit witness pair (A, B) in the certificate.",
  "confidence": 0.96,
  "claims": [
    {
      "id": "K",
      "statement": "Kneser: |A+B| >= |A+H|+|B+H|-|H| with H the stabilizer of A+B in a finite abelian group",
      "status": "cited",
      "evidence": "Kneser, Math. Z. 58 (1953) 459-484; Nathanson GTM 165 Thm 4.3; Tao-Vu Additive Combinatorics Thm 5.5"
    },
    {
      "id": "F",
      "statement": "mu_n(r,s) = min_{d|n} (ceil(r/d)+ceil(s/d)-1)d in Z/nZ",
      "status": "proved",
      "evidence": "Upper bound by unions of consecutive cosets; lower bound from K; brute-force verified for n<=12 in compute.py"
    },
    {
      "id": "C",
      "statement": "Exactly 1581 ordered pairs (r,s) in [1,60]^2 are deficient",
      "status": "computed",
      "evidence": "compute.py enumeration; cert/deficient_pairs.json with explicit witnesses"
    }
  ],
  "author": "claude:claude-opus-5-5:ee0fa497-c994-4f9f-a791-5d3b617472d3",
  "canonical": "1581"
}
```

### PROOF.md (`PROOF.md`, sha256 14beb0a6a42f, ~1532 tokens)

```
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
```

## Run limits

- Working directory: `runs/sig-u-kneser-z60-deficient/20261207-055620-5df7/review` (your current directory). Write only inside it.
- Token budget for this step: 800,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
