# Cardiovascular pilot: what changed vs. the current app files

Source: MATC EMS Guidelines v3.1, pages 26-49. All six test-built cleanly (0 warnings, 0 broken links).
Every source_pages range was off by about 2 pages in the old files; all corrected.

## Errors fixed (old file disagreed with the guideline)
- **Syncope:** NEMSIS code was 9914143 (that's STEMI). Now 9914149.
- **Chest Pain/STEMI:** old file said to get right-sided leads (V4R) for inferior STEMI and use "extreme caution" with nitro. The guideline says the opposite: right-sided leads add nothing once inferior STEMI is diagnosed, and inferior/RV infarct does not rule out nitro (just monitor BP). Added the missing STEMI NEMSIS code 9914143.
- **Bradycardia:** HR threshold was < 50; guideline is < 60. Adult epi drip was 2-10 mcg/min; guideline is 0.02-0.2 mcg/kg/min. Added push-dose epi and norepinephrine doses and the pediatric CPR rule.
- **VAD:** old file started CPR on EtCO2 < 20 or MAP < 50 and gave a MAP goal of 70-85. Neither is in the guideline. The guideline says no CPR if there is any sign the pump is working; CPR only if the pump has stopped, restart failed, and no signs of life. NEMSIS codes were wrong (9914115 = Bradycardia); now 9914065 and 9914069. Added the 30 mL/kg push-pull fluid bolus.
- **Tachycardia:** inclusion was HR >= 150; guideline is > 100. NEMSIS 9914145 is Stroke; now 9914147, 9914151, 9914199. Added missing diltiazem second dose and age > 65 cap, verapamil, procainamide, lidocaine doses, pediatric joules, and the metoprolol SBP > 120 rule.
- **Stroke/TIA:** NEMSIS was 9914141; guideline is 9914145. Head of bed was "30 degrees if normotensive"; guideline is 15-30 degrees if SBP > 100. Added the 4.5 h / 24 h eligibility windows.

## Decided by Chip (2026-12-18)
- **Bradycardia, pediatric push-dose epi:** the guideline's "0.01 mg/kg" was wrong. Now 0.001 mg/kg (1 mcg/kg = 0.1 mL/kg of 10 mcg/mL), max 10 mcg.
- **Bradycardia, pediatric atropine:** stays at 0.02 mg/kg per AHA PALS (min 0.1 mg, max initial 0.5 mg).
- **Stroke scales:** the program's BE-FAST and SNO tables (snippets/stroke-lvo-screen-tables.md) are now in the Assessment section, as written.
