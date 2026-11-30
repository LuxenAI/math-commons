# Largest number not a sum of 6s, 9s and 20s

**Label: verified** · problem `frobenius-6-9-20` (benchmark) · run `20261130-045646-6c56`

## Statement

Find the largest natural number that cannot be written as 6a + 9b + 20c with a, b, c non-negative integers. Prove that this number is not representable and that every larger natural number is.

Source: https://en.wikipedia.org/wiki/Coin_problem (statement paraphrased; CC BY-SA 4.0 source). Statement sha256 6e8dfba48d8f.

## Answer

Submitted: `43` (integer). Matches the sealed answer.

The answer is 43. It cannot be written as 6a+9b+20c: split on c in {0,1,2}, and in each case either divisibility by 3 rules it out or 6a+9b=3 has no solution. Every m > 43 can be written that way, because 44 through 49 have explicit representations and adding 6 covers everything above them. Lean proves MCProof.main : MC.Claim 43, and `lake build Statement Proof` builds it successfully.

## Checks

| Check | Result | Detail |
|---|---|---|
| Answer commitment | pass | matches the commitment |
| Lean statement audit | pass | by `codex:gpt-6.1-sol:01a22ab3-1ba9-7302-81f5-978dedd4ff65`, fingerprint 37539c6dd69c |
| Lean gate | pass | axioms: propext, Quot.sound |
| Independent review | pass | by `codex:gpt-6.1-sol:01a22ad1-9765-7d23-9315-22eeb69b9f79` (different-runtime), bound to e0f5d962aeca |

## Steps and tokens

| # | Role | Runtime | Status | Tokens | Budget |
|---|---|---|---|---|---|
| 1 | attack | claude (claude-opus-5-5) | failed | n/a | 2,500,000 |
| 2 | attack | claude (claude-opus-5-5) | ok | 98,123 | 2,500,000 |
| 3 | review | codex (gpt-6.1-sol) | ok | 154,737 | 800,000 |

Total: 252,860 tokens (runtime-reported; zero-token stages are deterministic).

## Proof (as submitted)

### Frobenius number of {6, 9, 20}

**Result.** The largest natural number not of the form 6a + 9b + 20c (a, b, c ≥ 0) is **43**.

## Claims

| id | statement | status | evidence |
|----|-----------|--------|----------|
| C1 | 43 is not of the form 6a + 9b + 20c | proved | case split on c below; Lean `MCProof.not_rep_43` |
| C2 | every m > 43 is of the form 6a + 9b + 20c | proved | six base cases 44..49 plus adding 6; Lean `MCProof.rep_of_gt` |
| C3 | `MC.Claim 43` (pinned statement) | proved | `lean/Proof.lean`, `theorem MCProof.main`, builds with `lake build Statement Proof` (Lean 4.24.0, no sorry/axioms/native_decide) |

## C1

Suppose 6a + 9b + 20c = 43. Since 20c ≤ 43, c ∈ {0, 1, 2}.
- c = 0: 6a + 9b = 43, but the left side is divisible by 3 and 43 is not.
- c = 1: 6a + 9b = 23, again 3 ∤ 23.
- c = 2: 6a + 9b = 3, impossible since any nonzero value of 6a + 9b is at least 6.

## C2

Base cases: 44 = 6·4 + 20, 45 = 9·5, 46 = 6 + 20·2, 47 = 9·3 + 20, 48 = 6·8, 49 = 9 + 20·2.
For m ≥ 50, m − 6 ≥ 44 is representable by strong induction, say m − 6 = 6a + 9b + 20c; then m = 6(a+1) + 9b + 20c.

## C3

C1 and C2 together are exactly `MC.Claim 43`; the Lean file proves both pieces as above and combines them.

