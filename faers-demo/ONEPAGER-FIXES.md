# FDA one-pager (back page, v2): wording fixes

File: `site/signal-demo/FDA-work-preview-back-v2-source.html` in Unconfound Labs. Not edited; paste these in.
All numbers below come from her Nov 10 pull, re-scored Nov 24 (`data/rescored.csv`).

## 1. Intro paragraph (section 1)
**Now:** "Of its 100 most-reported problems, 88 set off the standard disproportionality alarm against all other drugs. Most are the diabetes, not the drug. A fair comparison sorts them."

**Problem:** the ROR-lower-bound rule isn't "the standard" alarm (PRR/chi-square, IC025 and EBGM are), and only 23 of the 88 fade, so "most" is wrong.

**Replace with:** "Of its 100 most-reported problems, 88 clear the loosest common alarm against all other drugs. A stricter standard screen keeps 28. Comparing with other diabetes drugs then separates the illness from the drug."

## 2. Table rows
**Problem:** the ketoacidosis row "fades" partly because the diabetes-drug pool includes empagliflozin, an SGLT2 drug that carries its own ketoacidosis warning. A reviewer who knows the class will catch it.

**Replace the "Diabetic ketoacidosis" row with:**
`Hypoglycaemia | 10.8 | 1.1 | Shared` (low blood sugar is common to diabetes drugs; it barely beats them).
Change the "Result" words for the two marker rows from "Fades" to "The illness" if space allows; "Fades" is fine.

## 3. Caption under the table
**Now:** "1.0 means no difference. Every 95% interval shown is narrow and sits on the same side of 1."

**Problem:** false. The HbA1c row's interval vs diabetes drugs is 0.96 to 1.06, and "diabetes poorly controlled" is 0.96 to 1.07. Both cross 1.

**Replace with:** "1.0 means no difference. 'Diabetes drugs' means reports naming another diabetes drug and not metformin."

## 4. Bars and KPIs (right column)
**Now:** bars 88 → 65; KPIs "702 alarms across 8 widely used drugs" and "35% faded in a fair comparison."

These are correct (702 and 35% both check out: 247 of 702 fade). If you adopt the stricter screen, the stronger version is:
- Bars: "Metformin alarms 88" → "Pass a stricter screen 28" → "Also beat other diabetes drugs 17"
- KPIs: "702 alarms across 8 widely used drugs" and "378 pass a stricter standard screen" (or "286 also beat same-condition drugs").

Hold the "6 left for a person to read" figure for internal use until the label checks are done.

## 5. Deliverable bar
Fine as written.
