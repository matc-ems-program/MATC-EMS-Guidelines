# Quick Reference pages

Each `.md` file in this folder becomes one page under **Tools → Quick reference** in the app
(for example, Vital Signs by Age and GCS). The build skips this README and any file whose
name starts with `_`. That means you can keep drafts or a copy of the template as `_something.md`.

## Adding a page

1. Copy the template below into a new file, such as `ref-apgar.md`.
2. Fill in the frontmatter (the part between the `---` lines) and the body.
3. Commit the file to GitHub. The site rebuilds itself in a minute or two.
4. Check `build-report.txt` (in the Actions run summary) for broken links or warnings.

## Frontmatter fields

| Field | Required | What it does |
| :--- | :--- | :--- |
| `reference` | Yes | The page title. This field is also what marks the file as a quick reference page. |
| `slug` | Yes | The page's address, such as `#/r/ref-apgar`. Keep it the same as the file name, without `.md`. |
| `order` | No | Position in the Quick reference list (1 comes first). Pages without a number go to the end, sorted by title. |
| `aliases` | No | Other names people might search for, such as `[APGAR, Newborn Score]`. |
| `last_updated` | No | Shown as "Updated …" under the title. Use `"YYYY-MM-DD"` in quotes. |
| `description` | No | One line shown under the title in the list. It is also searched. |

## Writing the body

- Start with `# Title`. The app hides this line because the title comes from `reference:`.
- Each `## Heading` becomes a section box. Each one also becomes a jump button at the top of the page once there are three or more sections.
- `## Patient Safety Considerations` shows as a yellow box. `## Notes & Educational Pearls` shows as a blue box.
- **Tables:** the first column becomes the row label, and the `##` heading above the table becomes the table's name for screen readers. Give every table its own heading. Numbers in cells stay on one line.
- **Links to guidelines:** `[Head Injury](trauma-head-injury.md)`. Use the guideline's file name.
- **Medications:** write the drug name in **bold** at the start of the bold text, such as `**Epinephrine** 0.01 mg/kg`. It links to the med card automatically.
- **Choose-one lists:** end a line with `(choose one):` and indent the options under it as `*` bullets. They show as boxes with OR between them.
- **Hidden notes:** `<!-- like this -->` never appears in the app.
- Numbered sub-lists (`1.` indented under `1.`) show as 1. a. i. 1.

## Template

Copy everything inside the box below into a new file.

```markdown
---
reference: Page Title Here
slug: ref-page-title-here
order: 3
aliases: [Short Name, Abbreviation, Other Search Term]
last_updated: "YYYY-MM-DD"
description: "One line saying what this page gives you."
---
<!-- Source: name the reference this page is based on, and who checked it. -->

# Page Title Here

## Main Table
| Column 1 | Column 2 | Column 3 |
| :--- | :--- | :--- |
| Row label | Value | Value |
| Row label | Value | Value |

Units or a short note about the table go here.

## Second Table
| Column 1 | Column 2 |
| :--- | :--- |
| Row label | Value |

## Notes & Educational Pearls
* Key teaching point.
* Related guideline: see [Guideline Name](guideline-file-name.md).
```
