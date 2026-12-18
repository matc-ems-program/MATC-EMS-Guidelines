#!/usr/bin/env python3
"""Build the EMS protocol & medication quick-reference app.

Run:   python3 build.py            (from this folder; Python 3.8+, no extra packages)

Reads every .md file under content/ (any sub-folder), and writes docs/:
  index.html            the whole app in one file (works offline, can be emailed / opened directly)
  manifest.webmanifest  + sw.js + icons   used when docs/ is hosted (e.g. GitHub Pages) so phones
                        can "Add to Home Screen" and keep working with no signal.
  build-report.txt      broken links, missing fields, duplicate slugs.

A file is treated as a MEDICATION if its frontmatter has `medication:`, otherwise as a PROTOCOL.
"""
import base64, hashlib, html, json, math, os, re, struct, sys, zlib
from datetime import datetime

# ----------------------------------------------------------------------------- settings
APP_NAME = "MATC EMS Guideline Reference v3.1"
SHORT_NAME = "MATC Guidelines"
BANNER = ""   # optional strip under the search bar on every screen, e.g. "Education & simulation use only"; empty = hidden
DISCLAIMER = ("Quick reference for education and simulation use only. Always follow your agency's current "
              "protocols and online medical direction.")
THEME = "#050708"          # app bar / home-screen colour (matches the logo)
HIDE_NEMSIS = True         # strip NEMSIS element codes such as `eExam.19` from the text
# Protocol sections listed here appear first, in this order. Any other section follows alphabetically.
SECTION_ORDER = [   # matches the Master PDF table of contents
    "Universal Care", "Cardiovascular", "General Medical", "Resuscitation",
    "Pediatric-Specific Guidelines", "OB/GYN", "Respiratory", "Trauma", "Toxins and Environmental",
]
MED_SECTION = "Formulary"
REF_SECTION = "Quick Reference"
# Bullet labels on a medication page that are fields of their own (everything else after
# "Dosing:" is treated as a dose line, because the source files list doses un-indented).
MED_FIELDS = ["Brand Name", "Brand Names", "Class", "Mechanism of Action", "Indications", "Dosing",
              "Contraindications", "Precautions", "Warning", "Warnings", "Black Box Warning", "Side Effects", "Adverse Effects",
              "Onset", "Duration", "Pregnancy", "Notes", "Special Considerations", "Protocols"]

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(HERE, "content")
DIST = os.path.join(HERE, "docs")   # "docs" so GitHub Pages can serve it directly
ASSETS = os.path.join(HERE, "assets")   # logo.png, favicon.png, icon-192/512.png, apple-touch-icon.png
IMAGES = os.path.join(CONTENT, "images")   # pictures used on pages:  ![alt text](images/name.jpg "optional caption")
IMAGE_MAX_PX = 1400        # longer side is shrunk to this (only when Pillow is installed)
IMAGE_WARN_KB = 400        # build report warns about any picture bigger than this after shrinking

report = []          # lines for build-report.txt
skipped = []         # files ignored on purpose (names starting with _ , README.md)
def warn(msg): report.append(msg)

# ----------------------------------------------------------------------------- frontmatter
def split_list(s):
    out, cur, q = [], "", None
    for ch in s:
        if q:
            if ch == q: q = None
            else: cur += ch
        elif ch in "\"'": q = ch
        elif ch == ",": out.append(cur.strip()); cur = ""
        else: cur += ch
    if cur.strip(): out.append(cur.strip())
    return [x for x in out if x]

def unquote(v):
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'": return v[1:-1]
    return v

def parse_frontmatter(text):
    meta = {}
    if not text.startswith("---"):
        return meta, text
    end = re.search(r"^---\s*$", text[3:], re.M)
    if not end:
        return meta, text
    block = text[3:3 + end.start()]
    body = text[3 + end.end():]
    key = None
    for line in block.splitlines():
        if not line.strip() or line.lstrip().startswith("#"): continue
        m = re.match(r"^([A-Za-z0-9_\-]+):\s*(.*)$", line)
        if m:
            key, val = m.group(1), m.group(2).strip()
            if val.startswith("[") and val.endswith("]"):
                meta[key] = split_list(val[1:-1])
            elif val == "":
                meta[key] = []
            else:
                meta[key] = unquote(val)
        elif key and re.match(r"^\s*-\s+", line):          # block-style list
            if not isinstance(meta.get(key), list): meta[key] = []
            meta[key].append(unquote(re.sub(r"^\s*-\s+", "", line)))
    return meta, body.lstrip("\n")

# ----------------------------------------------------------------------------- markdown
def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

NUMERIC_CELL = re.compile(r"^[\d\s.,–\-+×x()<>≥≤%/]*\d[\d\s.,–\-+×x()<>≥≤%/]*(mmHg|bpm|kg|mL)?$")  # keep ranges like 30–53 on one line

CHOOSE_RE = re.compile(r"\(choose one\)\s*:?\s*$", re.I)

class MD:
    """Small Markdown renderer covering what the protocol files use: headings, nested lists,
    paragraphs, tables, blockquotes, rules, bold/italic/code and links."""

    IMG_RE = re.compile(r'!\[([^\]]*)\]\(\s*([^)\s]+)(?:\s+"([^"]*)")?\s*\)')

    def __init__(self, resolve_link, resolve_image=None):
        self.resolve_link = resolve_link      # url, text -> html for an <a> (or a missing-link span)
        self.resolve_image = resolve_image    # alt, src, caption, block -> html for a picture

    def inline(self, s):
        codes = []
        def keep_code(m):
            codes.append("<code>" + html.escape(m.group(1), quote=False) + "</code>")
            return "\x00%d\x00" % (len(codes) - 1)
        s = re.sub(r"`([^`]+)`", keep_code, s)
        links = []
        def keep_image(m):
            links.append(self.image(m, block=False))
            return "\x01%d\x01" % (len(links) - 1)
        s = self.IMG_RE.sub(keep_image, s)
        def keep_link(m):
            links.append(self.resolve_link(m.group(2).strip(), self.inline(m.group(1))))
            return "\x01%d\x01" % (len(links) - 1)
        s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", keep_link, s)
        s = html.escape(s, quote=False)
        s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"__(.+?)__", r"<strong>\1</strong>", s)
        s = re.sub(r"(?<![\*\w])\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"<em>\1</em>", s)
        s = re.sub(r"(?<![\w])_(?!\s)(.+?)(?<!\s)_(?![\w])", r"<em>\1</em>", s)
        s = re.sub(r"\x01(\d+)\x01", lambda m: links[int(m.group(1))], s)
        s = re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], s)
        return s

    def render(self, text):
        lines = text.replace("\r\n", "\n").split("\n")
        out, para, items = [], [], []
        i = 0

        def flush_para():
            if para:
                joined = " ".join(x.strip() for x in para)
                m = self.IMG_RE.fullmatch(joined)
                if m:   # a picture on a line of its own becomes a full-width figure
                    out.append(self.image(m, block=True))
                else:
                    out.append("<p>" + self.inline(joined) + "</p>")
                para.clear()

        def flush_list():
            if items:
                out.append(self.render_list(items))
                items.clear()

        while i < len(lines):
            line = lines[i]
            st = line.strip()
            li = re.match(r"^(\s*)([*+\-]|\d+[.)])\s+(.*)$", line)
            if not st:
                flush_para(); i += 1
                # a blank line inside a list doesn't end it if the next line is another item
                if items and i < len(lines) and re.match(r"^\s*([*+\-]|\d+[.)])\s+", lines[i]):
                    continue
                flush_list(); continue
            if re.match(r"^(-{3,}|\*{3,}|_{3,})$", st) and not li:
                flush_para(); flush_list(); out.append("<hr>"); i += 1; continue
            h = re.match(r"^(#{1,6})\s+(.*?)\s*#*$", st)
            if h:
                flush_para(); flush_list()
                lvl, txt = len(h.group(1)), h.group(2)
                out.append('<h%d id="%s">%s</h%d>' % (lvl, slugify(re.sub(r"[*_`]", "", txt)), self.inline(txt), lvl))
                i += 1; continue
            if st.startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|?\s*:?-{2,}", lines[i + 1]):
                flush_para(); flush_list()
                rows = []
                while i < len(lines) and lines[i].strip().startswith("|"):
                    rows.append(lines[i].strip()); i += 1
                out.append(self.render_table(rows)); continue
            if st.startswith(">"):
                flush_para(); flush_list()
                quote = []
                while i < len(lines) and lines[i].strip().startswith(">"):
                    quote.append(re.sub(r"^\s*>\s?", "", lines[i])); i += 1
                out.append("<blockquote>" + self.render("\n".join(quote)) + "</blockquote>"); continue
            if li:
                flush_para()
                indent = len(li.group(1).replace("\t", "    "))
                marker = li.group(2)
                items.append([indent, marker[0].isdigit(), marker, li.group(3)])
                i += 1; continue
            if items and (line.startswith(" ") or line.startswith("\t")):   # continuation of an item
                items[-1][3] += " " + st; i += 1; continue
            flush_list()
            para.append(line); i += 1
        flush_para(); flush_list()
        return "\n".join(out)

    def image(self, m, block):
        alt, src, cap = m.group(1).strip(), m.group(2), (m.group(3) or "").strip()
        if self.resolve_image:
            return self.resolve_image(alt, src, cap and self.inline(cap), block)
        return '<img src="%s" alt="%s">' % (html.escape(src), html.escape(alt))

    def render_list(self, items):
        root = {"indent": -1, "children": []}
        stack = [root]
        for indent, ordered, marker, text in items:
            node = {"indent": indent, "ordered": ordered, "marker": marker, "text": text, "children": []}
            while len(stack) > 1 and stack[-1]["indent"] >= indent:
                stack.pop()
            stack[-1]["children"].append(node); stack.append(node)
        return self._render_nodes(root["children"])

    def _render_nodes(self, nodes, nested=False, choose=False):
        out, group = [], []
        def flush():
            if not group: return
            if group[0]["ordered"]:
                # sub-lists always restart at a./i./1., whatever number was typed
                start = 1 if nested else int(re.match(r"\d+", group[0]["marker"]).group())
                out.append("<ol%s>" % ("" if start == 1 else ' start="%d"' % start))
            else:
                out.append('<ul class="choose">' if choose else "<ul>")
            for n in group:
                text = n["text"]
                if n["ordered"]:   # "1. **1. Basic Airway:**" -> drop the repeated number
                    text = re.sub(r"^\*\*\d+\.\s+", "**", text)
                inner = self.inline(text)
                if n["children"]:
                    # "... (choose one):" -> the bullet list under it gets OR dividers
                    pick = bool(CHOOSE_RE.search(re.sub(r"[*_]", "", n["text"])))
                    inner += self._render_nodes(n["children"], nested=True, choose=pick)
                out.append("<li>" + inner + "</li>")
            out.append("</ol>" if group[0]["ordered"] else "</ul>")
            group.clear()
        for n in nodes:
            if group and group[0]["ordered"] != n["ordered"]: flush()
            group.append(n)
        flush()
        return "".join(out)

    def render_table(self, rows):
        def cells(r):
            r = r.strip().strip("|")
            return [c.strip() for c in r.split("|")]
        head, body = cells(rows[0]), [cells(r) for r in rows[2:]]
        out = ['<div class="tbl"><table><thead><tr>']
        out += ["<th>" + self.inline(c) + "</th>" for c in head]
        out.append("</tr></thead><tbody>")
        for r in body:
            out.append("<tr>" + "".join(("<td class=\"n\">" if NUMERIC_CELL.match(c) else "<td>") + self.inline(c) + "</td>" for c in r) + "</tr>")
        out.append("</tbody></table></div>")
        return "".join(out)

NEMSIS_RE = re.compile(r"`?\b[de][A-Z][A-Za-z]+\.\d{2,3}\b`?(\s*\(([^)]+)\))?(,\s*)?")
def strip_nemsis(text):
    """`eExam.19` (Mental Status) -> Mental Status ;  `eHistory.01`, -> (removed)"""
    def sub(m):
        if m.group(2): return m.group(2) + (m.group(3) or "")
        return ""
    return NEMSIS_RE.sub(sub, text)

SALTS = ("Sulfate", "Bromide", "Succinate", "Chloride")
def med_keys(name):
    """Names a medication goes by in protocol text: 'Aspirin (ASA)' -> Aspirin, ASA;
    'Calcium Chloride / Calcium Gluconate' -> both, plus Calcium; 'Morphine Sulfate' -> Morphine."""
    keys = []
    for m in re.finditer(r"\(([^)]+)\)", name):
        inner = m.group(1).strip()
        if re.fullmatch(r"[A-Za-z0-9\-]{2,6}", inner): keys.append(inner)      # ASA, TXA, 2-PAM
    base = re.sub(r"\s*\([^)]*\)", "", name)
    for part in re.split(r"\s*(?:/|&)\s*", base):
        part = part.strip()
        if len(part) < 3: continue
        keys.append(part)
        w = part.split()
        if len(w) == 2 and w[1] in SALTS: keys.append(w[0])
    return list(dict.fromkeys(keys))

def plain(html_s):
    s = re.sub(r"<[^>]+>", " ", html_s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()

PREFIXES = {"med", "universal", "resus", "cv", "resp", "medical", "peds", "env", "tox", "trauma", "obgyn", "ops"}
def pretty_slug(slug):
    words = slug.split("-")
    if len(words) > 1 and words[0] in PREFIXES: words = words[1:]
    return " ".join(w.capitalize() for w in words)

# ----------------------------------------------------------------------------- images
IMAGE_TYPES = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp",
               ".gif": "image/gif", ".svg": "image/svg+xml"}
_image_cache = {}

def image_data_uri(path):
    """Read a picture, shrink it if Pillow is available, and return it as a data: URI so the
    app keeps working offline as one file."""
    if path in _image_cache: return _image_cache[path]
    ext = os.path.splitext(path)[1].lower()
    raw, mime = open(path, "rb").read(), IMAGE_TYPES[ext]
    if ext in (".jpg", ".jpeg", ".png", ".webp"):
        try:
            from PIL import Image, ImageOps
            import io
            im = ImageOps.exif_transpose(Image.open(io.BytesIO(raw)))
            if max(im.size) > IMAGE_MAX_PX or len(raw) > IMAGE_WARN_KB * 1024:
                im.thumbnail((IMAGE_MAX_PX, IMAGE_MAX_PX))
                buf = io.BytesIO()
                if ext == ".png" and im.mode in ("RGBA", "LA", "P"):
                    im.save(buf, "PNG", optimize=True)
                else:
                    im.convert("RGB").save(buf, "JPEG", quality=82, optimize=True, progressive=True); mime = "image/jpeg"
                if buf.tell() < len(raw): raw = buf.getvalue()
                else: mime = IMAGE_TYPES[ext]
        except ImportError:
            pass
        except Exception as e:
            warn("IMAGE NOT SHRUNK %s (%s)" % (os.path.relpath(path, CONTENT), e))
    if len(raw) > IMAGE_WARN_KB * 1024:
        warn("LARGE IMAGE      %s is %d KB; resize it to about %d px wide to keep the app fast"
             % (os.path.relpath(path, CONTENT), len(raw) // 1024, IMAGE_MAX_PX))
    uri = "data:%s;base64,%s" % (mime, base64.b64encode(raw).decode())
    _image_cache[path] = uri
    return uri

def find_image(src, page_file):
    """images/x.jpg, ../images/x.jpg, /images/x.jpg or just x.jpg -> a file under content/."""
    src = src.split("#")[0].split("?")[0].replace("\\", "/")
    rel = re.sub(r"^(\./|\.\./|/)+", "", src)
    for cand in (os.path.join(os.path.dirname(os.path.join(CONTENT, page_file)), src),
                 os.path.join(CONTENT, rel), os.path.join(IMAGES, os.path.basename(rel))):
        cand = os.path.normpath(cand)
        if cand.startswith(CONTENT) and os.path.isfile(cand): return cand
    return None

def make_image_resolver(page_file):
    def resolve_image(alt, src, cap, block):
        if re.match(r"^[a-z]+:", src, re.I):
            warn("IMAGE NOT LOCAL  %s uses %s. Put the file in content/images/ so it works offline" % (page_file, src))
            return '<span class="missing">[image: %s]</span>' % html.escape(alt or src)
        path = find_image(src, page_file)
        if not path:
            warn("MISSING IMAGE    %s -> %s (put it in content/images/)" % (page_file, src))
            return '<span class="missing" title="Image not in this build">[image: %s]</span>' % html.escape(alt or src)
        ext = os.path.splitext(path)[1].lower()
        if ext not in IMAGE_TYPES:
            warn("IMAGE TYPE       %s -> %s (use .jpg, .png, .webp, .gif or .svg)" % (page_file, src))
            return '<span class="missing">[image: %s]</span>' % html.escape(alt or src)
        if not alt:
            warn("NO ALT TEXT      %s -> %s (describe the picture inside the [ ] for screen readers)" % (page_file, src))
        a = html.escape(alt, quote=True)
        img = '<img src="%s" alt="%s" loading="lazy" decoding="async">' % (image_data_uri(path), a)
        btn = ('<button type="button" class="zoom" aria-label="Enlarge image%s">%s</button>'
               % ((": " + a) if alt else "", img))
        if block:
            return '<figure class="fig">%s%s</figure>' % (btn, "<figcaption>%s</figcaption>" % cap if cap else "")
        return '<span class="fig-inline">%s</span>' % btn
    return resolve_image

# ----------------------------------------------------------------------------- load
def load():
    docs = []
    for dirpath, dirnames, filenames in os.walk(CONTENT):
        dirnames.sort()
        for fn in sorted(filenames):
            if not fn.lower().endswith(".md"): continue
            path = os.path.join(dirpath, fn)
            rel = os.path.relpath(path, CONTENT)
            if fn.startswith("_") or fn.lower() == "readme.md":      # templates, indexes, notes
                skipped.append(rel); continue
            text = open(path, encoding="utf-8-sig").read()
            meta, body = parse_frontmatter(text)
            if not meta:
                skipped.append(rel); warn("SKIPPED          %s (no frontmatter)" % rel); continue
            body = re.sub(r"^[ \t]*<!--.*?-->[ \t]*\n?", "", body, flags=re.S | re.M)   # whole-line comments
            body = re.sub(r"<!--.*?-->", "", body, flags=re.S)                          # inline comments
            if HIDE_NEMSIS: body = strip_nemsis(body)
            body = body.lstrip()
            stem = fn[:-3]
            is_med = "medication" in meta
            is_ref = "reference" in meta                       # quick-reference pages (Tools tab)
            is_about = "about" in meta                         # the About & acknowledgements page
            slug = meta.get("slug") or stem
            title = meta.get("medication") if is_med else meta.get("reference") if is_ref else meta.get("about") if is_about else meta.get("title")
            if not title:
                m = re.search(r"^#\s+(.+)$", body, re.M)
                title = m.group(1).strip() if m else pretty_slug(stem)
                warn("NO TITLE         %s (using '%s')" % (rel, title))
            section = meta.get("section") or (MED_SECTION if is_med else REF_SECTION if is_ref else "About" if is_about else "Other")
            if not is_med and not is_ref and not is_about and not meta.get("section"):
                warn("NO SECTION       %s (filed under 'Other')" % rel)
            if stem != slug:
                warn("SLUG MISMATCH    %s has slug '%s' (links to either name will work)" % (rel, slug))
            docs.append(dict(type="m" if is_med else "r" if is_ref else "a" if is_about else "p", slug=slug, stem=stem, file=rel, meta=meta,
                             body=body, title=title, section=section))
    return docs

# ----------------------------------------------------------------------------- medication pages
def med_structure(body):
    """Pull the bullet fields out of a medication body. Returns (fields, extra_markdown)."""
    lines = body.split("\n")
    keep, fields, doses = [], [], None
    field_set = {f.lower() for f in MED_FIELDS}
    for line in lines:
        st = line.strip()
        if re.match(r"^#{1,6}\s*medication:", st, re.I):     # stray copy of the frontmatter
            continue
        if re.match(r"^#{1,6}\s*\*\*[^*]+\*\*\s*$", st):       # "##### **Albuterol**"
            continue
        m = re.match(r"^(\s*)[*+\-]\s+\*\*(.+?):?\*\*:?\s*(.*)$", line)
        if m:
            indent, label, value = len(m.group(1)), m.group(2).strip().rstrip(":"), m.group(3).strip()
            if label.lower() in field_set and not (indent and doses is not None):
                fields.append({"label": label, "value": value, "items": []})
                doses = fields[-1]["items"] if label.lower() == "dosing" else None
                continue
            if doses is not None:
                doses.append({"label": label, "value": value}); continue
            fields.append({"label": label, "value": value, "items": []}); continue
        if doses is not None and re.match(r"^\s*[*+\-]\s+", line):       # dose line without a label
            doses.append({"label": "", "value": re.sub(r"^\s*[*+\-]\s+", "", line).strip()}); continue
        keep.append(line)
    return fields, "\n".join(keep).strip()

# ----------------------------------------------------------------------------- build
def build():
    docs = load()
    by_key, link_titles = {}, {}
    for d in docs:
        for k in (d["slug"], d["stem"]):
            if k in by_key and by_key[k] is not d:
                warn("DUPLICATE SLUG   '%s' in %s and %s" % (k, by_key[k]["file"], d["file"]))
            by_key.setdefault(k, d)
    meds = [d for d in docs if d["type"] == "m"]
    missing = {}   # target slug -> set of files referencing it

    def href(d): return "#/%s/%s" % (d["type"], d["slug"])

    def ref_html(slug, label, current):
        t = by_key.get(slug)
        if t: return '<a href="%s">%s</a>' % (href(t), label)
        missing.setdefault(slug, set()).add(current["file"])
        return '<span class="missing" title="Not in this build">%s</span>' % label

    for d in docs:
        def resolve(url, text, d=d):
            if re.match(r"^[a-z]+:", url, re.I):
                return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (html.escape(url), text)
            path = url.split("#")[0]
            if path.lower().endswith(".md"):
                slug = os.path.basename(path)[:-3]
                link_titles.setdefault(slug, plain(text))
                return ref_html(slug, text, d)
            return '<a href="%s">%s</a>' % (html.escape(url), text)
        d["md"] = MD(resolve, make_image_resolver(d["file"]))

    med_names = sorted(((k, m) for m in meds for k in med_keys(m["title"])), key=lambda x: -len(x[0]))
    mentions = {}   # protocol slug -> set of med slugs mentioned in bold

    for d in docs:
        meta = d["meta"]
        if d["type"] in ("p", "r", "a"):
            body = re.sub(r"^#\s+.*\n", "", d["body"], count=1) if re.match(r"^#\s", d["body"]) else d["body"]
            h = d["md"].render(body)
            # link bold medication names: <strong>Ketamine 1–2 mg/kg</strong>
            found = set()
            for name, m in med_names:
                pat = re.compile(r"<strong>(%s)\b" % re.escape(name), re.I)
                if pat.search(h):
                    found.add(m["slug"])
                    h = pat.sub(lambda mm, m=m: '<strong><a class="medlink" href="%s">%s</a>' % (href(m), mm.group(1)), h)
            mentions[d["slug"]] = found
            # wrap each h2 and its content in a <section> so it can be styled and jumped to
            parts = re.split(r'(?=<h2 id=")', h)
            jumps, secs = [], []
            for part in parts:
                mm = re.match(r'<h2 id="([^"]+)">(.*?)</h2>', part)
                if mm:
                    jumps.append([mm.group(1), plain(mm.group(2))])
                    secs.append('<section class="sec s-%s">%s</section>' % (mm.group(1), part))
                else:
                    secs.append(part)
            d["html"], d["jumps"] = "".join(secs), jumps
            d["aliases"] = meta.get("aliases") or []
            if isinstance(d["aliases"], str): d["aliases"] = [d["aliases"]]
        else:
            fields, extra = med_structure(d["body"])
            d["fields"] = []
            brand = []
            for f in fields:
                if f["label"].lower() == "protocols": continue        # rebuilt from frontmatter below
                if f["label"].lower().startswith("brand"):
                    brand = [b.strip(" ®™") for b in re.split(r"[,;/]", f["value"].replace("®", "").replace("™", "")) if b.strip()]
                items = []
                for it in f["items"]:
                    lines = []
                    for part in [p.strip() for p in it["value"].split(" | ")]:
                        pm = re.match(r"^([^:]{1,32}):\s+(.*)$", part)
                        lines.append([pm.group(1), d["md"].inline(pm.group(2))] if pm else ["", d["md"].inline(part)])
                    items.append({"label": d["md"].inline(it["label"]), "lines": lines})
                d["fields"].append({"label": f["label"], "value": d["md"].inline(f["value"]), "items": items})
            d["html"] = d["md"].render(extra) if extra else ""
            if not meta.get("class"):
                cls = next((f["value"] for f in fields if f["label"].lower() == "class"), "")
                meta["class"] = plain(cls)
            aliases = meta.get("aliases") or []
            if isinstance(aliases, str): aliases = [aliases]
            d["aliases"] = [a for a in dict.fromkeys(aliases + med_keys(d["title"]) + brand) if a != d["title"]]
            d["listed"] = meta.get("protocols") or []
            if isinstance(d["listed"], str): d["listed"] = split_list(d["listed"])

    # cross references in both directions
    for d in docs:
        if d["type"] == "m":
            refs = list(dict.fromkeys(d["listed"] + sorted(p for p, ms in mentions.items() if d["slug"] in ms)))
            d["refs"] = []
            for s in refs:
                t = by_key.get(s)
                if t:
                    d["refs"].append({"href": href(t), "title": t["title"], "sec": t["section"]})
                else:
                    missing.setdefault(s, set()).add(d["file"])
                    d["refs"].append({"href": "", "title": link_titles.get(s) or pretty_slug(s), "sec": ""})
            d["refs"].sort(key=lambda r: not r["href"])          # protocols in this build first
    for d in docs:
        if d["type"] in ("p", "r", "a"):
            ms = set(mentions.get(d["slug"], set()))
            ms |= {m["slug"] for m in meds if d["slug"] in m["listed"] or d["stem"] in m["listed"]}
            d["meds"] = sorted(([by_key[s]["title"], href(by_key[s])] for s in ms), key=lambda x: x[0].lower())

    for slug, files in sorted(missing.items()):
        warn("MISSING TARGET   %-45s referenced by %s" % (slug + ".md", ", ".join(sorted(files))))

    # ---------------------------------------------------------------- data for the page
    items = []
    for d in docs:
        meta = d["meta"]
        it = {"t": d["type"], "s": d["slug"], "title": d["title"], "sec": d["section"],
              "al": d["aliases"], "desc": meta.get("description", ""), "html": d["html"],
              "ver": str(meta.get("version", "") or ""), "upd": str(meta.get("last_updated", "") or ""),
              "md": str(meta.get("medical_director", "") or ""), "appr": str(meta.get("approved", "") or "")}
        if d["type"] in ("p", "r", "a"):
            it.update(jumps=d["jumps"], meds=d["meds"])
            if d["type"] == "r": it["ord"] = float(meta.get("order") or 99)
            it["txt"] = plain(d["html"])
        else:
            it.update(cls=meta.get("class", ""), fields=d["fields"], refs=d["refs"])
            it["txt"] = plain(" ".join(f["value"] + " " + " ".join(i["label"] + " " + " ".join(l[0] + " " + l[1] for l in i["lines"]) for i in f["items"]) for f in d["fields"]) + " " + d["html"])
        items.append(it)
    sections = sorted({d["section"] for d in docs if d["type"] == "p"},
                      key=lambda s: (SECTION_ORDER.index(s) if s in SECTION_ORDER else 999, s.lower()))
    built = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z")
    data = {"items": items, "sections": sections, "built": built, "name": APP_NAME, "disclaimer": DISCLAIMER, "banner": BANNER}
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    version = hashlib.sha1((payload + TEMPLATE).encode()).hexdigest()[:10]

    def asset_uri(name):
        path = os.path.join(ASSETS, name)
        if os.path.exists(path):
            return "data:image/png;base64," + base64.b64encode(open(path, "rb").read()).decode()
        return ""
    logo = asset_uri("logo.png")
    favicon = asset_uri("favicon.png") or "data:image/svg+xml;base64," + base64.b64encode(svg_icon().encode()).decode()
    page = TEMPLATE
    for k, v in {"__APP_NAME__": html.escape(APP_NAME), "__THEME__": THEME, "__DATA__": payload,
                 "__LOGO__": logo, "__VERSION__": version, "__FAVICON__": favicon}.items():
        page = page.replace(k, v)

    os.makedirs(DIST, exist_ok=True)
    def write(name, content, mode="w"):
        with open(os.path.join(DIST, name), mode, **({} if "b" in mode else {"encoding": "utf-8"})) as f:
            f.write(content)
    write("index.html", page)
    write("manifest.webmanifest", json.dumps({
        "name": APP_NAME, "short_name": SHORT_NAME, "start_url": "./", "scope": "./", "display": "standalone",
        "background_color": THEME, "theme_color": THEME,
        "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
                  {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}]}, indent=1))
    write("sw.js", SW.replace("__VERSION__", version))
    for name, size in (("icon-192.png", 192), ("icon-512.png", 512), ("apple-touch-icon.png", 180)):
        src = os.path.join(ASSETS, name)
        write(name, open(src, "rb").read() if os.path.exists(src) else png_icon(size), "wb")

    n_p = sum(1 for d in docs if d["type"] == "p")
    summary = ["%s build %s  (%s)" % (APP_NAME, version, built),
               "%d guidelines in %d sections, %d medications" % (n_p, len(sections), len(meds)),
               "%d broken link target(s), %d other warning(s)" % (len(missing), len(report) - len(missing)), ""]
    write("build-report.txt", "\n".join(summary + (report or ["No problems found."])) + "\n")
    if skipped: summary.insert(2, "Skipped on purpose: " + ", ".join(skipped))
    print("\n".join(summary))
    for r in report: print("  " + r)
    print("wrote", os.path.join(DIST, "index.html"), "(%d KB)" % (len(page.encode()) // 1024))

# ----------------------------------------------------------------------------- icons (star of life)
def star_inside(x, y, size):
    c = size / 2
    px, py = x - c, y - c
    L, W = size * 0.62, size * 0.17
    for ang in (90, 30, 150):
        a = math.radians(ang)
        u = px * math.cos(a) + py * math.sin(a)
        v = -px * math.sin(a) + py * math.cos(a)
        if abs(u) <= L / 2 and abs(v) <= W / 2: return True
    return False

def png_icon(size):
    bg, fg = (0x05, 0x07, 0x08), (0x18, 0x85, 0xc9)
    raw = bytearray()
    ss = [(0.25, 0.25), (0.75, 0.25), (0.25, 0.75), (0.75, 0.75)]
    for y in range(size):
        raw.append(0)
        for x in range(size):
            k = sum(star_inside(x + dx, y + dy, size) for dx, dy in ss) / 4
            raw += bytes(round(bg[i] * (1 - k) + fg[i] * k) for i in range(3))
    def chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))

def svg_icon():
    bars = "".join('<rect x="19" y="5.5" width="10" height="37" rx="1" transform="rotate(%d 24 24)"/>' % a for a in (0, 60, 120))
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><rect width="48" height="48" rx="10" fill="#050708"/>'
            '<g fill="#1885c9">%s</g></svg>' % bars)

# ----------------------------------------------------------------------------- service worker
SW = r"""// Offline cache for the protocol app. Serves the saved copy instantly, then refreshes it in the background.
const CACHE = 'protocols-__VERSION__';
const FILES = ['./', './index.html', './manifest.webmanifest', './icon-192.png', './icon-512.png', './apple-touch-icon.png'];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(caches.open(CACHE).then(async c => {
    const hit = await c.match(e.request, { ignoreSearch: true });
    const net = fetch(e.request).then(r => { if (r.ok) c.put(e.request, r.clone()); return r; }).catch(() => hit);
    return hit || net;
  }));
});
"""

TEMPLATE = open(os.path.join(HERE, "app-template.html"), encoding="utf-8").read() if os.path.exists(os.path.join(HERE, "app-template.html")) else None

if __name__ == "__main__":
    if TEMPLATE is None:
        sys.exit("app-template.html is missing (it must sit next to build.py)")
    build()
