# Erdős Problem 823 — answer: **yes (true)**

**Result.** For every real α ≥ 1 there are positive integers n_k, m_k with n_k/m_k → α and σ(n_k) = σ(m_k) for all k; this is a theorem of P. Pollack (2015).

## Claims

| id | statement | status | evidence |
|----|-----------|--------|----------|
| C1 | For every real β > 0 and every ε > 0 there exist positive integers m, n with σ(m) = σ(n) and \|m/n − β\| < ε. | cited | P. Pollack, "Remarks on fibers of the sum-of-divisors function", in *Analytic Number Theory: In Honor of Helmut Maier's 60th Birthday* (C. Pomerance, M. Th. Rassias, eds.), Springer, 2015, pp. 305–320, doi:10.1007/978-3-319-22240-0_18. The abstract states that every positive real number can be approximated arbitrarily closely by a fraction m/n with σ(m) = σ(n), answering a question of Erdős in the affirmative. erdosproblems.com/823 records the problem as proved by Pollack [Po15b]. |
| C2 | C1 implies the answer to Problem 823 is yes. | proved | Section C2 below. |

## C1 (cited)

This is Pollack's theorem; see the reference in the table. Problem 823 on erdosproblems.com (https://www.erdosproblems.com/823) is listed as **proved**, with a citation to this paper.

## C2 (proved from C1)

Fix α ≥ 1. For each k ≥ 1, apply C1 with β = α and ε = 1/k. This gives positive integers n_k, m_k with σ(n_k) = σ(m_k) and |n_k/m_k − α| < 1/k. Then n_k/m_k → α, and σ(n_k) = σ(m_k) for every k. (When α = 1 the trivial choice n_k = m_k = k also works.) So such a sequence exists for every α ≥ 1, and the answer is **true**.

The result depends on the cited theorem C1. It does not depend on any open or assumed claim. No computation is used, so there are no certificates. The harness did not provide a Lean statement, so there is no Lean file.
