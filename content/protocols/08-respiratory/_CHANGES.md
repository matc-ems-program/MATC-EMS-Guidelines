# Respiratory chapter: changes vs. current app files

Source: MATC EMS Guidelines v3.1, pages 171-200. Test-built with all rewrites: 0 warnings, 0 broken links.
All source_pages corrected.

## Fixes
- **Airway Management:** NEMSIS 9914001/3/5/7 -> 9914001, 9914133 (as listed in the guideline). Added BVM targets (PEEP 5 up by 2-3, 6-8 mL/kg, rates, EtCO2 35-40), the 2-failed-attempts rule, 15-second/SpO2 < 90% attempt limit, fentanyl pretreatment, vecuronium option, post-intubation sedation doses, cuff 20 cmH2O, and the pediatric ETT size table. Etomidate range is 0.2-0.3 mg/kg (old file said 0.3). No routine cricoid pressure.
- **Respiratory Distress:** NEMSIS 9914139 -> 9914137, 9914139. Removed "88-92% for COPD" (not in the guideline, which targets 94-98% for all). Added magnesium 40 mg/kg (max 2 g; 1 g geriatric), IM epinephrine for impending failure, PO vs. IV steroid options, the full SBP-based nitro/pressor ladder, and the "normal EtCO2 with tachypnea = impending failure" warning.
- **Mechanical Ventilation:** Added the guideline's initial-settings table (rate 12-14, Ti 1 s, FiO2 60%, sensitivity -2), alarm settings, bronchospasm settings, and a condensed ARDSNet IBW table (every 2 inches). The old file's DOPES troubleshooting step and "rate 12-16" aren't in this guideline and were removed; DOPE now lives in Tracheostomy, where the guideline has it.
- **Tracheostomy:** NEMSIS 9914001/9914139 -> 9914001, 9914003, 9914005. Old file said "deflate cuff" before a change and "occlude the stoma and ventilate from above"; replaced with the guideline sequence (suction, emergent change, smaller tube/ETT, side-approach). Added the Passy-Muir cuff rule and tracheoinnominate bleed management.

## Needs your decision
- **Mechanical Ventilation NEMSIS:** guideline lists none. Old file had 9914003 (Airway-Failed, per the Trach guideline), which does not fit; left empty (build.py does not read this field). Hidden REVIEW note in the file.
- **DOPES in Mechanical Ventilation:** if you teach DOPES for vent alarms, it's an easy add back.
