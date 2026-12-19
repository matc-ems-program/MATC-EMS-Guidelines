# EMS Guideline Reference app

A phone-friendly quick reference for protocols and medications, built from Markdown files.
No database and no extra software: one Python script turns the `.md` files into a single HTML app.

## Folder layout

```
MATC-EMS-Guidelines/
  build.py              the build script (Python 3.8+, standard library only)
  app-template.html     the app's look and behaviour (edit to restyle)
  content/
    protocols/          one file per protocol, in chapter folders
      02-universal-care/ … 10-toxins-environmental/
      _PROTOCOL_INDEX.md, _TEMPLATE_PROTOCOL_SLUG.md   (skipped by the build)
    medications/*.md    one file per medication
    reference/*.md      one file per reference document
    images/             pictures used on pages (.jpg, .png, .webp, .gif, .svg)
  docs/                 output: upload this folder to host the app
    index.html          the whole app in one file
    manifest.webmanifest, sw.js, icon-*.png   home-screen install + offline support
    build-report.txt    broken links and missing fields from the last build
```

Sub-folders under `content/` are only for your convenience: links work by slug, whatever the folder.
Files whose names start with `_` (index, template, notes) are skipped by the build. A file is treated as a
medication when its frontmatter has `medication:`, and as a protocol otherwise.
<!--
## Building

```
python3 build.py
```

It prints a summary and writes `docs/build-report.txt`. Check the report after adding files:
it lists every link that points to a file that isn't in the build, which slugs are duplicated, and
files missing a title or section. Missing targets never break the app; they show as grey text
marked "not in this build".-->

## File conventions the build relies on

**Protocols**

```yaml
---
title: Pediatric Respiratory Distress (Croup)
slug: peds-resp-distress-croup          # defaults to the file name
section: Pediatric-Specific Guidelines   # groups the home screen
aliases: [Croup, Stridor, Barking Cough] # extra search terms
last_updated: "2026-12-01"
description: "One sentence, shown in search."
---
```

* Link to other protocols or medications with ordinary relative links: `[Spinal Care](trauma-spinal-care.md)`.
* Each `## Heading` becomes a card with a jump button. "Patient Safety Considerations" is tinted amber and
  "Notes & Educational Pearls" blue (match those headings exactly to keep the colours).
* A **bolded** medication name, such as `**Dexamethasone 0.6 mg/kg PO**`, becomes a link to that
  medication, and the protocol gets that medication in its "Meds" bar. The bold must **start** with the
  medication name: `**No IV access:** **Glucagon IM/IN**` links; `**No IV access: glucagon**` does not.
* **Lists:** type `1.` `2.` `3.` (or `*`) and indent sub-steps 4 spaces; the app letters them a. b. c. and
  i. ii. iii. on its own. Never type the letters yourself.
* **Choose one:** end a step with `(choose one):` and type the options under it as `*` bullets (not numbers).
  The app puts OR between them. If the options are split by age, put `(choose one):` on each age line.
* **Tables** can't sit inside a list. Put a table after the last sub-step, at the left margin, with a blank
  line above and below; the numbering after it continues correctly.
* **Hidden notes:** `<!-- like this -->` never shows in the app. Keep the two plain hyphens on both ends,
  and don't indent a comment line 4+ spaces (GitHub then shows it as code). Comments in the frontmatter
  are not hidden.
* See `content/protocols/_TEMPLATE_PROTOCOL_SLUG.md` for a worked example of every pattern.

**Medications**

```yaml
---
medication: Midazolam
slug: med-midazolam
class: Benzodiazepine
protocols: [medical-seizures, resp-airway-management]   # drives "Used in protocols" both ways
aliases: [Versed]                                       # optional; brand names are added automatically
description: "One sentence."
---
* **Brand Name:** Versed®
* **Class:** Benzodiazepine
* **Indications:** ...
* **Dosing:**
* **Seizures (No IV):** 0.2 mg/kg IM (preferred) or IN (max 10 mg)
* **Contraindications:** ...
```

* Bullets after `**Dosing:**` become dose rows until the next known field (Contraindications, Precautions,
  Side Effects, Notes, Protocols and others listed in `MED_FIELDS` in `build.py`). Indenting the dose
  bullets also works.
* Inside a dose, ` | ` splits lines, and a short `Adult:` / `Pediatric:` prefix is highlighted.
* The stray `#### medication: ...` line and the `##### **Name**` heading at the top of the body are skipped.

## Pictures

1. Put the picture in `content/images/`, for example `content/images/croup-steeple-sign.jpg`.
2. In any protocol, medication or reference page, put this on a line of its own:

   ```
   ![Neck X-ray showing the steeple sign](images/croup-steeple-sign.jpg "Steeple sign: narrowing below the vocal cords")
   ```

   * The text in `[ ]` is the **alt text** that screen readers read. Describe what the picture shows.
     It is required for WCAG, and the build report warns when it is empty.
   * The text in quotes is an optional caption shown under the picture.
   * On a line of its own, the picture fills the width of the section. Inside a bullet it shows smaller.
3. In the app, tapping a picture opens it full screen. Tap it again for actual size (scroll to pan),
   and use ✕, Esc or a tap outside it to close.

Pictures are built into `index.html`, so they work offline. Every picture makes the app bigger, so
resize photos to about 1400 px on the long side and keep them under 400 KB before you upload them.
The build report lists any picture that is bigger, or missing. If Python's Pillow package is
installed where the build runs, the build shrinks large photos on its own.

## Settings

The top of `build.py` holds the app name, disclaimer, colour, and the order of sections on the home screen.

## Putting it on phones

On a phone, open the link once, then:

* **iPhone (Safari):** Share, then Add to Home Screen.
* **Android (Chrome):** menu, then Install app.

After the first visit the app works with no signal.

## Updating

Edit a .md file in `content/` on GitHub (open the file, click the pencil, Commit changes), or upload a replacement.
GitHub rebuilds and republishes the app automatically in about a minute; the Actions tab shows progress and the
build report (broken links etc.). There is no need to run `build.py` yourself or touch `docs/`.
New files work the same way: add them to `content/protocols/` or `content/medications/`. Phones pick up the new version on their next launch with signal (the build number in the footer changes).
<!--
Opening `docs/index.html` directly on a computer also works, without the install and offline features.-->
