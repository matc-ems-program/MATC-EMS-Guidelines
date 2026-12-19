# Resuscitation chapter: changes vs. current app files

Source: MATC EMS Guidelines v3.1, pages 112-138. Test-built with all rewrites: 0 warnings, 0 broken links.
All source_pages corrected.

## Fixes
- **Cardiac Arrest:** codes already right. Old file said pediatric defib "up to 10 J/kg" and adult "120-200 J"; guideline gives device-specific steps (Zoll 120/150/200 J, Lifepak 200/300/360 J) and peds 2 then 4 J/kg. Old file said "epinephrine after 2nd shock for VF"; guideline says first or second compression cycle. Old file said "bilateral needle thoracostomy"; guideline limits that to intubated patients with suspected tension pneumo. Added passive ventilation option, calcium/bicarb doses, hypovolemia fluids, pregnancy positioning, and the pit crew model.

## Needs your decision
- **Pediatric arrest epinephrine:** guideline says 0.1 mg/kg (max 1 mg). That is 10 times the PALS dose. Per your standing rule I used the PALS dose, **0.01 mg/kg**, and added the AHA every 3-5 min repeat (the guideline gives no interval). Hidden REVIEW note left in the file.
- **Post-ROSC:** NEMSIS 9914055 -> 9914019. Ventilation rate was 10/min; guideline is 8-10/min. Removed "1,000 mL bolus" (guideline defers to Shock) and "consider maintenance antiarrhythmic infusion" (the guideline says there is insufficient evidence for this). Added hyperthermia avoidance, glucose, and seizure steps.
- **Determination of Death:** removed extra code 9914171 (not listed in guideline). Added the specific withholding criteria list, the lightning/drowning/hypothermia exception, DNR-with-signs-of-life and DNI rules.
- **DNR / Advance Directives:** NEMSIS 9914177 -> 9914201 (now 9914201, 9914169, 9914171). Old file said a DNR patient with a pulse gets comfort care per End-of-Life; the guideline says **standard treatment per protocol** except interventions the document prohibits. Fixed. Removed the old "living will alone does not authorize withholding" line (not in guideline). Added physician/hospice RN decision rule.
- **Termination:** codes already right. Old file required physician authorization for every termination; the guideline says "consider" medical direction, and requires it only for penetrating trauma and for stopping narrow-PEA/VF cases before 60 minutes. Added the 20-minute/EtCO2 < 20 rule, 60-minute rule, blunt vs. penetrating trauma criteria, VF caution, and wilderness rule.
- **Traumatic Cardiac Arrest:** the guideline lists no NEMSIS codes; kept the existing ones (9914087, 9914201). Old file said "infuse crystalloid wide open and perform chest compressions"; the guideline says excess crystalloid has little value and may harm, and CPR only en route if safe. Fixed, and added the blood-product preference order and pelvic binder for all blunt/blast arrests.
