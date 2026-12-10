# FAERS back-test and re-score: summary (Dec 10, 2026)

Run on Hannah's Mac against FDA's quarterly FAERS/AERS files (fis.fda.gov), downloaded today to `/Volumes/T7/unconfound-data/faers-zips` (67 files). Code is Duet's `faers-demo` (Nov 24), committed to branch `claude/faers-backtest-2026-12-10` under `faers-demo/`. All numbers below come from today's runs. Nothing is estimated.

## 1. Back-test: ciprofloxacin and aortic aneurysm/dissection

**Question:** using only reports FDA had by the end of each year, would the method have flagged this before FDA's label change on Dec 20, 2018?

**Answer: no, the method as built does not flag it (neither grouped nor single term) at any year-end from 2004 through 2018Q3.** The two halves of the rule disagree:

- **The comparator arm sees it early.** Compared with amoxicillin, azithromycin, doxycycline and cephalexin, the lower 95% bound is above 1 at every year-end from 2014Q4 onward, for both term sets. That is 4 years before the label change and about 2.5 years before FDA's May 2017 announcement.
- **The screen against all drugs misses it.** PRR never reaches 2 (it peaks at 1.87 in 2017Q4). The method needs both arms to agree, so the pair is never flagged.

Suspect-only counting (PS/SS roles), latest version of each case:

| Through | Terms | Cipro reports with event / all cipro reports | PRR vs all drugs (95% CI) | IC025 | Comparator reports with event / comparator total | ROR vs alternatives (95% CI) |
|---|---|---|---|---|---|---|
| 2014Q4 | Grouped | 9 / 11,244 | 1.19 (0.62 to 2.30) | -0.90 | 2 / 17,844 | 7.15 (1.54 to 33.08) |
| 2014Q4 | Single "aortic aneurysm" | 7 / 11,244 | 1.48 (0.70 to 3.10) | -0.79 | 1 / 17,844 | 11.12 (1.37 to 90.36) |
| 2016Q4 | Grouped | 15 / 19,005 | 1.33 (0.80 to 2.20) | -0.48 | 3 / 30,374 | 8.00 (2.31 to 27.63) |
| 2017Q4 | Grouped | 30 / 22,401 | 1.74 (1.22 to 2.49) | 0.17 | 6 / 36,975 | 8.26 (3.44 to 19.85) |
| 2017Q4 | Single | 23 / 22,401 | 1.87 (1.24 to 2.81) | 0.17 | 3 / 36,975 | 12.67 (3.80 to 42.19) |
| 2018Q3 | Grouped | 32 / 25,867 | 1.70 (1.20 to 2.41) | 0.16 | 6 / 45,007 | 9.29 (3.88 to 22.22) |
| 2018Q3 | Single | 23 / 25,867 | 1.72 (1.14 to 2.59) | 0.06 | 3 / 45,007 | 13.35 (4.01 to 44.47) |

All 30 year-end rows are in `faers-demo/data/backtest.csv`, and the run log is in `faers-demo/data/backtest.log`. The PRR and ROR confidence intervals against all drugs were computed from the same counts (log-scale standard error). ROR against all drugs equals PRR to two decimals at these counts.

**How to say it honestly on a call:** "On a known case, the active-comparator arm picked it up 4 years before the label change, but our strict all-drug screen did not. That is exactly why the pilot proposes Empirical Bayes scores and validation against known pairs instead of fixed PRR cutoffs." Do not say "our method caught it early." As built, it did not.

**Caveats:**
- The comparator counts are tiny (1 to 6 reports), which is why the intervals are so wide. The 2014 to 2016 comparator "flag" rests on 1 to 3 comparator reports.
- In 2011Q4 and 2013Q4 the grouped term already shows a comparator lower bound above 1, on a single comparator report. That is noise, not a signal.
- Report counts jump in 2017 (15 to 30 grouped). That fits the stimulated reporting around FDA's 2016 to 2017 fluoroquinolone communications and the 2015 published studies. It is not evidence of early detection.

## 2. Re-score of the demo explorer

**The old numbers reproduce.** `rescore.py` on Duet's transcribed openFDA pairs gives 799 pairs with 0 transcription mismatches and **702** old ROR alarms. 378 pass the strict screen, 286 also beat the alternatives, and 208 of those are clinical, not-reviewed terms. After the first read and the label check, `build_outputs.py` gives the same short list as Nov 24: 6 label-checked pairs from the original 8 drugs plus 3 tirzepatide pairs, **with no new signals** among them.

**New: suspect-only, de-duplicated counts from FDA quarterly files, 2024Q4 to 2026Q3 (8 quarters, 2,893,356 cases after de-duplication).** On the same drug-event pairs (782 of 799 have 3 or more suspect reports):

| Step | openFDA (any role, Nov) | Quarterly files (suspect only, today) |
|---|---|---|
| Old alarm (ROR lower bound above 1) | 702 | 556 |
| Strict screen (PRR at least 2, chi-square at least 4, n at least 3, IC025 above 0) | 378 | 416 |
| Plus beats alternatives | 286 | 299 |
| Plus clinical term (not admin, not the illness) | 208 | 236 |

- **The fix works where the review said it would.** Metformin and injection site pain drops from an "alarm" to PRR 0.21. Atorvastatin and rhabdomyolysis now survives the comparison (ROR 2.87, 2.31 to 3.56 vs non-fibrate alternatives) instead of fading.
- **The old short list:** 4 of the 6 label-checked pairs still pass both arms (atorvastatin arthritis, metformin completed suicide, ciprofloxacin oedema, ciprofloxacin tinnitus). Ciprofloxacin dehydration and clozapine lower respiratory tract infection drop out. The earlier verdicts (known, weak, distortion, illness) are unchanged, so **the short list of new signals is still zero.**
- **Screening every term:** all terms with 3 or more reports gives 12,243 pairs (29 skipped because the ratio is undefined). 2,196 pass both arms, 2,100 of them clinical. Without the per-term label check (manual) that is not a review list. **Do not quote it as one.** It is the case for EBGM shrinkage and term grouping in the pilot.

## 3. Anything odd (unverified, worth a look before anyone quotes it)

- **Ciprofloxacin oedema:** 649 suspect reports, PRR 37, and ciprofloxacin asthma and wheezing are also high. That looks like a reporting cluster (one source or a batch of duplicate-style reports), not pharmacology. Not investigated.
- **Metformin completed suicide** still passes both arms (405 reports). The verdict stays "likely distortion" (overdose and poisoning reports). Not re-reviewed.

## 4. Code changes made today (all on the branch)

1. `backtest.py`: when choosing the latest version of a case, FAERS versions (2012Q4 on, small integers) were compared with legacy ISR numbers (large integers), so follow-ups crossing the 2012 switch were ignored. Now any FAERS version counts as later than the legacy version.
2. `backtest.py`: FDA named the 2018Q1 demographics file `DEMO18Q1_new.txt`, and the script crashed on it. The file-name match now allows `_new`.
3. `rescore.py`: pairs where every report of the event names the index drug have no background cell. The script crashed on them; they are now skipped and counted (29).

Not changed: the method, the thresholds, comparators, the first-read rules or the label checks.

## 5. Files

- `faers-demo/data/backtest.csv`, `backtest.log`: back-test
- `faers-demo/data/pull3_signals.csv`, `rescored_pull3.csv`: re-pull and re-score
- `faers-demo/data/rescored.csv`, `explorer_data.csv`, `review_list.csv`, `site/index.html`: rebuilt from the openFDA pairs (same results as Nov 24). The page now shows the back-test panel.
- Raw FDA zips, about 2 GB, are kept outside the repo in `/Volumes/T7/unconfound-data/faers-zips`.
