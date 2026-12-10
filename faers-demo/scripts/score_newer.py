"""Scores tirzepatide against all drugs and against the other GLP-1 drugs, from openFDA counts in data/newer/.
Terms missing from a top-N list get that list's cutoff as an upper bound, so PRR or comparator ROR is then a floor."""
import csv, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "scripts"))
import rescore
DIR = os.path.join(ROOT, "data", "newer")
D, P = 181068, 266340            # tirzepatide reports; semaglutide/liraglutide/dulaglutide/exenatide reports
E_CUT, C_CUT = 18643, 155        # below the last count shown in the all-drug top 600 and the GLP-1 top 600
def load(fn): return {l.split("|")[0]: int(l.split("|")[1]) for l in open(os.path.join(DIR, fn)) if "|" in l}
def title(t): return t.title().replace("Covid-19", "COVID-19")
tz, g, al = load("tirzepatide_terms.txt"), load("glp1_terms.txt"), load("all_terms.txt")
rows = []
for t, a in tz.items():
    r = {"drug": "Tirzepatide", "event": title(t), "reports": a, "a": a, "D": D, "P": P,
         "E": al.get(t, E_CUT), "c": g.get(t, C_CUT), "label": "Not reviewed"}
    r["event_reports"] = r["E"]; r["comp_reports"] = r["c"]
    r["E_bound"] = t not in al; r["c_bound"] = t not in g
    rows.append(rescore.score(r))
if __name__ == "__main__":
    out = [r for r in rows if r["strict"] and r["comp_flag"] and r["term_type"] != "admin"]
    out.sort(key=lambda r: -r["comp_ror"])
    print(len(rows), "terms;", sum(r["strict"] for r in rows), "strict;", len(out), "strict+comp (non-admin)")
    for r in out: print(f'{r["event"]:<45} n={r["a"]:<6} PRR={r["prr"]:<6} IC025={r["ic025"]:<5} compROR={r["comp_ror"]} ({r["comp_lo"]}-{r["comp_hi"]}) {"E-floor" if r["E_bound"] else ""} {"c-floor" if r["c_bound"] else ""}')
