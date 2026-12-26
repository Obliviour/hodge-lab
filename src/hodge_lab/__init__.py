"""hodge_lab: Exact mathematical oracles for the Hodge Conjecture Research OS."""

from .hodge_diamond import (
    HodgeDiamond,
    hypersurface_hodge_diamond,
    complete_intersection_hodge_diamond,
    hirzebruch_chi_y_complete_intersection,
)
from .cochain_hodge import (
    SimplicialComplex,
    sphere_s2_complex,
    torus_t2_complex,
    rp2_complex,
    moore_torsion_complex,
    smith_normal_form,
    analyze_cochain_hodge,
)
from .fermat_shioda import (
    analyze_fermat_hypersurface,
    stickelberger_kernel_analysis,
)
from .abelian_weil import (
    AbelianTorus,
    verify_riemann_relations,
    compute_rational_hodge_classes,
    compute_divisor_product_span,
    construct_weil_fourfold,
    construct_nonsplit_weil_fourfold,
    construct_nonprojective_kahler_torus,
    construct_indefinite_kahler_torus,
    construct_generic_pp_abelian_variety,
    construct_explicit_weil_basis,
    cup_product_pairing_h4,
)

__all__ = [
    "HodgeDiamond",
    "hypersurface_hodge_diamond",
    "complete_intersection_hodge_diamond",
    "hirzebruch_chi_y_complete_intersection",
    "SimplicialComplex",
    "sphere_s2_complex",
    "torus_t2_complex",
    "rp2_complex",
    "moore_torsion_complex",
    "smith_normal_form",
    "analyze_cochain_hodge",
    "analyze_fermat_hypersurface",
    "stickelberger_kernel_analysis",
    "AbelianTorus",
    "verify_riemann_relations",
    "compute_rational_hodge_classes",
    "compute_divisor_product_span",
    "construct_weil_fourfold",
    "construct_nonsplit_weil_fourfold",
    "construct_nonprojective_kahler_torus",
    "construct_indefinite_kahler_torus",
    "construct_generic_pp_abelian_variety",
    "construct_explicit_weil_basis",
    "cup_product_pairing_h4",
]
