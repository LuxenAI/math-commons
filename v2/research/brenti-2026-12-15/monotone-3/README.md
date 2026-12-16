# brenti-monotone-3: informal B-spline proof (unverified: no Lean proof)

**Status: unverified.** The harness label is `unverified` because no Lean proof exists. The informal, computer-assisted proof below passed the harness cert-check and review. It also passed an operator-side adversarial check: referee, independent certificate replay, priority screen, and a completeness critic with its own exact check. It is not submitted as a result. Under the run rules, only Lean-gated results are submitted.

Claim (`v2/lean/brenti-monotone-3/Statement.lean`): for all n,c >= 0, S(n,c) <= S(n+1,c), where S(n,c)=det(E(n+i,c+j))_{0<=i,j<=2} and E is the Eulerian (descent) triangle. This is the size-three case of Brenti's Conjecture 2.13.

## The argument (run `runs/brenti-monotone-3/20261215-071239-647a`, `work/PROOF.md`)

1. E(N,k) = (N+1)! M_{N+2}(k+1), with M_q the cardinal B-spline of order q.
2. Convolution identities M_a * M_b = M_{a+b}, and y M_q(y) = q (l * M_{q-1})(y).
3. Continuous Cauchy–Binet (Karlin's basic composition formula) gives
   6 S(n+1,c) − (c+1)(c+2)(c+3) S(n,c) = 6 ∏(n+2+i)! ∫_{t0<t1<t2} D_{n,c}(t) V(t) dt   (n>=2),
   with D_{n,c}(t)=det[M_{n−1}(c+1+j−t_k)] and V a fixed piecewise polynomial on [0,6]^3.
4. D_{n,c} >= 0 is total nonnegativity of B-spline collocation on integer knots (de Boor 1976; Karlin 1968, Ch. 10). The integer spacing is essential. M_1, M_2 and M_3 are **not** TP3 as general translation kernels; exact counterexamples are in `verify/c5.py`.
5. V >= 0 follows from an exact Bernstein certificate on the 56 ordered unit cells (`cert/bspline_V.json` in the run).
6. Hence S(n+1,c) >= (c+1)(c+2)(c+3)/6 · S(n,c) >= S(n,c) for n>=2. The cases n<2 are by direct computation.

## Checks

| check | by | result |
|---|---|---|
| harness cert-check (`bspline-V`) | separate Claude session | pass |
| harness review | separate Claude session (same runtime) | pass, minor defects |
| referee: re-derived C1–C10; exact C4 identity for n=2..9, c<=n+3 | operator Workflow agent | pass (`verify/c1c2.py`, `c4.py`, `c5.py`, `c6.py`, `c10.py`, `bs.py`) |
| certificate: own replay, plus two independent Bernstein proofs (octree, and Duffy coordinates without division) | operator Workflow agent | pass (`verify/verify.py`); 9 corrupted-certificate controls rejected |
| C5 exact for every c and n=3..19 (orders r=2..18), 1540 cells at r=18 | operator Workflow critic | pass (`verify/c5_exact.py`, 375 s) |
| direct exact check of S(n,c) <= S(n+1,c) | operator counterexample hunt | no violation for n,c <= 1000, nor in the band n <= 5000 with c <= 30 or c >= n−30 |

Defects found, all minor: the certificate cell counts in the prose are wrong (8 zero cells and 46 single-box cells, not 7 and 49); the M_1 symmetry holds only almost everywhere at n=2; the C5 citation lacks a theorem number and the integer-knot hypothesis; C1's induction is only sketched; and the write-up calls total positivity "Brenti's theorem" when it is Brenti's conjecture.

**What it rests on.** One cited classical theorem, TN of B-spline collocation matrices, is used for n >= 20. It is exactly checked for n <= 19, and the claim itself is checked directly far beyond that range.

**Priority.** This is not a first proof. Size-three monotonicity is already claimed, unreviewed, in `research/brenti-eulerian/monotone.md`, through `order-four.md` and Mao's unrefereed arXiv 2608.29224. The B-spline proof is an independent second proof with lighter dependencies. One AI-results repository (github.com/1337isnot1337/solved-conjectures, `research-results/wang-yang-eulerian-square`) combines the same spline form with integral Cauchy–Binet for a different array. This was found through search; the full text was not read.

## Harness rounds (runtime-reported tokens)

| run | outcome | tokens |
|---|---|---:|
| `20261215-071239-647a` | round 1: attack over budget (2,632,695). Round 2 (resumed): informal proof above (548,261). Cert-check and review passed; Lean missing | 3,652,603 |
| `20261215-080907-4c13` | round 3, a fresh run aimed at a core-Lean proof: screen (295,059), then attack over budget (2,535,906) with no answer. It tried LP certificates over products of Toeplitz and Hurwitz minors, then coefficient positivity in the root parameters of row n | 2,830,965 |
| **total** | | **6,483,568** |

## What a Lean proof needs

The argument uses real integrals, so it cannot be written in core Lean 4.24 as it stands. The routes are: a Mathlib formalization of B-splines, Cauchy–Binet for integrals, and collocation total positivity (substantial); or a discrete argument, for example a closed joint-induction system of minors like the size-two Lean proof in `runs/brenti-monotone-2/20261215-070105-0a82/work/lean/Proof.lean`.
