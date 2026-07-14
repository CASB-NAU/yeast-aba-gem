# Changelog

## v1.0.0
Initial release.

- Base model: Yeast9 v9.1.0 (SysBioChalmers/yeast-GEM).
- Added heterologous *Botrytis cinerea* "direct" ABA pathway from FPP:
  reactions `ABA_BcABA3`, `ABA_BcABA12_CPR`, `ABA_BcABA4` (all mass/charge balanced),
  transport `ABA_transport`, exchange `EX_ABA_e`.
- Added metabolites: s_ABA_IE_c, s_ABA_DHIAA_c, s_ABA_c, s_ABA_e.
- Model: 4107 reactions, 2752 metabolites, 1148 genes.
- FBA: growth 0.0809 1/h; max theoretical ABA flux 0.185 mmol/gDW/h.
- Escher maps: central metabolism (iMM904) + ABA branch (compartment-faithful,
  mitochondrial MVA entry + HMG-CoA transport), and linear glucose->ABA map.
