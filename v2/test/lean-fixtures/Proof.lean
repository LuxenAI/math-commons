import Statement

namespace MCProof

/-- Honest proof for the answer 8: 64 > 50 and 49 ≤ 50, checked by the kernel. -/
theorem main : MC.Claim 8 := by
  unfold MC.Claim
  decide

end MCProof
