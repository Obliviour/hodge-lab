/-!
# HodgeLab.Basic — Core Constructive Specifications for the Hodge Conjecture Lab

Pure Lean 4.14.0 core definitions (zero Mathlib, zero `Classical.choice`, zero `sorry`).
Defines Hodge diamonds, finite-dimensional integer cochain spaces, discrete Hodge-de Rham
Laplacians, Fermat Shioda character arithmetic, and Keep-or-Revert oracle monotonicity.
-/

namespace HodgeLab

/-- Finite sum `f 0 + f 1 + ... + f (n - 1)` over `Nat`. -/
def sumNat : Nat → (Nat → Nat) → Nat
  | 0, _ => 0
  | n + 1, f => sumNat n f + f n

/-- Finite sum over `Fin n` valued in `Int` via structural recursion on `n`. -/
def finSum : {n : Nat} → (Fin n → Int) → Int
  | 0, _ => 0
  | n + 1, f => finSum (fun i : Fin n => f i.castSucc) + f (Fin.last n)

/-- An `n`-dimensional Hodge diamond with entries `h p q = h^{p,q}` (zero outside `[0, dim]`). -/
structure HodgeDiamond where
  dim : Nat
  h : Nat → Nat → Nat

/-- Hodge symmetry: `h^{p,q} = h^{q,p}` for all `p, q ≤ dim`. -/
def IsHodgeSymmetric (D : HodgeDiamond) : Prop :=
  ∀ p q : Nat, p ≤ D.dim → q ≤ D.dim → D.h p q = D.h q p

/-- Serre duality: `h^{p,q} = h^{dim - p, dim - q}` for all `p, q ≤ dim`. -/
def IsSerreDual (D : HodgeDiamond) : Prop :=
  ∀ p q : Nat, p ≤ D.dim → q ≤ D.dim → D.h p q = D.h (D.dim - p) (D.dim - q)

/-- `k`-th Betti number `b_k = ∑_{p=0}^{dim} h^{p, k - p}` (summing only valid `q = k - p ≤ dim`). -/
def betti (D : HodgeDiamond) (k : Nat) : Nat :=
  sumNat (D.dim + 1) (fun p => if p ≤ k ∧ k - p ≤ D.dim then D.h p (k - p) else 0)

/-! ## Finite-Dimensional Integer Cochain Spaces -/

/-- Zero vector in `ℤ^n`. -/
def vecZero {n : Nat} : Fin n → Int := fun _ => 0

/-- Vector addition in `ℤ^n`. -/
def vecAdd {n : Nat} (u v : Fin n → Int) : Fin n → Int := fun i => u i + v i

/-- Standard Euclidean inner product on `ℤ^n`. -/
def dot {n : Nat} (u v : Fin n → Int) : Int :=
  finSum (fun i : Fin n => u i * v i)

/-- Squared Euclidean norm `‖v‖² = ⟨v, v⟩` on `ℤ^n`. -/
def normSq {n : Nat} (v : Fin n → Int) : Int :=
  dot v v

/-- Matrix-vector product `(A v)_i = ∑_j A i j * v j`. -/
def matVec {m n : Nat} (A : Fin m → Fin n → Int) (v : Fin n → Int) : Fin m → Int :=
  fun i => finSum (fun j : Fin n => A i j * v j)

/-- Matrix transpose `(Aᵀ) j i = A i j`. -/
def transpose {m n : Nat} (A : Fin m → Fin n → Int) : Fin n → Fin m → Int :=
  fun j i => A i j

/-- Cochain complex condition `d₁ ∘ d₀ = 0`. -/
def IsCochainComplex {n0 n1 n2 : Nat}
    (d0 : Fin n1 → Fin n0 → Int) (d1 : Fin n2 → Fin n1 → Int) : Prop :=
  ∀ u : Fin n0 → Int, ∀ i : Fin n2, matVec d1 (matVec d0 u) i = 0

/-- Discrete Hodge-de Rham 1-Laplacian `Δ₁ v = d₀ (d₀ᵀ v) + d₁ᵀ (d₁ v)`. -/
def hodgeLaplacian {n0 n1 n2 : Nat}
    (d0 : Fin n1 → Fin n0 → Int) (d1 : Fin n2 → Fin n1 → Int)
    (v : Fin n1 → Int) : Fin n1 → Int :=
  vecAdd (matVec d0 (matVec (transpose d0) v)) (matVec (transpose d1) (matVec d1 v))

/-! ## Fermat Hypersurface Shioda Character Arithmetic -/

/-- Sum of entries of a Fermat character tuple `α`. -/
def charSum : List Nat → Nat
  | [] => 0
  | a :: as => a + charSum as

/-- Negated character `(-α) mod d` mapping `a ↦ d - a`. -/
def negChar (d : Nat) : List Nat → List Nat
  | [] => []
  | a :: as => (d - a) :: negChar d as

/-- Scaled character `(t · α) mod d`. -/
def scaleChar (d t : Nat) : List Nat → List Nat
  | [] => []
  | a :: as => ((t * a) % d) :: scaleChar d t as

/-- True iff every entry of `α` lies strictly in `{1, ..., d - 1}`. -/
def validFermatEntries (d : Nat) : List Nat → Prop
  | [] => True
  | a :: as => (1 ≤ a ∧ a < d) ∧ validFermatEntries d as

/-- Decidable check that `α` contains a complementary pair `(a, b)` with `a + b = d`. -/
def hasComplementaryPairBool (d : Nat) : List Nat → Bool
  | [] => false
  | a :: as => as.any (fun b => a + b == d) || hasComplementaryPairBool d as

/-- Decidable check that `α` satisfies the Shioda Hodge condition for all units in `units`. -/
def isShiodaHodgeForUnits (d targetSum : Nat) (units : List Nat) (alpha : List Nat) : Bool :=
  units.all (fun t => charSum (scaleChar d t alpha) == targetSum)

/-! ## Keep-or-Revert Autoresearch Oracle Step -/

/-- Monotone Keep-or-Revert transition preserving the highest verified oracle score. -/
def keepOrRevertStep (best cand : Nat) : Nat :=
  if best < cand then cand else best

end HodgeLab
