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
