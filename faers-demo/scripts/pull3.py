#!/usr/bin/env python3
"""Re-pull for the FAERS signal explorer, from FDA's quarterly FAERS files (not the openFDA API).

Why the quarterly files: openFDA can't tell you which drug in a report was the suspect. A search like
'drug X AND drugcharacterization:1' matches any report where *some* drug is suspect, not drug X. The quarterly
files carry each drug's role (PS/SS = primary/secondary suspect), and a case id with versions, so this script can
  1. keep only the latest version of each case (de-duplication),
  2. count a report for a drug only when that drug is a suspect,
  3. screen every reaction with at least MIN_N reports (not just the top 100),
  4. drop comparators per reaction when they carry that reaction themselves (e.g. no SGLT2 drug when scoring
     ketoacidosis for metformin).

Run on a Mac (Python 3.9+, standard library only, nothing to install):
    python3 pull3.py                      # last 8 quarters, downloads to ./faers_zips
    python3 pull3.py --quarters 2023q1-2026q2
    python3 pull3.py --zips /path/to/folder_with_faers_ascii_zips   # use files you already have
Output: pull3_signals.csv next to this script. Then run rescore.py --input pull3_signals.csv.
Download size is roughly 60-90 MB per quarter. Expect about an hour for 8 quarters on a home connection.
Note: FDA announced in 2026 that FAERS is moving into its new Adverse Event Monitoring System (AEMS). If the
quarterly files stop updating, point --zips at whatever export replaces them; the column names may change.
"""
import argparse, collections, csv, io, os, re, sys, urllib.request, zipfile

MIN_N = 3
SUSPECT = {"PS", "SS"}
URL = "https://fis.fda.gov/content/Exports/faers_ascii_{y}q{q}.zip"
DRUGS = {  # index drug: same-condition comparators (as in her pull2.py)
 "atorvastatin": ["ezetimibe", "fenofibrate", "gemfibrozil", "colesevelam"],
 "metformin": ["glipizide", "glimepiride", "sitagliptin", "pioglitazone", "empagliflozin", "liraglutide"],
 "warfarin": ["apixaban", "rivaroxaban", "dabigatran"],
 "lisinopril": ["amlodipine", "losartan", "metoprolol", "hydrochlorothiazide"],
 "ciprofloxacin": ["amoxicillin", "azithromycin", "doxycycline", "cephalexin"],
 "clozapine": ["olanzapine", "quetiapine", "risperidone", "aripiprazole"],
 "amoxicillin": ["azithromycin", "doxycycline", "cephalexin", "ciprofloxacin"],
 "isotretinoin": ["minocycline", "doxycycline", "adapalene", "tretinoin"],
 # Newer drug (approved 2022): compared with the other GLP-1 drugs, so shared GLP-1 effects drop out.
 "tirzepatide": ["semaglutide", "liraglutide", "dulaglutide", "exenatide"],
}
# Per-reaction comparator exclusions: (reactions, comparators to drop for those reactions). Lower-case MedDRA PTs.
EXCLUDE = {
 "metformin": [({"diabetic ketoacidosis", "euglycaemic diabetic ketoacidosis", "ketoacidosis"}, {"empagliflozin"}),
               ({"pancreatitis", "pancreatitis acute", "pancreatitis chronic"}, {"sitagliptin", "liraglutide"})],
 "atorvastatin": [({"rhabdomyolysis", "myalgia", "myopathy", "blood creatine phosphokinase increased", "muscle spasms",
                    "muscular weakness", "myositis"}, {"fenofibrate", "gemfibrozil"})],
}
ALL_INGR = sorted(set(DRUGS) | {c for cs in DRUGS.values() for c in cs})
WORD = {i: re.compile(r"\b" + i.upper() + r"\b") for i in ALL_INGR}

def quarters(spec):
    a, b = spec.lower().split("-")
    y, q = int(a[:4]), int(a[5]); y2, q2 = int(b[:4]), int(b[5]); out = []
    while (y, q) <= (y2, q2):
        out.append((y, q)); q += 1
        if q == 5: y, q = y + 1, 1
    return out

def fetch(y, q, folder):
    path = os.path.join(folder, f"faers_ascii_{y}q{q}.zip")
    if not os.path.exists(path):
        print(f"downloading {y}Q{q} ...", flush=True)
        tmp = path + ".part"; urllib.request.urlretrieve(URL.format(y=y, q=q), tmp); os.replace(tmp, path)
    return path

def table(zf, kind):
    """Yield dict rows from the DEMO/DRUG/REAC table inside a FAERS ASCII zip ($-delimited, header row)."""
    name = next((n for n in zf.namelist() if re.search(kind + r"\d\dQ\d\.txt$", n, re.I)), None)
    if not name: raise SystemExit(f"{kind} table not found in {zf.filename}")
    with zf.open(name) as fh:
        rd = csv.reader(io.TextIOWrapper(fh, encoding="latin-1", newline=""), delimiter="$", quoting=csv.QUOTE_NONE)
        head = [h.strip().lower() for h in next(rd)]
        for row in rd: yield dict(zip(head, row))

def ingredients(row):
    text = " ".join((row.get("prod_ai") or "", row.get("drugname") or "")).upper()
    return [i for i in ALL_INGR if WORD[i].search(text)]

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--quarters", help="e.g. 2024q4-2026q3 (default: the 8 quarters before the latest you name or have)")
    ap.add_argument("--zips", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "faers_zips"))
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "pull3_signals.csv"))
    a = ap.parse_args(); os.makedirs(a.zips, exist_ok=True)
    if a.quarters: files = [fetch(y, q, a.zips) for y, q in quarters(a.quarters)]
    else:
        files = sorted(os.path.join(a.zips, f) for f in os.listdir(a.zips) if f.lower().endswith(".zip"))
        if not files: raise SystemExit("No zips found. Pass --quarters, e.g. --quarters 2024q4-2026q3")
        files = files[-8:]
    # Pass 1: latest version of each case
    latest = {}
    for f in files:
        with zipfile.ZipFile(f) as zf:
            for r in table(zf, "DEMO"):
                cid, pid = r.get("caseid"), r.get("primaryid")
                try: ver = int(r.get("caseversion") or 0)
                except ValueError: ver = 0
                if cid and pid and (cid not in latest or ver >= latest[cid][0]): latest[cid] = (ver, pid)
    keep = {pid for _, pid in latest.values()}; del latest
    print(f"{len(keep):,} cases after de-duplication", flush=True)
    # Pass 2: suspect ingredients per kept report, then reactions
    susp = collections.defaultdict(set)     # primaryid -> suspect ingredients of interest
    bg = collections.Counter(); withreac = set(); reac = {}   # reac kept only for reports naming a drug of interest
    for f in files:
        with zipfile.ZipFile(f) as zf:
            for r in table(zf, "DRUG"):
                pid = r.get("primaryid")
                if pid in keep and (r.get("role_cod") or "").upper() in SUSPECT:
                    for i in ingredients(r): susp[pid].add(i)
            seen = set()
            for r in table(zf, "REAC"):
                pid = r.get("primaryid"); pt = (r.get("pt") or "").strip()
                if pid not in keep or not pt: continue
                k = (pid, pt.lower())
                if k in seen: continue
                seen.add(k); bg[pt.lower()] += 1; withreac.add(pid)
                if pid in susp: reac.setdefault(pid, set()).add(pt.lower())
    N = len(withreac); del withreac  # kept reports with at least one coded reaction
    print(f"{N:,} reports with reactions", flush=True)
    rows = []
    for drug, comps in DRUGS.items():
        dr = [p for p, s in susp.items() if drug in s and p in reac]
        drug_n = len(dr); cnt = collections.Counter(pt for p in dr for pt in reac[p])
        pool_ids = {c: [p for p, s in susp.items() if c in s and drug not in s and p in reac] for c in comps}
        def pool(excl=frozenset()):
            ids = set().union(*(set(v) for c, v in pool_ids.items() if c not in excl)) if pool_ids else set()
            return len(ids), collections.Counter(pt for p in ids for pt in reac[p])
        base_n, base_cnt = pool(); special = {}
        for evs, excl in EXCLUDE.get(drug, []):
            n_, c_ = pool(frozenset(excl))
            for e in evs: special[e] = (n_, c_, sorted(set(comps) - excl))
        for pt, a_ in cnt.items():
            if a_ < MIN_N: continue
            pn, pc, used = special.get(pt, (base_n, base_cnt, comps))
            rows.append([drug.title(), pt.title(), a_, drug_n, bg[pt], N, pc.get(pt, 0), pn, " ".join(used)])
        print(f"{drug}: {drug_n:,} suspect reports, {sum(1 for v in cnt.values() if v >= MIN_N)} reactions with >= {MIN_N}", flush=True)
    with open(a.out, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["drug", "event", "reports", "drug_reports", "event_reports", "all_reports", "comp_reports", "comp_total", "comp_pool"])
        w.writerows(rows)
    print(f"wrote {len(rows):,} rows to {a.out} from {len(files)} quarter files")

if __name__ == "__main__":
    main()
