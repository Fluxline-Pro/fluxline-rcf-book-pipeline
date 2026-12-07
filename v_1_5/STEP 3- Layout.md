# STEP 3 — Layout (v1.5)

Replaces v1.3.0 PHASE 3 A0 (figure prompts), PHASE 3.5B (eBook pass and print IDMLs), PHASE 3.5 design QA, the PHASE 3W layout and sync, PHASE 4 Part 0P (print QA) and congruency pass 1. PHASE 3.5A (tagged-text import) is retired; v1.3.0 keeps it if it's ever needed. Started in chat ("build the eBook", "build print"). Needs a current hash of record: `MANUSCRIPT_LOCKED.md`, or after the final lock `MANUSCRIPT_SYNCED.md` (Step 2 §5).

## 1. Figures

Claude writes `Figures/<ChapterName>_FigurePrompts.md` as in v1.3.0 PHASE 3 A0, unchanged: a checklist of what to make in RGB and CMYK, a prompt for each figure (with a no-text fallback) and figure suggestions. An out-of-date figure gets an updated prompt.

<AUTHOR> makes each figure (Gemini, Firefly or Copilot Create), finishes it in Photoshop, and saves:
- the RGB master to `Figures/RGB/` (PNG for illustrations, JPG for photos);
- the CMYK TIFF to `Figures/CMYK/`.

The FigureRegistry records the tool. Figure checks look at labels, text in the image, watermarks and garbled text. **Background colour is not a check item.**

## 2. eBook pass

Claude builds the chapter's eBook page, `<EBOOK_DSM_ROOT>/Chapter<N>_eBook.dc.html`, from the locked DOCX, paginates it to 8.5 × 11 and prints a review PDF. It does the same for the workbook exercise's eBook page. This is v1.3.0 PHASE 3.5B §3 steps 1–4, unchanged:
1. the content;
2. pagination (`ebook_paginate.py`);
3. the book-level pages: the eBook contents page and the `startPage` renumbering;
4. the review PDF (`ebook_print.py`). With <AUTHOR>'s permission, the review copy is published as a private artifact.

<AUTHOR> reviews it and gives notes:
- **Layout notes** go into the eBook page.
- **Small wording edits** go into the eBook page too. Step 4 copies them to the manuscript once.
- **A change to a claim, number or citation** is a reopen (Step 2 §6).

Framework terms are styled in the eBook at their first, defining use only (house rule). Print keeps the manuscript's term bold.

## 3. Print IDMLs

When the eBook notes are in (or there are none), Claude builds the print IDMLs from the reviewed eBook. This is v1.3.0 PHASE 3.5B §4–§5, unchanged:
- the chapter, built on the last finished chapter IDML: `InDesign/<NNN>_Chapter<N>_<Title>.idml`. The print bold check (`print_bold_check.py`) must show 0 missing terms before <AUTHOR> gets it;
- the exercise, cloned from the previous exercise IDML: `Workbook/<NN>-<n>_Exercise_<L>_<N>_<Name>.idml`.

**What v1.5 changes in 3.5B §1 (the entry gate):**
- `WORKBOOK_MANUSCRIPT_READY.md` is replaced by the workbook hashes in the lock.
- "Request it with `RERUN_P3.5B.md` / `idml`" is replaced by <AUTHOR> saying "build print" once the eBook is reviewed.
- Everything else in §1 stands: the lock is current, the figures are finished, the print sources exist, and the eBook has been reviewed first.

The design rules are v1.3.0 PHASE 3.5B §2, unchanged: one column, black and white with gold, the template's print callouts, CMYK TIFFs for print only, no widows or orphans, and every chapter starting on a right-hand page.

<AUTHOR> opens each IDML in InDesign, re-applies fonts where needed, finishes the layout and passes it off. **<AUTHOR> is the final print authority.**

**Print wording edits are valid, and they sync outward.** A wording change <AUTHOR> makes in the print layout is carried into the eBook before the eBook's final export. It is a TODO item if <AUTHOR> makes it, or Claude makes it in the eBook page. Step 4 copies the manuscript from the eBook, so this is how a print edit reaches the manuscript, the Kindle and the narration. The format check (§5) compares print and eBook in both directions, so a print-only paragraph can't slip through.

**Keep the InDesign book file complete.** If a section is missing from the INDB, every later section's page numbers shift. The format check compares each section's first page number with the previous section's last.

## 4. Exports

| PDF | Save as |
|---|---|
| eBook (8.5 × 11) | `eBook/<ChapterName>_eBook.pdf` |
| Print (7 × 10 with 0.125 in bleed on the top, bottom and outside; no printer's marks) | `InDesign/<NNN>_Chapter<N>_<Title>.pdf` |
| Workbook eBook / print | the workbook profile's location and names (unchanged from v1.3.0 PHASE 3W) |
| Front matter, Parts, back matter | the same pattern in each section's `eBook/` and `InDesign/` folders |

Keep one current export per section. Re-saving over the old file is fine; an older copy you want to keep goes to the archive.

## 5. The format check (one report)

It runs automatically on every PDF export (a local watcher, report-only), or when <AUTHOR> asks.

> **Until `format_check.py` exists** (MIGRATION §4 step 4), the old print-QA watcher still fires on print exports and writes `_BookGovernance/PrintQA/<Section>_PrintQA.md`. Claude runs the other parts in chat (`congruency_check.py` text passes, `print_bold_check.py`, the KDP, numbering and running-head checks) and writes the combined report by hand.

It replaces Part 0's comparison, Part 0P print QA, congruency passes 1–3 and the separate bold check, and it adds the checks the first volume needed at release. It writes `_BookGovernance/FormatCheck/<ChapterName>_FormatCheck.md` (+ `.json`) and emails only when the verdict or the open items change.

| Check | Compares or measures | Notes |
|---|---|---|
| Manuscript ↔ eBook text | the manuscript at its hash of record (Step 2 §5) against the eBook PDF, word by word | Each difference is classed as `layout edit` (copied back at Step 4), `claim/number/citation` (needs a reopen) or `eBook wrong`. Replaces Part 0's comparison. After the final lock, any difference is `eBook wrong` |
| eBook ↔ print text, both directions | the print PDF against the eBook PDF, and the eBook against the print, plus a short-line pass | Line breaks, hyphenation, running heads (letter-spaced ones too) and folios are ignored. Print wording that should reach the manuscript goes into the eBook (§3). Wording meant to stay print-only (a page reference, say) is logged in `<ChapterName>_PrintOnlyDifferences.md` |
| Exercise ↔ workbook PDFs | the exercise DOCX against the workbook eBook and print PDFs | replaces the 3W sync check |
| Print layout | widows, orphans, runts, stranded headings, stacked hyphens, doubled words, blank pages, fonts embedded, image ppi (≥ 300) and colour mode | as `print_check.py` |
| Bold terms (print) | framework terms set bold as in the manuscript | as `print_bold_check.py` |
| Page geometry | page size with bleed; bleed on the outside edge of each page; the chapter starts on a right-hand page | |
| **KDP margins** | text ≥ the KDP gutter for the volume's estimated page count, plus a 0.05 in safety margin, from the binding edge; ≥ 0.25 in inside the trim on the top, bottom and outside | The page count comes from `estimatedPages` in `<RELEASE_ROOT>/_build/volume_config.json`. Until that exists, use 700 pages (0.75 in). KDP gutter minimums: 24–150 pp 0.375 in · 151–300 0.5 · 301–500 0.625 · 501–700 0.75 · 701–828 0.875. Reference numbers that hang left are the usual offender |
| **Reference numbering** | the numbers in the References list run 1..N with no gaps or repeats, and N equals the manuscript's reference count | |
| **Running heads and folios** | one running head and one folio per page (no duplicates); page numbers continue from the previous section; colour = the template's running-head swatch | |

**Verdict:** `PASS`, or `HOLD` with the open items. **`layout edit` items never affect the verdict.** They are listed for information and are always copied back at Step 4. Only these can cause a HOLD:
- `claim/number/citation` and `eBook wrong` differences;
- print-vs-eBook differences not logged as print-only;
- layout errors;
- KDP, numbering, running-head and geometry findings. <AUTHOR> fixes an item (and re-exports) or accepts it in chat. Accepted items are recorded in `_BookGovernance/FormatCheck/<ChapterName>_Accepted.json` with the reason, and aren't raised again unless the text around them changes. Never accept a wording difference that hasn't been read.

**House exceptions accepted automatically:** workbook PART thumb tabs bleed by design, prompt-line runts and colour step buttons are expected, and figure background colour is not checked.

## 6. Optional reviews

The Copilot design review and the Copilot print-PDF review are optional evidence (`COPILOT_HANDOFFS/`). Run them if you want a second opinion. They never gate anything.

## 7. Exit

The step is complete when the eBook, print and workbook PDFs are exported, the format check says PASS (or every open item is accepted), and the FigureRegistry has every figure marked final. `_Pipeline/STATUS.md` gets a line. Then <AUTHOR> says "final" (Step 4).
