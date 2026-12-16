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

- id: `brenti-order5` (open track)
- title: Brenti's total positivity conjecture for the Eulerian triangle at order five
- source: https://www.samuelfhopkins.com/OPAC/files/proceedings/brenti.pdf#page=10
- statement sha256: 1f9c99a76268

```
Let $E(n,k)$ be the Eulerian number counting permutations of $n+1$ letters with exactly $k$ descents, so the Eulerian triangle has rows $(1)$, $(1,1)$, $(1,4,1)$, $(1,11,11,1)$, … and $E(n,k)=0$ for $k>n$. It satisfies $E(0,0)=1$ and $E(n,k)=(k+1)E(n-1,k)+(n-k+1)E(n-1,k-1)$ for $n\ge1$.

Brenti's Conjecture 2.12 asserts that the Eulerian triangle is totally nonnegative. Mao proved every minor of order at most three is nonnegative (arXiv 2608.29224, Theorem 1.1) and reported symbolic evidence for order four. Prove the order-five case: for all strictly increasing row indices $a_0<\cdots<a_4$ and strictly increasing column indices $b_0<\cdots<b_4$,
$$\det\big(E(a_i,b_j)\big)_{0\le i,j\le4}\ge0.$$

The Lean statement defines $E$ by the descent recurrence above and the determinant by Laplace expansion along the first row.
```

## Notes from the harness

- A pinned Lean statement is in lean/Statement.lean (namespace MC). Prove it in lean/Proof.lean as `theorem MCProof.main : MC.Claim`, importing Statement. No sorry, axioms or native_decide. `Claim` is a def, so `unfold MC.Claim` (or `show`) before `decide` or `omega`. Check with `cd lean && lake build`.

## Run limits

- Working directory: `runs/brenti-order5/20261215-073521-c4e1/work` (your current directory). Write only inside it.
- Token budget for this step: 2,500,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
