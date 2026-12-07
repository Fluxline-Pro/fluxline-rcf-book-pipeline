"""Storefront eBook (PDF) assembly plus its download copy.
Joins the final eBook PDFs in book order (config ebook.pieces), adds one bookmark per piece (each piece's own bookmarks
nested under it), links every Contents row to its page, removes the storefront ISBN, and sets the document metadata.
Then makes the download copy with the images capped at ebook.downloadCopy.longSidePx. Re-run after any piece is re-rendered.
    python -I -B ebook_build.py --config volume_config.json [--out <dir>]
Output: <out>/eBook/<ebook.outputName> (+ _BuildReport.md and the _Download copy)"""
import datetime
import hashlib
import io
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import volcfg
import pymupdf
from PIL import Image

cfg, _ = volcfg.parse_args("Assemble the eBook PDF and its download copy.")
B = cfg.book_root
eb = cfg.need("ebook")
OUT = cfg.out("eBook") / eb["outputName"]
TOC_JSON = cfg.book(eb["tocJson"])
cfg.require([TOC_JSON] + [cfg.book(p["source"]) for p in eb["pieces"]])

TITLES = json.load(open(TOC_JSON, encoding="utf-8"))
T = {e["key"]: e for e in TITLES if e.get("key")}
PIECES = []
for p in eb["pieces"]:
    title = p["title"].replace("{toc}", T[p["key"]]["text"]) if "{toc}" in p["title"] else p["title"]
    PIECES.append((p["key"], title, cfg.book(p["source"]), p.get("tocLabel")))
PAGES = {}

out = pymupdf.open()
toc, start, rows = [], {}, []
for key, title, pdf, _lbl in PIECES:
    src = pymupdf.open(pdf)
    s = out.page_count
    out.insert_pdf(src)
    start[key] = s
    toc.append([1, title, s + 1])
    own = src.get_toc()
    # nest the piece's own bookmarks; drop a top entry that just repeats the piece title
    if own and own[0][0] == 1 and len([x for x in own if x[0] == 1]) == 1:
        own = own[1:]
    for lvl, t, pg in own:
        if pg >= 1:
            toc.append([min(lvl + 1, 3) if lvl >= 1 else 2, t, s + pg])
    PAGES[key] = src.page_count
    rows.append((key, title, pdf.name, src.page_count, s + 1, hashlib.sha256(pdf.read_bytes()).hexdigest()[:12]))
    src.close()
# levels must not jump by more than one
fixed, prev = [], 0
for lvl, t, pg in toc:
    lvl = min(lvl, prev + 1)
    fixed.append([lvl, t, pg])
    prev = lvl
out.set_toc(fixed)

# link the Contents rows: search each row's text on the Contents page
links = 0
linked = set()
tp0 = start["toc"]
toc_pages = range(tp0, tp0 + PAGES["toc"])             # every page of the Contents piece
for e in TITLES:
    key = e.get("key")
    if not key or key not in start:
        continue
    for pi in toc_pages:
        page = out[pi]
        hits = page.search_for(e["text"])
        if not hits and len(e["text"]) > 30:
            hits = page.search_for(e["text"][:30])
        if hits:
            r = hits[0]
            row = pymupdf.Rect(page.rect.x0 + 60, r.y0 - 2, page.rect.x1 - 60, r.y1 + 2)
            page.insert_link({"kind": pymupdf.LINK_GOTO, "from": row, "page": start[key], "to": pymupdf.Point(0, 0)})
            links += 1
            linked.add(key)
            break
# Labels set in spaced capitals (pieces with tocLabel, e.g. "LESSON1") are matched by their joined words
for key, _t, _p, label in PIECES:
    if not label:
        continue
    done = False
    for pi in toc_pages:
        lines = {}
        for w in out[pi].get_text("words"):
            lines.setdefault((w[5], w[6]), []).append(w)
        for ln in lines.values():
            if "".join(x[4] for x in ln).upper().startswith(label.upper()):
                r = pymupdf.Rect(ln[0][:4])
                for x in ln:
                    r.include_rect(pymupdf.Rect(x[:4]))
                pg = out[pi]
                pg.insert_link({"kind": pymupdf.LINK_GOTO, "from": pymupdf.Rect(pg.rect.x0 + 60, r.y0 - 2, pg.rect.x1 - 60, r.y1 + 2),
                                "page": start[key], "to": pymupdf.Point(0, 0)})
                links += 1
                linked.add(key)
                done = True
                break
        if done:
            break
unlinked = sorted({e["key"] for e in TITLES if e.get("key") in start} - linked)
if unlinked:
    raise SystemExit(f"Contents rows not linked (no match on the Contents page(s)): {unlinked}")
# Storefront PDFs carry no ISBN. Remove just the "· ISBN …" words from the configured copyright page; the line is
# left-aligned, so the rest stays where it was. Text only; background art untouched.
isbn_removed = 0
rem = eb.get("storefrontIsbnRemoval")
if rem:
    cp = out[start[rem["piece"]] + rem["pageInPiece"] - 1]
    ws = cp.get_text("words")
    for i, w in enumerate(ws):
        if w[4] == "ISBN" and i + 1 < len(ws) and re.fullmatch(r"97[89][-\d]+", ws[i + 1][4]):
            r = pymupdf.Rect(w[:4]) | pymupdf.Rect(ws[i + 1][:4])
            if i > 0 and ws[i - 1][4] == "·":
                r |= pymupdf.Rect(ws[i - 1][:4])
            cp.add_redact_annot(r + (-0.5, -0.5, 0.5, 0.5), fill=False)
            isbn_removed += 1
    cp.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    assert isbn_removed == 1 and "ISBN" not in cp.get_text(), "storefront ISBN removal failed"
out.set_metadata({"title": eb["metaTitle"], "author": cfg["book"]["author"], "subject": eb["metaSubject"],
                  "keywords": eb["metaKeywords"], "creator": eb["metaCreator"], "producer": "PyMuPDF"})
out.set_language("en-US")
OUT.parent.mkdir(parents=True, exist_ok=True)
tmp = OUT.with_suffix(".tmp.pdf")
out.save(tmp, garbage=3, deflate=True)
out.close()
tmp.replace(OUT)
d = pymupdf.open(OUT)
sha = hashlib.sha256(OUT.read_bytes()).hexdigest()
rep = [f"# eBook build ({datetime.datetime.now():%Y-%m-%d %H:%M})", "",
       f"`{OUT.name}`: **{d.page_count} pages**, {OUT.stat().st_size / 1e6:.0f} MB, {len(d.get_toc())} bookmarks, {links} linked TOC rows. SHA-256 `{sha}`.", "",
       "| Piece | Source PDF | Pages | Starts at PDF page | Source SHA-256 (12) |", "|---|---|---|---|---|"]
rep += [f"| {t} | `{n}` | {c} | {s} | {h} |" for k, t, n, c, s, h in rows]
rep += ["", "Re-run after any piece is re-rendered."]
(OUT.parent / f"{OUT.stem}_BuildReport.md").write_text("\n".join(rep) + "\n", encoding="utf-8")
print("\n".join(rep[:3]))

# ---- Storefront download copy: images capped at ~200 ppi so the file downloads easily but prints at home like the master.
# Each oversized image is resized in place (same object number, so pattern fills and masks that point to it keep working;
# MuPDF's rewrite_images dropped pattern fills). Any image is at most page-sized, so fitting it inside the cap keeps it at
# about 200 ppi or more wherever it's placed. Opaque images become JPEG; transparency masks stay lossless. Text, vectors,
# links and bookmarks are untouched.
dc = eb["downloadCopy"]
DL = OUT.with_name(OUT.stem + dc.get("suffix", "_Download") + ".pdf")
LONG, Q = dc["longSidePx"], dc.get("jpegQuality", 90)
d = pymupdf.open(OUT)
done = 0


def put(xref, data, cs, filt):
    """Overwrite an image object's pixels in place (same object number, so every reference keeps working)."""
    d.update_stream(xref, data, compress=False)
    for k in ("DecodeParms", "Decode", "Intent"):
        d.xref_set_key(xref, k, "null")
    d.xref_set_key(xref, "Filter", filt)
    d.xref_set_key(xref, "ColorSpace", cs)
    d.xref_set_key(xref, "BitsPerComponent", "8")


masks = {int(v.split()[0]) for x in range(1, d.xref_length()) if d.xref_is_image(x)
         for t, v in [d.xref_get_key(x, "SMask")] if t == "xref"}
for x in sorted({im[0] for p in d for im in p.get_images(full=True)} - masks):
    w, h = int(d.xref_get_key(x, "Width")[1]), int(d.xref_get_key(x, "Height")[1])
    s = min(1.0, LONG / max(w, h))
    flate = "FlateDecode" in d.xref_get_key(x, "Filter")[1]
    if s >= 1.0 and not flate:
        continue                                   # already small JPEG
    pix = pymupdf.Pixmap(d, x)
    if pix.alpha:
        pix = pymupdf.Pixmap(pix, 0)
    if not pix.colorspace or pix.colorspace.n not in (1, 3):
        pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
    img = Image.frombytes("L" if pix.n == 1 else "RGB", (pix.width, pix.height), pix.samples)
    nw, nh = max(1, round(w * s)), max(1, round(h * s))
    if s < 1.0:
        img = img.resize((nw, nh), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=Q, optimize=True)
    put(x, buf.getvalue(), "/DeviceGray" if img.mode == "L" else "/DeviceRGB", "/DCTDecode")
    d.xref_set_key(x, "Width", str(nw))
    d.xref_set_key(x, "Height", str(nh))
    t, v = d.xref_get_key(x, "SMask")             # transparency mask: same size, lossless grey
    if t == "xref":
        mx = int(v.split()[0])
        mp = pymupdf.Pixmap(d, mx)
        m = Image.frombytes("L", (mp.width, mp.height), mp.samples if mp.n == 1 else pymupdf.Pixmap(pymupdf.csGRAY, mp).samples)
        if m.size != (nw, nh):
            m = m.resize((nw, nh), Image.LANCZOS)
        d.update_stream(mx, m.tobytes(), compress=True)
        for k in ("DecodeParms", "Decode", "Matte"):
            d.xref_set_key(mx, k, "null")
        d.xref_set_key(mx, "ColorSpace", "/DeviceGray")
        d.xref_set_key(mx, "BitsPerComponent", "8")
        d.xref_set_key(mx, "Width", str(nw))
        d.xref_set_key(mx, "Height", str(nh))
    done += 1
d.save(DL, garbage=3, deflate=True)
d.close()
print(f"Download copy: {DL.name}, {DL.stat().st_size / 1e6:.1f} MB ({done} images resized/recompressed)")
