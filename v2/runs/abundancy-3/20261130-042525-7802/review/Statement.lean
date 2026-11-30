namespace MC

/-- Sum of the positive divisors of `n` (so `sigma 0 = 0`). -/
def sigma (n : Nat) : Nat :=
  ((List.range (n + 1)).filter (fun d => d > 0 && n % d == 0)).foldl (· + ·) 0

/-- `ans` is the smallest positive integer `n` whose divisor sum is at least `3 * n`. -/
def Claim (ans : Nat) : Prop :=
  0 < ans ∧ 3 * ans ≤ sigma ans ∧ ∀ m, 0 < m → m < ans → sigma m < 3 * m

end MC
