import HodgeLab.Basic
import HodgeLab.CochainComplex
import HodgeLab.FermatShioda

/-!
# HodgeLab.Audit — Machine-Checked `#print axioms` TCB Audit

Audits all 25 exported constructive theorems in `HodgeLab` to confirm:
  - ZERO `sorryAx`
  - ZERO custom `axiom`
  - ZERO `Lean.ofReduceBool` / `native_decide`
  - ZERO `Classical.choice`
-/

#print axioms HodgeLab.dot_comm
#print axioms HodgeLab.dot_add_right
#print axioms HodgeLab.normSq_nonneg
#print axioms HodgeLab.normSq_eq_zero_iff
#print axioms HodgeLab.dot_matVec_adj
#print axioms HodgeLab.hodgeLaplacian_quad_form
#print axioms HodgeLab.hodgeLaplacian_psd
#print axioms HodgeLab.hodgeLaplacian_symm
#print axioms HodgeLab.harmonic_iff_closed_coclosed
#print axioms HodgeLab.exact_orth_coexact
#print axioms HodgeLab.harmonic_orth_exact
#print axioms HodgeLab.harmonic_orth_coexact
#print axioms HodgeLab.euler_poincare_rank_nullity
#print axioms HodgeLab.triangle_boundary_sq_zero
#print axioms HodgeLab.integral_torsion_vs_torsionfree
#print axioms HodgeLab.hodge_serre_combined_symm
#print axioms HodgeLab.poincare_duality_betti
#print axioms HodgeLab.fermat_negChar_sum
#print axioms HodgeLab.fermat_mid_weight_neg_preserved
#print axioms HodgeLab.fermat_pair_scale_invariant
#print axioms HodgeLab.fermat_d3_cubic_witness
#print axioms HodgeLab.fermat_d6_indecomposable_witness
#print axioms HodgeLab.fermat_d12_sporadic_witness
#print axioms HodgeLab.fermat_d21_sporadic_witness
#print axioms HodgeLab.keep_or_revert_monotone
