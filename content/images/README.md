# Pictures

Put every picture used in the app in this folder. Pictures are built into the app, so they work
offline. The build ignores this README.

## Adding a picture to a page

1. **Prepare the picture.** Resize it to about 1400 px on the long side and keep it under 400 KB.
   Use .jpg for photos and .png for charts or diagrams. Give it a short lowercase name with hyphens,
   such as `rule-of-nines.png`, with no spaces.
2. **Upload it** to this folder (`content/images/`). On GitHub: open this folder, then
   **Add file → Upload files**, then **Commit changes**.
3. **Open the page** you want it on, such as `content/protocols/trauma-burns.md`, and click the pencil to edit it.
4. **Add the picture line** where you want it. Put it on its own line, with a blank line above and below:

   ```
   ![Rule of Nines body chart for adult and child](images/rule-of-nines.png "Rule of Nines: adult and child")
   ```

   | Part | What it is |
   | :--- | :--- |
   | `!` | Marks the line as a picture. |
   | `[ ... ]` | **Alt text**, which a screen reader reads aloud. Describe what the picture shows. It is required for WCAG. |
   | `(images/name.png` | The path. It is always `images/` plus the file name, even from inside `protocols/`, `medications/` or `reference/`. |
   | `"Caption"` | Optional. Shown in small text under the picture. Leave it out if not needed. |
   | `)` | Closes the line. |

5. **Commit changes.** When the site rebuilds, open the run under the **Actions** tab and read
   the build report. It warns you if a picture is missing, too big, or has no alt text.

## How pictures look in the app

* On its own line, a picture fills the width of the section. Indented under a bullet, it shows smaller.
* Tapping a picture opens it full screen. Tapping again shows it at actual size, so you can scroll to pan.
  ✕, Esc or a tap outside closes it.

## Tips

* Every picture makes the app bigger, because the app downloads all of them for offline use. Add only pictures that help in the field or in class.
* Use pictures you have the rights to: your own, your program's, or openly licensed ones. Credit the source in the caption if the license asks for it.
* Don't use patient photos unless they are fully de-identified and your program allows it.
* Renaming or deleting a picture breaks every page that uses it. The build report lists those pages as "MISSING IMAGE".
