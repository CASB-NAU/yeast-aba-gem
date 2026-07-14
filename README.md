# yeast-ABA-GEM

**A genome-scale metabolic model (GEM) of an abscisic-acid–producing *Saccharomyces cerevisiae* strain.**

This repository extends the consensus yeast GEM **Yeast9 (v9.1.0)** with a heterologous
*Botrytis cinerea*–type "direct" abscisic acid (ABA) biosynthetic pathway branching from
farnesyl diphosphate (FPP). It is intended as a design scaffold for ABA cell-factory
engineering in the **BY4742** chassis.

---

## Pathway map

The figure below shows the *S. cerevisiae* central carbon metabolism (Escher **iMM904**
layout — glycolysis, pentose phosphate pathway, TCA cycle, fermentation) with the
heterologous **mevalonate → FPP → ABA** branch appended. Arrow width / colour encodes
parsimonious-FBA flux under maximal ABA production.

The map is **compartment-faithful**: in Yeast9 the mevalonate-pathway entry
(ERG10, ERG13) is **mitochondrial**; HMG-CoA is then transported to the cytosol
before tHMG1 (HMG-CoA reductase), and the remainder of the MVA/FPP route and the
ABA pathway are cytosolic.

![Central metabolism + ABA pathway](figures/central_metabolism_plus_ABA.png)

A linear, step-by-step view of the glucose → ABA route (with cofactors and pFBA flux
per step) is also provided:

![Glucose to ABA linear pathway](figures/glucose_to_ABA_pathway.png)

Interactive versions (drag/zoom, hover for reaction detail) are in [`maps/`](maps/):
open the `.html` files in a browser, or load the `.escher.json` files at
[escher.github.io](https://escher.github.io).

---

## Model overview

| Property | Value |
|---|---|
| Model ID | `yeastGEM_ABA_v1` |
| Base model | Yeast9 v9.1.0 (`SysBioChalmers/yeast-GEM`) |
| Chassis | BY4742 |
| Reactions | 4107 |
| Metabolites | 2752 |
| Genes | 1148 |
| Objective | `r_2111` (biomass / growth) |
| Predicted growth (glucose, aerobic) | 0.0809 h⁻¹ |
| Max. theoretical ABA flux | 0.185 mmol·gDW⁻¹·h⁻¹ |
| ABA flux at 90 % of max growth | 0.023 mmol·gDW⁻¹·h⁻¹ |

---

## Strain design encoded in this model

**Heterologous ABA pathway** (*Botrytis cinerea* "direct" route from FPP; genes
codon-optimised for *Yarrowia lipolytica*, sequences in [`data/`](data/)):

| Reaction ID | Gene(s) | Equation | Balanced |
|---|---|---|---|
| `ABA_BcABA3` | YlABA3 | FPP → α-ionylideneethane + PPi | ✓ |
| `ABA_BcABA12_CPR` | YlABA1 · YlABA2 · YlCPR1 | α-IE + 5 O₂ + 5 NADPH + 5 H⁺ → DH-α-IAA + 6 H₂O + 5 NADP⁺ | ✓ |
| `ABA_BcABA4` | YlABA4 | DH-α-IAA + NAD⁺ → ABA + NADH + H⁺ | ✓ |
| `ABA_transport` | — (passive diffusion, no GPR) | ABA[c] → ABA[e] | — |
| `EX_ABA_e` | — (exchange) | ABA[e] → | — |

New metabolites: `s_ABA_IE_c` (C₁₅H₂₄), `s_ABA_DHIAA_c` (C₁₅H₂₂O₄),
`s_ABA_c` / `s_ABA_e` (C₁₅H₂₀O₄).

**Native overexpression targets** (mevalonate/FPP precursor supply):

| Gene | Systematic name |
|---|---|
| ERG10 | YPL028W |
| ERG13 | YML126C |
| tHMG1 (HMG1) | YML075C |
| ERG12 | YMR208W |
| ERG8 | YMR220W |
| ERG19 | YNR043W |
| IDI1 | YPL117C |

**Knockout:** GAL80 (YML051W).

---

## Important modelling caveats

1. **GAL80 knockout is *not* represented in the model.** GAL80 is a transcriptional
   regulator with no associated metabolic reaction, so it cannot be encoded as a
   reaction deletion in a constraint-based GEM. It matters biologically (de-repression
   of GAL-promoter–driven heterologous genes) but is out of scope for stoichiometric FBA.

2. **Native-gene overexpression cannot be quantified by plain FBA.** Overexpression of
   ERG10/13/12/8/19, IDI1 and tHMG1 has no effect in unconstrained FBA (no enzyme
   capacity constraints). Use an enzyme-constrained model (**GECKO / ecYeast**) for
   overexpression-quantitative predictions.

3. **The P450 oxidation steps are lumped.** BcABA1 and BcABA2 (two cytochrome-P450
   monooxygenases) plus CPR1 are collapsed into one net reaction
   (α-IE + 5 O₂ + 5 NADPH → DH-α-IAA). This is a standard, mass/charge-balanced
   simplification for GEM/FBA and omits the individual intermediates
   (α-ionylideneacetic acid, 1′-deoxy-ABA, …).

4. **ABA export (`ABA_transport`) is a no-GPR passive-diffusion reaction.** It is required
   for ABA to leave the system in FBA. It assumes weak-acid passive diffusion
   (ABA pKa ≈ 4.7) plus ion trapping at acidic extracellular pH — it does **not** claim a
   dedicated efflux transporter has been introduced. If intracellular ABA accumulation is
   observed experimentally, secretion may be rate-limiting and would require a dedicated
   efflux transporter — a limitation not predictable by stoichiometric FBA.

---

## Repository layout

```
yeast-ABA-GEM/
├── model/
│   ├── yeast-ABA-GEM.xml        # SBML L3 FBC2 (primary model)
│   ├── yeast-ABA-GEM.json       # COBRApy JSON
│   └── model_summary.json       # machine-readable summary + FBA results
├── maps/
│   ├── central_metabolism_plus_ABA.escher.json  # Escher map (iMM904 + ABA)
│   ├── central_metabolism_plus_ABA.html         # interactive
│   ├── glucose_to_ABA.escher.json               # linear glucose→ABA map
│   └── glucose_to_ABA.html                      # interactive
├── figures/
│   ├── central_metabolism_plus_ABA.png
│   └── glucose_to_ABA_pathway.png
├── code/
│   ├── load_model.py            # load + FBA sanity check
│   └── build_aba_model.py       # reproducible build from Yeast9 v9.1.0
├── data/
│   └── heterologous_genes.gb    # 5 heterologous protein sequences (GenBank)
├── requirements.txt
├── CHANGELOG.md
├── CITATION.cff
├── LICENSE
└── README.md
```

---

## Quick start

```bash
pip install -r requirements.txt
python code/load_model.py          # loads model, runs FBA, prints growth & max ABA
```

```python
import cobra
m = cobra.io.read_sbml_model("model/yeast-ABA-GEM.xml")
m.objective = "EX_ABA_e"
print(m.optimize().objective_value)   # max theoretical ABA flux
```

---

## Provenance & citation

- **Base model:** "Yeast9: a consensus genome-scale metabolic model
  for *S. cerevisiae* …", *Molecular Systems Biology* (2024).
  doi:10.1038/s44320-024-00060-7 · `SysBioChalmers/yeast-GEM` (v9.1.0)
- **ABA pathway:** "Production of abscisic acid in the oleaginous yeast *Yarrowia
  lipolytica*", *FEMS Yeast Research* 22(1) (2022). doi:10.1093/femsyr/foac015 —
  *Botrytis cinerea* BcABA1–4 + BcCPR1 "direct" route.
- **Central-metabolism map layout:** Escher iMM904 central carbon metabolism
  (*PLoS Comput Biol*, 2015).

See [`CITATION.cff`](CITATION.cff). If you use this model, please cite the base Yeast9
and ABA-pathway references above.

## License

Model files inherit the base Yeast9 licensing terms. See [`LICENSE`](LICENSE).
