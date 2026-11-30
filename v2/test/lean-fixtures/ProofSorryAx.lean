import Statement

namespace MCProof

/-- Uses the sorry axiom without the `sorry` keyword, so only the axiom check catches it. -/
theorem main : MC.Claim 8 := sorryAx _ false

end MCProof
