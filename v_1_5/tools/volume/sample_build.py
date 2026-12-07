"""Retail sample PDF, no watermark, for bookstores, retailers and press.
Pages, all at the trim size (bleed cut off), copied as vectors from the final print files:
  front cover, blank inside cover,
  the chosen edition's interior pages 1..(arabicStartPage - 1 + sample.lastBodyFolio): front matter through a natural
    stopping point in the first chapter (about 10%),
  About the Author spread (the page whose folio is sample.aboutFolio, then the next), back cover.
Even page counts before each spread keep left/right pages facing as in the book.
    python -I -B sample_build.py --config volume_config.json [--out <dir>]
Output: <out>/Samples/<sample.outputName>"""
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import volcfg
import pymupdf as fitz

cfg, _ = volcfg.parse_args("Build the retail sample PDF from a print interior.")
sm = cfg.need("sample")
ed = cfg.edition(sm["interiorEdition"])
INTERIOR = cfg.out("PrintInteriors") / cfg["print"]["interiorName"].format(edition=ed["key"])
COVER = cfg.out(sm["cover"]) if cfg.out(sm["cover"]).exists() else cfg.release_file(sm["cover"])
OUT = cfg.out("Samples") / sm["outputName"]
cfg.require([INTERIOR, COVER])
LAST_IDX, ABOUT_IDX = volcfg.sample_pages(cfg["print"]["folio"], sm)   # 0-based interior page indices
t = cfg["trim"]
W, H = t["widthIn"] * 72, t["heightIn"] * 72

src = fitz.open(INTERIOR)
cov = fitz.open(COVER)
B, SPINE = t["bleedIn"] * 72, sm["spineIn"] * 72
assert abs(cov[0].mediabox.width - (2 * W + SPINE + 2 * B)) < 1.5, \
    f"cover width {cov[0].mediabox.width / 72:.3f} in is not 2 x trim + spine ({sm['spineIn']} in) + 2 x bleed: check sample.spineIn"
back_r = fitz.Rect(B, B, B + W, B + H)
front_r = fitz.Rect(B + W + SPINE, B, B + W + SPINE + W, B + H)

out = fitz.open()


def add_from(doc, pno, clip):
    pg = out.new_page(width=W, height=H)
    pg.show_pdf_page(pg.rect, doc, pno, clip=clip)


add_from(cov, 0, front_r)
out.new_page(width=W, height=H)                                   # inside front cover
last = LAST_IDX + 1                                                # interior pages kept
for pno in range(0, last):
    add_from(src, pno, src[pno].trimbox)
about = ABOUT_IDX
assert re.search(rf"(^|\n){sm['aboutFolio']}(\n|$)", src[about].get_text()), f"folio {sm['aboutFolio']} is not on interior page {about + 1}"
if out.page_count % 2 == 0:                                       # the spread must open on a left (even) page number
    out.new_page(width=W, height=H)
add_from(src, about, src[about].trimbox)
add_from(src, about + 1, src[about + 1].trimbox)
add_from(cov, 0, back_r)

toc = []
for b in sm["bookmarks"]:
    pg = b["page"]
    pg = out.page_count - 2 if pg == "about" else out.page_count if pg == "last" else pg
    toc.append([1, b["title"], pg])
out.set_toc(toc)
out.set_metadata({"title": f"{cfg['book']['title']}, {cfg['book']['volumeLine']} (Sample)",
                  "author": cfg["book"]["author"], "subject": sm["metaSubject"],
                  "creator": "sample_build.py", "producer": "PyMuPDF"})
OUT.parent.mkdir(parents=True, exist_ok=True)
out.save(OUT, garbage=3, deflate=True)

# checks
d = fitz.open(OUT)
txt = [p.get_text() for p in d]
kept = txt[last + 1]                                             # last kept body page (the cover and inside cover come first)
assert sm["stopAfterText"].lower() in kept.lower(), "last body page is not the stopping point"
assert sm["nextHeading"].upper() not in kept.upper(), "sample runs past the stopping point"
assert sm["nextHeading"].upper() in src[last].get_text().upper(), "the page after the stop does not carry the next heading"
assert str(sm["aboutFolio"]) in txt[-3] and str(sm["aboutFolio"] + 1) in txt[-2] and (d.page_count - 2) % 2 == 0, "About the Author spread not on left/right"
water = [i + 1 for i, s in enumerate(txt) if re.search(r"sample|preview|watermark|not for resale", s, re.I)]
print(f"{OUT.name}: {d.page_count} pages, {OUT.stat().st_size / 1e6:.1f} MB; last body page = PDF p{last + 2}; "
      f"About the Author = PDF p{d.page_count - 2}-{d.page_count - 1}; pages mentioning sample/preview/watermark: {water}")
