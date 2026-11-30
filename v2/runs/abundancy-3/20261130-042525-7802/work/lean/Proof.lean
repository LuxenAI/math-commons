import Statement

set_option maxRecDepth 100000
set_option maxHeartbeats 0

namespace MCProof

private theorem small_cases :
    ∀ m : Fin 120, 0 < m.val → MC.sigma m.val < 3 * m.val := by
  decide

theorem main : MC.Claim (120 : Nat) := by
  unfold MC.Claim
  refine ⟨by decide, by decide, ?_⟩
  intro m hm hlt
  exact small_cases ⟨m, hlt⟩ hm

end MCProof
