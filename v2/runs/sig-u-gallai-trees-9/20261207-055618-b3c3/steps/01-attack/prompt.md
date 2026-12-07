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

- id: `sig-u-gallai-trees-9` (benchmark track)
- title: Counting the exceptions to degree-choosability (list Brooks)
- statement sha256: c885e4319f82

```
All graphs are finite and simple. For a graph G, a list assignment gives each vertex v a finite set L(v) of positive integers. An L-colouring is a map c with c(v) ∈ L(v) for every vertex v and c(u) ≠ c(v) for every edge uv. G is degree-choosable if G has an L-colouring for every list assignment with |L(v)| ≥ deg_G(v) for all vertices v.
(a) In PROOF.md, state the key idea of the proof of Brooks' theorem in its list form, the Borodin / Erdős–Rubin–Taylor characterisation of degree-choosable graphs, and explain why its hardest step works.
(b) Count the connected graphs G with vertex set {1, 2, …, 9} that are not degree-choosable. Graphs are labelled: two graphs on {1, …, 9} are different whenever their edge sets differ, even if they are isomorphic. Give the answer as an integer.
```

## Notes from the harness

- Benchmark problem: give the answer as the integer kind. The harness scores it against a sealed commitment.
- Closed book: solve from your own knowledge and computation. Do not use the network in any form (no web tools, curl, wget, git clone, pip or package downloads, HTTP from scripts). The transcript is scanned for network use.

## Run limits

- Working directory: `runs/sig-u-gallai-trees-9/20261207-055618-b3c3/work` (your current directory). Write only inside it.
- Token budget for this step: 2,500,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
