# Second-language checker, return value (workflow wf_941bce6b-750)

Structured return of the agent that wrote checker-c. Same operator.

## verdict

PASS

## details

The four certificates pass my second checker. It is written in C with GMP, and `run_all.sh` exits 0 with every negative control rejected by the check meant to catch it. The verdict and checklist were written into `checker-c/README.md` before I opened `checker/VERIFIER.md`. I never opened `gen.py`, `bbcore.py`, `check.py`, `strict_check.py`, `checker/verify.py` or any referee script. From the certifier README I read only sections 1-3.

**What it checks.** I derived the method from the definitions and wrote it in a different way from both existing checkers.
- **B-spline pieces** are built from the convolution recursion M_{q+1}(x) = int_{x-1}^{x} M_q in exact rationals. Self-tests:
  - E(N,k) = (N+1)! M_{N+2}(k+1) for N <= 12, from both adjacent pieces;
  - agreement with the truncated-power formula at 1080 rational points;
  - partition of unity;
  - every piece on a cell c >= q is the zero polynomial, so K = 0 outside [0, a+m-1).
- **Top patterns** must be exactly all C(D+m, m) nondecreasing cell tuples, in lexicographic order.
- **Tree parse:** every code is in [-1, m-1] and every list is consumed exactly. Each split is checked to produce r+1 valid children that partition the parent; the README gives the proof, and an extra grid-count test confirms it.
- **Bernstein coefficients** are computed by Taylor composition. For every leaf interval they are checked against direct evaluation and against halving of the parent's coefficients. Each vector is scaled by a positive multiplier to integers, and the scaling is re-verified exactly.
- **Leaf identity:** K(s) = sum_J det[b_J] * (product of Bernstein minors) is checked exactly at two points per leaf. This covers every leaf for m <= 4 and every 31st leaf for m = 5; the optional full run covers every leaf.
- **Leaf minors:** every one is computed in 256-bit integers, which is exact because the program confirms the Hadamard bound is below 2^255 (it is at most 2^149). The number of minors at each leaf must equal prod C(D+1, r_g). GMP elimination recomputes every minor for m <= 4 and every 997th for m = 5.

**Results.** No leaf minor is negative.

| certificate | leaves | split nodes | max level | leaf minors |
|---|---|---|---|---|
| (2,1) | 3 | 0 | 0 | 6 |
| (3,4) | 65 | 4 | 2 | 7,936 |
| (4,5) | 375 | 17 | 2 | 686,610 |
| (5,7) | 3068 | 18 | 1 | 200,121,493 |

The (5,7) check takes about 14 s. The optional `full_xcheck_m5.sh` run (about 7 minutes) recomputed all 200,121,493 minors of (5,7) with GMP, all equal. It also confirmed the leaf identity at every leaf (400,242,986 terms) and ended VERIFIED.

**Negative controls**, each rejected by the intended check:

| control | rejected by | detail |
|---|---|---|
| (3,3) with only the top patterns as leaves | C4.minors | 5 of 2300 minors negative. Any (3,3) certificate must fail, since K_{3,3}(31/32, 33/32, 9/8) = -112868489/105553116266496 < 0 exactly. |
| cert_m5_a7 with split node 0 (top (0,1,1,1,1)) made a leaf, subtree removed | C4.minors | 11 negative minors |
| same split code overwritten without removing the subtree | C2.tree | list not consumed |
| last top deleted | C1.tops | |
| first two tops swapped | C1.tops | |
| extra code added to a tree list | C2.tree | |

In a further sweep, turning each split node into a leaf, one at a time, was rejected in every case: 4/4, 17/17 and 18/18. So no split in the certificates is unnecessary.

**Comparison with the first checker**, done after the verdict was pinned:
- Leaves, minors, all-zero leaves (1, 8, 55, 455) and maximum level match exactly for all four certificates.
- The certificate hashes are the same.
- Its (3,3) witness, -75/1073741824 at (15/16, 1, 9/8), matches my own evaluation.
- For (3,4), the JSON's own `stats.minors` says 8156, but both checkers count 7936 (the referee's defect D4).

**Assumptions:**
- gcc, GMP and the hardware are correct.
- Standard facts about determinants and positivity of generalized Vandermonde determinants.
- The convolution definition matches the cardinal B-spline in the statement (cross-checked two ways).
- The half-open boundary convention, which matters only for (2,1).

**Not covered:** Theorem B, the R1/Andreief representation, L4 (Schoenberg-Whitney), and the C3 reduction in PROOF.md. All of these are needed to get from Theorem A to the order-5 Brenti statement.

**Departures from the template:** the generic instruction to write a Python `verify.py` and set the verifier in `manifest.json` conflicts with this task, which asked for a compiled checker in `checker-c/` and forbade editing `certifier/`. I followed the task and put the verifier path and command in a new `checker-c/manifest.json`. I installed libgmp-dev with apt-get. Nothing was committed. `.gitignore` keeps the compiled binary out of commits. Nothing outside `checker-c/` was modified. The untracked `CITATIONS.md` and `order6-kernel/` are not mine.

## command

cd /home/user/math-commons/v2/research/brenti-2026-12-15/order5/order-kernel && checker-c/run_all.sh > checker-c/run_all_out.txt 2>&1   # optional full GMP cross-check of all m5 minors: checker-c/build.sh && checker-c/full_xcheck_m5.sh

