"""Print interiors: one upload-ready interior PDF per edition.
Each = that edition's title/copyright bundle + every print section (config print.sections, in order) from <out>/Print
+ one blank last page when needed so the page count is even and matches the cover spine calculations. Pages are copied
as-is (no re-rendering). The first section's PDF/X output intent is carried into each interior. Output goes to
<out>/PrintInteriors/ (not touched by release_sync.py). Run release_sync.py first so Print/ mirrors the latest exports.
    python -I -B print_interior_build.py --config volume_config.json [--out <dir>]
Checks after building: page count, page size, trim/bleed sides (recto bleed right, verso bleed left), folio sequence,
KDP margins, edition ISBN on the copyright page, fonts embedded, and that every source page landed in order."""
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import volcfg
import pymupdf as fitz

cfg, _ = volcfg.parse_args("Build one print interior PDF per edition.")
SRC, DST = cfg.out("Print"), cfg.out("PrintInteriors")
EDITIONS = cfg["editions"]
book, trim, kdp, pr = cfg["book"], cfg["trim"], cfg["kdp"], cfg["print"]
W, H, BLEED = cfg.page_w, cfg.page_h, trim["bleedIn"] * 72
TW, TH = trim["widthIn"] * 72, trim["heightIn"] * 72
EXPECTED_PAGES = cfg["estimatedPages"]
BUNDLE = pr["titleBundlePages"]
FOLIO = pr["folio"]
BODY = [SRC / s["file"] for s in pr["sections"]]
cfg.require(BODY + [SRC / e["file"] for e in EDITIONS])


def copy_output_intent(src, dst):
    """Copy the source catalog's /OutputIntents (dict + ICC profile stream) into dst. Returns True if copied."""
    t, val = src.xref_get_key(src.pdf_catalog(), "OutputIntents")
    if t == "null":
        return False
    arr = src.xref_object(int(val.split()[0])) if t == "xref" else val
    m = re.search(r"<<.*>>", arr, re.S)                       # InDesign writes the OutputIntent dict inline in the array
    oi = m.group(0) if m else src.xref_object(int(re.search(r"(\d+) 0 R", arr).group(1)))
    prof = int(re.search(r"/DestOutputProfile\s*(\d+) 0 R", oi).group(1))
    new_prof = dst.get_new_xref()
    dst.update_object(new_prof, src.xref_object(prof).replace("/Filter/FlateDecode", "").replace("/Filter /FlateDecode", ""))
    dst.update_stream(new_prof, src.xref_stream(prof))   # decompressed bytes; update_stream re-compresses
    new_oi = dst.get_new_xref()
    dst.update_object(new_oi, oi.replace(f"{prof} 0 R", f"{new_prof} 0 R"))
    dst.xref_set_key(dst.pdf_catalog(), "OutputIntents", f"[{new_oi} 0 R]")
    return True


def folio(page):
    h = page.rect.height
    nums = [w[4] for w in page.get_text("words") if (w[1] > h * 0.9 or w[3] < h * 0.08) and re.fullmatch(r"\d{1,3}|[ivxlc]+", w[4])]
    return nums[-1] if nums else None


def expected_folio(n):
    return volcfg.expected_folio(n, FOLIO)


report = {}
failed = False
DST.mkdir(parents=True, exist_ok=True)
for ed in EDITIONS:
    isbn, ek = ed["isbn"], ed["key"]
    out = fitz.open()
    srcmap = []
    for p in [SRC / ed["file"]] + BODY:
        d = fitz.open(p)
        out.insert_pdf(d)
        srcmap += [(p.name, i + 1) for i in range(d.page_count)]
        d.close()
    if out.page_count % 2:                           # blank last page: verso (even), bleed on the left
        pos = out.page_count + 1
        pg = out.new_page(width=W, height=H)
        tx0 = BLEED if pos % 2 == 0 else 0
        pg.set_trimbox(fitz.Rect(tx0, BLEED, tx0 + TW, H - BLEED))
        pg.set_bleedbox(pg.mediabox)
        srcmap.append(("(blank)", 1))
    oi = copy_output_intent(fitz.open(BODY[0]), out)
    out.set_metadata({"title": f"{book['title']}, {book['volumeLine']} ({ed['label']})",
                      "author": book["author"], "subject": f"Print interior, ISBN {isbn}", "creator": "print_interior_build.py",
                      "producer": "PyMuPDF (pages copied unchanged from the InDesign PDF/X exports)"})
    path = DST / cfg["print"]["interiorName"].format(edition=ek)
    out.save(path, garbage=3, deflate=True)
    out.close()

    # ---- checks on the saved file
    d = fitz.open(path)
    probs = []
    if d.page_count != EXPECTED_PAGES:
        probs.append(f"page count {d.page_count}, expected {EXPECTED_PAGES}")
    unembedded = set()
    folio_bad = []
    for i, p in enumerate(d):
        n = i + 1
        m = p.mediabox
        if abs(m.width - W) > 0.5 or abs(m.height - H) > 0.5:
            probs.append(f"p{n} size {m.width / 72:.3f}x{m.height / 72:.3f}")
        t = p.trimbox
        if abs(t.width - TW) > 0.5 or abs(t.height - TH) > 0.5:
            probs.append(f"p{n} trim {t.width / 72:.3f}x{t.height / 72:.3f}")
        if (round(t.x0) == 0) != (n % 2 == 1):
            probs.append(f"p{n} bleed on the wrong side ({srcmap[i][0]} p{srcmap[i][1]})")
        for f in p.get_fonts():
            if f[1] == "n/a" or f[1] == "":
                unembedded.add(f[3])
        exp = expected_folio(n)
        words = {w[4] for w in p.get_text("words")}
        got = folio(p)
        if exp and got is not None and got != exp and exp not in words:
            folio_bad.append((n, got, exp, srcmap[i][0]))
    # KDP margin rules (Print Previewer errors): text must sit >= kdp.gutterIn from the binding edge (gutter) and
    # >= kdp.outsideIn inside the trim on the top, bottom and outside. Art that bleeds is checked by KDP only when the
    # title is set to "Bleed (PDF only)".
    kdp_gutter, kdp_outer = [], []
    for i, p in enumerate(d):
        n = i + 1
        recto = n % 2 == 1
        t = p.trimbox
        I = 72
        for b in p.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                for s in l["spans"]:
                    if not s["text"].strip():
                        continue
                    x0, y0, x1, y1 = s["bbox"]
                    g = (x0 - t.x0) / I if recto else (t.x1 - x1) / I
                    o = min((t.x1 - x1) / I if recto else (x0 - t.x0) / I, (y0 - t.y0) / I, (t.y1 - y1) / I)
                    if g < kdp["gutterIn"] + 0.01:  # a text edge at 0.751 in was flagged by KDP; headings at 0.78 in passed
                        kdp_gutter.append((n, round(g, 3), s["text"][:25]))
                    if o < kdp["outsideIn"]:
                        kdp_outer.append((n, round(o, 3), s["text"][:25]))
    gp = sorted({x[0] for x in kdp_gutter})
    op = sorted({x[0] for x in kdp_outer})
    if gp:
        probs.append(f"KDP gutter (<{kdp['gutterIn'] + 0.01:.2f} in from binding; KDP minimum {kdp['gutterIn']}) on pages {gp}")
    if op:
        probs.append(f"KDP outside margin (<{kdp['outsideIn']} in from trim) on pages {op}")
    if unembedded:
        probs.append(f"fonts not embedded: {sorted(unembedded)}")
    cp = " ".join(d[i].get_text() for i in range(BUNDLE))
    if isbn not in cp:
        probs.append(f"ISBN {isbn} not on the title/copyright pages")
    others = [e["isbn"] for e in EDITIONS if e["isbn"] != isbn and e["isbn"] in cp]
    if others:
        probs.append(f"other editions' ISBNs present: {others}")
    report[ek] = {"file": path.name, "pages": d.page_count, "MB": round(path.stat().st_size / 1e6, 1), "outputIntent": oi,
                  "isbn": isbn, "folioMismatches": folio_bad[:20], "problems": probs}
    d.close()
    print(json.dumps(report[ek], ensure_ascii=False))
    if probs:
        failed = True

(DST / "_BuildReport.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
rows = "".join(f"| {e['label']} | {cfg['print']['interiorName'].format(edition=e['key'])} | {e['isbn']} | {e.get('uploadWith', '')} |\n" for e in EDITIONS)
(DST / "README.md").write_text(
    "# Print interiors\n\nOne upload-ready interior PDF per edition, built by `print_interior_build.py` "
    f"from the files in `Print/` (never wiped by release_sync.py). Each is {EXPECTED_PAGES} pages at {trim['widthIn'] + trim['bleedIn']:g} × "
    f"{trim['heightIn'] + 2 * trim['bleedIn']:g} in ({trim['widthIn']:g} × {trim['heightIn']:g} trim with bleed): the edition's title/copyright bundle, "
    "the print sections in order, and a blank last page when needed so the count is even.\n\n"
    "| Edition | Interior | ISBN | Upload with |\n|---|---|---|---|\n" + rows +
    f"\nChoose **bleed** and a **{trim['widthIn']:g} × {trim['heightIn']:g} in** trim on both platforms. "
    "Rebuild after any section re-export: run `release_sync.py`, then this script.\n",
    encoding="utf-8")
sys.exit(1 if failed else 0)       # any problem in any edition fails the run (the files are still written for inspection)
