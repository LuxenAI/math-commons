# Frobenius number of {6, 9, 20}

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
