import HodgeLab.Basic

/-!
# HodgeLab.FermatShioda — Constructive Hodge Symmetry, Poincare Duality & Fermat Shioda Theorems

Proves (with zero `sorry`, zero `native_decide`, zero `Classical.choice`):
  - Combined Hodge + Serre diamond involution `h^{p,q} = h^{n-q, n-p}`
  - Poincaré duality for Betti numbers `b_k = b_{2n - k}` from Hodge + Serre duality
  - Fermat character negation weight sum `charSum (negChar d α) + charSum α = |α| * d`
  - Middle Hodge weight preservation under `t = -1 ∈ (ℤ/dℤ)^×`
  - Complementary-pair Shioda weight invariance under any `t` coprime to `d`
  - Verified witnesses for `X_4^3` (decomposable), `X_4^6`, `X_4^{12}`, `X_4^{21}` (indecomposable!)
  - Keep-or-Revert autoresearch oracle monotonicity
-/

namespace HodgeLab

/-! ## Helper Lemmas for `sumNat` -/

theorem sumNat_congr {n : Nat} {f g : Nat → Nat} (h : ∀ i, i < n → f i = g i) :
    sumNat n f = sumNat n g := by
  induction n with
  | zero => rfl
  | succ m ih =>
    simp only [sumNat]
    rw [ih (fun i hi => h i (Nat.lt_succ_of_lt hi)), h m (Nat.lt_succ_self m)]

theorem sumNat_add_shift (m : Nat) (f : Nat → Nat) :
    sumNat (m + 1) f = f 0 + sumNat m (fun i => f (i + 1)) := by
  induction m with
  | zero =>
    simp [sumNat]
  | succ k ih =>
    change sumNat (k + 1) f + f (k + 1) = f 0 + (sumNat k (fun i => f (i + 1)) + f (k + 1))
    rw [ih]
    omega

theorem sumNat_rev (n : Nat) (f : Nat → Nat) :
    sumNat n (fun i => f (n - 1 - i)) = sumNat n f := by
  induction n with
  | zero => rfl
  | succ m ih =>
    have hnorm : sumNat (m + 1) (fun i => f (m + 1 - 1 - i)) = sumNat (m + 1) (fun i => f (m - i)) :=
      sumNat_congr (fun i _ => by
        have : m + 1 - 1 - i = m - i := by omega
        rw [this])
    rw [hnorm, sumNat_add_shift m (fun i => f (m - i))]
    have h0 : m - 0 = m := Nat.sub_zero m
    rw [h0]
    have htail : sumNat m (fun i => f (m - (i + 1))) = sumNat m (fun i => f (m - 1 - i)) :=
      sumNat_congr (fun i _ => by
        have : m - (i + 1) = m - 1 - i := by omega
        rw [this])
    rw [htail, ih]
    simp only [sumNat]
    omega

/-! ## Hodge Diamond & Poincaré Duality Theorems -/

/-- Theorem 16: Hodge symmetry + Serre duality implies anti-diagonal symmetry `h^{p,q} = h^{n-q, n-p}`. -/
theorem hodge_serre_combined_symm (D : HodgeDiamond)
    (hh : IsHodgeSymmetric D) (hs : IsSerreDual D)
    (p q : Nat) (hp : p ≤ D.dim) (hq : q ≤ D.dim) :
    D.h p q = D.h (D.dim - q) (D.dim - p) := by
  rw [hh p q hp hq]
  exact hs q p hq hp

/-- Theorem 17: Poincaré Duality `b_k = b_{2n - k}` derived constructively from Serre duality. -/
theorem poincare_duality_betti (D : HodgeDiamond)
    (hs : IsSerreDual D) (k : Nat) (hk : k ≤ 2 * D.dim) :
    betti D k = betti D (2 * D.dim - k) := by
  unfold betti
  rw [← sumNat_rev (D.dim + 1)
    (fun p => if p ≤ 2 * D.dim - k ∧ 2 * D.dim - k - p ≤ D.dim then D.h p (2 * D.dim - k - p) else 0)]
  apply sumNat_congr
  intro p hp
  have hp_le : p ≤ D.dim := by omega
  have hrev : D.dim + 1 - 1 - p = D.dim - p := by omega
  rw [hrev]
  cases inferInstanceAs (Decidable (p ≤ k ∧ k - p ≤ D.dim)) with
  | isTrue hcond =>
    have h1 : D.dim - p ≤ 2 * D.dim - k := by omega
    have h2 : 2 * D.dim - k - (D.dim - p) ≤ D.dim := by omega
    rw [if_pos hcond, if_pos ⟨h1, h2⟩]
    have hq_eq : 2 * D.dim - k - (D.dim - p) = D.dim - (k - p) := by omega
    rw [hq_eq]
    exact hs p (k - p) hp_le hcond.2
  | isFalse hcond =>
    have hnot2 : ¬ (D.dim - p ≤ 2 * D.dim - k ∧ 2 * D.dim - k - (D.dim - p) ≤ D.dim) := by
      intro h2
      have h2a := h2.1
      have h2b := h2.2
      have hp_k : p ≤ k := by clear hcond h2; omega
      have hkp_d : k - p ≤ D.dim := by clear hcond h2; omega
      exact hcond ⟨hp_k, hkp_d⟩
    rw [if_neg hcond, if_neg hnot2]

/-! ## Fermat Hypersurface Shioda Character-Sum Theorems -/

/-- Theorem 18: Character negation sum identity `charSum (negChar d α) + charSum α = |α| * d`. -/
theorem fermat_negChar_sum (d : Nat) (alpha : List Nat) (hv : validFermatEntries d alpha) :
    charSum (negChar d alpha) + charSum alpha = alpha.length * d := by
  induction alpha with
  | nil =>
    simp [charSum, negChar]
  | cons a as ih =>
    rcases hv with ⟨⟨_, hlt⟩, hrest⟩
    have htail := ih hrest
    simp only [negChar, charSum, List.length_cons]
    have hmul : (as.length + 1) * d = as.length * d + d := Nat.succ_mul as.length d
    omega

/-- Theorem 19: Middle Hodge weight `(m+1)*d` is identically preserved by `t = -1 ∈ (ℤ/dℤ)^×`. -/
theorem fermat_mid_weight_neg_preserved (d m : Nat) (alpha : List Nat)
    (hlen : alpha.length = 2 * m + 2)
    (hv : validFermatEntries d alpha)
    (hmid : charSum alpha = (m + 1) * d) :
    charSum (negChar d alpha) = (m + 1) * d := by
  have hsum := fermat_negChar_sum d alpha hv
  rw [hlen, hmid] at hsum
  have h2 : (2 * m + 2) * d = (m + 1) * d + (m + 1) * d := by
    have : 2 * m + 2 = (m + 1) + (m + 1) := by omega
    rw [this, Nat.add_mul]
  omega

/-- Theorem 20: Complementary pair invariance under scaling `(t * a) % d + (t * (d - a)) % d = d`.
    This is the fundamental arithmetic engine behind Shioda's decomposable Hodge classes! -/
theorem fermat_pair_scale_invariant (d t a : Nat)
    (hd : 0 < d) (ha_lt : a < d) (hnonzero : 0 < (t * a) % d) :
    (t * a) % d + (t * (d - a)) % d = d := by
  have hsum_eq : t * a + t * (d - a) = t * d := by
    rw [← Nat.mul_add]
    have : a + (d - a) = d := by omega
    rw [this]
  have hmod0 : (t * a + t * (d - a)) % d = 0 := by
    rw [hsum_eq, Nat.mul_mod_left]
  have hr1_lt : (t * a) % d < d := Nat.mod_lt _ hd
  have hr2_lt : (t * (d - a)) % d < d := Nat.mod_lt _ hd
  have hadd_mod : ((t * a) % d + (t * (d - a)) % d) % d = 0 := by
    rw [← Nat.add_mod, hmod0]
  have hlt2d : (t * a) % d + (t * (d - a)) % d < 2 * d := by omega
  have hpos : 0 < (t * a) % d + (t * (d - a)) % d := by omega
  have hdiv : ((t * a) % d + (t * (d - a)) % d) = d * (((t * a) % d + (t * (d - a)) % d) / d) := by
    have hdm := Nat.div_add_mod ((t * a) % d + (t * (d - a)) % d) d
    rw [hadd_mod, Nat.add_zero] at hdm
    exact hdm.symm
  cases hq : ((t * a) % d + (t * (d - a)) % d) / d with
  | zero =>
    rw [hq, Nat.mul_zero] at hdiv
    omega
  | succ q' =>
    cases q' with
    | zero =>
      rw [hq, Nat.mul_one] at hdiv
      exact hdiv
    | succ q'' =>
      rw [hq] at hdiv
      have hge2d : d * 2 ≤ d * (q'' + 1 + 1) := Nat.mul_le_mul_left d (by omega)
      omega

/-- Theorem 21: Verified Shioda Hodge & decomposable witness `[1,1,1,2,2,2]` on cubic fourfold `X_4^3`. -/
theorem fermat_d3_cubic_witness :
    isShiodaHodgeForUnits 3 9 [1, 2] [1, 1, 1, 2, 2, 2] = true ∧
    hasComplementaryPairBool 3 [1, 1, 1, 2, 2, 2] = true := by
  exact ⟨rfl, rfl⟩

/-- Theorem 22: Verified Shioda Hodge & INDECOMPOSABLE witness `[1,1,4,4,4,4]` on sextic fourfold `X_4^6`. -/
theorem fermat_d6_indecomposable_witness :
    isShiodaHodgeForUnits 6 18 [1, 5] [1, 1, 4, 4, 4, 4] = true ∧
    hasComplementaryPairBool 6 [1, 1, 4, 4, 4, 4] = false := by
  exact ⟨rfl, rfl⟩

/-- Theorem 23: Verified Shioda Hodge & INDECOMPOSABLE sporadic witness `[1,1,7,7,10,10]` on `X_4^{12}`. -/
theorem fermat_d12_sporadic_witness :
    isShiodaHodgeForUnits 12 36 [1, 5, 7, 11] [1, 1, 7, 7, 10, 10] = true ∧
    hasComplementaryPairBool 12 [1, 1, 7, 7, 10, 10] = false := by
  exact ⟨rfl, rfl⟩

/-- Theorem 24: Verified Shioda Hodge & INDECOMPOSABLE sporadic witness `[1,4,10,13,16,19]` on `X_4^{21}`. -/
theorem fermat_d21_sporadic_witness :
    isShiodaHodgeForUnits 21 63 [1, 2, 4, 5, 8, 10, 11, 13, 16, 17, 19, 20] [1, 4, 10, 13, 16, 19] = true ∧
    hasComplementaryPairBool 21 [1, 4, 10, 13, 16, 19] = false := by
  exact ⟨rfl, rfl⟩

/-- Theorem 25: Keep-or-Revert oracle monotonicity — verified score never degrades across steps. -/
theorem keep_or_revert_monotone (best cand : Nat) :
    best ≤ keepOrRevertStep best cand ∧ cand ≤ keepOrRevertStep best cand := by
  unfold keepOrRevertStep
  cases Nat.decLt best cand with
  | isTrue h =>
    rw [if_pos h]
    exact ⟨Nat.le_of_lt h, Nat.le_refl cand⟩
  | isFalse h =>
    rw [if_neg h]
    exact ⟨Nat.le_refl best, Nat.le_of_not_lt h⟩

end HodgeLab
