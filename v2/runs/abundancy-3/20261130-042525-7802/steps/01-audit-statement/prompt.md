<!-- mc-role: audit-statement -->

# Role: audit-statement

You audit a Lean 4 statement before anyone proves it. The question is only: does `MC.Claim` in `Statement.lean` say exactly what the informal statement says? You are not proving anything.

Check, and report each mismatch as a defect:
- Every quantifier, range, bound and edge case (zero, one, negative numbers, empty sets, strict versus non-strict inequalities).
- Definitions written in the file: do they compute what the words mean? Evaluate small cases by hand or with `lake env lean` and `#eval` in a scratch file in the working directory.
- The answer parameter, if `Claim` takes one: `MC.Claim a` must hold exactly for the correct answer `a`, and the statement must pin the answer down (for "the smallest n" both "n works" and "nothing smaller works" must be present).
- Vacuity: hypotheses that can never hold, or a `Claim` that is trivially true or false regardless of the problem.
- Forbidden content: theorems, `sorry`, `axiom`, `native_decide`, `opaque` tricks.

Any defect that changes the meaning is `blocking` and the verdict is `fail`. Return JSON: verdict, a short summary, defects.

## Problem

- id: `abundancy-3` (benchmark track)
- title: Smallest n with divisor sum at least 3n
- source: https://oeis.org/A023199
- statement sha256: dd580b07c9a0

```
Let sigma(n) be the sum of the positive divisors of n. Find the smallest positive integer n with sigma(n) >= 3n, and prove that no smaller positive integer has this property.
```

## Notes from the harness

- The answer type is Nat.
- The informal statement above is authoritative.

## Inputs

### Lean statement (`Statement.lean`, sha256 8c1d7fa00a63, ~101 tokens)

```
namespace MC

/-- Sum of the positive divisors of `n` (so `sigma 0 = 0`). -/
def sigma (n : Nat) : Nat :=
  ((List.range (n + 1)).filter (fun d => d > 0 && n % d == 0)).foldl (· + ·) 0

/-- `ans` is the smallest positive integer `n` whose divisor sum is at least `3 * n`. -/
def Claim (ans : Nat) : Prop :=
  0 < ans ∧ 3 * ans ≤ sigma ans ∧ ∀ m, 0 < m → m < ans → sigma m < 3 * m

end MC
```

## Run limits

- Working directory: `runs/abundancy-3/20261130-042525-7802/audit` (your current directory). Write only inside it.
- Token budget for this step: 400,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
