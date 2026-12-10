"""Rescore Hannah's FAERS pairs with stricter screening rules.
Input: data/pairs_raw.txt (transcribed from signals2.csv). Output: data/rescored.csv
Every number derives from reports (a), drug_reports, event_reports, N and the comparator pool counts."""
import csv, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
N = 21054159
DRUG = {  # drug: (drug_reports, comparator pool total)
 "Atorvastatin": (252398, 125252), "Metformin": (445559, 208444), "Warfarin": (126980, 348833),
 "Lisinopril": (314699, 825675), "Ciprofloxacin": (97939, 207279), "Clozapine": (126474, 434249),
 "Amoxicillin": (81476, 223742), "Isotretinoin": (50010, 274717)}
LABEL = {"N": "Not reviewed", "K": "Known reaction (on the label)", "A": "Reporting artifact",
         "I": "Illness being treated or one that travels with it"}
# Report-handling / administrative terms: never product signals
ADMIN = {"Drug Ineffective","Off Label Use","Product Dose Omission Issue","Drug Dose Omission","Overdose",
 "Toxicity To Various Agents","Incorrect Dose Administered","Inappropriate Schedule Of Product Administration",
 "Product Use Issue","Product Quality Issue","Product Use In Unapproved Indication","Treatment Noncompliance",
 "Therapy Interrupted","Therapy Cessation","Product Administration Interrupted","Hospitalisation","Death",
 "Condition Aggravated","Adverse Drug Reaction","Adverse Event","No Adverse Event","No Adverse Effect",
 "Drug Level Increased","Antipsychotic Drug Level Increased","Laboratory Test Abnormal","Drug Intolerance",
 "Drug Interaction","Maternal Exposure During Pregnancy","Exposure During Pregnancy","Drug Exposure During Pregnancy",
 "Pregnancy","Unintended Pregnancy","Abortion Induced","General Physical Health Deterioration","Malaise",
 "Feeling Abnormal","Pain","Injury","Emotional Distress","Anhedonia","Covid-19","Injection Site Pain"}
# Terms that are the treated illness or travel with it (per drug)
INDICATION = {
 "Atorvastatin": {"Blood Cholesterol Increased","Coronary Artery Disease","Myocardial Infarction","Cerebrovascular Accident","Cardiac Disorder","Chest Pain"},
 "Metformin": {"Blood Glucose Increased","Glycosylated Haemoglobin Increased","Diabetes Mellitus","Diabetes Mellitus Inadequate Control","Hyperglycaemia","Diabetic Ketoacidosis"},
 "Warfarin": {"Atrial Fibrillation","Thrombosis","Deep Vein Thrombosis","Pulmonary Embolism","Cerebrovascular Accident","International Normalised Ratio Decreased","International Normalised Ratio Abnormal"},
 "Lisinopril": {"Hypertension","Blood Pressure Increased","Cardiac Failure Congestive","Chronic Kidney Disease","End Stage Renal Disease","Type 2 Diabetes Mellitus","Blood Cholesterol Increased","Myocardial Infarction"},
 "Ciprofloxacin": {"Urinary Tract Infection","Infection","Pneumonia","Sepsis","Pyrexia","Febrile Neutropenia","Neutropenia"},
 "Clozapine": {"Schizophrenia","Psychotic Disorder","Hallucination","Hallucination, Auditory","Delusion","Mental Disorder","Mental Impairment","Suicidal Ideation","Suicide Attempt","Agitation","Aggression","Abnormal Behaviour"},
 "Amoxicillin": {"Sinusitis","Bronchitis","Pneumonia","Infection","Lower Respiratory Tract Infection","Productive Cough","Oropharyngeal Pain","Urinary Tract Infection","Influenza","Nasopharyngitis","Pyrexia","Cough"},
 "Isotretinoin": {"Acne","Dry Skin","Erythema"}}

def read_pairs():
    rows, drug = [], None
    for line in open(os.path.join(ROOT, "data", "pairs_raw.txt"), encoding="utf-8"):
        line = line.rstrip("\n")
        if line.startswith("#") and line[1:] in DRUG: drug = line[1:]; continue
        if not line or line.startswith("#"): continue
        ev, a, E, ror, c, cror, lab = line.split("|")
        rows.append(dict(drug=drug, event=ev, a=int(a), E=int(E), ror_src=float(ror), c=int(c), cror_src=float(cror), label=LABEL[lab]))
    return rows

def read_pull3(path):
    """Rows from pull3.py (suspect-only, de-duplicated). Ratios are recomputed, so ror_src/cror_src are placeholders."""
    rows = []
    for r in csv.DictReader(open(path, encoding="utf-8")):
        rows.append(dict(drug=r["drug"], event=r["event"], a=int(r["reports"]), E=int(r["event_reports"]), c=int(r["comp_reports"]),
                         D=int(r["drug_reports"]), P=int(r["comp_total"]), N=int(r["all_reports"]), label="Not reviewed",
                         ror_src=None, cror_src=None))
    return rows

def chi2_yates(a, b, c, d):
    n = a + b + c + d
    num = n * (abs(a*d - b*c) - n/2) ** 2
    den = (a+b) * (c+d) * (a+c) * (b+d)
    return num / den if den else 0.0

def score(r):
    D, P = r.get("D") or DRUG[r["drug"]][0], r.get("P") or DRUG[r["drug"]][1]
    N = r.get("N") or globals()["N"]
    a = r["a"]; b = D - a; c = r["E"] - a; d = N - a - b - c
    ror = (a*d) / (b*c); se = math.sqrt(1/a + 1/b + 1/c + 1/d)
    prr = (a/(a+b)) / (c/(c+d)); se_p = math.sqrt(1/a - 1/(a+b) + 1/c - 1/(c+d))
    chi = chi2_yates(a, b, c, d)
    exp = D * r["E"] / N
    ic = math.log2((a + 0.5) / (exp + 0.5))
    ic025 = ic - 3.3*(a+0.5)**-0.5 - 2*(a+0.5)**-1.5   # Noren et al. 2006 approximation
    # active comparator: index drug vs reports naming a same-indication alternative (not the drug)
    cc = r["c"]; cd = P - cc
    if cc > 0 and cd > 0:
        cror = (a*cd) / (b*cc); cse = math.sqrt(1/a + 1/b + 1/cc + 1/cd)
        clo, chi_ = math.exp(math.log(cror) - 1.96*cse), math.exp(math.log(cror) + 1.96*cse)
    else: cror = clo = chi_ = float("nan")
    r.update(drug_reports=D, expected=round(exp, 1), ror=round(ror, 2),
             ror_lo=round(math.exp(math.log(ror)-1.96*se), 2), prr=round(prr, 2),
             prr_lo=round(math.exp(math.log(prr)-1.96*se_p), 2), chi2=round(chi, 1),
             ic=round(ic, 2), ic025=round(ic025, 2), comp_total=P,
             comp_ror=round(cror, 2), comp_lo=round(clo, 2), comp_hi=round(chi_, 2))
    r["old_flag"] = r["ror_lo"] > 1
    r["evans"] = prr >= 2 and chi >= 4 and a >= 3
    r["ic_flag"] = ic025 > 0
    r["strict"] = r["evans"] and r["ic_flag"]
    r["comp_flag"] = clo > 1
    kind = "admin" if r["event"] in ADMIN else "indication" if r["event"] in INDICATION.get(r["drug"], set()) else "clinical"
    r["term_type"] = kind
    if r["strict"] and r["comp_flag"]: q = "Stands out vs all drugs and vs alternatives"
    elif r["strict"]: q = "Stands out vs all drugs, not vs alternatives (shared with the class or the illness)"
    elif r["comp_flag"]: q = "Weak overall, but more than alternatives"
    else: q = "Does not stand out"
    r["quadrant"] = q
    return r

def main():
    src = sys.argv[sys.argv.index("--input") + 1] if "--input" in sys.argv else None
    raw = read_pull3(src) if src else read_pairs()
    # Guard (added 2026-12-10): a term reported only with the index drug (event_reports == reports) has no
    # background cell, so ROR/PRR are undefined. Skip and count those instead of dividing by zero.
    undef = [r for r in raw if r["E"] - r["a"] <= 0 or (r.get("D") or DRUG[r["drug"]][0]) - r["a"] <= 0]
    if undef: print(f"skipped {len(undef)} pairs with an empty background cell (ratio undefined)", file=sys.stderr)
    rows = [score(r) for r in raw if r not in undef]
    bad = [] if src else [r for r in rows if abs(r["ror"]-r["ror_src"]) > 0.015*max(1, r["ror_src"]) or abs(r["comp_ror"]-r["cror_src"]) > 0.015*max(1, r["cror_src"])]
    for r in bad: print("CHECK", r["drug"], r["event"], r["ror"], r["ror_src"], r["comp_ror"], r["cror_src"], file=sys.stderr)
    cols = ["drug","event","reports","drug_reports","event_reports","expected","ror","ror_lo","prr","prr_lo","chi2","ic","ic025",
            "old_flag","evans","strict","comp_reports","comp_total","comp_ror","comp_lo","comp_hi","comp_flag","term_type","label","quadrant"]
    outname = "rescored_pull3.csv" if src else "rescored.csv"
    with open(os.path.join(ROOT, "data", outname), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(cols)
        for r in rows:
            w.writerow([r["drug"], r["event"], r["a"], r["drug_reports"], r["E"], r["expected"], r["ror"], r["ror_lo"], r["prr"], r["prr_lo"],
                        r["chi2"], r["ic"], r["ic025"], int(r["old_flag"]), int(r["evans"]), int(r["strict"]), r["c"], r["comp_total"],
                        r["comp_ror"], r["comp_lo"], r["comp_hi"], int(r["comp_flag"]), r["term_type"], r["label"], r["quadrant"]])
    print(f"{len(rows)} pairs, {len(bad)} transcription mismatches")
    print(f"{'drug':14}{'old ROR>1':>10}{'Evans':>7}{'strict':>8}{'+comp':>7}{'clinical':>10}")
    tot = [0]*5
    for d in dict.fromkeys(r["drug"] for r in rows):
        rs = [r for r in rows if r["drug"] == d]
        v = [sum(r["old_flag"] for r in rs), sum(r["evans"] for r in rs), sum(r["strict"] for r in rs),
             sum(r["strict"] and r["comp_flag"] for r in rs),
             sum(r["strict"] and r["comp_flag"] and r["term_type"]=="clinical" and r["label"]=="Not reviewed" for r in rs)]
        tot = [x+y for x, y in zip(tot, v)]
        print(f"{d:14}" + "".join(f"{x:>9}" for x in v))
    print(f"{'TOTAL':14}" + "".join(f"{x:>9}" for x in tot))
if __name__ == "__main__": main()
