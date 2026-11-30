import Statement

namespace MCProof

theorem rep_of_gt (m : Nat) (hm : 43 < m) : MC.Rep m := by
  induction m using Nat.strongRecOn with
  | _ m ih =>
    by_cases h : m < 50
    · have : m = 44 ∨ m = 45 ∨ m = 46 ∨ m = 47 ∨ m = 48 ∨ m = 49 := by omega
      rcases this with rfl | rfl | rfl | rfl | rfl | rfl
      · exact ⟨4, 0, 1, rfl⟩
      · exact ⟨0, 5, 0, rfl⟩
      · exact ⟨1, 0, 2, rfl⟩
      · exact ⟨0, 3, 1, rfl⟩
      · exact ⟨8, 0, 0, rfl⟩
      · exact ⟨0, 1, 2, rfl⟩
    · obtain ⟨a, b, c, hr⟩ := ih (m - 6) (by omega) (by omega)
      exact ⟨a + 1, b, c, by omega⟩

theorem not_rep_43 : ¬ MC.Rep 43 := by
  rintro ⟨a, b, c, h⟩
  have hc : c = 0 ∨ c = 1 ∨ c = 2 := by omega
  rcases hc with rfl | rfl | rfl
  · omega
  · omega
  · have : a = 0 := by omega
    subst this
    omega

theorem main : MC.Claim (43 : Nat) := by
  unfold MC.Claim
  exact ⟨not_rep_43, rep_of_gt⟩

end MCProof
