# FAERS signal explorer: review and rebuild (Nov 24, 2026)

Working copy for Hannah's internal FDA Signal Explorer. Her files in Unconfound Labs are untouched.

| File | What it is |
|---|---|
| REVIEW.md | The review: what's broken or stale, and the finish plan |
| site/index.html | Standalone rebuilt explorer (one file, data built in, no Claude runtime needed) |
| site/template.html | Page template; `scripts/build_outputs.py` fills it |
| data/pairs_raw.txt | Her signals2.csv counts, transcribed; every row re-checked against her ROR values |
| data/rescored.csv | All 799 pairs with PRR, chi-square, IC025, ROR and the comparator score |
| data/explorer_data.csv | rescored.csv plus a verdict, reason, and label source for the six label-checked pairs |
| data/review_list.csv | The short list (6 pairs) |
| scripts/rescore.py | Stricter screen; `--input pull3_signals.csv` scores a re-pull |
| scripts/annotate.py | First-read verdict rules, plus LABEL_CHECK: the six short-list pairs checked against FDA labels |
| scripts/pull3.py | Re-pull from FDA's quarterly FAERS files: suspect-only, de-duplicated, all reactions with 3+ reports, per-reaction comparator exclusions. Standard library only. Tested on synthetic files, not yet on real ones |
| ONEPAGER-FIXES.md | Paste-ready wording fixes for the FDA one-pager back page |

Rebuild: `python3 scripts/rescore.py && python3 scripts/build_outputs.py`

Note: 799 pairs, not 800. Her isotretinoin set has 99 rows.

## Newer drug: tirzepatide (added Nov 24 2026)
| File | What it is |
|---|---|
| data/newer/*.txt | openFDA counts (reports through June 30, 2026): tirzepatide top 300 terms, GLP-1 comparators top 600, all drugs top 600. Transcribed by hand from openFDA responses; the re-pull should confirm them. |
| scripts/score_newer.py | Scores tirzepatide vs all drugs and vs semaglutide, liraglutide, dulaglutide and exenatide. Missing terms use the list cutoff, so those figures are floors. |
| scripts/pull3.py | Now includes tirzepatide with the GLP-1 comparators, for suspect-only counts on her Mac. |

Result: 300 terms, 97 old flags, 60 strict, 39 beat the alternatives, 3 left after a first read, 0 after the label check (Zepbound label rev. 4/2026). The three survivors were consumer wording; grouping similar terms is the next method fix.

## Back-test: a warning FDA added later

**Case:** ciprofloxacin and aortic aneurysm/dissection. FDA required the label warning for fluoroquinolones on Dec 20, 2018 (it updated a May 2017 announcement).

**Question:** using only reports FDA had received by the end of each year before that, would the method (stricter screen plus beating amoxicillin, azithromycin, doxycycline and cephalexin) have flagged it, and when? It scores the grouped aortic aneurysm, dissection and rupture terms and the single term "aortic aneurysm" separately.

**Status: not run on real data.** openFDA's date-limited queries failed or came back unfiltered from here, so there are no reliable pre-2018 counts yet. `scripts/backtest.py` does it properly from FDA's quarterly files (2004Q1 to 2018Q3, suspect drugs only, latest version of each case, legacy and current file formats). It was checked on made-up sample files only.

**To run (Mac, Python 3.9+, nothing to install):**
```
python3 scripts/backtest.py
cp scripts/backtest.csv data/backtest.csv
python3 scripts/build_outputs.py
```
The download is several GB and takes hours; `--start 2010q1` shortens it, and `--zips` reuses files you already have. The page shows "Not run yet" until `data/backtest.csv` exists.
