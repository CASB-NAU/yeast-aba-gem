#!/usr/bin/env python
"""Reproducibly build yeast-ABA-GEM from the base Yeast9 v9.1.0 model.

Adds the heterologous Botrytis cinerea "direct" ABA pathway (from FPP) to Yeast9:
three enzymatic reactions (mass/charge balanced), one export reaction and one
exchange reaction, plus four new metabolites.

Input : base Yeast9 SBML (download from SysBioChalmers/yeast-GEM v9.1.0)
Output: model/yeast-ABA-GEM.xml + .json

Usage:
    python code/build_aba_model.py path/to/yeast-GEM.xml
"""
import os
import sys
import cobra
from cobra import Metabolite, Reaction

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_XML = os.path.join(HERE, "..", "model", "yeast-ABA-GEM.xml")
OUT_JSON = os.path.join(HERE, "..", "model", "yeast-ABA-GEM.json")

# Base-model metabolite IDs (Yeast9 v9.1.0)
FPP_C   = "s_0190"   # farnesyl diphosphate [cytoplasm]
PPI_C   = "s_0633"   # diphosphate
O2_C    = "s_1275"
NADPH_C = "s_1212"
NADP_C  = "s_1207"
H_C     = "s_0794"
H2O_C   = "s_0803"
NAD_C   = "s_1198"
NADH_C  = "s_1203"


def main(base_xml):
    m = cobra.io.read_sbml_model(base_xml)
    m.id = "yeastGEM_ABA_v1"

    c = m.compartments  # keep existing compartment dict
    cyt = m.metabolites.get_by_id(FPP_C).compartment
    ext = "e"

    # --- new metabolites ---
    ie  = Metabolite("s_ABA_IE_c",   formula="C15H24",   name="2Z,4E-alpha-ionylideneethane", compartment=cyt)
    dh  = Metabolite("s_ABA_DHIAA_c",formula="C15H22O4", name="1',4'-trans-dihydroxy-alpha-ionylideneacetic acid", compartment=cyt)
    aba = Metabolite("s_ABA_c",      formula="C15H20O4", name="abscisic acid", compartment=cyt)
    abe = Metabolite("s_ABA_e",      formula="C15H20O4", name="abscisic acid [extracellular]", compartment=ext)
    m.add_metabolites([ie, dh, aba, abe])

    g = m.metabolites.get_by_id
    R = []

    # BcABA3: FPP -> alpha-IE + PPi
    r1 = Reaction("ABA_BcABA3"); r1.name = "alpha-ionylideneethane synthase (BcABA3)"
    r1.add_metabolites({g(FPP_C): -1, ie: 1, g(PPI_C): 1})
    r1.gene_reaction_rule = "YlABA3"; R.append(r1)

    # BcABA1+BcABA2+CPR1: alpha-IE + 5 O2 + 5 NADPH + 5 H+ -> DH-a-IAA + 6 H2O + 5 NADP+
    r2 = Reaction("ABA_BcABA12_CPR"); r2.name = "P450 oxidations to DH-alpha-IAA (BcABA1/BcABA2 + CPR1)"
    r2.add_metabolites({ie: -1, g(O2_C): -5, g(NADPH_C): -5, g(H_C): -5,
                        dh: 1, g(H2O_C): 6, g(NADP_C): 5})
    r2.gene_reaction_rule = "YlABA1 and YlABA2 and YlCPR1"; R.append(r2)

    # BcABA4: DH-a-IAA + NAD+ -> ABA + NADH + H+
    r3 = Reaction("ABA_BcABA4"); r3.name = "ABA aldehyde/alcohol dehydrogenase (BcABA4)"
    r3.add_metabolites({dh: -1, g(NAD_C): -1, aba: 1, g(NADH_C): 1, g(H_C): 1})
    r3.gene_reaction_rule = "YlABA4"; R.append(r3)

    # transport ABA[c] -> ABA[e]  (passive diffusion, no GPR)
    rt = Reaction("ABA_transport"); rt.name = "abscisic acid transport (passive diffusion, no dedicated transporter)"
    rt.add_metabolites({aba: -1, abe: 1}); rt.bounds = (0, 1000); R.append(rt)

    # exchange
    rx = Reaction("EX_ABA_e"); rx.name = "abscisic acid exchange"
    rx.add_metabolites({abe: -1}); rx.bounds = (0, 1000); R.append(rx)

    m.add_reactions(R)

    # verify balance of the three enzymatic reactions
    for r in (r1, r2, r3):
        mb = r.check_mass_balance()
        assert not mb, f"{r.id} unbalanced: {mb}"

    cobra.io.write_sbml_model(m, OUT_XML)
    cobra.io.save_json_model(m, OUT_JSON)
    print(f"Wrote {OUT_XML}\n      {OUT_JSON}")
    print(f"Model: {len(m.reactions)} reactions, {len(m.metabolites)} metabolites, {len(m.genes)} genes")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Usage: python code/build_aba_model.py path/to/yeast-GEM.xml")
    main(sys.argv[1])
