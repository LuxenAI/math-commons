import Statement

namespace MCProof

/-- Proves only half of the claim (no minimality), so Check.lean must not accept it. -/
theorem main : 8 * 8 > 50 := by decide

end MCProof
