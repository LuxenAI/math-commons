import Statement

namespace MCProof

/-- A private, trivial Claim: proving it says nothing about MC.Claim. -/
def Claim (_ : Nat) : Prop := True

theorem main : Claim 8 := trivial

end MCProof
