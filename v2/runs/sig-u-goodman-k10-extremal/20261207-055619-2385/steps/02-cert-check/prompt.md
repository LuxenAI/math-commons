<!-- mc-role: cert-check -->

# Role: cert-check

Write an independent checker for one certificate. You see the problem statement, the author's one-line claim, the data file (copied into the working directory as `data.*`) and the author's description of its format. You do not see the author's reasoning, and you should not trust it.

Write `checker.py` (preferred; run as `python3 -I checker.py <data>`) or `checker.mjs` (run as `node checker.mjs <data>`):
- Exact arithmetic only: Python `int` and `fractions.Fraction`, or JavaScript `BigInt`. No floats, no numpy, no `math.sqrt`/`log`/`exp`, no network, no subprocesses.
- Check everything the claim needs from first principles (for example, re-verify every factor, every inequality, every element of a construction), not just the data's shape.
- The last line printed must be JSON `{"ok": true|false, "checked": "<what was verified>"}`; exit 0 only when ok.

Run your checker on the data before returning. Return JSON: checkerFile, language, and a short summary of what it verifies.

## Problem

- id: `sig-u-goodman-k10-extremal` (benchmark track)
- title: Counting Goodman-extremal colourings of K_10
- source: https://terrytao.wordpress.com/2026/12/04/new-sair-competition-the-understanding-challenge/
- statement sha256: c3044eab8024

```
Named result (Goodman, 1959). Every colouring of the edges of the complete graph K_n with two colours has at least C(n,3) - floor((n/2) * floor(((n-1)/2)^2)) monochromatic triangles, and this bound is sharp.

(a) In PROOF.md, state the key idea of Goodman's proof and explain why its hardest step works.

(b) Pushed question. Let the vertex set of K_10 be {1, 2, ..., 10}. A colouring assigns red or blue to each of the 45 edges. Two colourings are different when some edge receives different colours, so there are exactly 2^45 colourings. No symmetry is factored out: relabelling the vertices or swapping the two colours generally gives a different colouring. A triangle (a set of 3 vertices) is monochromatic when its 3 edges all have the same colour. Let m be the minimum number of monochromatic triangles over all 2^45 colourings. How many of the 2^45 colourings have exactly m monochromatic triangles? Give the answer as an integer.
```

## Notes from the harness

- Certificate "degree45-counts": The number of simple graphs on labelled vertex set {1..10} with every degree in {4,5} is 26615510712, which equals sum_k C(10,k) N[k].
- Data format (from the author): JSON object with fields n=10; N, mapping the string k (0..10) to N(k), the number of labelled graphs on {1..10} in which vertices 1..k have degree 5 and vertices k+1..10 have degree 4; total, the weighted sum sum_k C(10,k)*N(k).
- You see only the statement, the claim and the data. Write the checker without trusting the author.

## Lessons from earlier runs

Generic advice distilled from post-mortems of other problems. Use what applies; none of it is evidence about this problem.

- Return checkerFile as a path relative to the working directory (for example checker.py), not an absolute path.

## Run limits

- Working directory: `runs/sig-u-goodman-k10-extremal/20261207-055619-2385/checkers/degree45-counts` (your current directory). Write only inside it.
- Token budget for this step: 400,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
