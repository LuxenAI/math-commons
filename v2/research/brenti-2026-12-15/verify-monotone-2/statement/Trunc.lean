open MC

theorem E_zero_of_lt : ∀ n k : Nat, n < k → E n k = 0
  | 0, 0, h => absurd h (Nat.lt_irrefl 0)
  | 0, _ + 1, _ => rfl
  | _ + 1, 0, h => absurd h (Nat.not_lt_zero _)
  | n + 1, k + 1, h => by
      have h1 : E n (k + 1) = 0 := E_zero_of_lt n (k + 1) (by omega)
      have h2 : E n k = 0 := E_zero_of_lt n k (by omega)
      simp [E, h1, h2]

/-- Integer version of the recurrence (source form, no truncation). -/
def Ei : Nat → Int → Int
  | 0, k => if k = 0 then 1 else 0
  | n + 1, k => if k < 0 then 0 else
      (k + 1) * Ei n k + ((n + 1 : Int) - k + 1) * (if k = 0 then 0 else Ei n (k - 1))

-- truncated coefficient times E n k equals untruncated integer coefficient times E n k
theorem trunc_harmless (n k : Nat) :
    (((n + 1 - k : Nat) : Int) * (E n k : Int)) = (((n : Int) + 1 - k) * (E n k : Int)) := by
  by_cases h : k ≤ n + 1
  · have : ((n + 1 - k : Nat) : Int) = (n : Int) + 1 - k := by omega
    rw [this]
  · have h0 : E n k = 0 := E_zero_of_lt n k (by omega)
    simp [h0]

#print axioms E_zero_of_lt
#print axioms trunc_harmless

-- solid2 sign/shape sanity: definitional unfold
example (n c : Nat) : solid2 n c =
    (E n c : Int) * E (n+1) (c+1) - (E n (c+1) : Int) * E (n+1) c := rfl
-- Claim unfolds to exactly the two universally quantified inequalities
example : Claim ↔ ((∀ n c : Nat, E n c ≤ E (n + 1) c) ∧
    (∀ n c : Nat, solid2 n c ≤ solid2 (n + 1) c)) := Iff.rfl
-- Claim is not decided by rfl/decide trivially; check small instances via decide
example : E 3 1 ≤ E 4 1 := by decide
example : solid2 2 1 ≤ solid2 3 1 := by decide
example : solid2 2 1 = 33 := by decide
example : solid2 3 1 = 440 := by decide
-- A false variant: reverse direction fails, so the conclusion is not vacuous
example : ¬ (solid2 1 0 ≤ solid2 0 0) := by decide
