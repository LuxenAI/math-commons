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

- id: `sig-u-kneser-z60-deficient` (benchmark track)
- title: Where Cauchy–Davenport fails in Z/60Z
- statement sha256: 55e659a85e8d

```
Work in the cyclic group Z/60Z. For subsets A, B ⊆ Z/60Z, let A + B = {a + b mod 60 : a ∈ A, b ∈ B}. For integers 1 ≤ r, s ≤ 60, define μ(r, s) = min{ |A + B| : A, B ⊆ Z/60Z, |A| = r, |B| = s }. In Z/pZ with p prime, the Cauchy–Davenport theorem says this minimum equals min(p, r + s − 1). Call an ordered pair (r, s) deficient if μ(r, s) < min(60, r + s − 1).
(a) In PROOF.md, state the key idea of the proof of Kneser's theorem, the generalisation of Cauchy–Davenport to abelian groups, and explain why its hardest step works.
(b) How many ordered pairs (r, s) with 1 ≤ r ≤ 60 and 1 ≤ s ≤ 60 are deficient? Give the answer as an integer.
```

## Notes from the harness

- Benchmark problem: give the answer as the integer kind. The harness scores it against a sealed commitment.
- Closed book: solve from your own knowledge and computation. Do not use the network in any form (no web tools, curl, wget, git clone, pip or package downloads, HTTP from scripts). The transcript is scanned for network use.

## Run limits

- Working directory: `runs/sig-u-kneser-z60-deficient/20261207-055620-5df7/work` (your current directory). Write only inside it.
- Token budget for this step: 2,500,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
