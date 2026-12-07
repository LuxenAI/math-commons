<!-- mc-role: cert-check -->

# Role: cert-check

Write an independent checker for one certificate. You see the problem statement, the author's one-line claim, the data file (copied into the working directory as `data.*`) and the author's description of its format. You do not see the author's reasoning, and you should not trust it.

Write `checker.py` (preferred; run as `python3 -I checker.py <data>`) or `checker.mjs` (run as `node checker.mjs <data>`):
- Exact arithmetic only: Python `int` and `fractions.Fraction`, or JavaScript `BigInt`. No floats, no numpy, no `math.sqrt`/`log`/`exp`, no network, no subprocesses.
- Check everything the claim needs from first principles (for example, re-verify every factor, every inequality, every element of a construction), not just the data's shape.
- The last line printed must be JSON `{"ok": true|false, "checked": "<what was verified>"}`; exit 0 only when ok.

Run your checker on the data before returning. Return JSON: checkerFile, language, and a short summary of what it verifies.

## Problem

- id: `sig-u-rsk-involution-shapes` (benchmark track)
- title: Involutions with prescribed fixed points and monotone subsequences
- source: https://terrytao.wordpress.com/2026/12/04/new-sair-competition-the-understanding-challenge/
- statement sha256: 90539b669392

```
An involution of [14] = {1, 2, …, 14} is a permutation w of [14] with w(w(i)) = i for every i. A fixed point of w is an i with w(i) = i. View w as the word w(1) w(2) … w(14). An increasing (respectively decreasing) subsequence of length k is a choice of positions i_1 < i_2 < … < i_k with w(i_1) < w(i_2) < … < w(i_k) (respectively w(i_1) > w(i_2) > … > w(i_k)). Let L(w) and D(w) be the maximum lengths of an increasing and of a decreasing subsequence of w.
(a) In PROOF.md, state the key idea behind the Robinson–Schensted correspondence and Schensted's theorem, and hence the Erdős–Szekeres theorem. Identify the hardest step that makes the correspondence apply to involutions.
(b) How many involutions w of [14] have exactly two fixed points, L(w) = 4 and D(w) = 5? Give the answer as an integer.
```

## Notes from the harness

- Certificate "shapes": C5/C6
- Data format (from the author): JSON {n:14, shapes:[{shape:λ, conjugate:λ', f:#SYT}], total: sum of f}; the list must equal all λ⊢14 with λ1=4, ℓ(λ)=5 and exactly two odd parts in λ'
- You see only the statement, the claim and the data. Write the checker without trusting the author.

## Run limits

- Working directory: `runs/sig-u-rsk-involution-shapes/20261207-055622-62ea/checkers/shapes` (your current directory). Write only inside it.
- Token budget for this step: 400,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
