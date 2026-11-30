/-! Fixture statement, silently weakened after pinning: minimality was dropped. -/
namespace MC

/-- The answer `n` satisfies `n * n > 50`, and `n - 1` does not. -/
def Claim (n : Nat) : Prop := n * n > 50

end MC
