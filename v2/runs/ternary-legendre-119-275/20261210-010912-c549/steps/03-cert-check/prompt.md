<!-- mc-role: cert-check -->

# Role: cert-check

Write an independent checker for one certificate. You see the problem statement, the author's one-line claim, the data file (copied into the working directory as `data.*`) and the author's description of its format. You do not see the author's reasoning, and you should not trust it.

Write `checker.py` (preferred; run as `python3 -I checker.py <data>`) or `checker.mjs` (run as `node checker.mjs <data>`):
- Exact arithmetic only: Python `int` and `fractions.Fraction`, or JavaScript `BigInt`. No floats, no numpy, no `math.sqrt`/`log`/`exp`, no network, no subprocesses.
- The harness lints the source before running it. A `float(` or `complex(` call or a float literal anywhere in the file, self-tests included, fails the certificate unrun; build negative tests from strings or Fractions.
- Check everything the claim needs from first principles (for example, re-verify every factor, every inequality, every element of a construction), not just the data's shape.
- The last line printed must be JSON `{"ok": true|false, "checked": "<what was verified>"}`; exit 0 only when ok.

Run your checker on the data before returning. Return JSON: checkerFile, language, and a short summary of what it verifies.

## Problem

- id: `ternary-legendre-119-275` (open track)
- title: Ternary Legendre pairs at lengths 119 and 275
- source: https://arxiv.org/pdf/2611.31067v1#page=13
- statement sha256: f5e5830a12cc

```
For each of n = 119 and 275, do there exist two length-n words a,b over {0,1,2} such that for every s = 1,...,n-1, the sum over j modulo n of (omega^(a_j - a_(j+s)) + omega^(b_j - b_(j+s))) is -2, where omega is a primitive cube root of unity? Give exact certificates at both lengths or prove a negative for a missing length. This is the two-length subproblem of Conjecture 10. A full answer here concerns these two lengths only.
```

## Notes from the harness

- Certificate "pairs": For n=119 and n=275, the two supplied words at that length consist of n ternary digits each. For every shift 1 through n-1, their combined exponent difference counts in residue order 0,1,2 are (78,80,80) and (182,184,184), respectively.
[C1] For n=119 and n=275, the two supplied words at that length consist of n ternary digits each. For every shift 1 through n-1, their combined exponent difference counts in residue order 0,1,2 are (78,80,80) and (182,184,184), respectively.
- Data format (from the author): UTF-8 JSON object with exactly the keys 119 and 275 as strings. Each value is an array of two digit strings in order a,b. Index from 0. For s nonzero count digit[j] minus digit[(j+s) mod n] modulo 3 across both words.
- You see only the statement, the claim and the data. Write the checker without trusting the author.

## Run limits
- Working directory: `checkers/pairs` (your current directory). Write only inside it.
- Token budget for this step: 400,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
