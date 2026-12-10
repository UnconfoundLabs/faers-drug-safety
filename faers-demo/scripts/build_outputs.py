"""Joins rescored.csv with first-read verdicts; writes data/explorer_data.csv, data/review_list.csv and site/index.html."""
import csv, json, os, sys, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "scripts"))
from annotate import verdict, LABEL_CHECK
rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "rescored.csv"), encoding="utf-8")))
for r in rows: r["set"] = "original"
import score_newer   # tirzepatide, openFDA counts from data/newer/
for t in score_newer.rows:
    r = {k: t.get(k, "") for k in rows[0].keys()}
    for k in ("old_flag", "evans", "strict", "comp_flag"): r[k] = "1" if t[k] else "0"
    r["set"] = "newer"; r["bound"] = ("E" if t["E_bound"] else "") + ("c" if t["c_bound"] else "")
    rows.append(r)
for r in rows: r.setdefault("bound", "")
out = []
for r in rows:
    strict, comp = r["strict"] == "1", r["comp_flag"] == "1"
    if strict: v, why = verdict(r["drug"], r["event"], r["term_type"], r["label"], True, comp, float(r["comp_ror"]))
    else: v, why = ("Screened out", "Does not pass PRR>=2, chi-square>=4 and IC025>0.")
    lc = LABEL_CHECK.get((r["drug"], r["event"]))
    r["label_checked"], r["label_source"] = ("1", lc[2]) if lc else ("0", "")
    r["verdict"], r["why"] = v, why; out.append(r)
cols = list(out[0].keys())
with open(os.path.join(ROOT, "data", "explorer_data.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(out)
short = [r for r in out if r["label_checked"] == "1"]
short.sort(key=lambda r: -float(r["comp_ror"]))
with open(os.path.join(ROOT, "data", "review_list.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["drug","event","reports","prr","ic025","comp_ror","comp_lo","verdict_after_label_check","why","label_source"])
    for r in short: w.writerow([r[k] for k in ("drug","event","reports","prr","ic025","comp_ror","comp_lo","verdict","why","label_source")])
tally = collections.Counter(r["verdict"] for r in out)
print(dict(tally)); print("short list:", len(short))
# compact payload for the page
keys = ["drug","event","reports","drug_reports","event_reports","expected","ror","ror_lo","prr","chi2","ic025","comp_reports","comp_total","comp_ror","comp_lo","comp_hi","old_flag","strict","comp_flag","label","verdict","why","label_checked","label_source","set","bound"]
data = [[r[k] for k in keys] for r in out]
tpl = open(os.path.join(ROOT, "site", "template.html"), encoding="utf-8").read()
bt_path = os.path.join(ROOT, "data", "backtest.csv")
bt = list(csv.DictReader(open(bt_path, encoding="utf-8"))) if os.path.exists(bt_path) else None
html = tpl.replace("/*__DATA__*/", "const KEYS=" + json.dumps(keys) + ";\nconst ROWS=" + json.dumps(data, separators=(",", ":")) + ";\nconst BT=" + json.dumps(bt) + ";")
open(os.path.join(ROOT, "site", "index.html"), "w", encoding="utf-8").write(html)
print("page bytes:", len(html))
