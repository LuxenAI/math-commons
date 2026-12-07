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

- id: `sig-u-rsk-involution-shapes` (benchmark track)
- title: Involutions with prescribed fixed points and monotone subsequences
- source: https://terrytao.wordpress.com/2026/12/04/new-sair-competition-the-understanding-challenge/
- statement sha256: 90539b669392

```
An involution of [14] = {1, 2, …, 14} is a permutation w of [14] with w(w(i)) = i for every i. A fixed point of w is an i with w(i) = i. View w as the word w(1) w(2) … w(14). An increasing (respectively decreasing) subsequence of length k is a choice of positions i_1 < i_2 < … < i_k with w(i_1) < w(i_2) < … < w(i_k) (respectively w(i_1) > w(i_2) > … > w(i_k)). Let L(w) and D(w) be the maximum lengths of an increasing and of a decreasing subsequence of w.
(a) In PROOF.md, state the key idea behind the Robinson–Schensted correspondence and Schensted's theorem, and hence the Erdős–Szekeres theorem. Identify the hardest step that makes the correspondence apply to involutions.
(b) How many involutions w of [14] have exactly two fixed points, L(w) = 4 and D(w) = 5? Give the answer as an integer.
```

## Notes from the harness

- Certificate shapes: pass.
- You are the independent reviewer. The author will not see your reasoning before your verdict is recorded.

## Lessons from earlier runs

Generic advice distilled from post-mortems of other problems. Use what applies; none of it is evidence about this problem.

- If a claim rests on a certificate, ask for the data and the checker receipt in the packet; a claim you could not inspect is at most supported by the receipt, so say so.
- Say explicitly when the main result rests on a single cited theorem; that is a known-result citation, and the write-up should state its evidence level as cited.
- For each cited theorem, compare the printed hypotheses (thresholds, constants, ranges) with the case used; a missing small-case argument is a defect even when the conclusion is right.

## Inputs

### ANSWER.json (`ANSWER.json`, sha256 ef1122b36d42, ~453 tokens)

```
{
  "answer": "90519",
  "kind": "integer",
  "summary": "90519 involutions of [14] have exactly two fixed points, L(w) = 4 and D(w) = 5. Under RSK an involution corresponds to one standard Young tableau. Schensted's theorem gives L = λ1 and D = ℓ(λ), and Schützenberger's theorem says fixed points = number of odd columns. So the count is f^(4,4,3,2,1) + f^(4,4,2,2,2) + f^(4,3,3,3,1) = 48048 + 21450 + 21021 = 90519. A brute-force enumeration of all 2,390,480 involutions of [14] gives the same number.",
  "confidence": 0.99,
  "claims": [
    {
      "id": "C1",
      "statement": "RSK is a bijection S_n -> pairs of same-shape SYT",
      "status": "cited",
      "evidence": "Schensted 1961; Stanley EC2 Thm 7.11.5"
    },
    {
      "id": "C2",
      "statement": "lambda_1 = L(w), length(lambda) = D(w)",
      "status": "cited",
      "evidence": "Schensted, Canad. J. Math 13 (1961)"
    },
    {
      "id": "C3",
      "statement": "RSK(w^-1) = (Q,P); involutions <-> SYT",
      "status": "cited",
      "evidence": "Schützenberger 1963; EC2 Thm 7.13.1"
    },
    {
      "id": "C4",
      "statement": "fixed points of involution = number of odd columns of shape",
      "status": "cited",
      "evidence": "Schützenberger; Knuth TAOCP Vol. 3 5.1.4"
    },
    {
      "id": "C5",
      "statement": "Qualifying shapes are (4,4,3,2,1),(4,4,2,2,2),(4,3,3,3,1) with f = 48048, 21450, 21021",
      "status": "computed",
      "evidence": "shapes.py hook length formula -> cert/shapes.json"
    },
    {
      "id": "C6",
      "statement": "Count = 90519",
      "status": "computed",
      "evidence": "Sum of C5; independently confirmed by exhaustive enumeration in brute.c"
    }
  ],
  "author": "claude:claude-opus-5-5:53eb2926-bb02-4a52-a785-2e219718ecca",
  "canonical": "90519"
}
```

### PROOF.md (`PROOF.md`, sha256 564b0bb8ffc7, ~1225 tokens)

```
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
```

## Run limits

- Working directory: `runs/sig-u-rsk-involution-shapes/20261207-055622-62ea/review` (your current directory). Write only inside it.
- Token budget for this step: 800,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
