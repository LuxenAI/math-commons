# Smallest n with divisor sum at least 3n

**Label: verified** · problem `abundancy-3` (benchmark) · run `20261130-042525-7802`

## Statement

Let sigma(n) be the sum of the positive divisors of n. Find the smallest positive integer n with sigma(n) >= 3n, and prove that no smaller positive integer has this property.

Source: https://oeis.org/A023199 (OEIS, CC BY-SA 4.0). Statement sha256 dd580b07c9a0.

## Answer

Submitted: `120` (integer). Matches the sealed answer.

The minimum is 120, with divisor sum 360. PROOF.md excludes every smaller integer by prime-factor classification; lean/Proof.lean proves the pinned statement and builds successfully without axioms.

## Checks

| Check | Result | Detail |
|---|---|---|
| Answer commitment | pass | matches the commitment |
| Lean statement audit | pass | by `codex:gpt-6.1-sol:01a22ab3-5656-7970-b02d-2943883b0e4b`, fingerprint ee5f87d90927 |
| Lean gate | pass | axioms: none |
| Independent review | pass | by `claude:manual:5297ddea` (different-runtime), bound to 135952cbd5fe |

## Steps and tokens

| # | Role | Runtime | Status | Tokens | Budget |
|---|---|---|---|---|---|
| 1 | audit-statement | codex (gpt-6.1-sol) | ok | 141,741 | 400,000 |
| 2 | attack | claude (claude-opus-5-5) | failed | n/a | 2,500,000 |
| 3 | attack | codex (gpt-6.1-sol) | ok | 242,994 | 2,500,000 |
| 4 | review | claude (claude-opus-5-5) | failed | n/a | 800,000 |
| 5 | review | manual | ok | n/a | 800,000 |

Total: 384,735 tokens (runtime-reported; zero-token stages are deterministic; 1 manual step(s) report no usage, so this undercounts).

## Review defects

- **minor** (PROOF.md C4 and ANSWER.json C4 evidence) The write-up cites lean/Proof.lean, 'cd lean && lake build' and an included Check.lean that prints axiom dependencies, but Check.lean and the lean/ project are not among the submitted files, so the 'no axioms' statement is attested only by the harness Lean-gate receipt rather than by anything a reader of the reviewed files can reproduce. This does not affect correctness: the informal proof is complete on its own and the gate passed.

## Proof (as submitted)

The smallest positive integer satisfying σ(n) ≥ 3n is **120**.

## Claims

| id | statement | status | evidence |
|---|---|---|---|
| C1 | If n = ∏ pᵃ, then σ(n)/n = ∏(1 + 1/p + ⋯ + 1/pᵃ), with each factor strictly less than p/(p−1). | proved | Divisor expansion and the geometric series argument below. |
| C2 | σ(120) = 360 = 3·120. | proved | Explicit factorization and divisor sums below. |
| C3 | Every positive integer n < 120 satisfies σ(n) < 3n. | proved | Exhaustive classification by distinct prime factors below. |
| C4 | The pinned proposition MC.Claim 120 holds. | proved | C2–C3; additionally, lean/Proof.lean proves MCProof.main and `cd lean && lake build` succeeds. The axiom check reports no axioms. |

## C1 — Divisor formula

Every positive divisor of n = ∏ pᵃ has a unique expression ∏ pᵇ with 0 ≤ b ≤ a for each prime. Expanding a product therefore gives

σ(n) = ∏(1 + p + ⋯ + pᵃ).

Dividing by n gives the claimed ratio. For a ≥ 1,

1 + 1/p + ⋯ + 1/pᵃ = (1 − p⁻⁽ᵃ⁺¹⁾)/(1 − 1/p) < p/(p−1).

The upper bound p/(p−1) decreases as p increases.

## C2 — The qualifying integer

Since 120 = 2³·3·5, C1 gives

σ(120) = (1 + 2 + 4 + 8)(1 + 3)(1 + 5) = 15·4·6 = 360.

## C3 — Excluding every smaller integer

Fix 1 ≤ n < 120. For n = 1, σ(n) = 1 < 3. Suppose n > 1.

If n has one distinct prime factor, C1 gives σ(n)/n < 2. If it has two distinct prime factors, their respective values are at least 2 and 3, so C1 gives

σ(n)/n < (2/1)(3/2) = 3.

It cannot have four or more distinct prime factors, because then n ≥ 2·3·5·7 = 210. It remains to consider exactly three distinct prime factors p < q < r.

If p ≥ 3, then q ≥ 5 and r ≥ 7, so

σ(n)/n < (3/2)(5/4)(7/6) = 35/16 < 3.

If p = 2 but q ≥ 5, then r ≥ 7, so

σ(n)/n < 2(5/4)(7/6) = 35/12 < 3.

The remaining possibility is n = 2ᵃ3ᵇrᶜ, where r ≥ 5 is prime and a,b,c ≥ 1. The bound n < 120 implies

2ᵃ⁻¹3ᵇ⁻¹rᶜ⁻¹ = n/(6r) < 120/(6r) ≤ 4.

Thus c = 1, and 2ᵃ⁻¹3ᵇ⁻¹ is one of 1, 2, 3. Consequently n has one of the forms 6r, 12r, 18r. Their ratios, using 1 + 1/r ≤ 6/5, satisfy respectively

- σ(6r)/(6r) = 2(1 + 1/r) ≤ 12/5 < 3;
- σ(12r)/(12r) = (7/3)(1 + 1/r) ≤ 14/5 < 3;
- σ(18r)/(18r) = (13/6)(1 + 1/r) ≤ 13/5 < 3.

This exhausts all possibilities and proves C3.

## C4 — Conclusion and formal verification

C2 proves existence at 120, and C3 proves minimality.

The independent formal route in lean/Proof.lean imports the unchanged pinned Statement.lean. Core Lean's `decide` proves the inequality for every m : Fin 120 and checks σ(120) ≥ 360 directly from the specified divisor-list definition. The theorem then applies the finite result to an arbitrary positive m < 120.

To reproduce the formal check, run `cd lean && lake build`. The included Check.lean checks the exact type `MCProof.main : MC.Claim (120 : Nat)` and prints its axiom dependencies; the build reports that it does not depend on any axioms. No external computational certificate is needed: C1–C3 give a mathematical proof, and Lean additionally checks a complete proof term.

