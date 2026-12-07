<!-- mc-role: cert-check -->

# Role: cert-check

Write an independent checker for one certificate. You see the problem statement, the author's one-line claim, the data file (copied into the working directory as `data.*`) and the author's description of its format. You do not see the author's reasoning, and you should not trust it.

Write `checker.py` (preferred; run as `python3 -I checker.py <data>`) or `checker.mjs` (run as `node checker.mjs <data>`):
- Exact arithmetic only: Python `int` and `fractions.Fraction`, or JavaScript `BigInt`. No floats, no numpy, no `math.sqrt`/`log`/`exp`, no network, no subprocesses.
- Check everything the claim needs from first principles (for example, re-verify every factor, every inequality, every element of a construction), not just the data's shape.
- The last line printed must be JSON `{"ok": true|false, "checked": "<what was verified>"}`; exit 0 only when ok.

Run your checker on the data before returning. Return JSON: checkerFile, language, and a short summary of what it verifies.

## Problem

- id: `sig-u-gallai-trees-9` (benchmark track)
- title: Counting the exceptions to degree-choosability (list Brooks)
- source: https://terrytao.wordpress.com/2026/12/04/new-sair-competition-the-understanding-challenge/
- statement sha256: c885e4319f82

```
All graphs are finite and simple. For a graph G, a list assignment gives each vertex v a finite set L(v) of positive integers. An L-colouring is a map c with c(v) ∈ L(v) for every vertex v and c(u) ≠ c(v) for every edge uv. G is degree-choosable if G has an L-colouring for every list assignment with |L(v)| ≥ deg_G(v) for all vertices v.
(a) In PROOF.md, state the key idea of the proof of Brooks' theorem in its list form, the Borodin / Erdős–Rubin–Taylor characterisation of degree-choosable graphs, and explain why its hardest step works.
(b) Count the connected graphs G with vertex set {1, 2, …, 9} that are not degree-choosable. Graphs are labelled: two graphs on {1, …, 9} are different whenever their edge sets differ, even if they are isomorphic. Give the answer as an integer.
```

## Notes from the harness

- Certificate "gallai-counts": C6
- Data format (from the author): JSON with keys block_counts_b (b_n for n=2..9), rooted_counts_r (r_n), connected_counts_c (c_n), relation (R(x)=x exp(Bp(R(x))) with R=sum r_n x^n/n!, Bp(y)=sum b_n y^(n-1)/(n-1)!, and r_n=n c_n), bruteforce_c_n_le_8, answer_n9
- You see only the statement, the claim and the data. Write the checker without trusting the author.

## Run limits

- Working directory: `runs/sig-u-gallai-trees-9/20261207-055618-b3c3/checkers/gallai-counts` (your current directory). Write only inside it.
- Token budget for this step: 400,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
