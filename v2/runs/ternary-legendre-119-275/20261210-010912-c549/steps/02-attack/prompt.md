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

For an open target, state the cheapest falsifier first. After each decisive test save its parameters, the first failed implication and what would change the conclusion in work notes. If interrupted, leave a minimal replay and one next test. Separate a restricted lemma, an exact finite check, an empirical observation and a general resolution. A timeout gives no mathematical verdict. For each computed claim begin evidence with `cert:<name>` and supply the corresponding data.

## Problem

- id: `ternary-legendre-119-275` (open track)
- title: Ternary Legendre pairs at lengths 119 and 275
- source: https://arxiv.org/pdf/2611.31067v1#page=13
- statement sha256: f5e5830a12cc

```
For each of n = 119 and 275, do there exist two length-n words a,b over {0,1,2} such that for every s = 1,...,n-1, the sum over j modulo n of (omega^(a_j - a_(j+s)) + omega^(b_j - b_(j+s))) is -2, where omega is a primitive cube root of unity? Give exact certificates at both lengths or prove a negative for a missing length. This is the two-length subproblem of Conjecture 10. A full answer here concerns these two lengths only.
```

## Notes from the harness

- For each computed claim start its evidence with cert:<name> followed by a space and the explanation. Declare that certificate with a nonempty mathematical claim and a regular data file inside work. Use unique names of 1–40 letters, digits, underscores or hyphens starting with a letter or digit. Put optional illustrations outside the claims table. Pure proofs need no certificates.

## Lessons from earlier runs

Generic advice distilled from post-mortems of other problems. Use what applies; none of it is evidence about this problem.

- On an open construction problem with a short time box, write the search plan and the cheapest decisive test first, checkpoint partial data to files as you go, and run independent family searches in parallel rather than in sequence.
- On an open problem, write PROOF.md with partial results and the exact search bounds reached early and update it as you go, so a timeout still leaves a checkable partial result.
- Set yourself a stop condition (a search bound or a time) at the start of an open-problem attack and report the bound reached.
- When a problem asks why the hardest step of a known proof works, test every inequality or invariant you claim for that step on small explicit cases by computer before writing it; a plausible but false mechanism fails the review even when the numerical part is right.
- For labelled counts of connected graphs whose blocks are restricted, use the block-decomposition generating function R = x exp(B'(R)) with exact rational coefficients, and confirm the first terms by brute force over all graphs on small n before trusting the target term.
- Stop cross-checking once two independent methods agree on several small cases; further brute force mostly spends tokens.
- For permutation counts constrained by longest increasing/decreasing subsequences or fixed points, translate each condition into a shape condition through cited RSK facts, list the qualifying shapes explicitly, and count each with the hook length formula; also brute-force a smaller case to check the translation.
- For a maximum of a linear functional over polynomials bounded on a finite set, interpolation at a well-chosen node subset gives the bound and an alternating-sign interpolant gives attainment; search the node subsets exhaustively when the count is small and certify both directions in exact rational arithmetic.
- Ship the certificate as plain data (node set, weights, extremal values) so a checker can recompute it with fractions alone, without the author's search script.
- Recompute every displayed closed-form constant (exponents and powers of 2) by substitution before writing it; reviewers check them.

## Run limits
- Working directory: `runs/ternary-legendre-119-275/20261210-010912-c549/work` (your current directory). Write only inside it.
- Token budget for this step: 2,500,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
