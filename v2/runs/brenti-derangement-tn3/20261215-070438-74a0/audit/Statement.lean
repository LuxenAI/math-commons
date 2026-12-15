namespace MC

/-- `D h j` is the number of derangements of `h` letters with exactly `j` excedances
(positions `i` with `σ(i) > i`), with `D 0 0 = 1` for the empty derangement. Its rows are
`(1)`, `(0, 0)`, `(0, 1, 0)`, `(0, 1, 1, 0)`, `(0, 1, 7, 1, 0)`. It is defined by the
recurrence `D(h+1, j) = j D(h, j) + (h + 1 - j) D(h, j-1) + h D(h-1, j-1)` for `h ≥ 1`
(with `D(·, -1) = 0`), together with `D(0,0) = 1`, `D(0,j) = 0` for `j > 0`, and
`D(1,j) = 0`. In the last clause below `h + 2` and `j + 1` play the roles of `h + 1` and
`j`, so the middle coefficient `(h + 2) - (j + 1)` is written `h + 1 - j`. This
natural-number subtraction is exact whenever `j ≤ h + 1`, and when `j > h + 1` it multiplies
`D (h + 1) j = 0`. -/
def D : Nat → Nat → Nat
  | 0, 0 => 1
  | 0, _ + 1 => 0
  | 1, _ => 0
  | _ + 2, 0 => 0
  | h + 2, j + 1 => (j + 1) * D (h + 1) (j + 1) + (h + 1 - j) * D (h + 1) j + (h + 1) * D h j

/-- The 3 × 3 minor of `D` on rows `a, b, c` and columns `x, y, z`, as an integer
(cofactor expansion along the first row). -/
def minor3 (a b c x y z : Nat) : Int :=
  (D a x : Int) * ((D b y : Int) * (D c z : Int) - (D b z : Int) * (D c y : Int))
  - (D a y : Int) * ((D b x : Int) * (D c z : Int) - (D b z : Int) * (D c x : Int))
  + (D a z : Int) * ((D b x : Int) * (D c y : Int) - (D b y : Int) * (D c x : Int))

/-- Every 3 × 3 minor of the derangement–excedance triangle, with arbitrary increasing rows
and arbitrary increasing columns, is nonnegative. -/
def Claim : Prop :=
  ∀ a b c x y z : Nat, a < b → b < c → x < y → y < z → 0 ≤ minor3 a b c x y z

end MC
