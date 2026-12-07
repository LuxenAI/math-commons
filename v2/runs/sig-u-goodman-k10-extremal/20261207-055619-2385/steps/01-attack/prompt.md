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

- id: `sig-u-goodman-k10-extremal` (benchmark track)
- title: Counting Goodman-extremal colourings of K_10
- statement sha256: c3044eab8024

```
Named result (Goodman, 1959). Every colouring of the edges of the complete graph K_n with two colours has at least C(n,3) - floor((n/2) * floor(((n-1)/2)^2)) monochromatic triangles, and this bound is sharp.

(a) In PROOF.md, state the key idea of Goodman's proof and explain why its hardest step works.

(b) Pushed question. Let the vertex set of K_10 be {1, 2, ..., 10}. A colouring assigns red or blue to each of the 45 edges. Two colourings are different when some edge receives different colours, so there are exactly 2^45 colourings. No symmetry is factored out: relabelling the vertices or swapping the two colours generally gives a different colouring. A triangle (a set of 3 vertices) is monochromatic when its 3 edges all have the same colour. Let m be the minimum number of monochromatic triangles over all 2^45 colourings. How many of the 2^45 colourings have exactly m monochromatic triangles? Give the answer as an integer.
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

- Working directory: `runs/sig-u-goodman-k10-extremal/20261207-055619-2385/work` (your current directory). Write only inside it.
- Token budget for this step: 2,500,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
