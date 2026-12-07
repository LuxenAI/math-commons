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

- id: `sig-u-goodman-k10-extremal` (benchmark track)
- title: Counting Goodman-extremal colourings of K_10
- source: https://terrytao.wordpress.com/2026/12/04/new-sair-competition-the-understanding-challenge/
- statement sha256: c3044eab8024

```
Named result (Goodman, 1959). Every colouring of the edges of the complete graph K_n with two colours has at least C(n,3) - floor((n/2) * floor(((n-1)/2)^2)) monochromatic triangles, and this bound is sharp.

(a) In PROOF.md, state the key idea of Goodman's proof and explain why its hardest step works.

(b) Pushed question. Let the vertex set of K_10 be {1, 2, ..., 10}. A colouring assigns red or blue to each of the 45 edges. Two colourings are different when some edge receives different colours, so there are exactly 2^45 colourings. No symmetry is factored out: relabelling the vertices or swapping the two colours generally gives a different colouring. A triangle (a set of 3 vertices) is monochromatic when its 3 edges all have the same colour. Let m be the minimum number of monochromatic triangles over all 2^45 colourings. How many of the 2^45 colourings have exactly m monochromatic triangles? Give the answer as an integer.
```

## Notes from the harness

- Certificate degree45-counts: lint-fail.
- You are the independent reviewer. The author will not see your reasoning before your verdict is recorded.

## Lessons from earlier runs

Generic advice distilled from post-mortems of other problems. Use what applies; none of it is evidence about this problem.

- When a count rests on cited bijections, recompute the final number independently and check each cited theorem's exact hypotheses (e.g. which statistic maps to rows versus columns) rather than re-proving the theorems.
- If a claim rests on a certificate, ask for the data and the checker receipt in the packet; a claim you could not inspect is at most supported by the receipt, so say so.
- Say explicitly when the main result rests on a single cited theorem; that is a known-result citation, and the write-up should state its evidence level as cited.
- For each cited theorem, compare the printed hypotheses (thresholds, constants, ranges) with the case used; a missing small-case argument is a defect even when the conclusion is right.

## Inputs

### ANSWER.json (`ANSWER.json`, sha256 1398d43ecb87, ~450 tokens)

```
{
  "answer": "26615510712",
  "kind": "integer",
  "summary": "I used Goodman's identity: #mono = C(n,3) − ½ Σ r_v b_v. Every non-monochromatic triangle contains exactly two bichromatic angles. For K_10 this gives m = 20, attained exactly when every vertex has red degree 4 or 5. So the answer is the number of labelled graphs on 10 vertices with all degrees in {4,5}. Two independent exact computations, a vertex recursion and an edge-by-edge DP, both give 26,615,510,712. A brute-force check for n = 4, 5, 6 agrees with the reduction.",
  "confidence": 0.97,
  "claims": [
    {
      "id": "C1",
      "statement": "Goodman identity: #mono triangles = C(n,3) - (1/2) sum_v r_v b_v",
      "status": "proved",
      "evidence": "Each non-monochromatic triangle has exactly two bichromatic angles; each angle lies in exactly one triangle (PROOF.md §C1)"
    },
    {
      "id": "C2",
      "statement": "For n=10, m=20 and equality holds iff every red degree is in {4,5}",
      "status": "proved",
      "evidence": "r_v b_v <= 20 with equality iff {r_v,b_v}={4,5}; attained by the circulant C10(1,2) (PROOF.md §C2)"
    },
    {
      "id": "C3",
      "statement": "The answer equals the number of labelled graphs on {1..10} with all degrees in {4,5}",
      "status": "proved",
      "evidence": "Bijection between colourings and red-edge graphs (PROOF.md §C3)"
    },
    {
      "id": "C4",
      "statement": "That number is 26,615,510,712",
      "status": "computed",
      "evidence": "Two independent exact methods in scripts/count.py agree; per-k counts are in cert/degree45_counts.json; N(0)=66462606 is the count of labelled 4-regular graphs on 10 vertices"
    }
  ],
  "author": "claude:claude-opus-5-5:963761fa-a0ce-4843-b7d3-d397b72b8b43",
  "canonical": "26615510712"
}
```

### PROOF.md (`PROOF.md`, sha256 32b6ab4488d8, ~1449 tokens)

```
# Goodman-extremal colourings of K_10

**Result.** The minimum number of monochromatic triangles in a red/blue colouring of K_10 is m = 20, and exactly **26,615,510,712** of the 2^45 colourings attain it. These are exactly the colourings in which every vertex has red degree 4 or 5.

## Claims

| id | statement | status | evidence |
|----|-----------|--------|----------|
| C1 | (Goodman identity) For any 2-colouring of K_n with red degree r_v and blue degree b_v = n-1-r_v at vertex v, #mono triangles = C(n,3) − ½ Σ_v r_v b_v. | proved | Double count, §C1 |
| C2 | For n = 10: m = 20, and a colouring has exactly 20 monochromatic triangles iff r_v ∈ {4,5} for every v. | proved | §C2 (uses C1) |
| C3 | Colourings correspond bijectively to labelled simple graphs on {1..10} (the red edges), so the answer is the number of labelled graphs on 10 vertices with all degrees in {4,5}. | proved | §C3 |
| C4 | That number is 26,615,510,712. | computed | `cert/degree45_counts.json`; two independent programs in `scripts/count.py`, §C4 |

Every claim is `proved` or `computed`, and nothing rests on an `open` or `assumed` claim. The answer was found by computation. I do not know of a published value for this count, so I make no prior-art claim about it.

## (a) Key idea of Goodman's proof, and why the hardest step works

**Key idea.** Don't count monochromatic triangles directly. Count the non-monochromatic ones locally, through *bichromatic angles*. An angle is a pair of edges sharing a vertex v, and it is bichromatic when the two edges have different colours. The number of bichromatic angles at v is r_v·b_v, which depends only on v's red degree.

**The hardest step** is turning that local count into a global one. Every non-monochromatic triangle contains **exactly two** bichromatic angles, and every monochromatic triangle contains none. Here is why. A non-monochromatic triangle has colour pattern 2+1: two edges of one colour and one "odd" edge of the other. The vertex opposite the odd edge sees two edges of the same colour, so its angle is monochromatic. Each of the other two vertices meets the odd edge and one of the majority edges, so its angle is bichromatic. Every angle lies in exactly one triangle (the two edges vw and vu determine the triangle {v,u,w}). So Σ_v r_v b_v = 2·(#non-monochromatic triangles). The constant 2 is the same for every non-monochromatic triangle, and this is what makes the count exact rather than just a bound.

### C1
By the double count above, #non-mono = ½ Σ_v r_v b_v, so #mono = C(n,3) − ½ Σ_v r_v b_v. Since r_v + b_v = n−1, AM–GM over integers gives r_v b_v ≤ ⌊(n−1)/2⌋·⌈(n−1)/2⌉ = ⌊((n−1)/2)^2⌋. So #mono ≥ C(n,3) − ⌊(n/2)·⌊((n−1)/2)^2⌋⌋. The outer floor is valid because #mono is an integer.

### C2
For n = 10 we have r_v + b_v = 9, so r_v b_v ≤ 20, with equality iff {r_v, b_v} = {4,5}. Then #mono ≥ 120 − ½·10·20 = 20, which matches the stated formula: C(10,3) = 120 and ⌊5·⌊81/4⌋⌋ = 5·20 = 100. The bound is attained, for example, by colouring red the edges of the 4-regular circulant graph on Z_10 with connection set {±1, ±2}. Hence m = 20. Also #mono = 20 iff Σ_v r_v b_v = 200 = 10·20. Each term is at most 20, so this happens iff every term equals 20, that is, iff r_v ∈ {4,5} for all v.

### C3
A colouring is determined by its set of red edges, which is an arbitrary simple graph on the labelled vertex set {1,…,10}. The red degree r_v is that graph's degree at v. No symmetry is factored out. By C2, the answer is the number of labelled graphs on {1..10} with all degrees in {4,5}.

### C4
The degree sum is even, so the number k of degree-5 vertices is even. Let N(k) be the number of labelled graphs in which vertices 1..k have degree 5 and the rest have degree 4. By relabelling, the answer is Σ_k C(10,k)·N(k).

| k | N(k) |
|---|------|
| 0, 10 | 66,462,606 |
| 2, 8 | 55,843,830 |
| 4, 6 | 51,087,240 |
| odd | 0 |

Total = 2·66,462,606 + 2·45·55,843,830 + 2·210·51,087,240 = 132,925,212 + 5,025,944,700 + 21,456,640,800 = **26,615,510,712**.

Consistency checks:
- N(k) = N(10−k), because complementing a graph maps degree 4 to degree 5.
- N(0) = 66,462,606 is the number of labelled 4-regular graphs on 10 vertices.

The count was computed by two independent exact-integer methods in `scripts/count.py`, and both give 26,615,510,712:
- **(A)** Recursion on vertex 1. Choose its neighbour set among the remaining vertices to exhaust its residual degree, then recurse on the residual-degree multiset (memoised).
- **(B)** Edge-by-edge dynamic programming over the full labelled degree vector, in lexicographic edge order. Once all edges at vertex i have been decided, states where deg(i) ∉ {4,5} are discarded, and degrees are capped at 5.

The reduction C1–C3 was also checked against brute force over all 2^C(n,2) colourings for n = 4, 5, 6 (`scripts/brute_small.py`). For these n the number of minimum colourings equals the number of graphs with all degrees in {⌊(n−1)/2⌋, ⌈(n−1)/2⌉}: 18, 12 and 1760. The script also prints n = 3 and 7. There the outer floor is active and the reduction does not apply, but n = 10 is not such a case.

**Certificate `cert/degree45_counts.json`.** This is a JSON object with these fields:
- `n` = 10.
- `N`: maps the string "k" (k = 0..10) to N(k), the number of simple graphs on the labelled vertex set {1,…,10} in which vertices 1..k have degree exactly 5 and vertices k+1..10 have degree exactly 4.
- `total` = Σ_{k=0}^{10} C(10,k)·N(k), the number of labelled graphs on 10 vertices with every degree in {4,5}. This equals the answer.

To check it, recompute each N(k), for example by either method above, and the weighted sum, all in exact integer arithmetic.
```

## Run limits

- Working directory: `runs/sig-u-goodman-k10-extremal/20261207-055619-2385/review` (your current directory). Write only inside it.
- Token budget for this step: 800,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
