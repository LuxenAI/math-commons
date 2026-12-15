namespace MC

/-- `E n k` is the Eulerian number: the number of permutations of `n + 1` letters with
exactly `k` descents (the entry in row `n`, column `k` of the Eulerian triangle, whose first
rows are `(1)`, `(1, 1)`, `(1, 4, 1)`). It is defined by the descent recurrence
`E(0,0) = 1`, `E(0,k) = 0` for `k > 0`, and, for `n ≥ 1`,
`E(n,k) = (k + 1) E(n-1,k) + (n - k + 1) E(n-1,k-1)`, with `E(n-1,-1) = 0`.
In the last clause below `n + 1` and `k + 1` play the roles of `n` and `k`, so the
coefficient `(n + 1) - (k + 1) + 1` is written `n + 1 - k`. This natural-number subtraction
is exact whenever `k ≤ n + 1`, and when `k > n + 1` it multiplies `E n k = 0`. -/
def E : Nat → Nat → Nat
  | 0, 0 => 1
  | 0, _ + 1 => 0
  | n + 1, 0 => E n 0
  | n + 1, k + 1 => (k + 2) * E n (k + 1) + (n + 1 - k) * E n k

/-- The solid 2 × 2 minor of the Eulerian triangle on rows `n, n + 1` and columns
`c, c + 1`: `E(n,c) E(n+1,c+1) - E(n,c+1) E(n+1,c)`, as an integer. -/
def solid2 (n c : Nat) : Int :=
  (E n c : Int) * (E (n + 1) (c + 1) : Int) - (E n (c + 1) : Int) * (E (n + 1) c : Int)

/-- Brenti's monotonicity conjecture at sizes one and two, for every starting row and
column: sliding a solid block of size one or two down by one row never decreases its
determinant. -/
def Claim : Prop :=
  (∀ n c : Nat, E n c ≤ E (n + 1) c) ∧ (∀ n c : Nat, solid2 n c ≤ solid2 (n + 1) c)

end MC
