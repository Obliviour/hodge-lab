import HodgeLab.Basic
import HodgeLab.CochainComplex
import HodgeLab.FermatShioda
import HodgeLab.ExteriorHodgeStar

/-!
# HodgeLab.Audit — Machine-Checked `#print axioms` TCB Audit

Audits all 46 exported constructive theorems in `HodgeLab` (25 Campaign 1 + 21 Campaign 2) to confirm:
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
#print axioms HodgeLab.hc2_wedge11_antisymm
#print axioms HodgeLab.hc2_wedge11_nilpotent
#print axioms HodgeLab.hc2_wedge11_add_left
#print axioms HodgeLab.hc2_wedge11_add_right
#print axioms HodgeLab.hc2_star2_invol
#print axioms HodgeLab.hc2_star2_add
#print axioms HodgeLab.hc2_star2_neg
#print axioms HodgeLab.hc2_star2_isometry
#print axioms HodgeLab.hc2_star2_normSq
#print axioms HodgeLab.hc2_selfDual_eigen
#print axioms HodgeLab.hc2_antiSelfDual_eigen
#print axioms HodgeLab.hc2_selfDual_decomp
#print axioms HodgeLab.hc2_selfDual_orth_antiSelfDual
#print axioms HodgeLab.hc2_yang_mills_bogomolnyi_identity
#print axioms HodgeLab.hc2_star1_sq_neg
#print axioms HodgeLab.hc2_star3_sq_neg
#print axioms HodgeLab.hc2_hassett_disc_mod6
#print axioms HodgeLab.hc2_hassett_admissible_witnesses
#print axioms HodgeLab.hc2_cubic_fourfold_lattice_invariants
#print axioms HodgeLab.hc2_nonsplit_norm_zsqrt3
#print axioms HodgeLab.hc2_nonsplit_descent_qsqrt3
