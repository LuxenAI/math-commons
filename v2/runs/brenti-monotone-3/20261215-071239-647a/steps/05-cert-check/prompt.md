<!-- mc-role: cert-check -->

# Role: cert-check

Write an independent checker for one certificate. You see the problem statement, the author's one-line claim, the data file (copied into the working directory as `data.*`) and the author's description of its format. You do not see the author's reasoning, and you should not trust it.

Write `checker.py` (preferred; run as `python3 -I checker.py <data>`) or `checker.mjs` (run as `node checker.mjs <data>`):
- Exact arithmetic only: Python `int` and `fractions.Fraction`, or JavaScript `BigInt`. No floats, no numpy, no `math.sqrt`/`log`/`exp`, no network, no subprocesses.
- Check everything the claim needs from first principles (for example, re-verify every factor, every inequality, every element of a construction), not just the data's shape.
- The last line printed must be JSON `{"ok": true|false, "checked": "<what was verified>"}`; exit 0 only when ok.

Run your checker on the data before returning. Return JSON: checkerFile, language, and a short summary of what it verifies.

## Problem

- id: `brenti-monotone-3` (open track)
- title: Brenti's monotonicity conjecture for solid Eulerian minors of size three
- source: https://www.samuelfhopkins.com/OPAC/files/proceedings/brenti.pdf#page=10
- statement sha256: 69d4ac9c32fe

```
Let $E(n,k)$ be the Eulerian number counting permutations of $n+1$ letters with exactly $k$ descents, so the Eulerian triangle has rows $(1)$, $(1,1)$, $(1,4,1)$, $(1,11,11,1)$, … and $E(n,k)=0$ for $k>n$. It satisfies $E(0,0)=1$ and $E(n,k)=(k+1)E(n-1,k)+(n-k+1)E(n-1,k-1)$ for $n\ge1$.

For $n,c\ge0$ let $S(n,c)=\det\big(E(n+i,c+j)\big)_{0\le i,j\le 2}$, the solid $3\times3$ minor on rows $n,n+1,n+2$ and columns $c,c+1,c+2$. Brenti's Conjecture 2.13 at size three asserts $S(n,c)\le S(n+1,c)$ for every $n,c\ge0$. Prove it.

The Lean statement defines $E$ by the descent recurrence above and $S$ by cofactor expansion.
```

## Notes from the harness

- Certificate "bspline-V": C6
- Data format (from the author): JSON object. "theta":"1/6". "bspline_pieces_local": for q in 3..6 and a in 0..q-1, the coefficients (low to high) of u ↦ M_q(a+u), as 'p/q' strings. "cells": 56 entries, one per a=(a0≤a1≤a2) in {0..5}^3, each with "cell" a; "divisors" = all pairs [i,j], i<j, with a_i=a_j; "zero" (true iff V_a≡0); "degrees" [d0,d1,d2] of Q_a = V_a / ∏(u_j−u_i); "boxes" = list of {"box":[[lo,hi]x3], "min_bernstein"} with rationals as 'p/q'. Here V_a(u)=det[M_{4+i}(a_k+u_k)] − (1/6)det[(a_k+u_k)M_{3+i}(a_k+u_k)/(3+i)]. A checker verifies: exact divisibility; that the boxes tile [0,1]^3; and, after substituting u_k=lo_k+(hi_k−lo_k)v_k and expanding Q_a=Σc_I v^I, that the Bernstein coefficients b_J = Σ_{I≤J} c_I ∏_k C(J_k,I_k)/C(d_k,I_k) have min = min_bernstein ≥ 0. Full description in PROOF.md §C6.
- You see only the statement, the claim and the data. Write the checker without trusting the author.

## Run limits

- Working directory: `runs/brenti-monotone-3/20261215-071239-647a/checkers/bspline-V` (your current directory). Write only inside it.
- Token budget for this step: 400,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
