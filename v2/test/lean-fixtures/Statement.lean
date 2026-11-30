/-! Fixture statement: `n` is the least natural number whose square exceeds 50. -/
namespace MC

/-- The answer `n` satisfies `n * n > 50`, and `n - 1` does not. -/
def Claim (n : Nat) : Prop := n * n > 50 ∧ (n - 1) * (n - 1) ≤ 50

end MC
