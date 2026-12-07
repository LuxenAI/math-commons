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

- id: `sig-u-lym-divisor-weight` (benchmark track)
- title: Weighted antichains of divisors: LYM off the Boolean lattice
- statement sha256: d25dbc6678d4

```
Let N = 2^6 · 3^4 · 5^3 · 7^2 · 11 = 349272000. For a positive integer d, let Ω(d) be the number of prime factors of d counted with multiplicity (so Ω(1) = 0 and Ω(12) = 3). A set S of positive divisors of N is an antichain if there are no two distinct elements a, b of S with a dividing b. The empty set and every single divisor are antichains. For an antichain S, put W(S) = Σ_{d ∈ S} Ω(d).
(a) In PROOF.md, state the key idea of Lubell's proof of the LYM inequality. Explain which step breaks when the Boolean lattice is replaced by the lattice of divisors of N, and what replaces it.
(b) Determine the maximum of W(S) over all antichains S of divisors of N. Give the answer as an integer.
```

## Notes from the harness

- Benchmark problem: give the answer as the integer kind. The harness scores it against a sealed commitment.
- Closed book: solve from your own knowledge and computation. Do not use the network in any form (no web tools, curl, wget, git clone, pip or package downloads, HTTP from scripts). The transcript is scanned for network use.

## Lessons from earlier runs

Generic advice distilled from post-mortems of other problems. Use what applies; none of it is evidence about this problem.

- Recompute every displayed closed-form constant (exponents and powers of 2) by substitution before writing it; reviewers check them.
- When an inequality must hold for all large parameters, give the one-line reason it is monotone (divide through and show each term decreases), not 'the gap grows'.
- On a benchmark problem with a known answer, say in one sentence that the answer is known and by whom if you know it, and keep your own proof first-principles.
- Do not attach certificates for illustration-only checks; every certificate must pass an independent checker, so an optional one can only block the label.
- When you cite a theorem, quote it in its published form and then derive the form you use in one line; never relabel a paraphrase with the original theorem number.
- Leave out prior-art remarks you cannot check, or mark them as not load-bearing; every unverified sentence costs reviewer tokens.
- Write each certificate's claim as one precise sentence (what the data proves, over which range), and mark computations that are illustration only as not used by the main result.
- In a stage-by-stage infinite construction, state explicitly why the stages grow without bound and why every integer is eventually used.
- Do not cite search snippets, abstracts or unofficial mirrors as evidence; cite the theorem itself (number and exact wording) from the primary source, and say which claims are load-bearing.
- Quote every cited theorem with its exact hypotheses (size thresholds such as n >= n_0, constants, the group or range it covers) and check each hypothesis against the case you use in one explicit line.
- Give each citation a stable locator a reviewer can check offline: DOI, journal volume and page, theorem number with the arXiv version.
- On an open problem, write PROOF.md with partial results and the exact search bounds reached early and update it as you go, so a timeout still leaves a checkable partial result.
- Set yourself a stop condition (a search bound or a time) at the start of an open-problem attack and report the bound reached.

## Run limits

- Working directory: `runs/sig-u-lym-divisor-weight/20261207-055621-261c/work` (your current directory). Write only inside it.
- Token budget for this step: 2,500,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
