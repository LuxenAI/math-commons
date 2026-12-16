import Statement

/-!
Proof of `MC.Claim` (Brenti's monotonicity conjecture for solid blocks of size 1 and 2).

Strategy (see PROOF.md):
* extend `E` to integer column indices (`e`), so the recurrence holds exactly for all `k : Int`;
* the 2×2 minors `F, G, H, H'` of rows `n, n+1` are nonnegative (induction on `n`, using two
  polynomial identities and the "chain" identities `e·H = e·F + e·F`, `e·H' = e·G + e·G`);
* the key identity
  `2 F(n+1,c) = 2 F(n,c) + 2(n-c+2)^2 F(n,c-1) + 2(c^2+3c+1) F(n,c) + 2(c+1) G(n,c)
      + (c+2)(2(n-c)+5) H(n,c) + (n-c+3) H'(n,c)`
  then gives `F(n,c) ≤ F(n+1,c)`, which is part 2 since `solid2 n c = F n c`.
-/

namespace MCProof
open MC

theorem E_zero : ∀ n k : Nat, n < k → E n k = 0
  | 0, 0, h => absurd h (by omega)
  | 0, _ + 1, _ => rfl
  | _ + 1, 0, h => absurd h (by omega)
  | n + 1, k + 1, h => by
      simp only [E]
      rw [E_zero n (k + 1) (by omega), E_zero n k (by omega)]
      simp

theorem E_pos : ∀ n k : Nat, k ≤ n → 0 < E n k
  | 0, 0, _ => by decide
  | 0, _ + 1, h => absurd h (by omega)
  | n + 1, 0, _ => by
      simp only [E]
      exact E_pos n 0 (by omega)
  | n + 1, k + 1, h => by
      simp only [E]
      by_cases hk : k + 1 ≤ n
      · have := E_pos n (k + 1) hk
        have : 0 < (k + 2) * E n (k + 1) := Nat.mul_pos (by omega) this
        omega
      · have hkn : k = n := by omega
        subst hkn
        have := E_pos k k (Nat.le_refl _)
        have : 0 < (k + 1 - k) * E k k := Nat.mul_pos (by omega) this
        omega

/-- Part 1 of the claim. -/
theorem part1 (n c : Nat) : E n c ≤ E (n + 1) c := by
  cases c with
  | zero => simp [E]
  | succ k =>
      simp only [E]
      have : E n (k + 1) ≤ (k + 2) * E n (k + 1) := Nat.le_mul_of_pos_left _ (by omega)
      omega

/-- Eulerian numbers with integer column index (zero for negative columns). -/
def e (n : Nat) (k : Int) : Int := if k < 0 then 0 else (E n k.toNat : Int)

theorem e_nat (n k : Nat) : e n (k : Int) = (E n k : Int) := by
  have h : ¬ (k : Int) < 0 := by omega
  simp only [e, h, if_false, Int.toNat_natCast]

theorem e_neg (n : Nat) (k : Int) (h : k < 0) : e n k = 0 := by
  simp [e, h]

theorem e_big (n : Nat) (k : Int) (h : (n : Int) < k) : e n k = 0 := by
  have hk : ¬ k < 0 := by omega
  simp only [e, hk, if_false]
  have : n < k.toNat := by omega
  simp [E_zero n k.toNat this]

theorem e_nonneg (n : Nat) (k : Int) : 0 ≤ e n k := by
  unfold e
  split
  · exact Int.le_refl 0
  · exact Int.natCast_nonneg _

theorem e_pos (n : Nat) (k : Int) (h0 : 0 ≤ k) (h1 : k ≤ (n : Int)) : 0 < e n k := by
  have hk : ¬ k < 0 := by omega
  simp only [e, hk, if_false]
  have := E_pos n k.toNat (by omega)
  omega

/-- The descent recurrence, valid for every integer column index. -/
theorem e_rec (n : Nat) (k j : Int) (hj : j = k - 1) :
    e (n + 1) k = (k + 1) * e n k + ((n : Int) + 2 - k) * e n j := by
  subst hj
  by_cases hk : k < 0
  · rw [e_neg _ _ hk, e_neg _ _ hk, e_neg _ (k - 1) (by omega)]
    simp
  · obtain ⟨i, rfl⟩ := Int.eq_ofNat_of_zero_le (by omega : 0 ≤ k)
    cases i with
    | zero =>
        rw [e_neg n ((((0 : Nat) : Int)) - 1) (by omega)]
        simp [e, E]
    | succ i =>
        have h1 : ((i + 1 : Nat) : Int) - 1 = (i : Int) := by omega
        rw [h1, e_nat, e_nat, e_nat]
        simp only [E]
        by_cases hi : i ≤ n + 1
        · have : ((n + 1 - i : Nat) : Int) = (n : Int) + 1 - i := by omega
          push_cast [this]
          grind
        · rw [E_zero n i (by omega), E_zero n (i + 1) (by omega)]
          simp

/-- consecutive-column minor of rows `n, n+1` -/
def F (n : Nat) (k : Int) : Int := e n k * e (n + 1) (k + 1) - e n (k + 1) * e (n + 1) k
/-- mirrored consecutive minor -/
def G (n : Nat) (k : Int) : Int := e n k * e (n + 1) k - e n (k - 1) * e (n + 1) (k + 1)
/-- gap-two minor -/
def H (n : Nat) (k : Int) : Int := e n (k - 1) * e (n + 1) (k + 1) - e n (k + 1) * e (n + 1) (k - 1)
/-- mirrored gap-two minor -/
def H' (n : Nat) (k : Int) : Int := e n k * e (n + 1) (k - 1) - e n (k - 2) * e (n + 1) (k + 1)

theorem H_chain (n : Nat) (k : Int) :
    e n k * H n k = e n (k - 1) * F n k + e n (k + 1) * F n (k - 1) := by
  simp only [H, F, Int.sub_add_cancel]
  grind

theorem H'_chain (n : Nat) (k : Int) :
    e n (k - 1) * H' n k = e n k * G n (k - 1) + e n (k - 2) * G n k := by
  have h : k - 1 - 1 = k - 2 := by omega
  simp only [H', G, Int.sub_add_cancel, h]
  grind

theorem H_nonneg (n : Nat) (hF : ∀ k, 0 ≤ F n k) (k : Int) : 0 ≤ H n k := by
  by_cases h0 : k < 0
  · simp only [H]
    rw [e_neg n (k - 1) (by omega), e_neg (n + 1) (k - 1) (by omega)]
    simp
  by_cases h1 : (n : Int) < k
  · simp only [H]
    by_cases h2 : k = (n : Int) + 1
    · rw [e_big n (k + 1) (by omega), e_big (n + 1) (k + 1) (by omega)]
      simp
    · rw [e_big n (k + 1) (by omega), e_big n (k - 1) (by omega)]
      simp
  have hp := e_pos n k (by omega) (by omega)
  have hc := H_chain n k
  have : 0 ≤ e n k * H n k := by
    rw [hc]
    exact Int.add_nonneg (Int.mul_nonneg (e_nonneg _ _) (hF _))
      (Int.mul_nonneg (e_nonneg _ _) (hF _))
  exact Int.le_of_mul_le_mul_left (by simpa using this) hp

theorem H'_nonneg (n : Nat) (hG : ∀ k, 0 ≤ G n k) (k : Int) : 0 ≤ H' n k := by
  by_cases h0 : k ≤ 0
  · simp only [H']
    rw [e_neg n (k - 2) (by omega), e_neg (n + 1) (k - 1) (by omega)]
    simp
  by_cases h1 : (n : Int) + 1 < k
  · simp only [H']
    by_cases h2 : k = (n : Int) + 2
    · rw [e_big n k (by omega), e_big (n + 1) (k + 1) (by omega)]
      simp
    · rw [e_big n k (by omega), e_big n (k - 2) (by omega)]
      simp
  have hp := e_pos n (k - 1) (by omega) (by omega)
  have hc := H'_chain n k
  have : 0 ≤ e n (k - 1) * H' n k := by
    rw [hc]
    exact Int.add_nonneg (Int.mul_nonneg (e_nonneg _ _) (hG _))
      (Int.mul_nonneg (e_nonneg _ _) (hG _))
  exact Int.le_of_mul_le_mul_left (by simpa using this) hp

/-- The key identity for `F`, as a polynomial identity in four consecutive entries of row `n`. -/
theorem algF (n c p q r s bm1 b0 b1 : Int)
    (hbm1 : bm1 = c * q + (n + 3 - c) * p)
    (hb0 : b0 = (c + 1) * r + (n + 2 - c) * q)
    (hb1 : b1 = (c + 2) * s + (n + 1 - c) * r) :
    2 * (b0 * ((c + 2) * b1 + (n + 2 - c) * b0) - b1 * ((c + 1) * b0 + (n + 3 - c) * bm1))
      = 2 * (r * b1 - s * b0)
        + 2 * ((n - c + 2) * (n - c + 2)) * (q * b0 - r * bm1)
        + 2 * (c * c + 3 * c + 1) * (r * b1 - s * b0)
        + 2 * (c + 1) * (r * b0 - q * b1)
        + ((c + 2) * (2 * (n - c) + 5)) * (q * b1 - s * bm1)
        + (n - c + 3) * (r * bm1 - p * b1) := by
  subst hbm1 hb0 hb1
  grind

/-- The identity for `G` at row `n+1`. -/
theorem algG (n c p q r s bm1 b0 b1 : Int)
    (hbm1 : bm1 = c * q + (n + 3 - c) * p)
    (hb0 : b0 = (c + 1) * r + (n + 2 - c) * q)
    (hb1 : b1 = (c + 2) * s + (n + 1 - c) * r) :
    2 * (b0 * ((c + 1) * b0 + (n + 3 - c) * bm1) - bm1 * ((c + 2) * b1 + (n + 2 - c) * b0))
      = 2 * ((n + 1 - c) * (n + 1 - c) + 3 * (n + 1 - c) + 2) * (q * bm1 - p * b0)
        + 2 * ((c + 1) * (c + 1)) * (r * b0 - q * b1)
        + 2 * (n + 2 - c) * (q * b0 - r * bm1)
        + ((n + 3 - c) * (2 * c + 3)) * (r * bm1 - p * b1)
        + (c + 2) * (q * b1 - s * bm1) := by
  subst hbm1 hb0 hb1
  grind

/-- Expressing everything through the entries of row `n` at columns `c-2, …, c+1`. -/
theorem rows (n : Nat) (c : Int) :
    e (n + 1) (c - 1) = c * e n (c - 1) + ((n : Int) + 3 - c) * e n (c - 2) ∧
    e (n + 1) c = (c + 1) * e n c + ((n : Int) + 2 - c) * e n (c - 1) ∧
    e (n + 1) (c + 1) = (c + 2) * e n (c + 1) + ((n : Int) + 1 - c) * e n c ∧
    e (n + 2) c = (c + 1) * e (n + 1) c + ((n : Int) + 3 - c) * e (n + 1) (c - 1) ∧
    e (n + 2) (c + 1) = (c + 2) * e (n + 1) (c + 1) + ((n : Int) + 2 - c) * e (n + 1) c := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · rw [e_rec n (c - 1) (c - 2) (by omega)]
    have h1 : c - 1 + 1 = c := by omega
    have h2 : (n : Int) + 2 - (c - 1) = (n : Int) + 3 - c := by omega
    rw [h1, h2]
  · rw [e_rec n c (c - 1) rfl]
  · rw [e_rec n (c + 1) c (by omega)]
    have h1 : c + 1 + 1 = c + 2 := by omega
    have h2 : (n : Int) + 2 - (c + 1) = (n : Int) + 1 - c := by omega
    rw [h1, h2]
  · rw [e_rec (n + 1) c (c - 1) rfl]
    have h2 : ((n + 1 : Nat) : Int) + 2 - c = (n : Int) + 3 - c := by omega
    rw [h2]
  · rw [e_rec (n + 1) (c + 1) c (by omega)]
    have h1 : c + 1 + 1 = c + 2 := by omega
    have h2 : ((n + 1 : Nat) : Int) + 2 - (c + 1) = (n : Int) + 2 - c := by omega
    rw [h1, h2]

theorem F_step (n : Nat) (hF : ∀ k, 0 ≤ F n k) (hG : ∀ k, 0 ≤ G n k) (c : Int) :
    F n c ≤ F (n + 1) c := by
  by_cases h0 : c < 0
  · simp only [F]
    rw [e_neg n c h0, e_neg (n + 1) c h0, e_neg (n + 1 + 1) c h0]
    simp
  by_cases h1 : (n : Int) + 1 < c
  · simp only [F]
    rw [e_big n c (by omega), e_big n (c + 1) (by omega), e_big (n + 1) c (by omega),
      e_big (n + 1) (c + 1) (by omega)]
    simp
  have hH := H_nonneg n hF c
  have hH' := H'_nonneg n hG c
  have hF0 := hF c
  have hFm := hF (c - 1)
  have hG0 := hG c
  obtain ⟨hbm1, hb0, hb1, hc0, hc1⟩ := rows n c
  have hid := algF n c (e n (c - 2)) (e n (c - 1)) (e n c) (e n (c + 1))
    (e (n + 1) (c - 1)) (e (n + 1) c) (e (n + 1) (c + 1)) hbm1 hb0 hb1
  have eF1 : F (n + 1) c = e (n + 1) c * ((c + 2) * e (n + 1) (c + 1) + ((n : Int) + 2 - c) * e (n + 1) c)
      - e (n + 1) (c + 1) * ((c + 1) * e (n + 1) c + ((n : Int) + 3 - c) * e (n + 1) (c - 1)) := by
    simp only [F]; rw [hc0, hc1]
  have eF0 : F n c = e n c * e (n + 1) (c + 1) - e n (c + 1) * e (n + 1) c := rfl
  have eFm : F n (c - 1) = e n (c - 1) * e (n + 1) c - e n c * e (n + 1) (c - 1) := by
    simp only [F, Int.sub_add_cancel]
  have eG0 : G n c = e n c * e (n + 1) c - e n (c - 1) * e (n + 1) (c + 1) := rfl
  have eH : H n c = e n (c - 1) * e (n + 1) (c + 1) - e n (c + 1) * e (n + 1) (c - 1) := rfl
  have eH' : H' n c = e n c * e (n + 1) (c - 1) - e n (c - 2) * e (n + 1) (c + 1) := rfl
  rw [← eF1, ← eF0, ← eFm, ← eG0, ← eH, ← eH'] at hid
  have m1 : 0 ≤ 2 * (((n : Int) - c + 2) * ((n : Int) - c + 2)) * F n (c - 1) :=
    Int.mul_nonneg (Int.mul_nonneg (by omega) (Int.mul_nonneg (by omega) (by omega))) hFm
  have m2 : 0 ≤ 2 * (c * c + 3 * c + 1) * F n c :=
    Int.mul_nonneg (Int.mul_nonneg (by omega)
      (by have := Int.mul_nonneg (by omega : (0:Int) ≤ c) (by omega : (0:Int) ≤ c); omega)) hF0
  have m3 : 0 ≤ 2 * (c + 1) * G n c := Int.mul_nonneg (by omega) hG0
  have m4 : 0 ≤ ((c + 2) * (2 * ((n : Int) - c) + 5)) * H n c :=
    Int.mul_nonneg (Int.mul_nonneg (by omega) (by omega)) hH
  have m5 : 0 ≤ ((n : Int) - c + 3) * H' n c := Int.mul_nonneg (by omega) hH'
  omega

theorem G_step (n : Nat) (hF : ∀ k, 0 ≤ F n k) (hG : ∀ k, 0 ≤ G n k) (c : Int) :
    0 ≤ G (n + 1) c := by
  by_cases h0 : c < 0
  · simp only [G]
    rw [e_neg (n + 1) c h0, e_neg (n + 1) (c - 1) (by omega)]
    simp
  by_cases h1 : (n : Int) + 1 < c
  · simp only [G]
    rw [e_big (n + 1) c (by omega), e_big (n + 1 + 1) (c + 1) (by omega)]
    simp
  have hH := H_nonneg n hF c
  have hH' := H'_nonneg n hG c
  have hFm := hF (c - 1)
  have hG0 := hG c
  have hGm := hG (c - 1)
  obtain ⟨hbm1, hb0, hb1, hc0, hc1⟩ := rows n c
  have hid := algG n c (e n (c - 2)) (e n (c - 1)) (e n c) (e n (c + 1))
    (e (n + 1) (c - 1)) (e (n + 1) c) (e (n + 1) (c + 1)) hbm1 hb0 hb1
  have eG1 : G (n + 1) c = e (n + 1) c * ((c + 1) * e (n + 1) c + ((n : Int) + 3 - c) * e (n + 1) (c - 1))
      - e (n + 1) (c - 1) * ((c + 2) * e (n + 1) (c + 1) + ((n : Int) + 2 - c) * e (n + 1) c) := by
    simp only [G]; rw [hc0, hc1]
  have eGm : G n (c - 1) = e n (c - 1) * e (n + 1) (c - 1) - e n (c - 2) * e (n + 1) c := by
    have h : c - 1 - 1 = c - 2 := by omega
    simp only [G, Int.sub_add_cancel, h]
  have eG0 : G n c = e n c * e (n + 1) c - e n (c - 1) * e (n + 1) (c + 1) := rfl
  have eFm : F n (c - 1) = e n (c - 1) * e (n + 1) c - e n c * e (n + 1) (c - 1) := by
    simp only [F, Int.sub_add_cancel]
  have eH : H n c = e n (c - 1) * e (n + 1) (c + 1) - e n (c + 1) * e (n + 1) (c - 1) := rfl
  have eH' : H' n c = e n c * e (n + 1) (c - 1) - e n (c - 2) * e (n + 1) (c + 1) := rfl
  rw [← eG1, ← eGm, ← eG0, ← eFm, ← eH, ← eH'] at hid
  have m1 : 0 ≤ 2 * (((n : Int) + 1 - c) * ((n : Int) + 1 - c) + 3 * ((n : Int) + 1 - c) + 2)
      * G n (c - 1) :=
    Int.mul_nonneg (Int.mul_nonneg (by omega)
      (by have := Int.mul_nonneg (by omega : (0:Int) ≤ (n : Int) + 1 - c)
                    (by omega : (0:Int) ≤ (n : Int) + 1 - c); omega)) hGm
  have m2 : 0 ≤ 2 * ((c + 1) * (c + 1)) * G n c :=
    Int.mul_nonneg (Int.mul_nonneg (by omega) (Int.mul_nonneg (by omega) (by omega))) hG0
  have m3 : 0 ≤ 2 * ((n : Int) + 2 - c) * F n (c - 1) := Int.mul_nonneg (by omega) hFm
  have m4 : 0 ≤ (((n : Int) + 3 - c) * (2 * c + 3)) * H' n c :=
    Int.mul_nonneg (Int.mul_nonneg (by omega) (by omega)) hH'
  have m5 : 0 ≤ (c + 2) * H n c := Int.mul_nonneg (by omega) hH
  omega

theorem FG_base : (∀ k, 0 ≤ F 0 k) ∧ (∀ k, 0 ≤ G 0 k) := by
  have hrow : ∀ k : Int, e 1 k = (k + 1) * e 0 k + (2 - k) * e 0 (k - 1) := by
    intro k; rw [e_rec 0 k (k - 1) rfl]; simp
  have z0 : ∀ k : Int, k ≠ 0 → e 0 k = 0 := by
    intro k hk
    by_cases h : k < 0
    · exact e_neg 0 k h
    · exact e_big 0 k (by omega)
  have o0 : e 0 0 = 1 := by simp [e, E]
  constructor
  · intro k
    simp only [F]
    rw [hrow (k + 1), hrow k, Int.add_sub_cancel]
    by_cases hk : k = 0
    · subst hk; rw [z0 (0 + 1) (by decide), z0 (0 - 1) (by decide), o0]; decide
    by_cases hk' : k = -1
    · subst hk'; rw [z0 (-1) (by decide), z0 (-1 - 1) (by decide)]; simp
    · rw [z0 k hk, z0 (k + 1) (by omega)]; simp
  · intro k
    simp only [G]
    rw [hrow (k + 1), hrow k, Int.add_sub_cancel]
    by_cases hk : k = 0
    · subst hk; rw [z0 (0 + 1) (by decide), z0 (0 - 1) (by decide), o0]; decide
    by_cases hk' : k = 1
    · subst hk'; rw [z0 1 (by decide), z0 (1 + 1) (by decide)]; simp
    · rw [z0 k hk, z0 (k - 1) (by omega)]; simp

theorem FG_all : ∀ n : Nat, (∀ k, 0 ≤ F n k) ∧ (∀ k, 0 ≤ G n k)
  | 0 => FG_base
  | n + 1 => by
      obtain ⟨hF, hG⟩ := FG_all n
      exact ⟨fun k => Int.le_trans (hF k) (F_step n hF hG k), G_step n hF hG⟩

theorem part2 (n c : Nat) : solid2 n c ≤ solid2 (n + 1) c := by
  obtain ⟨hF, hG⟩ := FG_all n
  have h := F_step n hF hG (c : Int)
  have a1 : solid2 n c = F n (c : Int) := by
    simp only [solid2, F]
    rw [show ((c : Int) + 1) = ((c + 1 : Nat) : Int) by omega, e_nat, e_nat, e_nat, e_nat]
  have a2 : solid2 (n + 1) c = F (n + 1) (c : Int) := by
    simp only [solid2, F]
    rw [show ((c : Int) + 1) = ((c + 1 : Nat) : Int) by omega, e_nat, e_nat, e_nat, e_nat]
  rw [a1, a2]; exact h

theorem main : MC.Claim := ⟨part1, part2⟩

end MCProof
