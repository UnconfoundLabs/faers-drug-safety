# Verification of the 11/16 rerun (2026-12-16)

Independent check of PR #2 against FDA's public openFDA service (reports received 2024-07-01 to 2024-12-31). openFDA counts a drug in any suspect role, so its counts are close to, not identical with, the primary-suspect analysis. Script: `scripts/checks/openfda_crosscheck.py`. Raw output: `openfda_crosscheck_2026-12-16.txt`.

## Result: the rerun outputs are consistent with the paper text

| Check | Paper / tables on this branch | openFDA today | Holds? |
|---|---|---|---|
| ADHD cohort after fix | 3,088 cases (was 3,273) | n/a (different counting) | Yes, internally consistent across README, overview, stories, tables |
| Clonidine belongs in ADHD? | Removed | 544 suspect reports, ADHD indication in 4 (1%) | Yes, removal justified |
| Methamphetamine belongs? | Removed | 559 suspect reports, ADHD indication in 1 | Yes, removal justified |
| Withdrawal hypertension signal | Gone after fix | All 8 openFDA reports are clonidine | Yes |
| Valve: reports | 57 (PRR 85.4) | 61 methylphenidate reports, any role | Yes |
| Valve: one paper | 54 of 57 cite Ayme-Dietrich 2024 | 57 of 61 cite it; 4 have no reference | Yes |
| Valve: distinct patients | 23 age/sex profiles | 22 age/sex profiles; 7-year-old girl filed 6 times | Yes (22 to 23) |
| Valve: who filed | Manufacturer expedited reports | Mylan 23, Strides 22, Teva 9, Aurobindo 5, Sun 2 | Yes |
| PRR/ROR arithmetic | | 2x2 rows recompute (checked 11/16) | Yes |

Deduplicated valve PRR: 23 cases gives about 34 (paper text). The older PR description said "about 31 with 22 cases"; that was the openFDA-based figure and is superseded.

## Not rerun here

The FAERS quarterly ASCII files (fis.fda.gov) are not reachable from the cloud environment, so steps 01 to 05 were not re-executed tonight. The 11/16 rerun on the local data drive is the source of the tables on this branch.

## Small issue found (not blocking)

`output/tables/demographics_sex.csv` has two "Unknown" rows per class. `04_analysis.py` groups by the raw `sex` column (e.g. `UNK` and NULL separately) before relabeling. Totals are correct (ADHD 1,026 + 1,042 + 276 + 744 = 3,088). Fix: `GROUP BY 1, 2` in the sex query, then rerun step 04 locally.
