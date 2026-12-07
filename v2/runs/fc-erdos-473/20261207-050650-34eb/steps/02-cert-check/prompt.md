<!-- mc-role: cert-check -->

# Role: cert-check

Write an independent checker for one certificate. You see the problem statement, the author's one-line claim, the data file (copied into the working directory as `data.*`) and the author's description of its format. You do not see the author's reasoning, and you should not trust it.

Write `checker.py` (preferred; run as `python3 -I checker.py <data>`) or `checker.mjs` (run as `node checker.mjs <data>`):
- Exact arithmetic only: Python `int` and `fractions.Fraction`, or JavaScript `BigInt`. No floats, no numpy, no `math.sqrt`/`log`/`exp`, no network, no subprocesses.
- Check everything the claim needs from first principles (for example, re-verify every factor, every inequality, every element of a construction), not just the data's shape.
- The last line printed must be JSON `{"ok": true|false, "checked": "<what was verified>"}`; exit 0 only when ok.

Run your checker on the data before returning. Return JSON: checkerFile, language, and a short summary of what it verifies.

## Problem

- id: `fc-erdos-473` (benchmark track)
- title: Erdős Problem 473 (yes/no)
- source: https://github.com/google-deepmind/formal-conjectures/blob/9097e2f90e66d2f6244209cb1c07f7120d17ec53/FormalConjectures/ErdosProblems/473.lean
- statement sha256: a3e522efc1b1

```
Is there a permutation $a_1, a_2, \ldots$ of the positive integers such that $a_k + a_{k+1}$ is
always prime?
```

## Notes from the harness

- Certificate "prefix": P
- Data format (from the author): JSON object {"sequence": [a_1,...,a_n]} with n=4586 positive integers (max 75699). Check that the entries are distinct, that a_k+a_{k+1} is prime for all k<n, and that every integer 1..2000 occurs.
- You see only the statement, the claim and the data. Write the checker without trusting the author.

## Run limits

- Working directory: `runs/fc-erdos-473/20261207-050650-34eb/checkers/prefix` (your current directory). Write only inside it.
- Token budget for this step: 400,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
