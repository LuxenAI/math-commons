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

- id: `fc-erdos-24` (benchmark track)
- title: Erdős Problem 24 (yes/no)
- source: https://github.com/google-deepmind/formal-conjectures/blob/9097e2f90e66d2f6244209cb1c07f7120d17ec53/FormalConjectures/ErdosProblems/24.lean
- statement sha256: 78eeda313c02

```
Does every triangle-free graph on $5n$ vertices contain at most $n^5$ copies of $C_5$?
```

## Notes from the harness

- Certificate check-n1: error.
- You are the independent reviewer. The author will not see your reasoning before your verdict is recorded.

## Lessons from earlier runs

Generic advice distilled from post-mortems of other problems. Use what applies; none of it is evidence about this problem.

- If a claim rests on a certificate, ask for the data and the checker receipt in the packet; a claim you could not inspect is at most supported by the receipt, so say so.
- Say explicitly when the main result rests on a single cited theorem; that is a known-result citation, and the write-up should state its evidence level as cited.
- For each cited theorem, compare the printed hypotheses (thresholds, constants, ranges) with the case used; a missing small-case argument is a defect even when the conclusion is right.

## Inputs

### ANSWER.json (`ANSWER.json`, sha256 14c2c057f31d, ~449 tokens)

```
{
  "answer": "true",
  "kind": "boolean",
  "summary": "The answer is yes, based on a cited theorem rather than a new proof. Grzesik (JCTB 2012) and, independently, Hatami, Hladký, Král', Norine and Razborov (JCTA 2013) proved with flag algebras that every triangle-free graph on N vertices has at most (N/5)^5 five-cycles; taking N=5n gives n^5. The balanced blow-up of C5 shows the bound is sharp, and a brute-force check confirms the n=1 case.",
  "confidence": 0.97,
  "claims": [
    {
      "id": "C1",
      "statement": "Every triangle-free graph on N vertices has at most (N/5)^5 copies of C5.",
      "status": "cited",
      "evidence": "Grzesik, J. Combin. Theory Ser. B 102 (2012) 1061-1066, doi:10.1016/j.jctb.2012.04.001, arXiv:1102.0962; Hatami-Hladky-Kral-Norine-Razborov, J. Combin. Theory Ser. A 120 (2013) 722-732, doi:10.1016/j.jcta.2012.12.008, arXiv:1102.1634 (cited from memory; closed-book run)"
    },
    {
      "id": "C2",
      "statement": "With N=5n, the bound in C1 is n^5, so the answer is yes.",
      "status": "proved",
      "evidence": "substitution"
    },
    {
      "id": "C3",
      "statement": "The balanced blow-up C5[n] is triangle-free and has exactly n^5 copies of C5, so the bound is sharp.",
      "status": "proved",
      "evidence": "each closed 5-walk must step the class index +1 five times or -1 five times, so it visits each class once"
    },
    {
      "id": "C4",
      "statement": "For n=1, the maximum number of C5 copies over triangle-free graphs on 5 vertices is 1.",
      "status": "computed",
      "evidence": "cert/check_n1.py exhaustive check (illustration only), plus a hand argument via Mantel's theorem"
    }
  ],
  "author": "claude:claude-opus-5-5:c90ac632-3922-4034-b140-5c28829a6f85",
  "canonical": "true"
}
```

### PROOF.md (`PROOF.md`, sha256 bc76c161cb5a, ~942 tokens)

```
# Erdős Problem 24 — answer: **yes**

**Result.** Every triangle-free graph on $5n$ vertices contains at most $n^5$ (unlabelled) copies of $C_5$; equality is attained by the balanced blow-up of $C_5$. This is a known theorem (Grzesik 2012; independently Hatami–Hladký–Král'–Norine–Razborov 2013), proved with Razborov's flag algebras. The answer rests on a **cited** theorem. I did not re-derive the flag-algebra certificate in this run.

## Claims

| id | statement | status | evidence |
|----|-----------|--------|----------|
| C1 | For every $N$, every triangle-free graph on $N$ vertices has at most $(N/5)^5$ copies of $C_5$. | cited | Grzesik, JCTB 102 (2012) 1061–1066, main theorem; Hatami, Hladký, Král', Norine, Razborov, JCTA 120 (2013) 722–732, Theorem 1 |
| C2 | Taking $N=5n$ in C1 gives at most $n^5$ copies, so the answer is yes. | proved | substitution (below) |
| C3 | The bound is sharp: the balanced blow-up $C_5[n]$ is triangle-free and has exactly $n^5$ copies of $C_5$. | proved | short argument below |
| C4 | Sanity check for $n=1$: the maximum over all triangle-free graphs on 5 labelled vertices is 1. | computed | `cert/check_n1.py`, output `cert/check_n1.txt` (illustration only; the main result does not use it) |

## C1 (cited)

- A. Grzesik, "On the maximum number of five-cycles in a triangle-free graph", *J. Combin. Theory Ser. B* 102 (2012), no. 5, 1061–1066, doi:10.1016/j.jctb.2012.04.001 (arXiv:1102.0962). Main theorem: every triangle-free graph on $n$ vertices contains at most $(n/5)^5$ cycles of length five. For $n$ divisible by 5, the balanced blow-up of $C_5$ is the only graph attaining the bound.
- H. Hatami, J. Hladký, D. Král', S. Norine, A. Razborov, "On the number of pentagons in triangle-free graphs", *J. Combin. Theory Ser. A* 120 (2013), no. 3, 722–732, doi:10.1016/j.jcta.2012.12.008 (arXiv:1102.1634). This is an independent proof of the same bound, which resolves the conjecture of Erdős (1984) stated here.

Hypothesis check: both theorems hold for every finite simple triangle-free graph on $N$ vertices, with no lower threshold on $N$. Our graph has $N=5n$ vertices and is triangle-free, so the theorems apply.

These citations are from memory; this was a closed-book run with no network access. The DOIs and arXiv numbers should be checked by the reader.

## C2

Substituting $N=5n$ gives $(5n/5)^5=n^5$.

## C3

Replace each vertex $i\in\mathbb Z_5$ of $C_5$ by an independent set $V_i$ of size $n$. Join every vertex of $V_i$ to every vertex of $V_{i\pm1}$.
- **No triangles.** A triangle would need three vertex classes that are pairwise adjacent in $C_5$, and $C_5$ has no triangle.
- **Each 5-cycle uses all five classes once.** Every edge moves between consecutive classes, so a closed walk of length 5 changes the class index by a total of $\pm1$ five times. That total must be $\equiv 0 \pmod 5$, so all five steps go the same way. Hence the cycle visits $V_0,\dots,V_4$ once each in cyclic order.
- **Count.** Every choice of $v_i\in V_i$ gives a 5-cycle, and different choices give different cycles. That makes exactly $n^5$ copies.

## C4

The script `cert/check_n1.py` goes through all $2^{10}$ graphs on vertex set $\{0,\dots,4\}$. It discards those containing a triangle, and for each remaining graph counts the distinct 5-cycles (as edge sets; $K_5$ has 12 of them). The maximum is 1, which matches $n^5=1$. This check is an illustration only; the main result does not use it.

There is also a hand argument for $n=1$. Two distinct 5-cycles on 5 vertices together have at least 6 edges. A triangle-free graph on 5 vertices has at most $\lfloor 25/4\rfloor = 6$ edges (Mantel). With exactly 6 edges it is $K_{2,3}$, which is bipartite and so contains no 5-cycle.
```

## Run limits

- Working directory: `runs/fc-erdos-24/20261207-052942-0e4d/review` (your current directory). Write only inside it.
- Token budget for this step: 800,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
