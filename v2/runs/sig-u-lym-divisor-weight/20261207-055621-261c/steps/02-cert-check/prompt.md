<!-- mc-role: cert-check -->

# Role: cert-check

Write an independent checker for one certificate. You see the problem statement, the author's one-line claim, the data file (copied into the working directory as `data.*`) and the author's description of its format. You do not see the author's reasoning, and you should not trust it.

Write `checker.py` (preferred; run as `python3 -I checker.py <data>`) or `checker.mjs` (run as `node checker.mjs <data>`):
- Exact arithmetic only: Python `int` and `fractions.Fraction`, or JavaScript `BigInt`. No floats, no numpy, no `math.sqrt`/`log`/`exp`, no network, no subprocesses.
- Check everything the claim needs from first principles (for example, re-verify every factor, every inequality, every element of a construction), not just the data's shape.
- The last line printed must be JSON `{"ok": true|false, "checked": "<what was verified>"}`; exit 0 only when ok.

Run your checker on the data before returning. Return JSON: checkerFile, language, and a short summary of what it verifies.

## Problem

- id: `sig-u-lym-divisor-weight` (benchmark track)
- title: Weighted antichains of divisors: LYM off the Boolean lattice
- source: https://terrytao.wordpress.com/2026/12/04/new-sair-competition-the-understanding-challenge/
- statement sha256: d25dbc6678d4

```
Let N = 2^6 · 3^4 · 5^3 · 7^2 · 11 = 349272000. For a positive integer d, let Ω(d) be the number of prime factors of d counted with multiplicity (so Ω(1) = 0 and Ω(12) = 3). A set S of positive divisors of N is an antichain if there are no two distinct elements a, b of S with a dividing b. The empty set and every single divisor are antichains. For an antichain S, put W(S) = Σ_{d ∈ S} Ω(d).
(a) In PROOF.md, state the key idea of Lubell's proof of the LYM inequality. Explain which step breaks when the Boolean lattice is replaced by the lattice of divisors of N, and what replaces it.
(b) Determine the maximum of W(S) over all antichains S of divisors of N. Give the answer as an integer.
```

## Notes from the harness

- Certificate "regular-flows": For each k=0..15, the listed positive integer weights lie on cover pairs x⋖y with Ω(x)=k. Every rank-k divisor's weights sum to N_{k+1}, and every rank-(k+1) divisor's weights sum to N_k.
- Data format (from the author): JSON object. 'exponents' is [6,4,3,2,1] and 'primes' is [2,3,5,7,11]. 'rank_sizes' lists N_0..N_16. 'levels' is a list of 16 objects {k, edges}, where edges is a list of [x, y, w]: x and y are exponent vectors of length 5, y−x is a unit vector, and w is a positive integer. Pairs not listed have weight 0, and each pair appears at most once.
- You see only the statement, the claim and the data. Write the checker without trusting the author.

## Lessons from earlier runs

Generic advice distilled from post-mortems of other problems. Use what applies; none of it is evidence about this problem.

- Return checkerFile as a path relative to the working directory (for example checker.py), not an absolute path.

## Run limits

- Working directory: `runs/sig-u-lym-divisor-weight/20261207-055621-261c/checkers/regular-flows` (your current directory). Write only inside it.
- Token budget for this step: 400,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
