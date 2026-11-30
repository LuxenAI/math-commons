import Statement

namespace MCProof

theorem main : MC.Claim 8 := by
  unfold MC.Claim
  native_decide

end MCProof
