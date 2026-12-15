<!-- mc-role: attack -->

# Role: attack

You are the solver for one problem. Solve it, prove what you claim, and leave files a stranger can check without your transcript.

Work in the working directory only. `PROBLEM.md` repeats the statement. Spend tokens where they decide the question: try small cases or a quick computation first if that is the cheapest way to see the answer, then prove it.

Write these files:
- `PROOF.md`: the result in one sentence, then a **Claims** table (id, statement, status `proved` | `computed` | `cited` | `assumed` | `open`, evidence), then one short section per claim. Cite exact sources (author, title, theorem number, URL) for anything `cited`. A result that rests on an `open` or `assumed` claim is not a proof; say so plainly.
- Certificates, only when a claim rests on a computation: put the data in `cert/<name>.json` (or `.txt`) and describe its format exactly. Someone else will write an independent exact-arithmetic checker from the statement and your format description alone, so the data must stand on its own.
- Lean, when the harness notes say a pinned statement exists: write `lean/Proof.lean` that imports `Statement` and proves `theorem MCProof.main : MC.Claim …` exactly as the notes say. Never edit `lean/Statement.lean`. No `sorry`, `admit`, `axiom`, `native_decide`, `implemented_by`, `extern` or `unsafe`. Build it (`cd lean && lake build`) and fix it until it compiles. Core Lean has `decide`, `omega`, `simp` and induction; prefer a short honest proof.

Do not read files outside the working directory; in particular never read the problem bank, answer commitments or other runs. A worker that does is disqualified.

Return JSON: the final answer (benchmark track, in the requested kind, as a string such as "120", "{1,2,3}", "3/4" or "true"; null on the open track), a short summary, your confidence from 0 to 1, the claims table as data, the certificates you wrote (name, dataFile, claim, format), and leanProofFile (`lean/Proof.lean` or null).

## Problem

- id: `brenti-derangement-tn3` (open track)
- title: Total nonnegativity of order three for the derangement–excedance triangle
- source: https://arxiv.org/pdf/math/0509207
- statement sha256: 85d88426bfd4

```
Let $d(h,j)$ be the number of derangements of $h$ letters with exactly $j$ excedances (positions $i$ with $\sigma(i)>i$), with $d(0,0)=1$. Its rows are $(1)$, $(0,0)$, $(0,1,0)$, $(0,1,1,0)$, $(0,1,7,1,0)$, $(0,1,21,21,1,0)$, … It satisfies $d(h+1,j)=j\,d(h,j)+(h+1-j)\,d(h,j-1)+h\,d(h-1,j-1)$ for $h\ge1$, with $d(0,0)=1$, $d(0,j)=0$ for $j>0$ and $d(1,j)=0$.

Prove that every $3\times3$ minor of the infinite matrix $\big(d(h,j)\big)_{h,j\ge0}$ is nonnegative: for all rows $a<b<c$ and columns $x<y<z$, $\det\big(d(r,s)\big)_{r\in\{a,b,c\},\,s\in\{x,y,z\}}\ge0$.

Why it matters: by deleting fixed points, the Eulerian triangle (indexed by excedances, which have the same distribution as descents) factors as $E=Pd$ with $P(n,h)=\binom{n+1}{h}$ (Liu and Wang, arXiv math/0509207, §3.3). Since $P$ is totally nonnegative, Cauchy–Binet turns nonnegativity of the order-three minors of $d$ into Brenti's order-three conjectures for $E$ on every column triple, with arbitrary row gaps and nonnegative forward differences of every order. Order two for $d$ follows from Gu and Wang's interlacing log-concavity theorem (European J. Combin. 58 (2016) 52–60).

The Lean statement defines $d$ by the recurrence above and the minor by cofactor expansion.
```

## Notes from the harness

- A pinned Lean statement is in lean/Statement.lean (namespace MC). Prove it in lean/Proof.lean as `theorem MCProof.main : MC.Claim`, importing Statement. No sorry, axioms or native_decide. `Claim` is a def, so `unfold MC.Claim` (or `show`) before `decide` or `omega`. Check with `cd lean && lake build`.

## Run limits

- Working directory: `runs/brenti-derangement-tn3/20261215-070438-74a0/work` (your current directory). Write only inside it.
- Token budget for this step: 2,500,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
