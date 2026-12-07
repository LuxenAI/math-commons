<!-- mc-role: cert-check -->

# Role: cert-check

Write an independent checker for one certificate. You see the problem statement, the author's one-line claim, the data file (copied into the working directory as `data.*`) and the author's description of its format. You do not see the author's reasoning, and you should not trust it.

Write `checker.py` (preferred; run as `python3 -I checker.py <data>`) or `checker.mjs` (run as `node checker.mjs <data>`):
- Exact arithmetic only: Python `int` and `fractions.Fraction`, or JavaScript `BigInt`. No floats, no numpy, no `math.sqrt`/`log`/`exp`, no network, no subprocesses.
- Check everything the claim needs from first principles (for example, re-verify every factor, every inequality, every element of a construction), not just the data's shape.
- The last line printed must be JSON `{"ok": true|false, "checked": "<what was verified>"}`; exit 0 only when ok.

Run your checker on the data before returning. Return JSON: checkerFile, language, and a short summary of what it verifies.

## Problem

- id: `sig-u-kneser-z60-deficient` (benchmark track)
- title: Where Cauchy–Davenport fails in Z/60Z
- source: https://terrytao.wordpress.com/2026/12/04/new-sair-competition-the-understanding-challenge/
- statement sha256: 55e659a85e8d

```
Work in the cyclic group Z/60Z. For subsets A, B ⊆ Z/60Z, let A + B = {a + b mod 60 : a ∈ A, b ∈ B}. For integers 1 ≤ r, s ≤ 60, define μ(r, s) = min{ |A + B| : A, B ⊆ Z/60Z, |A| = r, |B| = s }. In Z/pZ with p prime, the Cauchy–Davenport theorem says this minimum equals min(p, r + s − 1). Call an ordered pair (r, s) deficient if μ(r, s) < min(60, r + s − 1).
(a) In PROOF.md, state the key idea of the proof of Kneser's theorem, the generalisation of Cauchy–Davenport to abelian groups, and explain why its hardest step works.
(b) How many ordered pairs (r, s) with 1 ≤ r ≤ 60 and 1 ≤ s ≤ 60 are deficient? Give the answer as an integer.
```

## Notes from the harness

- Certificate "deficient-pairs": C
- Data format (from the author): JSON {N:60,count:1581,pairs:[{r,s,mu,cd_bound,d,A,B}]}; A,B are lists of distinct residues mod 60 with |A|=r,|B|=s,|A+B|=mu<cd_bound=min(60,r+s-1); unlisted pairs satisfy min_{d|60}(ceil(r/d)+ceil(s/d)-1)d = min(60,r+s-1)
- You see only the statement, the claim and the data. Write the checker without trusting the author.

## Run limits

- Working directory: `runs/sig-u-kneser-z60-deficient/20261207-055620-5df7/checkers/deficient-pairs` (your current directory). Write only inside it.
- Token budget for this step: 400,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
