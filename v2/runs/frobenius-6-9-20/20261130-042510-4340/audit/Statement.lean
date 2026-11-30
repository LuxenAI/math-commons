namespace MC

/-- `n` is a sum of non-negative multiples of 6, 9 and 20. -/
def Rep (n : Nat) : Prop := ∃ a b c : Nat, 6 * a + 9 * b + 20 * c = n

/-- `ans` is the largest natural number that is not of the form 6a + 9b + 20c
with a, b, c non-negative integers. -/
def Claim (ans : Nat) : Prop := ¬ Rep ans ∧ ∀ m, ans < m → Rep m

end MC
