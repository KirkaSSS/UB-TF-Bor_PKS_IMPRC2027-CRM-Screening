"""CRM screening of published Cr3+ Dq/B predictions (IMPRC 2027 paper, use case).

Input : final_prediction_with_uncertainty.xlsx from
        https://github.com/BrgochGroup/DqBpredictor  (Kumar et al., Chem. Mater. 37 (2025) 7762)
Usage : python crm_screening.py path/to/final_prediction_with_uncertainty.xlsx
Output: crm_screening_oxides.csv and the numbers quoted in the paper, printed.
All choices that are the author's (not the source's) are marked CHOICE.
"""
import re
import sys
from collections import Counter

import pandas as pd

# ---------- formula parser (handles nested parentheses and decimal subscripts)
def parse(formula):
    f = str(formula).replace(" ", "")
    stack, i = [Counter()], 0
    while i < len(f):
        c = f[i]
        if c in "([":
            stack.append(Counter()); i += 1
        elif c in ")]":
            m = re.match(r"[)\]](\d*\.?\d*)", f[i:])
            n = float(m.group(1)) if m.group(1) else 1.0
            top = stack.pop()
            for k, v in top.items():
                stack[-1][k] += v * n
            i += len(m.group(0))
        else:
            m = re.match(r"([A-Z][a-z]?)(\d*\.?\d*)", f[i:])
            if not m:
                raise ValueError(formula)
            stack[-1][m.group(1)] += float(m.group(2)) if m.group(2) else 1.0
            i += len(m.group(0))
    return dict(stack[0])

# ---------- EU CRM list, Regulation (EU) 2024/1252 Annex II, mapped to elements
REE = ["Y", "La", "Ce", "Pr", "Nd", "Pm", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]
# CHOICE: element-level mapping; Si NOT counted (list names silicon metal, not silica/silicates)
# CHOICE: split into minor/by-product metals vs bulk CRMs
MINOR = {"Sc", "Ga", "Ge", "Hf", "Nb", "Ta", "Sb", "Bi", "W", "Be", "Co",
         "Ru", "Rh", "Pd", "Os", "Ir", "Pt", "As", "He"} | set(REE)
BULK = {"Al", "Mg", "P", "Ti", "Ba", "Sr", "B", "Li", "Mn", "V", "Cu", "Ni", "F"}

def crm_class(els):
    s = set(els)
    if s & MINOR:
        return "minor-metal CRM"
    if s & BULK:
        return "bulk CRM only"
    return "no CRM"

THRESHOLD = 2.3   # CHOICE: weak/strong-field crossover (Tanabe-Sugano, ~2.3)

def main(path):
    d = pd.read_excel(path)
    print("entries in source file:", len(d))
    d["els"] = d["Formula"].apply(parse)
    # CHOICE: oxide = contains O and none of F, Cl, Br, I, N, S, H
    d["is_oxide"] = d.els.apply(lambda e: "O" in e and not (set(e) & {"F", "Cl", "Br", "I", "N", "S", "H"}))
    ox = d[d.is_oxide].copy()
    ox["cls"] = ox.els.apply(crm_class)
    ox["weak"] = ox["Predicted Dq/B"] < THRESHOLD
    ox["weak_conf"] = ox["Predicted Dq/B"] + ox["Uncertainty"] < THRESHOLD   # Eq. (1)
    w = ox[ox.weak_conf]

    print("oxide entries:", len(ox), "| distinct formulas:", ox.Formula.nunique())
    print("Dq/B range %.2f-%.2f, median %.2f" % (ox["Predicted Dq/B"].min(), ox["Predicted Dq/B"].max(), ox["Predicted Dq/B"].median()))
    print("weak (point estimate):", int(ox.weak.sum()), "| confident weak (Eq. 1):", len(w), "| distinct:", w.Formula.nunique())
    print("oxides with no CRM at all:", int((ox.cls == "no CRM").sum()))
    print("confident weak by class:"); print(w.cls.value_counts().to_string())
    print((w.cls.value_counts(normalize=True) * 100).round(1).to_string())
    nc = w[w.cls == "no CRM"]
    print("no-CRM confident weak, substituted cation:", nc["central cation"].value_counts().to_dict())
    print("share of those containing In/Sn/Se/Te: %.1f%%" % (100 * nc.els.apply(lambda e: bool(set(e) & {"In", "Sn", "Se", "Te"})).mean()))
    keys = ["P", "Mg", "Nb", "REE", "Ti", "Sb", "Sc", "Sr", "Ba", "Li", "Ta", "Hf", "Al", "W"]
    has = lambda e, k: any(x in REE for x in e) if k == "REE" else k in e
    print("share of confident weak entries containing element (%):")
    print({k: round(100 * w.els.apply(lambda e: has(e, k)).mean(), 1) for k in keys})
    print("share of ALL oxide entries containing P: %.1f%%" % (100 * ox.els.apply(lambda e: "P" in e).mean()))
    free = w[w.cls != "minor-metal CRM"]
    print("confident weak entries free of minor-metal CRMs:", len(free),
          "| of which phosphates:", int(free.els.apply(lambda e: "P" in e).sum()))
    print("  most frequent substituted cations:", free["central cation"].value_counts().head(3).to_dict())
    for f in ["LiScP2O7", "ScBO3"]:
        r = ox[ox.Formula == f]
        print(f, r[["Predicted Dq/B", "Uncertainty"]].values.tolist())

    # sensitivity: does the headline survive other choices?
    print("\nSENSITIVITY (share of confident weak-field entries):")
    for th in (2.2, 2.3, 2.4):
        ww = ox[ox["Predicted Dq/B"] + ox["Uncertainty"] < th]
        print(f"  threshold {th}: n={len(ww)}", (ww.cls.value_counts(normalize=True) * 100).round(1).to_dict())
    uniq = w.drop_duplicates("Formula")
    print("  distinct formulas only:", (uniq.cls.value_counts(normalize=True) * 100).round(1).to_dict())

    ox["elements"] = ox.els.apply(lambda e: " ".join(sorted(e)))
    ox.drop(columns=["els"]).to_csv("crm_screening_oxides.csv", index=False)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "final_prediction_with_uncertainty.xlsx")
