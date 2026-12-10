# MATC EMS Guideline Reference app

A phone-friendly quick reference for protocols and medications, built from Markdown files.
No database and no extra software: one Python script turns the `.md` files into a single HTML app.

## Folder layout

```
protocol-app/
  build.py              the build script (Python 3.8+, standard library only)
  app-template.html     the app's look and behaviour (edit to restyle)
  content/
    protocols/*.md      one file per protocol
    medications/*.md    one file per medication
    reference/*.md      one file per reference document
  docs/                 output: upload this folder to host the app
    index.html          the whole app in one file
    manifest.webmanifest, sw.js, icon-*.png   home-screen install + offline support
    build-report.txt    broken links and missing fields from the last build
```

Sub-folders under `content/` are only for your convenience. A file is treated as a
medication when its frontmatter has `medication:`, and as a protocol otherwise.

<!--## Building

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
  medication, and the protocol gets that medication in its "Meds" bar.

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

<!--## Settings

The top of `build.py` holds the app name, disclaimer, colour, and the order of sections on the home screen.

## Putting it on phones (GitHub Pages)

1. Create a repository on GitHub and upload this whole `protocol-app` folder's contents (keep `docs/` at the top level).
2. In the repository: Settings, then Pages. Under "Build and deployment" set **Source** to **GitHub Actions**.
   (The included `.github/workflows/build.yml` rebuilds and publishes the app on every change.)
3. After a minute GitHub shows the address, such as `https://<your-account>.github.io/<repo-name>/`. Share that link.-->

On a phone, open the link once, then:

* **iPhone (Safari):** Share, then Add to Home Screen.
* **Android (Chrome):** menu, then Install app.

After the first visit the app works with no signal.

## Updating

Edit a .md file in `content/` on GitHub (open the file, click the pencil, Commit changes), or upload a replacement.
GitHub rebuilds and republishes the app automatically in about a minute; the Actions tab shows progress and the
build report (broken links etc.). There is no need to run `build.py` yourself or touch `docs/`.
New files work the same way: add them to `content/protocols/` or `content/medications/`. Phones pick up the new version on their next launch with signal (the build number in the footer changes).

<!--Opening `docs/index.html` directly on a computer also works, without the install and offline features.-->
