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

/-- Determinant of a square matrix given as a list of rows, by Laplace expansion along the
first row: `det [] = 1` and `det (r :: rs) = ∑ j, (-1)^j * r[j] * det (rs with column j
deleted)`. The first argument is fuel; `det M` uses `M.length`, which is exactly the number
of expansion steps a square matrix needs. -/
def detAux : Nat → List (List Int) → Int
  | 0, _ => 1
  | _ + 1, [] => 1
  | f + 1, r :: rs =>
    ((List.range r.length).map fun j =>
      (if j % 2 = 0 then (1 : Int) else -1) * r.getD j 0 *
        detAux f (rs.map fun row => row.eraseIdx j)).sum

/-- Determinant of a square matrix (list of rows) by Laplace expansion. -/
def det (M : List (List Int)) : Int := detAux M.length M

/-- The submatrix of the Eulerian triangle with the given row indices and column indices,
in the given order. -/
def sub (rows cols : List Nat) : List (List Int) :=
  rows.map fun i => cols.map fun j => (E i j : Int)

/-- Order five of Brenti's total positivity conjecture for the Eulerian triangle: every
5 × 5 minor, for arbitrary strictly increasing row indices and arbitrary strictly increasing
column indices, is nonnegative. -/
def Claim : Prop :=
  ∀ a0 a1 a2 a3 a4 b0 b1 b2 b3 b4 : Nat,
    a0 < a1 → a1 < a2 → a2 < a3 → a3 < a4 →
    b0 < b1 → b1 < b2 → b2 < b3 → b3 < b4 →
    0 ≤ det (sub [a0, a1, a2, a3, a4] [b0, b1, b2, b3, b4])

end MC
