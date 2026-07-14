#!/usr/bin/env python
"""Load the yeast-ABA-GEM, run a sanity FBA, and report growth + max ABA flux.

Usage:
    python code/load_model.py
"""
import os
import cobra

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(HERE, "..", "model", "yeast-ABA-GEM.xml")


def main():
    m = cobra.io.read_sbml_model(MODEL)
    print(f"Model: {m.id}")
    print(f"  reactions   : {len(m.reactions)}")
    print(f"  metabolites : {len(m.metabolites)}")
    print(f"  genes       : {len(m.genes)}")

    # 1) growth (default objective r_2111)
    sol = m.optimize()
    print(f"\nGrowth (biomass) : {sol.objective_value:.5f} 1/h  [{sol.status}]")

    # 2) max theoretical ABA secretion
    with m:
        m.objective = "EX_ABA_e"
        aba = m.optimize()
        print(f"Max ABA flux     : {aba.objective_value:.5f} mmol/gDW/h  [{aba.status}]")

    # 3) ABA at 90% of max growth
    with m:
        m.reactions.get_by_id("r_2111").lower_bound = 0.9 * sol.objective_value
        m.objective = "EX_ABA_e"
        try:
            aba2 = m.optimize()
            print(f"ABA @ 90% growth : {aba2.objective_value:.5f} mmol/gDW/h  [{aba2.status}]")
        except Exception as e:
            print(f"ABA @ 90% growth : infeasible ({e})")


if __name__ == "__main__":
    main()
