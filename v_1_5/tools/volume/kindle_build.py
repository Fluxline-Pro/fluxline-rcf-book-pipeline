"""Kindle edition (EPUB 3 for KDP) assembled from the per-section Kindle builds.

Reading order = the config's kindle.sections. Section kinds:
- front / part / lesson / chapter: body of the section's Kindle HTML, unchanged (ids already carry a section prefix);
  chapter figure ids are made unique across the book.
- front with `package`: a section of the front-matter package file (kindle.package), used where the final wording
  lives in the package rather than the section build.
- md: rendered here from the section's final Markdown (the same text as print; checked against the print IDML text in the report).
- glossary: built from the print IDML itself.
- title: generated (the volume line, no ISBN: KDP assigns the ASIN). toc: generated. No cover inside: KDP takes the cover separately.
Nothing is uploaded.

Run: python -I -B kindle_build.py --config volume_config.json [--out <dir>] [--write]
Without --write it only builds and checks in memory. Output: <out>/Kindle/<kindle.stem>.epub (+ .html proof, figures/, build report).
"""
import datetime, difflib, hashlib, html, json, os, re, shutil, sys, uuid, zipfile
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import volcfg
from idml_text import idml_paragraphs

CFG, ARGS = volcfg.parse_args("Build the Kindle EPUB.", extra=lambda ap: ap.add_argument("--write", action="store_true", help="write the EPUB (otherwise check only)"))
KC, BOOK = CFG.need("kindle"), CFG["book"]
B = str(CFG.book_root)
OUT = str(CFG.out("Kindle"))
STEM = KC["stem"]
PKG = str(CFG.book(KC["package"])) if KC.get("package") else None
NOW = datetime.datetime.now()
TITLE, SUBTITLE, VOLUME = BOOK["title"], BOOK["subtitle"], BOOK["volumeLine"]
AUTHOR, PUBLISHER = BOOK["author"], BOOK["publisher"]
AUTHOR_X = html.escape(AUTHOR)
START_SECTION = KC.get("startSection", KC["sections"][0]["key"])
CONTENTS_AFTER = KC.get("contentsAfter")
GLOSSARY_TITLE = KC.get("glossaryTitle", "Glossary")
MARKS = "|".join(KC.get("registeredMarkPatterns", ["®"]))
PATH_FIELDS = ("html", "figdir", "md", "idml", "photo")


def kindle(rel):
    return str(CFG.book(rel))


SECTIONS = []
for s in KC["sections"]:
    s = dict(s)
    for f in PATH_FIELDS:
        if s.get(f):
            s[f] = kindle(s[f])
    SECTIONS.append(s)
EPUB_TYPE = {s["key"]: s.get("epubType", "chapter") for s in SECTIONS}
_missing = [p for s in SECTIONS for f in ("html", "md", "idml", "photo") for p in [s.get(f)] if p and not os.path.exists(p)]
if PKG and not os.path.exists(PKG):
    _missing.append(PKG)
if _missing:
    raise SystemExit("missing input files:\n  " + "\n  ".join(_missing))

CSS = """body { font-family: Georgia, serif; line-height: 1.5; margin: 0 5%; }
h1 { text-align: center; page-break-before: always; }
h2, h3, h4 { page-break-after: avoid; }
p { margin: 0 0 0.6em 0; }
p.stanza { text-align: center; font-style: italic; }
p.sidebar-title { font-weight: bold; margin-top: 1em; }
blockquote { margin: 1em 1.5em; font-style: italic; }
blockquote.callout { color: #b3261e; }
ol.sub { margin-left: 2em; }
figure { margin: 1em 0; text-align: center; }
figure img { max-width: 100%; height: auto; }
figcaption, p.caption { font-size: 0.85em; color: #5a6770; }
aside { margin: 1em 0; padding: 0.5em 1em; border-left: 3px solid #7a3e9b; }
.titlepage { text-align: center; }
.titlepage h1 { page-break-before: avoid; margin-top: 3em; font-size: 1.8em; }
.titlepage .subtitle { font-style: italic; margin-top: 1em; }
.titlepage .volume { margin-top: 2em; font-variant: small-caps; letter-spacing: 0.05em; }
.titlepage .author { margin-top: 3em; font-weight: bold; }
.toc p { margin: 0 0 0.3em 0; }
.toc p.sub { margin-left: 1.5em; font-size: 0.95em; }
p.gl-entry { margin-bottom: 0.9em; }
span.gl-ref { font-size: 0.85em; color: #5a6770; }
.about-photo img { max-width: 45%; height: auto; }
"""


# ---------- section bodies ----------
def body_of(path):
    s = open(path, encoding="utf-8").read()
    return s.split("<body>", 1)[1].rsplit("</body>", 1)[0].strip()


def package_section(sid):
    s = open(PKG, encoding="utf-8").read()
    return re.search(rf'<section epub:type="[^"]+" id="{sid}">(.*?)</section>', s, re.S).group(1).strip()


def slug(t, prefix):
    t = re.sub(r"<[^>]+>", "", t); t = html.unescape(t).lower()
    return prefix + "-" + re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:40]


def inline(t):
    """Pandoc-style markdown inline -> XHTML."""
    t = re.sub(r"\{width=[^}]*\}", "", t)
    t = t.replace("\\\n", "\x00BR\x00")
    t = re.sub(r"\\([\\`*_{}\[\]()#+\-.!'\"|<>~^])", lambda m: "\x01%d\x01" % ord(m.group(1)), t)
    t = html.escape(t, quote=False)
    t = re.sub(r"\s*---\s*", lambda m: " — " if m.group(0).strip() != m.group(0) else "—", t)
    t = re.sub(r"\*\*\*(.+?)\*\*\*", r"<strong><em>\1</em></strong>", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"<em>\1</em>", t)   # pandoc allows intraword emphasis: *you*r
    t = re.sub(r"<em>\s*</em>|<strong>\s*</strong>", "", t)
    t = t.replace("*", "") if re.fullmatch(r"[\s*]*", t) else t
    t = re.sub(r"\x01(\d+)\x01", lambda m: html.escape(chr(int(m.group(1))), quote=False), t)
    t = re.sub(r"(\s*\x00BR\x00\s*)+$", "", t)
    t = t.replace("\x00BR\x00", "<br/>")
    t = re.sub(r" {2,}\n", "<br/>", t)
    t = re.sub(r"\s*\n\s*", " ", t)
    t = re.sub(r"<(em|strong)>(?:\s|<br/>)*</\1>", "", t)      # Word leftovers such as *\ + newline + * (Appendix A)
    t = re.sub(r"(<br/>\s*)+$", "", t.strip())
    return t.strip()


def md_to_xhtml(md, prefix, sec):
    md = md.replace("\r\n", "\n")
    md = re.split(r"\n#\s+PASS\b", md)[0]                      # pipeline notes after the text (Appendix B, C)
    md = re.sub(r"\[([^\]]*)\]\{\.underline\}", lambda m: m.group(1).replace("\\\n", "").strip(), md)   # empty underline spans (Appendix C)
    lines = md.split("\n")
    out, para, lst = [], [], []   # lst: stack of (type, indent)
    used = set()

    def close_lists(to=0):
        while len(lst) > to:
            out.append("</li></%s>" % lst.pop()[0])

    def flush():
        if para:
            text = inline("\n".join(para))
            if text:
                cls = ' class="gl-entry"' if sec.get("kind") == "glossary" else ""
                out.append(f"<p{cls}>{text}</p>")
            para.clear()

    for raw in lines + [""]:
        line = raw.rstrip("\n")
        if not line.strip():
            flush(); continue
        if re.fullmatch(r"\s*-{3,}\s*", line):
            flush(); continue
        if sec.get("kind") == "glossary" and line.startswith("*Generated"):
            continue
        h = re.match(r"^(#{1,4})\s+(.*)$", line)
        m = re.match(r"^(\s*)(-|\d+\.)\s+(.*)$", line)
        if h:
            flush(); close_lists()
            lvl = len(h.group(1)); txt = h.group(2)
            img = re.search(r"!\[[^\]]*\]\([^)]*\)(\{[^}]*\})?", txt)
            txt = re.sub(r"!\[[^\]]*\]\([^)]*\)(\{[^}]*\})?", "", txt).strip()
            if lvl == 1 and sec.get("title"):
                txt = sec["title"]
            i = slug(txt, prefix)
            while i in used:
                i += "-x"
            used.add(i)
            out.append(f'<h{lvl} id="{i}">{inline(txt)}</h{lvl}>')
            if img and sec.get("photo"):
                out.append('<figure class="about-photo"><img src="figures/' + os.path.basename(sec["photo"]) + '" alt="' + html.escape(AUTHOR, quote=True) + '"/></figure>')
            continue
        if m:
            flush()
            ind = len(m.group(1)); typ = "ul" if m.group(2) == "-" else "ol"
            depth = ind // 4 + 1
            if len(lst) < depth:
                while len(lst) < depth:
                    out.append(f"<{typ}><li>"); lst.append((typ, ind))
            else:
                close_lists(depth)
                out.append("</li><li>")
            out.append(inline(m.group(3)))
            continue
        if lst and raw.startswith("    "):
            out.append(" " + inline(line.strip())); continue
        close_lists()
        para.append(line)
    flush(); close_lists()
    s = "\n".join(out)
    s = re.sub(r"<li>\s*</li>", "", s)
    return s


def glossary_from_idml(path):
    """Print glossary story -> XHTML: BM Glossary Letter = h2; each BM Glossary Entry line = one <p> (headword bold,
    note italic, chapter reference as print shows it)."""
    z = zipfile.ZipFile(path)
    dm = z.read("designmap.xml").decode("utf-8")
    out = [f'<h1 id="{slug(GLOSSARY_TITLE, "gloss")}">{html.escape(GLOSSARY_TITLE)}</h1>']
    for s in re.findall(r'<idPkg:Story src="([^"]+)"', dm):
        x = z.read(s).decode("utf-8")
        if "BM Glossary Entry" not in x:
            continue
        for pst, inner in re.findall(r'<ParagraphStyleRange AppliedParagraphStyle="ParagraphStyle/([^"]+)"[^>]*>(.*?)</ParagraphStyleRange>', x, re.S):
            if pst == "BM Glossary Letter":
                t = html.unescape("".join(re.findall(r"<Content>(.*?)</Content>", inner, re.S))).strip()
                if t:
                    out.append(f'<h2 id="gloss-{t.lower()}">{html.escape(t)}</h2>')
                continue
            if pst != "BM Glossary Entry":
                continue
            cur = []
            for cs, attrs, body in re.findall(r'<CharacterStyleRange AppliedCharacterStyle="CharacterStyle/([^"]+)"([^>]*)>(.*?)</CharacterStyleRange>', inner, re.S):
                for piece in re.split(r"(<Br\s*/>)", body):
                    if piece.startswith("<Br"):
                        if "".join(cur).strip():
                            out.append('<p class="gl-entry">' + "".join(cur).strip() + "</p>")
                        cur = []; continue
                    t = html.escape(html.unescape("".join(re.findall(r"<Content>(.*?)</Content>", piece, re.S))), quote=False)
                    if not t:
                        continue
                    lead = t[:len(t) - len(t.lstrip())]
                    if cs == "BM Headword":
                        cur.append(f"{lead}<strong>{t.strip()}</strong>")
                    elif cs == "BM Note Italic" or 'FontStyle="Italic"' in attrs:
                        cur.append(f"{lead}<em>{t.strip()}</em>")
                    elif cs == "BM Reference":
                        cur.append(f'{lead}<span class="gl-ref">{t.strip()}</span>')
                    else:
                        cur.append(t)
            if "".join(cur).strip():
                out.append('<p class="gl-entry">' + "".join(cur).strip() + "</p>")
    return "\n".join(out)


# ---------- assembly ----------
def well_formed(xhtml):
    try:
        ET.fromstring("<div xmlns:epub='http://www.idpf.org/2007/ops'>" + re.sub(r"&(?!amp;|lt;|gt;|quot;|apos;|#)", "&amp;", xhtml).replace("&nbsp;", "&#160;") + "</div>")
        return True, ""
    except ET.ParseError as e:
        return False, str(e)


def text_norm(s):
    s = re.sub(r"<[^>]+>", " ", s); s = html.unescape(s)
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", s).strip()


def words(s):
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("—", " ").replace("–", " ")
    return re.findall(r"[A-Za-z0-9']+", s)


def title_page():
    sub = html.escape(SUBTITLE).replace(". ", ".<br/>")
    return (f'<div class="titlepage"><h1 id="title-page">{html.escape(TITLE)}</h1>\n<p class="subtitle">{sub}</p>\n'
            f'<p class="volume">{html.escape(VOLUME)}</p>\n<p class="author">{AUTHOR_X}</p>\n<p class="publisher">{html.escape(PUBLISHER)}</p></div>')


def main(write):
    report = {"built": NOW.isoformat(timespec="seconds"), "sections": [], "problems": []}
    bodies, figs = {}, {}
    for sec in SECTIONS:
        k = sec["key"]
        if sec["kind"] == "title":
            bodies[k] = title_page(); src = "generated"
        elif sec["kind"] == "toc":
            bodies[k] = None; src = "generated"
        elif sec.get("package"):
            bodies[k] = package_section(sec["package"]); src = os.path.relpath(PKG, B) + "#" + sec["package"]
        elif sec["kind"] == "glossary":
            bodies[k] = glossary_from_idml(sec["idml"]); src = os.path.relpath(sec["idml"], B) + " (print source)"
        elif sec["kind"] == "md":
            bodies[k] = md_to_xhtml(open(sec["md"], encoding="utf-8").read(), sec["prefix"], sec); src = os.path.relpath(sec["md"], B)
        else:
            bodies[k] = body_of(sec["html"]); src = os.path.relpath(sec["html"], B)
            if sec["kind"] == "chapter":   # figure ids are fig-N in every chapter: make them unique across the book
                bodies[k] = re.sub(r'(id|href)="(#?)fig-(\d+)"', lambda m: f'{m.group(1)}="{m.group(2)}{k}-fig-{m.group(3)}"', bodies[k])
        if sec.get("figdir") and os.path.isdir(sec["figdir"]):
            for f in os.listdir(sec["figdir"]):
                if f in figs and figs[f] != os.path.join(sec["figdir"], f):
                    report["problems"].append(f"figure name clash: {f}")
                figs[f] = os.path.join(sec["figdir"], f)
        if sec.get("photo"):
            figs[os.path.basename(sec["photo"])] = sec["photo"]
        report["sections"].append({"key": k, "source": src})

    # headings, ids, hrefs
    id_file, heads = {}, []
    for sec in SECTIONS:
        k = sec["key"]
        if bodies[k] is None:
            continue
        for i in re.findall(r'\sid="([^"]+)"', bodies[k]):
            if i in id_file:
                report["problems"].append(f"duplicate id {i} ({id_file[i]} / {k})")
            id_file[i] = k
        for lvl, i, t in re.findall(r'<h([12])[^>]*id="([^"]+)"[^>]*>(.*?)</h\1>', bodies[k], re.S):
            heads.append((k, int(lvl), i, text_norm(t)))
    id_file["contents"] = "contents"

    # contents page + nav entries: every h1; chapter h2s nested
    nav = []
    for k, lvl, i, t in heads:
        if k == "title":
            continue
        kind = next(s["kind"] for s in SECTIONS if s["key"] == k)
        if lvl == 1:
            nav.append([k, i, t, []])
            if k == CONTENTS_AFTER:
                nav.append(["contents", "contents", "Contents", []])
        elif kind == "chapter" and nav:
            nav[-1][3].append((k, i, t))
    toc_p = ['<h1 id="contents">Contents</h1>', '<div class="toc">']
    for k, i, t, subs in nav:
        if k == "contents":
            continue
        toc_p.append(f'<p><a href="{k}.xhtml#{i}">{html.escape(t)}</a></p>')
        for k2, i2, t2 in subs:
            toc_p.append(f'<p class="sub"><a href="{k2}.xhtml#{i2}">{html.escape(t2)}</a></p>')
    toc_p.append("</div>")
    bodies["contents"] = "\n".join(toc_p)

    # rewrite internal links to file#id; check every target
    def fix(m, k):
        tgt = m.group(1)
        if tgt not in id_file:
            report["problems"].append(f"broken link #{tgt} in {k}")
            return m.group(0)
        return f'href="{id_file[tgt]}.xhtml#{tgt}"'
    for sec in SECTIONS:
        k = sec["key"]
        if k != "contents":
            bodies[k] = re.sub(r'href="#([^"]+)"', lambda m: fix(m, k), bodies[k])
        ok, err = well_formed(bodies[k])
        if not ok:
            report["problems"].append(f"not well-formed: {k}: {err}")
        for img in re.findall(r'src="figures/([^"]+)"', bodies[k]):
            if img not in figs:
                report["problems"].append(f"missing figure {img} in {k}")

    # checks: section text vs source, back matter vs print
    for sec, row in zip(SECTIONS, report["sections"]):
        k = sec["key"]
        if sec.get("html"):
            a = text_norm(re.sub(r'href="[^"]*"', "", bodies[k])); b = text_norm(re.sub(r'href="[^"]*"', "", body_of(sec["html"])))
            row["textMatchVsSection"] = 1.0 if a == b else round(difflib.SequenceMatcher(None, a, b).ratio(), 4)
            row["images"] = bodies[k].count("<img")
        if sec.get("idml"):
            pw = words(" ".join(idml_paragraphs(sec["idml"])).lower()); kw = words(text_norm(bodies[k]).lower())
            if sec["kind"] == "glossary":
                kw = [w for w in kw if w != "reference"]   # print shows only "Ch N"
            sm = difflib.SequenceMatcher(None, kw, pw, autojunk=False)
            # share of the Kindle words found in order in the print text
            row["wordsInPrintOrder"] = round(sum(b.size for b in sm.get_matching_blocks()) / max(1, len(kw)), 4)
            row["kindleWordsNotInPrint"] = [" ".join(kw[i1:i2]) for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag in ("replace", "delete") and i2 - i1 <= 12][:25]
    full = "\n".join(bodies[s["key"]] for s in SECTIONS)
    report["checks"] = {"registered_mark_on_title": len(re.findall(MARKS, full)), "isbn_lines": len(re.findall(r"97[89]-\d|ISBN", full)),
                        "volume_line": VOLUME in html.unescape(full), "images": full.count("<img"), "figure_files": len(figs),
                        "internal_links": len(re.findall(r'href="[a-z0-9]+\.xhtml#', full)), "nav_entries": len(nav) + sum(len(n[3]) for n in nav)}

    print(json.dumps({"checks": report["checks"], "problems": report["problems"][:40],
                      "sections": [{k: v for k, v in r.items() if k != "kindleWordsNotInPrint"} for r in report["sections"]]}, ensure_ascii=False, indent=1))
    for r in report["sections"]:
        if r.get("kindleWordsNotInPrint"):
            print(r["key"], "differs from print:", r["kindleWordsNotInPrint"][:12])
    if not write:
        return

    # ---------- EPUB ----------
    os.makedirs(OUT, exist_ok=True)
    epub = os.path.join(OUT, STEM + ".epub")
    for f in (epub, os.path.join(OUT, STEM + ".html")):
        if os.path.exists(f):
            bk = os.path.join(OUT, "ARCHIVE", NOW.strftime("%Y%m%d_%H%M")); os.makedirs(bk, exist_ok=True); shutil.move(f, os.path.join(bk, os.path.basename(f)))
    bid = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, KC["uuidSeed"]))
    def xhtml(k, t):
        et = EPUB_TYPE.get(k, "chapter")
        return (f'<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="en-US" xml:lang="en-US">\n'
                f'<head><meta charset="utf-8"/><title>{html.escape(t)}</title><link rel="stylesheet" type="text/css" href="style.css"/></head>\n'
                f'<body><section epub:type="{et}" id="sec-{k}">\n{bodies[k]}\n</section></body>\n</html>\n')
    titles = {n[0]: n[2] for n in nav}; titles["title"] = TITLE
    navli = []
    for k, i, t, subs in nav:
        inner = "".join(f'<li><a href="{k2}.xhtml#{i2}">{html.escape(t2)}</a></li>' for k2, i2, t2 in subs)
        navli.append(f'<li><a href="{k}.xhtml#{i}">{html.escape(t)}</a>' + (f"<ol>{inner}</ol>" if inner else "") + "</li>")
    first_ch = next(k for k, i, t, s in nav if k == START_SECTION)
    navx = ('<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="en-US">\n'
            '<head><meta charset="utf-8"/><title>Contents</title></head><body>\n<nav epub:type="toc" id="toc"><h1>Contents</h1><ol>' + "".join(navli) + "</ol></nav>\n"
            f'<nav epub:type="landmarks" hidden=""><ol><li><a epub:type="toc" href="contents.xhtml#contents">Contents</a></li>'
            f'<li><a epub:type="bodymatter" href="{first_ch}.xhtml">Start</a></li></ol></nav>\n</body></html>\n')
    pts, n = [], 0
    for k, i, t, subs in nav:
        n += 1; sub = ""
        for k2, i2, t2 in subs:
            n += 1; sub += f'<navPoint id="np{n}" playOrder="{n}"><navLabel><text>{html.escape(t2)}</text></navLabel><content src="{k2}.xhtml#{i2}"/></navPoint>'
        pts.append(f'<navPoint id="np{n - len(subs)}" playOrder="{n - len(subs)}"><navLabel><text>{html.escape(t)}</text></navLabel><content src="{k}.xhtml#{i}"/>{sub}</navPoint>')
    ncx = (f'<?xml version="1.0" encoding="utf-8"?>\n<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1"><head><meta name="dtb:uid" content="{bid}"/></head>'
           f'<docTitle><text>{html.escape(TITLE)}</text></docTitle><navMap>' + "".join(pts) + "</navMap></ncx>\n")
    items, spine = [], []
    for s in SECTIONS:
        items.append(f'<item id="x-{s["key"]}" href="{s["key"]}.xhtml" media-type="application/xhtml+xml"/>'); spine.append(f'<itemref idref="x-{s["key"]}"/>')
    for i, f in enumerate(sorted(figs)):
        items.append(f'<item id="img{i}" href="figures/{f}" media-type="image/{"png" if f.lower().endswith(".png") else "jpeg"}"/>')
    opf = (f'<?xml version="1.0" encoding="utf-8"?>\n<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid" xml:lang="en-US">\n'
           f'<metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="bookid">{bid}</dc:identifier><dc:title>{html.escape(TITLE)}</dc:title>'
           f'<dc:creator>{AUTHOR_X}</dc:creator><dc:publisher>{html.escape(PUBLISHER)}</dc:publisher><dc:language>en-US</dc:language>'
           f'<dc:description>{html.escape(SUBTITLE + " " + VOLUME)}</dc:description><meta property="dcterms:modified">{datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}</meta></metadata>\n'
           '<manifest><item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/><item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>'
           '<item id="css" href="style.css" media-type="text/css"/>' + "".join(items) + '</manifest>\n<spine toc="ncx">' + "".join(spine) + "</spine>\n"
           '<guide><reference type="toc" title="Contents" href="contents.xhtml#contents"/></guide>\n</package>\n')
    with zipfile.ZipFile(epub, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", '<?xml version="1.0"?>\n<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles>'
                   '<rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>\n', compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/content.opf", opf, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/nav.xhtml", navx, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/toc.ncx", ncx, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/style.css", CSS, compress_type=zipfile.ZIP_DEFLATED)
        for s in SECTIONS:
            z.writestr(f'OEBPS/{s["key"]}.xhtml', xhtml(s["key"], titles.get(s["key"], s["key"])), compress_type=zipfile.ZIP_DEFLATED)
        for f, p in sorted(figs.items()):
            z.write(p, f"OEBPS/figures/{f}", compress_type=zipfile.ZIP_DEFLATED)
    # single-file HTML proof (links rewritten back to #id)
    one = "\n".join(f'<section id="sec-{s["key"]}">' + re.sub(r'href="[a-z0-9]+\.xhtml#', 'href="#', bodies[s["key"]]) + "</section>" for s in SECTIONS)
    open(os.path.join(OUT, STEM + ".html"), "w", encoding="utf-8").write(
        f'<!DOCTYPE html>\n<html lang="en-US"><head><meta charset="utf-8"/><title>{html.escape(TITLE)}</title><style>{CSS}</style></head><body>\n{one}\n</body></html>\n')
    if os.path.isdir(os.path.join(OUT, "figures")):
        shutil.rmtree(os.path.join(OUT, "figures"))
    os.makedirs(os.path.join(OUT, "figures"))
    for f, p in figs.items():
        shutil.copy2(p, os.path.join(OUT, "figures", f))
    report["epub"] = {"path": epub, "bytes": os.path.getsize(epub), "sha256": hashlib.sha256(open(epub, "rb").read()).hexdigest()}
    json.dump(report, open(os.path.join(OUT, STEM + "_BuildReport.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("written", epub, report["epub"]["bytes"])


if __name__ == "__main__":
    main(ARGS.write)
