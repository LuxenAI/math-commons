# Chebyshev's extremal growth on an integer grid

**Label: verified** · problem `sig-u-discrete-chebyshev-6-14` (benchmark) · run `20261207-055617-9218`

Label notes:
- review came from the same runtime (allowed by policy for this label)

Policy: a review from the same runtime was allowed for this label (`--allow-same-runtime`).

## Statement

Named result (Chebyshev, 1854). If P is a real polynomial of degree at most n with |P(x)| <= 1 for all x in [-1, 1], then |P(x)| <= |T_n(x)| for every real x with |x| >= 1, where T_n is the Chebyshev polynomial defined by T_n(cos t) = cos(nt).

(a) In PROOF.md, state the key idea of the proof and explain why its hardest step works.

(b) Pushed question. Let S be the set of all polynomials P with real coefficients and degree at most 6 such that |P(k)| <= 1 for each of the 15 integers k = 0, 1, 2, ..., 14. Nothing is required of P at non-integer points. Determine the maximum value of P(15) over all P in S (this maximum exists). Give the answer as a reduced fraction p/q.

Source: https://terrytao.wordpress.com/2026/12/04/new-sair-competition-the-understanding-challenge/ (MIT (math-commons v2)). Statement sha256 db1a3b51ef60.

## Answer

Submitted: `90421/7371` (rational). Matches the sealed answer.

The maximum value of P(15) is 90421/7371. Upper bound: Lagrange interpolation at the nodes {0,1,4,7,10,13,14} gives P(15) = Σ w_j P(x_j), so P(15) ≤ Σ|w_j| = 90421/7371. The bound is attained by the degree-6 interpolant of the alternating values ±1 at those nodes, which stays within [−1,1] at every integer from 0 to 14. Both parts were checked in exact rational arithmetic, and the node set was found by an exhaustive search over all 6435 seven-node subsets.

## Checks

| Check | Result | Detail |
|---|---|---|
| Answer commitment | pass | matches the commitment |
| Certificate extremal | pass | checker by `claude:manual:wf-cert-check-1`, same-runtime |
| Independent review | pass | by `claude:manual:wf-review-2` (same-runtime), bound to d7835f9d8f5f |

## Steps and tokens

| # | Role | Runtime | Status | Tokens | Budget |
|---|---|---|---|---|---|
| 1 | attack | claude (claude-opus-5-5) | ok | 70,774 | 2,500,000 |
| 2 | cert-check | manual | ok | n/a | 400,000 |
| 3 | review | manual | ok | n/a | 800,000 |

Total: 70,774 tokens (runtime-reported; zero-token stages are deterministic; 2 manual step(s) report no usage, so this undercounts).

## Review defects

- **minor** (PROOF.md, B1 and B2 evidence columns and the 'Certificate cert/extremal.json' section; ANSWER.json claims B1 and B2) D1: The evidence cites cert/extremal.json, but that file is not among the reviewed copies, so the reviewer could not inspect it; only the harness receipt shows it passed. This is not load-bearing: PROOF.md prints every exact weight, coefficient and value, and all were independently recomputed. Repair: include the certificate (and a verify script) in the review packet, or cite the inline data as the evidence.
- **minor** (PROOF.md, Section B1) D2: Notation clash. The problem uses S for the set of admissible polynomials, but B1 redefines S as the node tuple (0,1,4,7,10,13,14) and then writes 'every P in S satisfies', which literally reads as polynomials belonging to the node set. Repair: rename the node set (for example N) and keep S for the polynomial class.
- **minor** (PROOF.md, Section A) D3: Part (a) has two small gaps in exposition. (i) eta_k = cos(k*pi/n) is undefined for n = 0, and the trivial n = 0 case (P constant, T_0 = 1) is not mentioned. (ii) 'sign l_k(x) = (-1)^k' fails at x = 1, where l_k(1) = 0 for k >= 1. The correct statement is (-1)^k l_k(x) >= 0. Neither affects the conclusion. Repair: assume n >= 1 and dispose of n = 0 in one line, and state the weak inequality.

## Proof (as submitted)

### Discrete Chebyshev extremal growth: max P(15) = 90421/7371

**Result.** Over all real polynomials P of degree ≤ 6 with |P(k)| ≤ 1 for k = 0,…,14, the maximum of P(15) is **90421/7371** (≈ 12.2671), attained by the polynomial Q of degree 6 that interpolates the alternating values +1,−1,+1,−1,+1,−1,+1 at the nodes 0, 1, 4, 7, 10, 13, 14.

## Claims

| id | statement | status | evidence |
|----|-----------|--------|----------|
| A | (Part a) Chebyshev's inequality \|P(x)\| ≤ \|T_n(x)\| for \|x\| ≥ 1: proof via Lagrange interpolation at the extremal points of T_n | proved | Section A |
| B1 | Upper bound: every admissible P has P(15) ≤ Σ_j \|ℓ_j(15)\| = 90421/7371, where ℓ_j are the Lagrange basis polynomials for the nodes S = {0,1,4,7,10,13,14} | proved (with exact arithmetic) | Section B1, `cert/extremal.json` |
| B2 | Attainment: Q (coefficients in the certificate) has degree 6, \|Q(k)\| ≤ 1 for k = 0..14, and Q(15) = 90421/7371 | computed (exact rational arithmetic) | Section B2, `cert/extremal.json` |
| B | max P(15) = 90421/7371 | proved | B1 + B2 |

The main result depends only on B1 and B2. Both are finite exact-rational checks that the certificate makes easy to repeat.

## A. Key idea of Chebyshev's theorem (part a)

Let η_k = cos(kπ/n), k = 0..n. These are the n+1 points of [−1,1] where T_n(η_k) = (−1)^k. Because deg P ≤ n, P equals its Lagrange interpolant on these n+1 nodes:
P(x) = Σ_k ℓ_k(x) P(η_k). Applying the same identity to T_n gives T_n(x) = Σ_k ℓ_k(x)(−1)^k.

**Hardest step: why |P(x)| ≤ |T_n(x)| for |x| ≥ 1.** Take x ≥ 1 (the case x ≤ −1 follows by symmetry). Write ℓ_k(x) = Π_{i≠k}(x−η_i)/(η_k−η_i). For x ≥ 1 ≥ every η_i, each factor x − η_i is ≥ 0. The sign of the denominator is (−1)^k, because the nodes are decreasing in k and exactly k of the other nodes lie above η_k. So sign ℓ_k(x) = (−1)^k for every k: the interpolation weights alternate in sign **in exactly the same way** as the values of T_n. Hence
|P(x)| ≤ Σ_k |ℓ_k(x)|·|P(η_k)| ≤ Σ_k |ℓ_k(x)| = |Σ_k ℓ_k(x)(−1)^k| = |T_n(x)|.
The whole argument depends on this sign match. T_n is the polynomial that puts the largest allowed value, with the right sign, on every interpolation weight, so no other admissible P can do better. (Equivalently: if |P(x_0)| > |T_n(x_0)|, then T_n − λP with λ = T_n(x_0)/P(x_0) and |λ| < 1 changes sign between consecutive η_k. That gives n zeros in (−1,1) plus the zero at x_0, so n+1 zeros for a polynomial of degree ≤ n. It must therefore vanish identically, which is impossible since |λP(1)| < 1 = T_n(1).)

Part (b) is the discrete version of the same argument. The continuum [−1,1] becomes the grid {0,…,14}, and the alternation points η_k become the best set of 7 grid nodes.

## B1. Upper bound

Let S = (x_0,…,x_6) = (0,1,4,7,10,13,14) and let w_j = ℓ_j(15) = Π_{i≠j}(15−x_i)/(x_j−x_i). Exact values:
w = (22/91, −550/1053, 70/81, −275/189, 154/81, −3850/1053, 330/91).
Because Lagrange interpolation on 7 distinct nodes is exact for degree ≤ 6, every P in S satisfies P(15) = Σ_j w_j P(x_j). (Equivalently, Σ_j w_j x_j^e = 15^e for e = 0..6, which the certificate lets anyone check.) So
P(15) ≤ Σ_j |w_j| = 22/91 + 550/1053 + 70/81 + 275/189 + 154/81 + 3850/1053 + 330/91 = 90421/7371.

## B2. Attainment

Q is the degree-6 interpolant with Q(x_j) = sign(w_j) = (−1)^j. Then Q(15) = Σ_j |w_j| = 90421/7371.
Q(x) = 1 − (116320/22113)x + (76456/17199)x² − (30104/22113)x³ + (29086/154791)x⁴ − (88/7371)x⁵ + (44/154791)x⁶.
Its exact values at k = 0..14 are
1, −1, 653/51597, 7349/7371, 1, 4049/17199, −4661/7371, −1, −4661/7371, 4049/17199, 1, 7349/7371, 653/51597, −1, 1.
All of these have absolute value ≤ 1, and Q is symmetric about x = 7. So Q ∈ S and the bound in B1 is attained.

How the node set was found (not needed for the proof): by LP duality, the maximum equals the minimum of Σ|c_k| over all representations P(15) = Σ c_k P(k), and some optimal representation is supported on 7 nodes. An exact search over all C(15,7) = 6435 node sets found that the one with the smallest Σ|ℓ_j(15)| is also the only one whose alternating interpolant stays within [−1,1] on the grid. That one is S above.

## Certificate `cert/extremal.json`

The certificate is a JSON object. Every number in it is a string holding an exact rational "p/q" or an integer.
- `answer`: "90421/7371".
- `nodes`: the integer list [0,1,4,7,10,13,14] (the set S).
- `dual_weights`: w_j = ℓ_j(15) for the nodes, in the same order. Check (i) Σ_j w_j·x_j^e = 15^e for e = 0..6, and (ii) Σ_j |w_j| = answer. These give the upper bound B1.
- `P_coefficients_ascending`: the coefficients a_0..a_6 of Q(x) = Σ a_e x^e.
- `P_values_at_0_to_15`: Q(0),…,Q(15). Check that they match the coefficients, that |Q(k)| ≤ 1 for k = 0..14, and that Q(15) = answer. This gives the attainment B2.

**Claim proved by the certificate:** for every real polynomial P of degree ≤ 6 with |P(k)| ≤ 1 on k = 0..14, P(15) ≤ 90421/7371, and equality holds for Q.

