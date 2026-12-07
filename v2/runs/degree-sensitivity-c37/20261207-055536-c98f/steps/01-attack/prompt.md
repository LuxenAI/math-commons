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

- id: `degree-sensitivity-c37` (open track)
- title: Beat the Kushilevitz exponent log_3 6 for sensitivity versus degree
- source: https://github.com/teorth/optimizationproblems/blob/main/constants/37a.md
- statement sha256: e482d610f052

```
For a Boolean function $f:\{0,1\}^n\to\{0,1\}$ let $s(f)$ be its (maximum) sensitivity and $\deg(f)$ the degree of its unique multilinear real polynomial. The degree-sensitivity exponent is $C_{37}=\sup \log s(f)/\log \deg(f)$ over all $n\ge 2$ and all $f$ with $\deg(f)>1$. The Kushilevitz function on 6 bits ($s=6$, $\deg=3$) gives $C_{37}\ge\log_3 6\approx 1.63093$, and $C_{37}\le 2$. Question: is $C_{37}>\log_3 6$? Equivalently (by translating a sensitive input to 0, complementing, fixing insensitive coordinates, and composing), find an integer $d\ge 2$ and a multilinear polynomial $P$ on $n$ variables with $\deg P\le d$, $P(\{0,1\}^n)\subseteq\{0,1\}$, $P(0)=0$ and $P(e_i)=1$ for every $i\le n$, where $n>d^{\log_3 6}$ (for example $n\ge 24$ at $d=7$, $n\ge 30$ at $d=8$, $n\ge 37$ at $d=9$). A partial result is an exhaustively checked non-existence statement for a named symmetric family (for example all $M_{24}$-, $PSL(2,23)$- or $PGL(2,23)$-invariant functions on 24 points at $d=7$), with its exact search space stated.
```

## Lessons from earlier runs

Generic advice distilled from post-mortems of other problems. Use what applies; none of it is evidence about this problem.

- On an open problem, write PROOF.md with partial results and the exact search bounds reached early and update it as you go, so a timeout still leaves a checkable partial result.
- Set yourself a stop condition (a search bound or a time) at the start of an open-problem attack and report the bound reached.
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

## Run limits

- Working directory: `runs/degree-sensitivity-c37/20261207-055536-c98f/work` (your current directory). Write only inside it.
- Token budget for this step: 2,500,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
