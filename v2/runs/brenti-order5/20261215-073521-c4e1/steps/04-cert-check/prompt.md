<!-- mc-role: cert-check -->

# Role: cert-check

Write an independent checker for one certificate. You see the problem statement, the author's one-line claim, the data file (copied into the working directory as `data.*`) and the author's description of its format. You do not see the author's reasoning, and you should not trust it.

Write `checker.py` (preferred; run as `python3 -I checker.py <data>`) or `checker.mjs` (run as `node checker.mjs <data>`):
- Exact arithmetic only: Python `int` and `fractions.Fraction`, or JavaScript `BigInt`. No floats, no numpy, no `math.sqrt`/`log`/`exp`, no network, no subprocesses.
- Check everything the claim needs from first principles (for example, re-verify every factor, every inequality, every element of a construction), not just the data's shape.
- The last line printed must be JSON `{"ok": true|false, "checked": "<what was verified>"}`; exit 0 only when ok.

Run your checker on the data before returning. Return JSON: checkerFile, language, and a short summary of what it verifies.

## Problem

- id: `brenti-order5` (open track)
- title: Brenti's total positivity conjecture for the Eulerian triangle at order five
- source: https://www.samuelfhopkins.com/OPAC/files/proceedings/brenti.pdf#page=10
- statement sha256: 1f9c99a76268

```
Let $E(n,k)$ be the Eulerian number counting permutations of $n+1$ letters with exactly $k$ descents, so the Eulerian triangle has rows $(1)$, $(1,1)$, $(1,4,1)$, $(1,11,11,1)$, … and $E(n,k)=0$ for $k>n$. It satisfies $E(0,0)=1$ and $E(n,k)=(k+1)E(n-1,k)+(n-k+1)E(n-1,k-1)$ for $n\ge1$.

Brenti's Conjecture 2.12 asserts that the Eulerian triangle is totally nonnegative. Mao proved every minor of order at most three is nonnegative (arXiv 2608.29224, Theorem 1.1) and reported symbolic evidence for order four. Prove the order-five case: for all strictly increasing row indices $a_0<\cdots<a_4$ and strictly increasing column indices $b_0<\cdots<b_4$,
$$\det\big(E(a_i,b_j)\big)_{0\le i,j\le4}\ge0.$$

The Lean statement defines $E$ by the descent recurrence above and the determinant by Laplace expansion along the first row.
```

## Notes from the harness

- Certificate "contiguous-minors-N600": C4
- Data format (from the author): Lines starting with # are comments. Each data line is 'm n count hash mindigits', one per pair (m,n) with 1≤m≤5 and 0≤n≤601−m. Here D_m(n,k)=det(E(n+i,k+j))_{0≤i,j<m}, with E from the recurrence E(0,0)=1, E(n,k)=(k+1)E(n−1,k)+(n−k+1)E(n−1,k−1). count=n+1. hash: start h=0, then for k=0..n set h=(h*1000003 + (D_m(n,k) mod 1000000007)) mod 1000000007. mindigits is the minimum over k of the number of decimal digits of D_m(n,k). The claim is that every D_m(n,k) > 0.
- You see only the statement, the claim and the data. Write the checker without trusting the author.

## Run limits

- Working directory: `runs/brenti-order5/20261215-073521-c4e1/checkers/contiguous-minors-N600` (your current directory). Write only inside it.
- Token budget for this step: 400,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
