import Lake
open Lake DSL

package «hodge_lab_lean» where
  leanOptions := #[
    ⟨`autoImplicit, false⟩,
    ⟨`relaxedAutoImplicit, false⟩
  ]

@[default_target]
lean_lib «HodgeLab» where
  roots := #[
    `HodgeLab.Basic,
    `HodgeLab.CochainComplex,
    `HodgeLab.FermatShioda,
    `HodgeLab.ExteriorHodgeStar,
    `HodgeLab.Audit
  ]
