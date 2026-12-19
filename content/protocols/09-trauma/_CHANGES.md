# Trauma chapter: changes vs. current app files

Source: MATC EMS Guidelines v3.1, pages 201-244. Test-built with all rewrites: 0 warnings, 0 broken links.
All source_pages corrected. Almost every old file had wrong NEMSIS codes (mostly burn codes copied across); all now match the guideline.

## Fixes
- **General Trauma:** NEMSIS -> 9914207. Old target SBP was 80-90; guideline is SBP 90 (110 with head injury). Added the "SBP > 90 and HR < 120 = no fluids" rule, 500 mL boluses with consult after 2 L, peds 20 mL/kg with consult after 60 mL/kg, MARCH, AT-MIST, and the withhold/terminate criteria. TXA links to the med page (guideline gives no dose; old file said 1 g).
- **Blast Injuries:** NEMSIS -> 9914045. Removed the old "left lateral decubitus for air embolism" step (not in the guideline). Added secondary-device warning and "minimize fluids without shock."
- **Burns:** NEMSIS 9914089 (Crush) -> 9914085. Old fluid rates (500/250/125 mL/hr at TBSA >= 20%) and "cool small burns with water" are not in this guideline; replaced with the Rule of 10 and the TBSA/weight chart, linked to the Burn TBSA reference page. Added burn center criteria and "shock in the first hour is not from the burn."
- **Crush:** NEMSIS -> 9914089. Old NS 1-1.5 L/hr, peds 20 mL/kg, calcium gluconate 1-3 g, albuterol 10-20 mg, and "never succinylcholine" were not in the guideline; replaced with the guideline's 1 L before release, bicarb 1 mEq/kg, calcium chloride 1 g or gluconate 3 g (peds doses), albuterol 5 mg, and post-extrication rates.
- **Extremity/Hemorrhage:** NEMSIS -> 9914083, 9914097. Old "hold pressure 3 minutes" and saline-wrapped amputated part were replaced with the guideline (pack and hold; part kept cool and dry). Added pediatric tourniquet notes and traction splint caution.
- **Facial/Dental:** NEMSIS -> 9914057, 9914099, 9914205. Removed oxymetazoline and Hank's solution/reimplant rules (not in the guideline). Added avulsed globe, unstable mandible, and nose/ear avulsion care.
- **Head Injury:** NEMSIS 9914097 -> 9914101. Removed the old "brief hyperventilation to 30-35 for herniation" (this guideline says never hyperventilate). Added age-based BVM rates and pediatric SBP minimums.
- **High Threat:** Old file described Rescue Task Force and cold-zone steps not in the guideline; replaced with the guideline's hot/warm zone content.
- **Spinal Care:** codes were already right. Added penetrating neck (no collar), car seat and self-extrication, football helmet removal, and strap placement for children.
- **MCI:** rewritten to the guideline's triage, treatment, and transport order.

## Needs your decision
- **Crush calcium chloride:** "1 g over 5 minutes" vs. "do not exceed 1 mL/min" (same conflict as Hyperglycemia). Used 1 g over 5 min.
- **Hyperventilation for herniation:** Airway Management allows EtCO2 >= 30 briefly; Head Injury says never hyperventilate. Kept each as written.
- **High Threat and MCI NEMSIS:** guideline lists none; old codes were burn codes, so I left them empty.
