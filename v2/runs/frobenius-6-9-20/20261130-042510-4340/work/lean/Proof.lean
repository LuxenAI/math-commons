import Statement
import Std.Tactic

namespace MCProof

theorem main : MC.Claim (43 : Nat) := by
  unfold MC.Claim
  constructor
  · rintro ⟨a, b, c, h⟩
    omega
  · intro m
    induction m using Nat.strongRecOn with
    | ind m ih =>
      intro hm
      by_cases hsmall : m < 50
      · have cases : m = 44 ∨ m = 45 ∨ m = 46 ∨ m = 47 ∨ m = 48 ∨ m = 49 := by
          omega
        rcases cases with h | h | h | h | h | h
        · exact ⟨4, 0, 1, by omega⟩
        · exact ⟨0, 5, 0, by omega⟩
        · exact ⟨1, 0, 2, by omega⟩
        · exact ⟨0, 3, 1, by omega⟩
        · exact ⟨8, 0, 0, by omega⟩
        · exact ⟨0, 1, 2, by omega⟩
      · obtain ⟨a, b, c, h⟩ := ih (m - 6) (by omega) (by omega)
        exact ⟨a + 1, b, c, by omega⟩

end MCProof
