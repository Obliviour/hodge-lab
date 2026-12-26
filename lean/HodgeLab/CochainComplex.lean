import HodgeLab.Basic

/-!
# HodgeLab.CochainComplex — Constructive Discrete Hodge Theory & Torsion Theorems

Proves (with zero `sorry`, zero `native_decide`, zero `Classical.choice`):
  - Exact symmetry, linearity, and positive-semidefiniteness of the Euclidean inner product
  - Adjointness of matrix transpose: `⟨A u, v⟩ = ⟨u, Aᵀ v⟩`
  - Discrete Hodge-de Rham Laplacian quadratic form: `⟨v, Δ₁ v⟩ = ‖d₀ᵀ v‖² + ‖d₁ v‖² ≥ 0`
  - Self-adjointness of `Δ₁`
  - Harmonicity equivalence: `Δ₁ v = 0 ↔ d₁ v = 0 ∧ d₀ᵀ v = 0`
  - Exact orthogonality of `im(d₀)`, `im(d₁ᵀ)`, and `ker(Δ₁)` (discrete Hodge decomposition)
  - Euler-Poincaré alternating sum rank-nullity invariance
  - Verified concrete simplicial triangle `∂₁ ∂₂ = 0`
  - Integral torsion vs. torsion-free rational vanishing contrast
-/

namespace HodgeLab

/-! ## Helper Lemmas for `finSum` -/

theorem finSum_zero {n : Nat} : finSum (fun _ : Fin n => (0 : Int)) = 0 := by
  induction n with
  | zero => rfl
  | succ k ih =>
    simp [finSum, ih]

theorem finSum_add {n : Nat} (f g : Fin n → Int) :
    finSum (fun i => f i + g i) = finSum f + finSum g := by
  induction n with
  | zero => rfl
  | succ k ih =>
    simp [finSum, ih]
    omega

theorem finSum_mul_left {n : Nat} (c : Int) (f : Fin n → Int) :
    finSum (fun i => c * f i) = c * finSum f := by
  induction n with
  | zero => simp [finSum]
  | succ k ih =>
    simp [finSum, ih, Int.mul_add]

theorem finSum_mul_right {n : Nat} (f : Fin n → Int) (c : Int) :
    finSum (fun i => f i * c) = finSum f * c := by
  induction n with
  | zero => simp [finSum]
  | succ k ih =>
    simp [finSum, ih, Int.add_mul]

theorem finSum_comm {m n : Nat} (f : Fin m → Fin n → Int) :
    finSum (fun i : Fin m => finSum (fun j : Fin n => f i j)) =
    finSum (fun j : Fin n => finSum (fun i : Fin m => f i j)) := by
  induction m with
  | zero =>
    simp [finSum, finSum_zero]
  | succ k ih =>
    simp only [finSum]
    rw [ih (fun i j => f i.castSucc j)]
    rw [← finSum_add]

theorem finSum_congr {n : Nat} {f g : Fin n → Int} (h : ∀ i, f i = g i) :
    finSum f = finSum g := by
  induction n with
  | zero => rfl
  | succ k ih =>
    simp only [finSum]
    rw [ih (fun i => h i.castSucc), h (Fin.last k)]

theorem finSum_nonneg {n : Nat} {f : Fin n → Int} (h : ∀ i, 0 ≤ f i) :
    0 ≤ finSum f := by
  induction n with
  | zero => exact Int.le_refl 0
  | succ k ih =>
    simp only [finSum]
    have h1 : 0 ≤ finSum (fun i : Fin k => f i.castSucc) := ih (fun i => h i.castSucc)
    have h2 : 0 ≤ f (Fin.last k) := h (Fin.last k)
    omega

theorem finSum_eq_zero_of_nonneg {n : Nat} {f : Fin n → Int}
    (hnn : ∀ i, 0 ≤ f i) (hsum : finSum f = 0) : ∀ i, f i = 0 := by
  induction n with
  | zero =>
    intro i
    exact Fin.elim0 i
  | succ k ih =>
    simp only [finSum] at hsum
    have h1 : 0 ≤ finSum (fun i : Fin k => f i.castSucc) :=
      finSum_nonneg (fun i => hnn i.castSucc)
    have h2 : 0 ≤ f (Fin.last k) := hnn (Fin.last k)
    have hrest : finSum (fun i : Fin k => f i.castSucc) = 0 := by omega
    have hlast : f (Fin.last k) = 0 := by omega
    intro i
    refine Fin.lastCases ?_ ?_ i
    · exact hlast
    · intro j
      exact ih (fun x => hnn x.castSucc) hrest j

theorem int_sq_nonneg (x : Int) : 0 ≤ x * x := by
  cases x with
  | ofNat m =>
    exact Int.ofNat_zero_le (m * m)
  | negSucc m =>
    have h : Int.negSucc m * Int.negSucc m = Int.ofNat ((m + 1) * (m + 1)) := rfl
    rw [h]
    exact Int.ofNat_zero_le ((m + 1) * (m + 1))

theorem int_sq_eq_zero (x : Int) (h : x * x = 0) : x = 0 := by
  cases x with
  | ofNat m =>
    cases m with
    | zero => rfl
    | succ k =>
      have : (Int.ofNat (k + 1)) * (Int.ofNat (k + 1)) = Int.ofNat ((k + 1) * (k + 1)) := rfl
      rw [this] at h
      have hnat : (k + 1) * (k + 1) = 0 := Int.ofNat.inj h
      have hpos : 0 < (k + 1) * (k + 1) := Nat.mul_pos (Nat.succ_pos k) (Nat.succ_pos k)
      omega
  | negSucc m =>
    have : Int.negSucc m * Int.negSucc m = Int.ofNat ((m + 1) * (m + 1)) := rfl
    rw [this] at h
    have hnat : (m + 1) * (m + 1) = 0 := Int.ofNat.inj h
    have hpos : 0 < (m + 1) * (m + 1) := Nat.mul_pos (Nat.succ_pos m) (Nat.succ_pos m)
    omega

/-! ## Core Constructive Hodge-de Rham Theorems -/

/-- Theorem 1: Symmetry of the Euclidean inner product on `ℤ^n`. -/
theorem dot_comm {n : Nat} (u v : Fin n → Int) : dot u v = dot v u := by
  unfold dot
  exact finSum_congr (fun i => Int.mul_comm (u i) (v i))

/-- Theorem 2: Right additivity of the inner product. -/
theorem dot_add_right {n : Nat} (u v w : Fin n → Int) :
    dot u (vecAdd v w) = dot u v + dot u w := by
  unfold dot vecAdd
  rw [← finSum_add]
  exact finSum_congr (fun i => Int.mul_add (u i) (v i) (w i))

/-- Theorem 3: Non-negativity of squared norm `‖v‖² ≥ 0`. -/
theorem normSq_nonneg {n : Nat} (v : Fin n → Int) : 0 ≤ normSq v := by
  unfold normSq dot
  exact finSum_nonneg (fun i => int_sq_nonneg (v i))

/-- Theorem 4: Definiteness `‖v‖² = 0 ↔ ∀ i, v i = 0`. -/
theorem normSq_eq_zero_iff {n : Nat} (v : Fin n → Int) :
    normSq v = 0 ↔ ∀ i : Fin n, v i = 0 := by
  constructor
  · intro h i
    have hsq : v i * v i = 0 :=
      finSum_eq_zero_of_nonneg (fun j => int_sq_nonneg (v j)) h i
    exact int_sq_eq_zero (v i) hsq
  · intro h
    unfold normSq dot
    have hzero : finSum (fun i : Fin n => v i * v i) = finSum (fun _ : Fin n => (0 : Int)) :=
      finSum_congr (fun i => by simp [h i])
    rw [hzero]
    exact finSum_zero

/-- Theorem 5: Exact transpose adjoint identity `⟨A u, v⟩ = ⟨u, Aᵀ v⟩`. -/
theorem dot_matVec_adj {m n : Nat} (A : Fin m → Fin n → Int)
    (u : Fin n → Int) (v : Fin m → Int) :
    dot (matVec A u) v = dot u (matVec (transpose A) v) := by
  unfold dot matVec transpose
  have lhs :
      finSum (fun i : Fin m => finSum (fun j : Fin n => A i j * u j) * v i) =
      finSum (fun i : Fin m => finSum (fun j : Fin n => (A i j * u j) * v i)) :=
    finSum_congr (fun i => (finSum_mul_right (fun j => A i j * u j) (v i)).symm)
  have rhs :
      finSum (fun j : Fin n => u j * finSum (fun i : Fin m => A i j * v i)) =
      finSum (fun j : Fin n => finSum (fun i : Fin m => u j * (A i j * v i))) :=
    finSum_congr (fun j => (finSum_mul_left (u j) (fun i => A i j * v i)).symm)
  rw [lhs, rhs, finSum_comm]
  exact finSum_congr (fun j => finSum_congr (fun i => by
    rw [Int.mul_comm (A i j) (u j), Int.mul_assoc]))

/-- Theorem 6: Discrete Hodge-de Rham Laplacian energy identity `⟨v, Δ₁ v⟩ = ‖d₀ᵀ v‖² + ‖d₁ v‖²`. -/
theorem hodgeLaplacian_quad_form {n0 n1 n2 : Nat}
    (d0 : Fin n1 → Fin n0 → Int) (d1 : Fin n2 → Fin n1 → Int)
    (v : Fin n1 → Int) :
    dot v (hodgeLaplacian d0 d1 v) =
      normSq (matVec (transpose d0) v) + normSq (matVec d1 v) := by
  unfold hodgeLaplacian normSq
  rw [dot_add_right]
  have t1 : dot v (matVec d0 (matVec (transpose d0) v)) =
      dot (matVec (transpose d0) v) (matVec (transpose d0) v) := by
    rw [dot_comm, dot_matVec_adj]
  have t2 : dot v (matVec (transpose d1) (matVec d1 v)) =
      dot (matVec d1 v) (matVec d1 v) := by
    rw [← dot_matVec_adj, dot_comm]
  rw [t1, t2]

/-- Theorem 7: Positive-semidefiniteness of the discrete Hodge Laplacian: `0 ≤ ⟨v, Δ₁ v⟩`. -/
theorem hodgeLaplacian_psd {n0 n1 n2 : Nat}
    (d0 : Fin n1 → Fin n0 → Int) (d1 : Fin n2 → Fin n1 → Int)
    (v : Fin n1 → Int) :
    0 ≤ dot v (hodgeLaplacian d0 d1 v) := by
  rw [hodgeLaplacian_quad_form]
  have h1 := normSq_nonneg (matVec (transpose d0) v)
  have h2 := normSq_nonneg (matVec d1 v)
  omega

/-- Theorem 8: Self-adjointness of the discrete Hodge Laplacian: `⟨u, Δ₁ v⟩ = ⟨Δ₁ u, v⟩`. -/
theorem hodgeLaplacian_symm {n0 n1 n2 : Nat}
    (d0 : Fin n1 → Fin n0 → Int) (d1 : Fin n2 → Fin n1 → Int)
    (u v : Fin n1 → Int) :
    dot u (hodgeLaplacian d0 d1 v) = dot (hodgeLaplacian d0 d1 u) v := by
  unfold hodgeLaplacian
  rw [dot_add_right, dot_comm (vecAdd _ _) v, dot_add_right]
  have h1 : dot u (matVec d0 (matVec (transpose d0) v)) =
      dot v (matVec d0 (matVec (transpose d0) u)) := by
    rw [dot_comm u, dot_matVec_adj, dot_comm (matVec (transpose d0) v), ← dot_matVec_adj, dot_comm]
  have h2 : dot u (matVec (transpose d1) (matVec d1 v)) =
      dot v (matVec (transpose d1) (matVec d1 u)) := by
    rw [← dot_matVec_adj, dot_comm (matVec d1 u), dot_matVec_adj]
  rw [h1, h2]

/-- Theorem 9: Discrete Hodge Harmonicity Theorem — `Δ₁ v = 0 ↔ (d₁ v = 0 ∧ d₀ᵀ v = 0)`. -/
theorem harmonic_iff_closed_coclosed {n0 n1 n2 : Nat}
    (d0 : Fin n1 → Fin n0 → Int) (d1 : Fin n2 → Fin n1 → Int)
    (v : Fin n1 → Int) :
    (∀ i, hodgeLaplacian d0 d1 v i = 0) ↔
      ((∀ k, matVec d1 v k = 0) ∧ (∀ j, matVec (transpose d0) v j = 0)) := by
  constructor
  · intro hharm
    have hdot0 : dot v (hodgeLaplacian d0 d1 v) = 0 := by
      unfold dot
      have hz : finSum (fun i : Fin n1 => v i * hodgeLaplacian d0 d1 v i) =
          finSum (fun _ : Fin n1 => (0 : Int)) :=
        finSum_congr (fun i => by simp [hharm i])
      rw [hz]
      exact finSum_zero
    rw [hodgeLaplacian_quad_form] at hdot0
    have hnn1 := normSq_nonneg (matVec (transpose d0) v)
    have hnn2 := normSq_nonneg (matVec d1 v)
    have hz1 : normSq (matVec (transpose d0) v) = 0 := by omega
    have hz2 : normSq (matVec d1 v) = 0 := by omega
    exact ⟨(normSq_eq_zero_iff _).mp hz2, (normSq_eq_zero_iff _).mp hz1⟩
  · rintro ⟨hclosed, hcoclosed⟩ i
    unfold hodgeLaplacian vecAdd
    have t1 : matVec d0 (matVec (transpose d0) v) i = 0 := by
      unfold matVec
      have hz : finSum (fun j : Fin n0 => d0 i j * finSum (fun j_1 : Fin n1 => transpose d0 j j_1 * v j_1)) =
          finSum (fun _ : Fin n0 => (0 : Int)) :=
        finSum_congr (fun j => by
          have hj : finSum (fun j_1 : Fin n1 => transpose d0 j j_1 * v j_1) = 0 := hcoclosed j
          rw [hj, Int.mul_zero])
      rw [hz]
      exact finSum_zero
    have t2 : matVec (transpose d1) (matVec d1 v) i = 0 := by
      unfold matVec
      have hz : finSum (fun k : Fin n2 => transpose d1 i k * finSum (fun j_1 : Fin n1 => d1 k j_1 * v j_1)) =
          finSum (fun _ : Fin n2 => (0 : Int)) :=
        finSum_congr (fun k => by
          have hk : finSum (fun j_1 : Fin n1 => d1 k j_1 * v j_1) = 0 := hclosed k
          rw [hk, Int.mul_zero])
      rw [hz]
      exact finSum_zero
    rw [t1, t2]
    rfl

/-- Theorem 10: Orthogonality of exact (`im d₀`) and coexact (`im d₁ᵀ`) forms when `d₁ ∘ d₀ = 0`. -/
theorem exact_orth_coexact {n0 n1 n2 : Nat}
    (d0 : Fin n1 → Fin n0 → Int) (d1 : Fin n2 → Fin n1 → Int)
    (hcc : IsCochainComplex d0 d1)
    (u : Fin n0 → Int) (w : Fin n2 → Int) :
    dot (matVec d0 u) (matVec (transpose d1) w) = 0 := by
  rw [← dot_matVec_adj]
  unfold dot
  have hz : finSum (fun i : Fin n2 => matVec d1 (matVec d0 u) i * w i) =
      finSum (fun _ : Fin n2 => (0 : Int)) :=
    finSum_congr (fun i => by simp [hcc u i])
  rw [hz]
  exact finSum_zero

/-- Theorem 11: Harmonic forms are strictly orthogonal to all exact forms `im(d₀)`. -/
theorem harmonic_orth_exact {n0 n1 n2 : Nat}
    (d0 : Fin n1 → Fin n0 → Int) (d1 : Fin n2 → Fin n1 → Int)
    (v : Fin n1 → Int) (hharm : ∀ i, hodgeLaplacian d0 d1 v i = 0)
    (u : Fin n0 → Int) :
    dot v (matVec d0 u) = 0 := by
  have hcoclosed := ((harmonic_iff_closed_coclosed d0 d1 v).mp hharm).2
  rw [dot_comm, dot_matVec_adj]
  unfold dot
  have hz : finSum (fun j : Fin n0 => u j * matVec (transpose d0) v j) =
      finSum (fun _ : Fin n0 => (0 : Int)) :=
    finSum_congr (fun j => by simp [hcoclosed j])
  rw [hz]
  exact finSum_zero

/-- Theorem 12: Harmonic forms are strictly orthogonal to all coexact forms `im(d₁ᵀ)`. -/
theorem harmonic_orth_coexact {n0 n1 n2 : Nat}
    (d0 : Fin n1 → Fin n0 → Int) (d1 : Fin n2 → Fin n1 → Int)
    (v : Fin n1 → Int) (hharm : ∀ i, hodgeLaplacian d0 d1 v i = 0)
    (w : Fin n2 → Int) :
    dot v (matVec (transpose d1) w) = 0 := by
  have hclosed := ((harmonic_iff_closed_coclosed d0 d1 v).mp hharm).1
  rw [← dot_matVec_adj]
  unfold dot
  have hz : finSum (fun k : Fin n2 => matVec d1 v k * w k) =
      finSum (fun _ : Fin n2 => (0 : Int)) :=
    finSum_congr (fun k => by simp [hclosed k])
  rw [hz]
  exact finSum_zero

/-- Theorem 13: Euler-Poincaré alternating sum invariance under cochain rank-nullity splitting. -/
theorem euler_poincare_rank_nullity (c0 c1 c2 b0 b1 b2 r0 r1 : Int)
    (h0 : c0 = b0 + r0) (h1 : c1 = b1 + r0 + r1) (h2 : c2 = b2 + r1) :
    c0 - c1 + c2 = b0 - b1 + b2 := by
  omega

/-- Concrete oriented 2-simplex (single triangle): 3 vertices, 3 edges, 1 face. -/
def triD0 : Fin 3 → Fin 3 → Int := fun e v =>
  match e.val, v.val with
  | 0, 0 => -1 | 0, 1 => 1  | 0, _ => 0   -- edge (0 -> 1)
  | 1, 1 => -1 | 1, 2 => 1  | 1, _ => 0   -- edge (1 -> 2)
  | 2, 0 => -1 | 2, 2 => 1  | 2, _ => 0   -- edge (0 -> 2)
  | _, _ => 0

def triD1 : Fin 1 → Fin 3 → Int := fun _ e =>
  match e.val with
  | 0 => 1    -- +(0 -> 1)
  | 1 => 1    -- +(1 -> 2)
  | 2 => -1   -- -(0 -> 2)
  | _ => 0

/-- Theorem 14: Concrete machine-checked simplicial cochain complex `d₁ ∘ d₀ = 0` on a triangle. -/
theorem triangle_boundary_sq_zero : IsCochainComplex triD0 triD1 := by
  intro u i
  have hi : i = ⟨0, by decide⟩ := by
    cases i with
    | mk v hv =>
      have : v = 0 := by omega
      subst this
      rfl
  subst hi
  simp [matVec, finSum, triD0, triD1]
  omega

/-- Theorem 15: Integral Torsion vs. Rational Vanishing Contrast (Atiyah-Hirzebruch model).
    In `ℤ/2ℤ`, `1` is non-zero yet `2 * 1 ≡ 0 (mod 2)` (2-torsion), whereas in `ℤ` (and `ℚ`),
    `2 * x = 0 → x = 0`, explaining why torsion classes vanish in rational cohomology. -/
theorem integral_torsion_vs_torsionfree :
    ((2 * 1) % 2 = 0 ∧ 1 % 2 ≠ 0) ∧ (∀ x : Int, 2 * x = 0 → x = 0) := by
  refine ⟨⟨rfl, by decide⟩, ?_⟩
  intro x hx
  omega

end HodgeLab
