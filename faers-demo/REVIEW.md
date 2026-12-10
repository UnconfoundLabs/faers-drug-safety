# FAERS signal triage demo: review

Reviewed Nov 24, 2026, from the files in the Unconfound Labs project (site/fda-signal-explorer and site/signal-demo). Nothing of Hannah's was changed or published.

## Verdict

The idea is strong and the math is right, but the real-data explorer isn't ready to put in front of an FDA reviewer yet. Its alarm threshold flags almost everything. It counts a drug even when it was only a background medicine in the report. And the "fair comparison" drops some of the drug's own labeled reactions (rhabdomyolysis for atorvastatin, GI bleeding for warfarin). The FDA one-pager (work-preview back page, v2) also has one false caption and one claim its own numbers contradict. Both are 30-minute fixes. The simulated demo at unconfoundlabs.com/demo is fine as it is.

About 2 to 3 working days gets the explorer to "credible pilot" for the Booz Allen nudge (Dec 2), FDA BAA Day (Dec 8) and the REI call (Dec 10). The BAA-grade version (deduplicated quarterly files, Empirical Bayes scores, validation against known drug-event pairs) is the work the concept paper should propose, not something to finish first.

---

## 1. What exists today

**A. FDA Signal Explorer (real data)**: site/fda-signal-explorer/index.html plus CSVs
- Source: openFDA drug event API, pulled Nov 10, 2026 (service data dated Oct 28, 2026). About 21.05 million reports.
- 8 drugs (atorvastatin, metformin, warfarin, lisinopril, ciprofloxacin, clozapine, amoxicillin, isotretinoin). For each, the 100 most-reported reaction terms (MedDRA PT).
- Score: reporting odds ratio (ROR) from a 2x2 table against all other reports, 95% CI from the log-odds standard error. Flag = lower CI bound above 1. I re-derived atorvastatin/fatigue by hand (ROR 1.61, expected 9,343) and it matches.
- "Fair comparison": ROR recomputed against reports that mention same-indication drugs and not the index drug (comparators.csv). This is an active-comparator disproportionality design, which is a legitimate approach.
- First read: about 40 drug-event pairs hand-sorted into known reaction / illness / reporting artifact (notes.csv). Everything else is "Not reviewed".
- Plain view (dots, three piles) and Analyst view (forest plot, observed vs expected, yearly trend, table). Clean, honest limits section.
- Built as a Claude dashboard: it needs that runtime (dash.data, d3, host CSS variables) and won't open as a standalone web page.

**B. Signal Demo (simulated)**: site/signal-demo/signal-demo.html, live at unconfoundlabs.com/demo (checked today, loads, clearly says simulated)
- Two planted cases: a false alarm (age confounding) and a hidden signal (age masking). Name standardization, deduplication, Mantel-Haenszel adjustment with the Robins-Breslow-Greenland variance. Method is correct and clearly labeled as simulated. No changes needed.

**C. FDA one-pager back page, v2 NDA-safe** (FDA-work-preview-back-v2): metformin example from A, simulated cases from B, QR to the demo.

## 2. Data freshness

- I could not reach the openFDA API from this cloud environment (the network blocks api.fda.gov, download.open.fda.gov, fis.fda.gov and DailyMed). So I couldn't read today's last_updated value myself.
- What I could see: the demo's own pull on Nov 10 showed data dated Oct 28, 2026, so the service was still updating four weeks ago. openFDA's page still says it updates quarterly and can lag 3+ months. NLM's FAERS page says FDA is folding FAERS into the new Adverse Event Monitoring System (AEMS, launched Mar 11, 2026, refreshed daily), with quarterly files continuing.
- Takeaway for the BAA: openFDA is fine for a demo, but the proposal should name the FAERS quarterly files (or AEMS) as the production source and say how the pipeline handles the AEMS transition. That is the Dec 4 check, mostly answered.
- **Dec 1 check:** openFDA reports last_updated 2026-07-30, with reports received through 2026-06-30. FDA's own quarterly files (page now titled AEMS) are current: July to September 2026 posted Oct 28, 2026, at the same download addresses. So openFDA has not picked up the newest quarter five weeks after FDA posted it; its previous update came one day after the matching file. The "Oct 28" date above was most likely the quarterly-file posting date, not openFDA's.
- To confirm today's date: open https://api.fda.gov/drug/event.json?limit=1 in a browser and read meta.last_updated.

## 3. What a reviewer at FDA would poke at

Ranked by how fast a pharmacovigilance reviewer would spot it.

1. **The alarm threshold flags nearly everything.** With hundreds of thousands of reports, "lower CI above 1" fires on almost any term: 93 of atorvastatin's 100 terms, 88 of metformin's. Fatigue at ROR 1.6 is an "alarm". FDA's own screening uses Empirical Bayes (EBGM, with EB05 at least 2 as the usual bar). Common published alternatives are PRR at least 2 with chi-square at least 4 and n at least 3 (Evans), or the BCPNN IC025 above 0. Calling lower-CI-above-1 "the standard disproportionality alarm" (one-pager) will draw a correction.

2. **A drug counts even when it was only a background medicine.** The search matches the drug in any role, including concomitant. Result: metformin, an oral drug, is "flagged" for injection site pain (7,871 reports, ROR 1.22), and that flag survives the diabetes-drug comparison (1.53). Atorvastatin has 2,241 injection-site-pain reports. Restricting to primary or secondary suspect fixes much of this. [Correction, Nov 24: it is not one search term. openFDA can't tie the suspect role to a particular drug in a report, so `drugcharacterization:1` matches any report where some drug is suspect. Suspect-only counting needs FDA's quarterly FAERS files; `scripts/pull3.py` does it that way.]

3. **The fair comparison throws out real signals.** Comparators that share the reaction cancel it out:
   - Atorvastatin: rhabdomyolysis (0.49), myalgia (0.96) and CK increased (0.68) all fade against fibrates and ezetimibe. Fibrates cause muscle toxicity too. The litigation-driven type 2 diabetes term is what "stays" (10.2). So the review list loses the drug's best-known labeled reactions and keeps the artifact.
   - Warfarin: GI haemorrhage (0.27), haemorrhage (0.91) and epistaxis (0.71) fade against DOACs. The page's method note admits this ("bleeding across blood thinners"), but the plain view still says "the ones that stay are the review list".
   - Metformin: diabetic ketoacidosis fades (0.68), which the one-pager presents as "the diabetes". But empagliflozin is in the comparator pool, and SGLT2 inhibitors carry an FDA warning for ketoacidosis. Pancreatitis fades (0.44) against a pool that includes liraglutide. A reviewer will know both.
   Fix: never auto-dismiss a pair because it fades. Show both scores, flag labeled reactions so they can't drop out, and choose comparators per event (exclude drugs known to cause that event).

4. **"Short review list" isn't shown.** For metformin, the comparison takes 88 alarms to 65. The 65 survivors include injection site pain, incorrect dose administered, completed suicide and toxicity to various agents (overdose terms). That's a long list dominated by noise, not the short reasoned list the deliverable promises.

5. **Top 100 terms only.** Safety signals are usually rare, serious events, which sit below the 100 most-reported terms. Screening only the top 100 favors nonspecific terms (nausea, fatigue). Screen every term with at least 3 reports.

6. **No deduplication, and harmonized names only.** Disclosed on the page, which is good. Two things are worth adding to the limits text: duplicate case versions aren't removed (openFDA counts can't do this; the quarterly files can, by case ID and latest version), and openfda.generic_name only exists on reports FDA could match to a product, so some reports are missed.

7. **Some hand calls are contestable.** Atorvastatin and type 2 diabetes is filed as "reporting artifact", but the statin label carries a glucose/HbA1c warning and trial evidence supports a small real increase. "Labeled effect plus litigation-stimulated reporting" is more defensible. The first-read reasons also need label citations (DailyMed section) for an FDA audience.

8. **Not standalone.** The explorer only runs inside Claude's dashboard runtime, so there's no link to send Booz, REI or FDA. The QR on the one-pager goes to the simulated demo, not the real-data work.

## 4. Claims check on the FDA one-pager (back page, v2)

Checked against signals2.csv:

| Claim | Status |
| --- | --- |
| 445,559 reports mention metformin | Correct (any role) |
| 88 of top 100 set off the alarm | Correct |
| 65 after comparison | Correct (23 fade) |
| Lactic acidosis 76.9 vs 18.7, stays | Correct |
| HbA1c 13.7 to 1.0, diabetes poorly controlled 13.1 to 1.0, DKA 12.1 to 0.7 | Correct |
| "Every 95% interval shown is narrow and sits on the same side of 1" | **False.** HbA1c comparison CI is 0.96 to 1.06 and poorly controlled is 0.96 to 1.07. Both straddle 1 |
| "Most are the diabetes, not the drug" | **Contradicted by its own numbers.** 23 of 88 fade (26%). The rest weren't reviewed |
| "the standard disproportionality alarm" | Overstated. Say "a basic disproportionality screen (ROR, lower 95% bound above 1)" |
| DKA "goes" as a diabetes marker | Partly comparator effect (SGLT2 ketoacidosis warning) |
| 702 alarms across 8 drugs, 35% faded | Not re-checked (metformin figures all match) |
| Simulated table: 2.29 to 1.84 to 1.02; Drug B 1.06 to 2.00 | Not re-run; the code that produces them is correct |

Note: the Nov 16 Tasks row and the Nov 23 weekly log say a 2-page FDA capability statement went out with the SRS sources-sought response on Nov 23. I can't open the iCloud SEND folder, so I can't tell whether this back page was in it. Either way, fix it before the next send (micro-purchase package, Booz, REI).

## 5. Finish plan (for approval before any build)

Ranked by value for the micro-purchase pitch and the BAA. Effort is my working time. One constraint: this cloud environment can't reach openFDA, so any data re-pull has to run on Hannah's Mac (or Cooper on desktop). I'd write the scripts so it's one command, roughly an hour of unattended API calls.

| # | What | Why it matters | Effort |
| --- | --- | --- | --- |
| 1 | **Fix the one-pager wording**: the false CI caption, "most are the diabetes", "standard alarm", the DKA line | It's what FDA, Booz and REI actually read. Wrong statistical claims are the fastest way to lose an epidemiologist reviewer | 30 min |
| 2 | **Re-pull with suspect-only counting and a defensible threshold** (n at least 3, PRR at least 2 plus chi-square, and IC025 shown alongside ROR) | Removes the injection-site-pain-for-a-pill problem and the 90% flag rate. Gives a number FDA staff recognise | Half a day for scripts + her one-hour run + half a day to recompute |
| 3 | **Redesign the comparison**: per-event comparator exclusions (no SGLT2 for DKA, no fibrates for muscle terms, no GLP-1 for pancreatitis), label-aware so labeled reactions never drop, both scores always shown | Fixes the "triage drops rhabdomyolysis" problem, which is the one that would sink the pitch | 1 day |
| 4 | **Show the actual short review list** per drug: survivors that aren't labeled and aren't administrative terms, top 10 to 15 with one-line reasons and label citations; screen all terms with n at least 3, not just the top 100 | This is the deliverable FDA would buy. Turns "88 to 65" into "88 to 12, here's why" | 1 day |
| 5 | **Standalone page** for unconfoundlabs.com (data embedded, dated, same plain/analyst views), plus a QR to it | Something to link in the Booz nudge and show on the REI call | Half a day |
| 6 | **BAA pilot spec, not build**: quarterly FAERS files with case deduplication, RxNorm drug normalization, EBGM/EB05, validation against a published reference set of known positive and negative drug-event pairs, AEMS transition plan | Belongs in the concept paper (due Jan 22, internal Jan 19) as the proposed work. Writing it is part of the BAA task | 2 to 3 hours to draft the method section |

Suggested order: 1 now, then 2 to 5 as one push before Dec 2. Total about 3 working days of mine plus one hour of Hannah's machine time. Item 6 folds into the FDA BAA concept paper task.

Related Notion items: "FDA micro-purchase pitch: assemble the letterhead PDF package" (Waiting) should use the corrected one-pager. "FAERS paper" and "sparse-pair spot-check (week of 11/30)" are parked in this week's log; item 4 overlaps with the spot-check.

## What I couldn't check

- Today's openFDA last_updated (network blocked here)
- The 702 / 35% eight-drug totals (only metformin was recounted)
- Which files were in the Nov 23 SRS package (iCloud)
- The front page of the FDA capability statement PDF (only the back page source was reviewed)
