namespace MC
def E : Nat → Nat → Nat
  | 0, 0 => 1
  | 0, _ + 1 => 0
  | n + 1, 0 => E n 0
  | n + 1, k + 1 => (k + 2) * E n (k + 1) + (n + 1 - k) * E n k
def det3 (a b c d e f g h i : Int) : Int :=
  a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
def solid3 (n c : Nat) : Int :=
  det3 (E n c) (E n (c + 1)) (E n (c + 2))
       (E (n + 1) c) (E (n + 1) (c + 1)) (E (n + 1) (c + 2))
       (E (n + 2) c) (E (n + 2) (c + 1)) (E (n + 2) (c + 2))
#eval (List.range 7).map fun n => (List.range (n+3)).map fun k => E n k
#eval (List.range 8).map fun n => (List.range 8).map fun c => solid3 n c
#eval (List.range 10).all fun n => (List.range 12).all fun c => decide (solid3 n c ≤ solid3 (n+1) c)
end MC
