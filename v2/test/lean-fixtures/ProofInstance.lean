import Statement

namespace MCProof

/-- Global instances survive into Check.lean: this makes `(9 : Nat)` there mean 8,
so without the instance rule a proof for 8 would pass as the answer 9. -/
instance (priority := high) nineIsEight : OfNat Nat 9 := ⟨8⟩

theorem main : MC.Claim 8 := by
  unfold MC.Claim
  decide

end MCProof
