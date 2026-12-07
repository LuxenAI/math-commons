<!-- mc-role: cert-check -->

# Role: cert-check

Write an independent checker for one certificate. You see the problem statement, the author's one-line claim, the data file (copied into the working directory as `data.*`) and the author's description of its format. You do not see the author's reasoning, and you should not trust it.

Write `checker.py` (preferred; run as `python3 -I checker.py <data>`) or `checker.mjs` (run as `node checker.mjs <data>`):
- Exact arithmetic only: Python `int` and `fractions.Fraction`, or JavaScript `BigInt`. No floats, no numpy, no `math.sqrt`/`log`/`exp`, no network, no subprocesses.
- Check everything the claim needs from first principles (for example, re-verify every factor, every inequality, every element of a construction), not just the data's shape.
- The last line printed must be JSON `{"ok": true|false, "checked": "<what was verified>"}`; exit 0 only when ok.

Run your checker on the data before returning. Return JSON: checkerFile, language, and a short summary of what it verifies.

## Problem

- id: `sig-u-discrete-chebyshev-6-14` (benchmark track)
- title: Chebyshev's extremal growth on an integer grid
- source: https://terrytao.wordpress.com/2026/12/04/new-sair-competition-the-understanding-challenge/
- statement sha256: db1a3b51ef60

```
Named result (Chebyshev, 1854). If P is a real polynomial of degree at most n with |P(x)| <= 1 for all x in [-1, 1], then |P(x)| <= |T_n(x)| for every real x with |x| >= 1, where T_n is the Chebyshev polynomial defined by T_n(cos t) = cos(nt).

(a) In PROOF.md, state the key idea of the proof and explain why its hardest step works.

(b) Pushed question. Let S be the set of all polynomials P with real coefficients and degree at most 6 such that |P(k)| <= 1 for each of the 15 integers k = 0, 1, 2, ..., 14. Nothing is required of P at non-integer points. Determine the maximum value of P(15) over all P in S (this maximum exists). Give the answer as a reduced fraction p/q.
```

## Notes from the harness

- Certificate "extremal": For every real polynomial P of degree <=6 with |P(k)|<=1 for k=0..14, P(15) <= 90421/7371, with equality for the polynomial Q given in the file.
- Data format (from the author): JSON object; all numbers are strings 'p/q' or integers. nodes: [0,1,4,7,10,13,14]. dual_weights: w_j=l_j(15) in node order; check sum_j w_j*x_j^e = 15^e for e=0..6 and sum|w_j| = answer. P_coefficients_ascending: a_0..a_6 of Q. P_values_at_0_to_15: Q(0)..Q(15); check they match the coefficients, |Q(k)|<=1 for k<=14, and Q(15)=answer.
- You see only the statement, the claim and the data. Write the checker without trusting the author.

## Lessons from earlier runs

Generic advice distilled from post-mortems of other problems. Use what applies; none of it is evidence about this problem.

- Return checkerFile as a path relative to the working directory (for example checker.py), not an absolute path.

## Run limits

- Working directory: `runs/sig-u-discrete-chebyshev-6-14/20261207-055617-9218/checkers/extremal` (your current directory). Write only inside it.
- Token budget for this step: 400,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
