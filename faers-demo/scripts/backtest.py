#!/usr/bin/env python3
"""Back-test: would the explorer's method have flagged ciprofloxacin and aortic aneurysm/dissection before FDA
added it to the label (Drug Safety Communication, Dec 20 2018)?

Reads FDA's quarterly files from 2004 up to the last full quarter before the label change (2018Q3), in time
order, and scores the reaction at the end of each year using only reports received by then. Same rules as the
explorer: PRR >= 2, chi-square >= 4, n >= 3, IC025 > 0 (the stricter screen), and a comparison with the same
alternative antibiotics as the main demo (amoxicillin, azithromycin, doxycycline, cephalexin). It scores the
grouped term (any of the aortic aneurysm, dissection and rupture terms) and the single term "aortic aneurysm",
to show what grouping similar terms buys.

Counting: latest version of each case only; a report counts for a drug only when that drug is a suspect
(role PS or SS). Legacy AERS files (2004 to 2012Q3) and FAERS files (2012Q4 on) are both handled.

Run on a Mac (Python 3.9+, standard library only, nothing to install):
    python3 backtest.py                       # downloads 2004q1-2018q3 to ./faers_zips (several GB, hours)
    python3 backtest.py --start 2010q1        # shorter window
    python3 backtest.py --zips /path/to/zips  # use files you already have (aers_ascii_* and faers_ascii_*)
Output: backtest.csv next to this script. Copy it to data/backtest.csv and run build_outputs.py to add it to the page.
Memory: keeps one small entry per case, roughly 1 GB at the end.
"""
import argparse, csv, io, math, os, re, urllib.request, zipfile

DRUG = "ciprofloxacin"
COMPS = ["amoxicillin", "azithromycin", "doxycycline", "cephalexin"]
GROUP = {"aortic aneurysm", "aortic dissection", "aortic aneurysm rupture", "aortic rupture", "aortic dissection rupture"}
SINGLE = "aortic aneurysm"
LABEL_DATE = "2018-12-20"
URLS = {"aers": "https://fis.fda.gov/content/Exports/aers_ascii_{y}q{q}.zip",
        "faers": "https://fis.fda.gov/content/Exports/faers_ascii_{y}q{q}.zip"}
WORD = {i: re.compile(r"\b" + i.upper() + r"\b") for i in [DRUG] + COMPS}
# flags per report
REAC, GRP, ONE, IDX, CMP = 1, 2, 4, 8, 16

def quarters(a, b):
    y, q = int(a[:4]), int(a[5]); y2, q2 = int(b[:4]), int(b[5]); out = []
    while (y, q) <= (y2, q2):
        out.append((y, q)); q += 1
        if q == 5: y, q = y + 1, 1
    return out

def fetch(y, q, folder):
    kind = "aers" if (y, q) <= (2012, 3) else "faers"
    path = os.path.join(folder, f"{kind}_ascii_{y}q{q}.zip")
    if not os.path.exists(path):
        print(f"downloading {kind} {y}Q{q} ...", flush=True)
        tmp = path + ".part"; urllib.request.urlretrieve(URLS[kind].format(y=y, q=q), tmp); os.replace(tmp, path)
    return path

def table(zf, kind):
    name = next((n for n in zf.namelist() if re.search(kind + r"\d\dQ\d(_new)?\.txt$", n, re.I)), None)
    if not name: raise SystemExit(f"{kind} table not found in {zf.filename}")
    with zf.open(name) as fh:
        rd = csv.reader(io.TextIOWrapper(fh, encoding="latin-1", newline=""), delimiter="$", quoting=csv.QUOTE_NONE)
        head = [h.strip().lower() for h in next(rd)]
        for row in rd: yield dict(zip(head, row))

def rid(r): return r.get("primaryid") or r.get("isr")

def chi2_yates(a, b, c, d):
    n = a + b + c + d; num = n * max(0, abs(a*d - b*c) - n/2) ** 2
    den = (a+b) * (c+d) * (a+c) * (b+d)
    return num / den if den else 0.0

def score(a, D, E, N, c, P):
    out = dict(reports=a, drug_reports=D, event_reports=E, all_reports=N, comp_reports=c, comp_total=P)
    if a == 0 or D == a or E == a: return {**out, "prr": "", "chi2": "", "ic025": "", "comp_ror": "", "comp_lo": "", "comp_hi": "", "strict": 0, "comp_flag": 0}
    b, cc = D - a, E - a; d = N - a - b - cc
    prr = (a / D) / (cc / (N - D)); chi = chi2_yates(a, b, cc, d)
    exp = D * E / N; ic = math.log2((a + .5) / (exp + .5)); ic025 = ic - 3.3*(a+.5)**-.5 - 2*(a+.5)**-1.5
    if c > 0 and P - c > 0:
        r = (a * (P - c)) / (b * c); se = math.sqrt(1/a + 1/b + 1/c + 1/(P - c))
        lo, hi = math.exp(math.log(r) - 1.96*se), math.exp(math.log(r) + 1.96*se)
    else: r = lo = hi = None
    strict = int(prr >= 2 and chi >= 4 and a >= 3 and ic025 > 0)
    rd = lambda x: "" if x is None else round(x, 2)
    return {**out, "prr": round(prr, 2), "chi2": round(chi, 1), "ic025": round(ic025, 2), "comp_ror": rd(r),
            "comp_lo": rd(lo), "comp_hi": rd(hi), "strict": strict, "comp_flag": int(lo is not None and lo > 1)}

def tally(cases):
    t = dict(N=0, D=0, P=0, Eg=0, Es=0, ag=0, as_=0, cg=0, cs=0)
    for packed in cases.values():
        f = packed & 31
        if not f & REAC: continue
        t["N"] += 1; g, s = bool(f & GRP), bool(f & ONE)
        t["Eg"] += g; t["Es"] += s
        if f & IDX: t["D"] += 1; t["ag"] += g; t["as_"] += s
        elif f & CMP: t["P"] += 1; t["cg"] += g; t["cs"] += s
    return t

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--start", default="2004q1"); ap.add_argument("--end", default="2018q3")
    here = os.path.dirname(os.path.abspath(__file__))
    ap.add_argument("--zips", default=os.path.join(here, "faers_zips"))
    ap.add_argument("--out", default=os.path.join(here, "backtest.csv"))
    a = ap.parse_args(); os.makedirs(a.zips, exist_ok=True)
    qs = quarters(a.start.lower(), a.end.lower())
    cases = {}          # case id -> (version << 5) | flags, for the latest version seen so far
    rows = []
    for i, (y, q) in enumerate(qs):
        with zipfile.ZipFile(fetch(y, q, a.zips)) as zf:
            demo = {}
            for r in table(zf, "DEMO"):
                p = rid(r); case = r.get("caseid") or r.get("case")
                if not p or not case: continue
                v = r.get("caseversion") or p          # legacy files: a later ISR is a later version
                # FAERS (2012Q4 on) case versions are small integers while legacy ISRs are large, so offset FAERS
                # versions to make any FAERS follow-up count as later than the legacy version of the same case.
                era = 0 if r.get("caseversion") is None else 10**9
                try: demo[p] = (int(case), era + int(v))
                except ValueError: continue
            flags = dict.fromkeys(demo, 0)
            for r in table(zf, "DRUG"):
                p = rid(r)
                if p not in flags or (r.get("role_cod") or "").upper() not in ("PS", "SS"): continue
                text = " ".join((r.get("prod_ai") or "", r.get("drugname") or "")).upper()
                if WORD[DRUG].search(text): flags[p] |= IDX
                elif any(WORD[c].search(text) for c in COMPS): flags[p] |= CMP
            for r in table(zf, "REAC"):
                p = rid(r); pt = (r.get("pt") or "").strip().lower()
                if p not in flags or not pt: continue
                flags[p] |= REAC | (GRP if pt in GROUP else 0) | (ONE if pt == SINGLE else 0)
        for p, (case, v) in demo.items():
            f = flags[p]
            if f & IDX: f &= ~CMP                       # comparator pool excludes reports naming ciprofloxacin
            old = cases.get(case)
            if old is None or v >= (old >> 5): cases[case] = (v << 5) | f
        print(f"{y}Q{q}: {len(cases):,} cases so far", flush=True)
        if q == 4 or i == len(qs) - 1:
            t = tally(cases)
            for name, ae, ee, ce in (("Aortic aneurysm, dissection or rupture (grouped)", "ag", "Eg", "cg"),
                                     ("Aortic aneurysm (single term)", "as_", "Es", "cs")):
                s = score(t[ae], t["D"], t[ee], t["N"], t[ce], t["P"])
                rows.append({"through": f"{y}Q{q}", "terms": name, **s})
                print(f"  {name}: n={s['reports']} PRR={s['prr']} IC025={s['ic025']} vs alternatives={s['comp_ror']} "
                      f"({s['comp_lo']}-{s['comp_hi']}) {'FLAGGED' if s['strict'] and s['comp_flag'] else ''}", flush=True)
    with open(a.out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    for name in sorted({r["terms"] for r in rows}):
        first = next((r["through"] for r in rows if r["terms"] == name and r["strict"] and r["comp_flag"]), None)
        print(f"{name}: first flagged {first or 'never'} (label change {LABEL_DATE})")
    print(f"wrote {a.out}")

if __name__ == "__main__":
    main()
