"""Audiobook companion PDF (supplemental material for ACX and Findaway Voices): config companion.pieces, in order
(appendices, glossary, About the Author).
Pages come from the approved eBook PDFs, copied unchanged except that the eBook page numbers are removed (they would not
match anything a listener has). Text only is removed; art is untouched.
    python -I -B companion_build.py --config volume_config.json [--out <dir>]
Output: <bookRoot>/<companion.output>/<companion.outputName> (the previous one goes to an ARCHIVE folder beside it).
With --out the file goes to <out>/Audiobook/ instead and nothing is archived.
Then run release_sync.py to copy it to <releaseRoot>/Audiobook."""
import datetime
import pathlib
import re
import shutil
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import volcfg
import pymupdf as fitz

cfg, _ = volcfg.parse_args("Build the audiobook companion PDF.")
co = cfg.need("companion")
OUT = (cfg.out("Audiobook") if cfg.redirected else cfg.book(co["output"])) / co["outputName"]
PIECES = [(p["title"], cfg.book(p["source"])) for p in co["pieces"]]
cfg.require([p for _, p in PIECES])

out = fitz.open()
toc, removed = [], 0
for title, pdf in PIECES:
    src = fitz.open(pdf)
    toc.append([1, title, out.page_count + 1])
    out.insert_pdf(src)
    src.close()
for p in out:
    h = p.rect.height
    for w in p.get_text("words"):                    # page-number digits in the footer band
        if w[1] > h * 0.93 and re.fullmatch(r"\d{1,3}", w[4]):
            p.add_redact_annot(fitz.Rect(w[:4]) + (-0.5, -0.5, 0.5, 0.5), fill=False)
            removed += 1
    p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_NONE)
out.set_toc(toc)
book = cfg["book"]
out.set_metadata({"title": f"{book['title']}, {book['volumeLine']}: Audiobook Companion",
                  "author": book["author"], "subject": co["metaSubject"],
                  "creator": "companion_build.py", "producer": "PyMuPDF"})
out.set_language("en-US")
OUT.parent.mkdir(parents=True, exist_ok=True)
if OUT.exists() and not cfg.redirected:
    (OUT.parent / "ARCHIVE").mkdir(exist_ok=True)
    shutil.copy2(OUT, OUT.parent / "ARCHIVE" / f"{OUT.stem}_{datetime.datetime.fromtimestamp(OUT.stat().st_mtime):%Y%m%d_%H%M}.pdf")
tmp = OUT.with_suffix(".tmp.pdf")
out.save(tmp, garbage=3, deflate=True)
out.close()
tmp.replace(OUT)

d = fitz.open(OUT)
left = [i + 1 for i, p in enumerate(d) for w in p.get_text("words") if w[1] > p.rect.height * 0.93 and re.fullmatch(r"\d{1,3}", w[4])]
rmark = [i + 1 for i, p in enumerate(d) if re.search(book["noRegisteredMarkPattern"], p.get_text())]
print(f"{OUT.name}: {d.page_count} pages, {OUT.stat().st_size / 1e6:.1f} MB; bookmarks {[(t, pg) for _, t, pg in d.get_toc()]}; "
      f"page numbers removed {removed}, left {left}; title with a registered mark: {rmark}")
