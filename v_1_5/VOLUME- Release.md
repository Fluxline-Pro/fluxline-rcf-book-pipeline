# VOLUME — Release (v1.5)

Replaces, for each volume, v1.3.0 PHASE 3 book mode, PHASE 3W W4–W5, PHASE 4 Part B (with B0), PHASE 6.5 (chapter and book mode), PHASE 6.9 book mode and PHASE 7 (per chapter). A book is released one **volume** at a time, in every format. Started in chat ("assemble Volume <N>").

**Release folder:** `<RELEASE_ROOT>` = `<BOOK_ROOT>/_BookPublication/<VOLUME>_RELEASE/`, with `_build/` (the volume's `volume_config.json`), `Print/`, `PrintInteriors/`, `Kindle/`, `eBook/`, `Samples/`, `Covers/` (+ `Covers/Print/`), `Audiobook/` (+ `Audiobook/Done/`) and `QA/`. The scripts are generic and shared by every volume (`v_1_5/tools/volume/`, installed once in `<BOOK_ROOT>/_BookPublication/_VolumeTools/`). A new volume only writes its own `<RELEASE_ROOT>/_build/volume_config.json` (copy `volume_config.example.json`): section lists, editions and ISBNs, title and author, `estimatedPages`, the sample's stopping point, the audio done list.

## 1. Entry

- Claude reads `MY_PIPELINE.md` and builds only the editions it lists: print off drops the interiors, print covers and sample; eBook PDF off drops the storefront PDF and download copy; Kindle off drops the Kindle EPUB from what ships; EPUB off drops the retail EPUB; audiobook `none` drops the companion PDF and §6. The checklist (§5) records each as `skipped (author setting)`.
- **Front matter, Parts and back matter** use the same four steps, trimmed: no research review or source check unless the text makes Tier 1 claims (Step 2 §4); Kindle and narration only where the section is in that format.
- **Kindle off, EPUB on:** the retail EPUB is built from the Kindle EPUB, so Claude still runs `kindle_build.py` as an intermediate. That Kindle EPUB is not shipped, uploaded or listed on the checklist as an edition.
- **AI-use level.** At `checks only`, Claude lists the edits for <AUTHOR>, makes no DOCX change, writes no Kindle files or narration script, builds no editions, and runs only the checks. At `by hand`, Claude acts only when asked.
- **AI note.** With `AI note in the book: yes`, Claude drafts a short AI-use note for the copyright or front matter (what AI helped with, and that <AUTHOR> approved every change). It checks that the note is in the copyright or front matter of every edition (Step 4 adds it when that section is finalised). <AUTHOR> approves the wording first; nothing is added without that.
- Every section in the volume is **Final** (Step 4): chapters, Parts and Lessons, front matter (title and copyright bundles, one per print edition; acknowledgments; contents; introduction; prologue) and back matter (interlude, appendices, the volume glossary, About the Author).
- **Cross-chapter consistency check** (v1.3.0 PHASE 0.9 Mode D, reduced): conflicts *between* chapters only. A final-locked chapter is never reopened for one. It goes to the next-edition log, unless it's a major error (Step 4 §6).

## 2. Builds (each with its own checks)

| Build | Script | Output | Checks |
|---|---|---|---|
| Release mirror | `release_sync.py` | `Print/` (every section's print PDF in book order), copies of the covers, cover notes, recording plan and companion PDF | sources exist; an index in `README.md` |
| Print interiors (one per print edition) | `print_interior_build.py` | `PrintInteriors/<Book>_Volume<N>_Interior_<Edition>.pdf` | an even page count (a blank last page if needed); every page at trim + bleed; bleed on each page's outside edge; folios continuous; TOC page numbers match; only that edition's ISBN; fonts embedded; **KDP margins**; reference numbering 1..N in every chapter |
| Kindle EPUB | `kindle_build.py --write` | `Kindle/<Book>_Volume<N>_Kindle.epub` | every section matches its final text; links and ids resolve; well-formed XML; no ISBN; no cover inside |
| Retail EPUB | `retail_epub_build.py` | `eBook/<Book>_Volume<N>_<Retailer>.epub` | the eBook ISBN in the package and on the copyright page; the cover inside (≤ 4 MP); structure checks (the retailer runs EPUBCheck on upload) |
| Storefront eBook PDF + download copy | `ebook_build.py` | `eBook/<Book>_Volume<N>_eBook.pdf` and `_Download.pdf` | no ISBN (storefront PDFs carry none); TOC rows linked; the download copy's images capped at 1700 px on the long side, done in place so pattern fills survive; every page visually equal to the master |
| Retail sample | `sample_build.py` | `Samples/<Book>_Volume<N>_Sample.pdf` | front matter through a natural stopping point in the first chapter (about 10%), then the About the Author spread; trimmed pages; no watermark |
| Audiobook companion PDF | `companion_build.py` | `Audiobook/<Book>_Volume<N>_Audiobook_CompanionPDF.pdf` | appendices, glossary, About the Author, in that order; eBook page numbers removed; bookmarks |

Every script is run as `python -I -B <script>.py --config <RELEASE_ROOT>/_build/volume_config.json [--out <dir>]`; `--out` sends the outputs elsewhere for a trial run. Run order and details: `v_1_5/tools/volume/README.md`. After any section is re-exported, run `release_sync.py`, then the affected builds. **Kindle Previewer** is run once, by <AUTHOR>, on the volume EPUB.

## 3. Covers

Five files per volume: retail softcover color, retail softcover B&W and hardcover from the full-distribution printer, plus softcover color and B&W from KDP. Platform spines differ, so each needs its own file. Also needed: the eBook front cover (≥ 1,400 px on the short side, RGB), the Kindle cover (the print front, ≥ 625 × 1,000 px; 1,600 × 2,560 ideal) and the square audiobook cover (2,400–3,000 px).

Claude works out the dimensions from the interior page count (`Covers/<Volume>_CoverDimensions.md`) and checks each exported PDF:
- page size = back + spine + front + 0.125 in bleed on all sides (hardcover: the template's wrap);
- the spine matches that platform's formula for the paper chosen;
- spine text clears each spine edge;
- **barcodes:**
  - the full-distribution printer's covers carry a vector EAN-13 at 100% K on a white box, inside the template's safe area. Claude decodes it from the bars, checking the ISBN and check digit. The optional EAN-5 price add-on encodes the list price (`5` + price; `90000` = no price; `59999` = $99.99 or more);
  - KDP covers carry **no barcode**: leave KDP's box clear, and KDP prints its own.

**One ISBN, one list price** on every platform. A price change means re-exporting that cover's barcode.

Marketing images: the front and back panels at trim, high-res (300 dpi) and low-res (800 px), saved in `Covers/`.

## 4. Platform settings (lessons from the first volume)

- **KDP:** set Bleed Settings to **"Bleed (PDF only)"** whenever any art touches the page edge. "No bleed" turns every bleeding image into an "outside the margins" error.
- **KDP gutter** is set by page count (Step 3 §5). Reference numbers hanging into it were the first volume's only gutter errors.
- **KDP colour:** over 600 pages, colour paperbacks must be **premium colour**. Hardcovers stop at 550 pages, so a longer hardcover goes through the full-distribution printer only.
- **KDP paperbacks:** each KDP title holds one paperback. A second paperback edition (B&W next to colour) is a **separate KDP title** with its own ISBN, matching title and author; Amazon groups the editions. Leave Expanded Distribution off when the full-distribution printer serves bookstores.
- **Full-distribution printer:** choose bleed and the same trim; upload the edition's interior and cover; enter the eBook ISBN for the retail EPUB.
- Set each edition's release date to match the book's launch plan.

## 5. The volume release checklist (the one sign-off)

Claude pre-fills `<RELEASE_ROOT>/QA/<Volume>_ReleaseChecklist.md`. Each item Claude can prove from the files is ticked with its evidence; judgment items are marked 👤 for <AUTHOR>:

- [ ] Every section Final (a list with each section's `finalLock` date)
- [ ] Format check PASS (or reading comparison with no open HOLD) for every section; cross-chapter check done
- [ ] Every build above ran clean (each build report linked)
- [ ] Covers: dimensions, spine and barcodes verified for every file 👤 (proofs)
- [ ] ISBNs: one per print edition, plus the retail eBook; metadata (title, subtitle, page count, trim, binding, list price) matches the ISBN agency record 👤
- [ ] Kindle Previewer pass on the volume EPUB 👤
- [ ] B&W interior reviewed for colour turning to grey 👤
- [ ] Uploads done; proofs ordered; proofs approved 👤
- [ ] Release dates set to match the launch plan 👤

<AUTHOR> signs the last line (`Signed: <initials> <YYYY-MM-DD>`). A copy goes to `_FinalizedReleases/<Volume>_ReleaseChecklist.md`, and each section in the volume is recorded as **Published** (`_Pipeline/STATUS.md`, plus a `Published/` copy of its final files). Working drafts move to the archive.

## 6. Audiobook (never a gate)

- Each chapter's narration script exists from Step 4. <AUTHOR> records in any order: one file per chapter, or two when it would run past 120 minutes.
- The front matter, the Part and Lesson openers, About the Author (ending with the companion-PDF pointer) and the opening and closing credits are recorded as their own files. The glossary and appendices are **not narrated**: they ship in the companion PDF.
- **Export spec:** mono, 44.1 kHz, MP3 CBR 256 kbps, RMS about −20 dB (ACX: −23 to −18), Hard Limiter at −3.5 dB (peaks ≤ −3 dB), noise floor ≤ −60 dB, 0.5–1 s of room tone at the head and 1–5 s at the tail, 120 minutes at most.
- **On each export, the audio check runs:** the ACX numbers (`acx_check.py`) and a comparison with the script (`script_check.py`, faster-whisper). Its findings come with timestamps and need a listen, because Whisper can invent repeats in pauses.
- **Passed files** are listed in the config (`release.audioDone`) and mirrored to `Audiobook/Done/`. `Audiobook/TODO.md` is <AUTHOR>'s recording list (never overwritten).
- **When every file has passed:** the final track list and upload names, a 1–5 minute retail sample, a last check of the whole set, then the upload to ACX (non-exclusive) and Findaway Voices, with the companion PDF and the square cover.
