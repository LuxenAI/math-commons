# Erdős Problem 823 (yes/no)

**Label: verified** · problem `fc-erdos-823` (benchmark) · run `20261207-050652-55ae`

Label notes:
- review came from the same runtime (allowed by policy for this label)
- boolean answer: the commitment check alone has a 50% guess rate

Policy: a review from the same runtime was allowed for this label (`--allow-same-runtime`).

## Statement

Let $\alpha\geq 1$. Is there a sequence of integers $n_k,m_k$ such that $n_k/m_k\to \alpha$ and
$\sigma(n_k)=\sigma(m_k)$ for all $k\geq 1$, where $\sigma$ is the sum of divisors function?

Source: https://github.com/google-deepmind/formal-conjectures/blob/9097e2f90e66d2f6244209cb1c07f7120d17ec53/FormalConjectures/ErdosProblems/823.lean (Apache-2.0 (formal-conjectures)). Statement sha256 988542851fec.

## Answer

Submitted: `true` (boolean). Matches the sealed answer.

The answer is yes. Pollack proved that every positive real number can be approximated arbitrarily closely by m/n with σ(m)=σ(n) ("Remarks on fibers of the sum-of-divisors function", Springer 2015, pp. 305–320), and erdosproblems.com lists Problem 823 as proved by Pollack. Applying that theorem with ε = 1/k gives the required sequence for every α ≥ 1.

## Checks

| Check | Result | Detail |
|---|---|---|
| Answer commitment | pass | matches the commitment |
| Independent review | pass | by `claude:manual:wf-review-1` (same-runtime), bound to 453bde8cbf18 |

## Steps and tokens

| # | Role | Runtime | Status | Tokens | Budget |
|---|---|---|---|---|---|
| 1 | attack | claude (claude-opus-5-5) | ok | 114,993 | 2,500,000 |
| 2 | review | manual | ok | n/a | 800,000 |

Total: 114,993 tokens (runtime-reported; zero-token stages are deterministic; 1 manual step(s) report no usage, so this undercounts).

## Review defects

- **minor** (PROOF.md, Claims table row C1 ('The abstract states that every positive real number can be approximated arbitrarily closely ...')) D1. The submission attributes the statement to the chapter's abstract. I could not check the abstract's wording because Springer and Crossref are blocked here. The mathematical content matches Pollack's Theorem 1 as quoted word for word from secondary sources, so this is a precision problem with the citation, not a gap in the argument. Repair: cite 'Theorem 1' of the chapter, which is p. 1 of the author's manuscript and opens the chapter at p. 305, with its exact wording, instead of the abstract.
- **minor** (PROOF.md C1 statement ('positive integers m, n')) D2. Pollack's Theorem 1 says 'integers m and n'. The submission says 'positive integers' without comment. Positivity is implicit in the source, because σ is defined only on positive integers and n ≠ 0 for m/n to make sense, and the formal statement requires it. Repair: add one sentence saying that positivity is implicit in the source and is needed for the formal (∀ k, 0 < n k) ∧ (∀ k, 0 < m k) conjuncts.
- **minor** (ANSWER.json summary and PROOF.md section C1 (erdosproblems.com status claim)) D3. The claim that erdosproblems.com lists Problem 823 as proved by Pollack was not checked directly, because that site is excluded from review by policy. The claim is not load-bearing, and the formal-conjectures docstring at the pinned commit corroborates it ('The answer is yes, proved by Pollack [Po15b]'; category research solved). Repair: cite the formal-conjectures docstring, or drop the claim; the result does not need it.
- **minor** (PROOF.md last paragraph ('The harness did not provide a Lean statement, so there is no Lean file')) D4. The problem source is a formal-conjectures Lean file that contains a formal statement (Erdos823.erdos_823), and an external formal proof is linked from it (plby/lean-proofs@8822f7d). The write-up does not mention either, so the result carries no Lean-gate receipt. Under the harness's quality bar it should therefore be labeled a cited known result, not a verified solve. Repair: reference the formal statement and the external formal proof, and state the evidence level explicitly.

## Proof (as submitted)

### Erdős Problem 823 — answer: **yes (true)**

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

