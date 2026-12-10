"""First-read verdicts for pairs that pass the strict screen. These are Claude's reads, not a line-by-line
label check. The six pairs left after the first read were checked against FDA labels on Nov 24 2026 (see LABEL_CHECK)."""
KIDNEY = {"Chronic Kidney Disease","End Stage Renal Disease","Acute Kidney Injury","Renal Failure","Renal Failure Acute",
          "Renal Injury","Renal Impairment","Blood Creatinine Increased","Tubulointerstitial Nephritis","Hyperkalaemia"}
CBC = {"Neutrophilia","White Blood Cell Count Increased","Leukocytosis","Platelet Count Increased","Lymphocyte Count Decreased",
       "Haemoglobin Decreased","Haematocrit Decreased","Red Blood Cell Count Decreased","Eosinophilia","Differential White Blood Cell Count Abnormal",
       "Eosinophil Count Decreased","Neutrophil Count Increased","C-Reactive Protein Increased","Anaemia","Thrombocytopenia","Platelet Count Decreased"}
ISO_GI = {"Inflammatory Bowel Disease","Crohn'S Disease","Colitis Ulcerative","Colitis","Intestinal Haemorrhage","Anal Fistula","Anal Fissure",
          "Large Intestine Polyp","Gastrointestinal Injury","Intestinal Obstruction","Small Intestinal Obstruction","Rectal Haemorrhage",
          "Haematochezia","Irritable Bowel Syndrome","Haemorrhoids","Gastrointestinal Disorder"}
HYPERSENS = {"Anaphylactic Shock","Anaphylactic Reaction","Angioedema","Rash","Rash Maculo-Papular","Rash Pruritic","Urticaria","Pruritus",
             "Erythema","Swelling Face","Drug Reaction With Eosinophilia And Systemic Symptoms","Drug Hypersensitivity","Hypersensitivity"}
K, D, C, I, W, WK, S, U = ("Known", "Likely distortion", "Channeling", "Illness or indication", "Worth a look", "Weak", "Shared with alternatives", "Not yet read")
# Label check, Nov 24 2026: the six pairs left after the first read, checked against FDA labels on Drugs@FDA.
# (verdict, why, source)
LABEL_CHECK = {
 ("Metformin","Completed Suicide"): (D, "Metformin is the means, not the cause: these read as intentional overdoses. The label covers overdose (section 10: lactic acidosis in about 32% of overdose cases) but not suicide. A narrative check would confirm.", "Glumetza (metformin ER) label, rev. 4/2017, section 10"),
 ("Clozapine","Lower Respiratory Tract Infection"): (K, "On the label: section 6.2 lists pneumonia and lower respiratory tract infection.", "Clozaril label, rev. 6/2025, section 6.2"),
 ("Ciprofloxacin","Tinnitus"): (K, "On the label: tinnitus and hearing loss are listed under special senses.", "Cipro tablets label, rev. 7/2016, section 6.1, Table 6"),
 ("Ciprofloxacin","Oedema"): (WK, "Not on the label as general oedema; the label lists facial, laryngeal and angioedema as allergic reactions. Only 1.55x the alternatives, and peripheral oedema doesn't stand out (0.98x). Probably allergic swelling coded broadly.", "Cipro tablets label, rev. 7/2016, sections 5.7 and 6.1"),
 ("Ciprofloxacin","Dehydration"): (I, "Not on the label. Most likely follows the diarrhea and infections ciprofloxacin is given for; only 1.5x the alternatives.", "Cipro tablets label, rev. 7/2016"),
 ("Atorvastatin","Arthritis"): (WK, "Not on the label as arthritis, but arthralgia and joint swelling are. Only 1.5x the alternatives, and arthralgia itself doesn't beat them (1.02x), so probably labeled joint pain coded differently.", "Lipitor label, rev. 12/2022, section 6.1"),
 ("Tirzepatide","Depressed Mood"): (D, "Not on the current label (the suicidal-thoughts warning was removed in 2/2026). But plain depression is reported less than with the other GLP-1 drugs (0.66x), and the two terms together come to about 1.0x. Most likely consumer wording, not a mood effect.", "Zepbound label, rev. 4/2026"),
 ("Tirzepatide","Brain Fog"): (WK, "Not on the label. But memory impairment (0.26x) and confusion (0.29x) are reported far less than with the other GLP-1 drugs, so this looks like consumer wording for the same complaints.", "Zepbound label, rev. 4/2026"),
 ("Tirzepatide","Sleep Disorder Due To General Medical Condition, Insomnia Type"): (D, "Not on the label. A rare coding term; plain insomnia is reported less than with the other GLP-1 drugs (0.77x). Probably how one reporting source codes sleep complaints.", "Zepbound label, rev. 4/2026"),
}

SPECIFIC = {
 ("Atorvastatin","Type 2 Diabetes Mellitus"): (K, "Statin labels have warned of raised blood sugar and HbA1c since 2012. Lawsuits also inflated the count. Her sheet calls this an artifact; it should read known."),
 ("Atorvastatin","Diabetes Mellitus"): (K, "Same as type 2 diabetes: raised blood sugar is on statin labels."),
 ("Atorvastatin","Amnesia"): (K, "Memory loss was added to statin labels in 2012."),
 ("Atorvastatin","Drug Hypersensitivity"): (K, "Generic allergy term; hypersensitivity is on the label."),
 ("Atorvastatin","Cardiac Failure Congestive"): (I, "Heart patients are who get statins."),
 ("Atorvastatin","Hypertension"): (I, "Travels with the heart disease being treated."),
 ("Atorvastatin","Blood Pressure Increased"): (I, "Travels with the heart disease being treated."),
 ("Atorvastatin","Atrial Fibrillation"): (I, "Travels with the heart disease being treated."),
 ("Atorvastatin","Oedema Peripheral"): (I, "Likely heart-failure patients."),
 ("Atorvastatin","Arthritis"): (W, "1.5x the alternatives. Joint pain is labeled; arthritis as such is worth checking."),
 ("Atorvastatin","Neuropathy Peripheral"): (WK, "Only 1.45x the alternatives, though reported in the literature. Check label later."),
 ("Atorvastatin","Cataract"): (WK, "Only 1.4x the alternatives; debated in the literature."),
 ("Atorvastatin","Haemoglobin Decreased"): (WK, "Only 1.3x the alternatives."),
 ("Metformin","Lactic Acidosis"): (K, "Boxed warning."),
 ("Metformin","Metabolic Acidosis"): (K, "The same reaction as lactic acidosis, coded more broadly."),
 ("Metformin","Completed Suicide"): (W, "4x the alternatives. Likely intentional overdoses; a narrative check would confirm."),
 ("Metformin","Hypotension"): (WK, "Only 1.4x the alternatives; probably part of acidosis cases."),
 ("Metformin","Hypoglycaemia"): (K, "Labeled, mainly with insulin or sulfonylureas."),
 ("Metformin","Diarrhoea"): (K, "Labeled stomach side effect."), ("Metformin","Vomiting"): (K, "Labeled stomach side effect."),
 ("Metformin","Decreased Appetite"): (K, "Labeled."), ("Metformin","Weight Decreased"): (K, "Expected effect."),
 ("Metformin","Pancreatitis"): (K, "Not a metformin reaction. It 'fades' because the comparison pool holds GLP-1 and DPP-4 drugs, which carry pancreatitis warnings. The re-pull drops those from this comparison."),
 ("Metformin","Diabetic Ketoacidosis"): (I, "Fades because the pool holds an SGLT2 drug, which is labeled for ketoacidosis. Re-pull drops it from this comparison."),
 ("Warfarin","International Normalised Ratio Increased"): (K, "The drug's main known effect."),
 ("Warfarin","Gastric Haemorrhage"): (K, "Bleeding is the boxed warning."),
 ("Lisinopril","Angioedema"): (K, "Labeled warning for all ACE inhibitors."),
 ("Lisinopril","Swelling"): (K, "Probably angioedema reported in other words."),
 ("Lisinopril","Drug Hypersensitivity"): (K, "Generic allergy term."),
 ("Lisinopril","Mobility Decreased"): (WK, "Vague term, 1.7x the alternatives."),
 ("Lisinopril","Sinusitis"): (WK, "1.5x the alternatives; may ride along with ACE-inhibitor cough."),
 ("Lisinopril","Alopecia"): (K, "Hair loss is listed on the label. Check label."),
 ("Lisinopril","Flushing"): (K, "Listed on the label. Check label."),
 ("Ciprofloxacin","Neuropathy Peripheral"): (K, "Boxed warning."),
 ("Ciprofloxacin","Burning Sensation"): (K, "Symptom of the boxed nerve warning."),
 ("Ciprofloxacin","Paraesthesia"): (K, "Symptom of the boxed nerve warning."),
 ("Ciprofloxacin","Myalgia"): (K, "Part of the boxed disabling-effects warning."),
 ("Ciprofloxacin","Muscular Weakness"): (K, "Part of the boxed warning."),
 ("Ciprofloxacin","Arthralgia"): (K, "Part of the boxed warning."),
 ("Ciprofloxacin","Pain In Extremity"): (K, "Part of the boxed warning."),
 ("Ciprofloxacin","Hallucination"): (K, "Psychiatric reactions are labeled."),
 ("Ciprofloxacin","Tinnitus"): (W, "2.5x the alternatives. Check label."),
 ("Clozapine","Neutropenia"): (K, "Boxed warning."), ("Clozapine","Agranulocytosis"): (K, "Boxed warning."),
 ("Clozapine","Neutrophil Count Decreased"): (K, "Boxed warning, as a lab value."), ("Clozapine","White Blood Cell Count Decreased"): (K, "Boxed warning, as a lab value."),
 ("Clozapine","Leukopenia"): (K, "Boxed warning family."),
 ("Clozapine","Myocarditis"): (K, "Boxed warning."), ("Clozapine","Troponin Increased"): (K, "Lab marker of the boxed myocarditis warning."),
 ("Clozapine","Salivary Hypersecretion"): (K, "Common labeled effect."), ("Clozapine","Sedation"): (K, "Labeled."),
 ("Clozapine","Tachycardia"): (K, "Labeled."), ("Clozapine","Sinus Tachycardia"): (K, "Labeled."),
 ("Clozapine","Orthostatic Hypotension"): (K, "Boxed warning."), ("Clozapine","Constipation"): (K, "Labeled; serious bowel problems are a warning."),
 ("Clozapine","Pneumonia Aspiration"): (K, "Linked to drooling and sedation; labeled."),
 ("Clozapine","Treatment Noncompliance"): (D, "Report-handling term."),
 ("Isotretinoin","Blood Triglycerides Increased"): (K, "Labeled."), ("Isotretinoin","Blood Cholesterol Increased"): (K, "Labeled."),
 ("Isotretinoin","Xerosis"): (K, "Labeled."), ("Isotretinoin","Cheilitis"): (K, "Labeled."), ("Isotretinoin","Chapped Lips"): (K, "Labeled."),
 ("Isotretinoin","Lip Dry"): (K, "Labeled."), ("Isotretinoin","Dry Eye"): (K, "Labeled."), ("Isotretinoin","Epistaxis"): (K, "Labeled."),
 ("Isotretinoin","Myalgia"): (K, "Labeled."), ("Isotretinoin","Back Pain"): (K, "Labeled."), ("Isotretinoin","Arthralgia"): (K, "Labeled."),
 ("Isotretinoin","Hepatic Enzyme Increased"): (K, "Labeled."), ("Isotretinoin","Aspartate Aminotransferase Increased"): (K, "Labeled."),
 ("Isotretinoin","Alanine Aminotransferase Increased"): (K, "Labeled."), ("Isotretinoin","Vision Blurred"): (K, "Labeled."),
 ("Isotretinoin","Abortion Spontaneous"): (K, "Pregnancy harm is the boxed warning."),
 ("Lisinopril","Acute Kidney Injury"): (K, "Kidney problems are a labeled ACE-inhibitor warning."),
 ("Lisinopril","Renal Failure"): (K, "Kidney problems are a labeled ACE-inhibitor warning."),
 ("Lisinopril","Renal Failure Acute"): (K, "Kidney problems are a labeled ACE-inhibitor warning."),
 ("Ciprofloxacin","Drug Hypersensitivity"): (K, "Allergic reactions are labeled."),
 ("Ciprofloxacin","Depression"): (K, "Psychiatric reactions are labeled."), ("Ciprofloxacin","Anxiety"): (K, "Psychiatric reactions are labeled."),
 ("Ciprofloxacin","Insomnia"): (K, "Psychiatric reactions are labeled."), ("Ciprofloxacin","Confusional State"): (K, "Psychiatric reactions are labeled."),
 ("Ciprofloxacin","Hypoaesthesia"): (K, "Symptom of the boxed nerve warning."), ("Ciprofloxacin","Gait Disturbance"): (K, "Part of the boxed disabling-effects warning."),
 ("Ciprofloxacin","Palpitations"): (K, "Heart-rhythm effects are labeled for this class. Check label."),
 ("Ciprofloxacin","Tachycardia"): (K, "Heart-rhythm effects are labeled for this class. Check label."),
 ("Clozapine","Chronic Obstructive Pulmonary Disease"): (I, "Heavy smoking is common in this patient group."),
 ("Clozapine","Lower Respiratory Tract Infection"): (W, "2.6x the alternatives. Pneumonia is a known clozapine concern; smoking muddies it. Check label."),

}
TZ_ADMIN_WORDS = ("Product", "Dose", "Underdose", "Overdose", "Device", "Intercepted", "Tampering", "Wrong ", "Medication Error",
                  "Insurance", "Therapeutic Response", "Therapeutic Product", "Therapy ", "Treatment Failure", "Illness", "Incorrect Route")
TZ_APPETITE = {"Hunger", "Food Craving", "Increased Appetite", "Feeding Disorder", "Hypophagia", "Decreased Appetite", "Weight Increased", "Weight Decreased", "Weight Fluctuation"}
TZ_HYPERSENS = {"Hypersensitivity", "Anaphylactic Reaction", "Angioedema", "Urticaria", "Rash", "Rash Pruritic", "Pruritus", "Swelling Face", "Lip Swelling", "Drug Hypersensitivity"}

PSY_ISO = {"Depression","Suicidal Ideation","Suicide Attempt","Completed Suicide","Mood Altered","Mood Swings","Anger","Aggression","Irritability",
           "Anxiety","Depressed Mood","Panic Attack","Stress","Mental Disorder","Emotional Distress"}

def verdict(drug, event, term_type, label, strict, comp, comp_ror=None):
    if (drug, event) in LABEL_CHECK: return LABEL_CHECK[(drug, event)][:2]
    if (drug, event) in SPECIFIC: return SPECIFIC[(drug, event)]
    if drug == "Tirzepatide":
        if any(w in event for w in TZ_ADMIN_WORDS):
            return (D, "Dosing, product or device report, not a reaction. Tirzepatide has many of these (pens, vials, dose steps, likely compounded versions).")
        if event.startswith("Injection Site"): return (K, "Injection site reactions are on the label: 6 to 8% vs 2% on placebo.")
        if event in TZ_HYPERSENS: return (K, "Hypersensitivity reactions are a labeled warning (section 5.6).")
        if event in TZ_APPETITE: return (I, "Appetite and weight changes are how the drug works; hunger reports usually mean the effect wore off.")
    if term_type == "admin": return (D, "Report-handling or exposure term, not a reaction.")
    if label.startswith("Known"): return (K, "Her sheet marks it as on the label.")
    if label.startswith("Reporting"): return (D, "Her sheet marks it as a reporting artifact.")
    if term_type == "indication" or label.startswith("Illness"): return (I, "The illness being treated, or one that travels with it.")
    if event in KIDNEY and drug in ("Amoxicillin", "Ciprofloxacin", "Metformin", "Warfarin", "Atorvastatin"):
        return (D, "Kidney cluster. Probably reports where this drug was only co-listed, such as the heartburn-drug kidney lawsuits. The suspect-only re-pull tests this.")
    if drug == "Clozapine" and event in CBC:
        return (D, "Clozapine requires regular blood counts, so lab results get reported far more than for other drugs.")
    if drug == "Isotretinoin" and event in ISO_GI:
        return (K, "Bowel inflammation is in the label's warnings; lawsuits inflated the counts. Her sheet calls IBD an artifact; it should read known.")
    if drug == "Isotretinoin" and event in PSY_ISO: return (K, "Psychiatric effects are a labeled warning.")
    if drug == "Amoxicillin" and event in HYPERSENS: return (K, "Allergic reactions are labeled.")
    if drug == "Amoxicillin" and event in ("Gastrooesophageal Reflux Disease", "Dysphagia"):
        return (D, "Points to stomach-ulcer regimens, where amoxicillin is given with a heartburn drug.")
    if drug == "Warfarin" and strict and comp:
        return (C, "Warfarin goes to sicker patients (failing kidneys, heart valves) who can't take the newer drugs, so it looks worse than them.")
    if drug == "Warfarin" and ("Haem" in event or event in ("Melaena", "Epistaxis", "Haematoma", "Contusion")):
        return (K, "Bleeding is the boxed warning. Other blood thinners bleed too, so it does not beat them.")
    if drug == "Clozapine" and event in ("Neuroleptic Malignant Syndrome", "Dystonia", "Electrocardiogram Qt Prolonged", "Dyskinesia", "Seizure", "Diabetes Mellitus", "Weight Increased"):
        return (K, "Labeled antipsychotic class effect, shared with the alternatives.")
    if strict and not comp: return (S, "Shared with the alternatives: a class effect or the illness.")
    if strict and comp and comp_ror is not None and comp_ror < 1.5: return (WK, "Under 1.5x the alternatives: too small to act on with report data.")
    if strict and comp: return (U, "Passes both tests; not yet read by a person.")
    return ("", "")
