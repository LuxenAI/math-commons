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

- id: `abundancy-3` (benchmark track)
- title: Smallest n with divisor sum at least 3n
- source: https://oeis.org/A023199
- statement sha256: dd580b07c9a0

```
Let sigma(n) be the sum of the positive divisors of n. Find the smallest positive integer n with sigma(n) >= 3n, and prove that no smaller positive integer has this property.
```

## Notes from the harness

- Benchmark problem: give the answer as the integer kind. The harness scores it against a sealed commitment.
- A pinned Lean statement is in lean/Statement.lean (namespace MC). Prove it in lean/Proof.lean as `theorem MCProof.main : MC.Claim (<your answer> : Nat)`, importing Statement. No sorry, axioms or native_decide. `Claim` is a def, so `unfold MC.Claim` (or `show`) before `decide` or `omega`. Check with `cd lean && lake build`.

## Run limits

- Working directory: `runs/abundancy-3/20261130-042525-7802/work` (your current directory). Write only inside it.
- Token budget for this step: 2,500,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
