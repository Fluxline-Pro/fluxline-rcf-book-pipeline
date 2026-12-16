# STEP 3 — Layout (v1.5)

Replaces v1.3.0 PHASE 3 A0 (figure prompts), PHASE 3.5B (eBook pass and print IDMLs), PHASE 3.5 design QA, the PHASE 3W layout and sync, PHASE 4 Part 0P (print QA) and congruency pass 1. PHASE 3.5A (tagged-text import) is retired; v1.3.0 keeps it if it's ever needed. Started in chat ("build the eBook", "build print"). Needs a current hash of record: `MANUSCRIPT_LOCKED.md`, or after the final lock `MANUSCRIPT_SYNCED.md` (Step 2 §5).

**Author settings** (`MY_PIPELINE.md`, `PIPELINE_OVERVIEW.md` §1). The eBook pass (§2) always runs, because every other format is checked against it. Print off: skip §3–§4's print parts and the print checks. Print layout tool other than InDesign: skip §3. <AUTHOR> lays out the print book in their own tool from the reviewed eBook, exports a print PDF with bleed, and the format check (§5) runs on that PDF (the KDP margins, references, folios and duplicate heads all work on any PDF; the bold check needs an IDML and is skipped). Workbook off: skip the exercise. At `checks only` or `by hand`, <AUTHOR> builds the layouts, and Claude runs the format check when asked.

## 1. Figures

With `Images: AI-made`, Claude writes `Figures/<ChapterName>_FigurePrompts.md` as in v1.3.0 PHASE 3 A0, unchanged: a checklist of what to make in RGB and CMYK, a prompt for each figure (with a no-text fallback) and figure suggestions. An out-of-date figure gets an updated prompt.

<AUTHOR> makes each figure (from the prompts with Gemini, Firefly or Copilot Create, or as their own art), finishes it, and saves:
- the RGB master to `Figures/RGB/` (PNG for illustrations, JPG for photos);
- the CMYK TIFF to `Figures/CMYK/`.

The FigureRegistry records the tool. Figure checks look at labels, text in the image, watermarks and garbled text. **Background colour is not a check item.**

With `Images: none` or `my own`, Claude writes no prompts and only checks that each figure the manuscript mentions is placed, numbered and captioned.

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

**Keep the InDesign book file complete.** If a section is missing from the INDB, every later section's page numbers shift. The format check compares every printed folio with the volume config's folio rule, so a missing section shows up as folio HOLDs from that point on.

## 4. Exports

| PDF | Save as |
|---|---|
| eBook (8.5 × 11) | `eBook/<ChapterName>_eBook.pdf` |
| Print (7 × 10 with 0.125 in bleed on the top, bottom and outside; no printer's marks) | `InDesign/<NNN>_Chapter<N>_<Title>.pdf` |
| Workbook eBook / print | the workbook profile's location and names (unchanged from v1.3.0 PHASE 3W) |
| Front matter, Parts, back matter | the same pattern in each section's `eBook/` and `InDesign/` folders |

Keep one current export per section. Re-saving over the old file is fine; an older copy you want to keep goes to the archive.

## 5. The format check (one report)

The three existing tools it calls are set in `format_check.config.json` (`tools.printCheck`, `tools.congruencyCheck`, `tools.printBoldCheck`). The example file ships with all three empty: fill a path in (for example `<LOCAL_TOOLS_ROOT>/print_check.py`) **only if you have that tool**. A tool left empty is reported as `not installed` (INFO, never a HOLD) and that part is skipped, so the format check's own PDF checks still run for a book without them. A tool that is set but fails HOLDs.

**The reading comparison.** With print off there is no print PDF, so the format check doesn't run. Where `congruency_check.py` isn't installed, the format check can't compare the text. In either case Claude does a **reading comparison** before Step 4 and writes it to `_BookGovernance/FormatCheck/<ChapterName>_ReadingComparison.md`:
- every wording difference between the eBook PDF and the manuscript, sorted the same way as the format check: `layout edit` (wording the author changed in the layout), `claim` (a number, citation or added or strengthened claim: HOLD) or `eBook wrong` (HOLD);
- the reference count in the eBook against the manuscript (HOLD on a mismatch);
- each PDF's SHA-256.

Wherever a later step asks for a format check PASS, a reading comparison with no open HOLD counts too, and its `layout edit` items are what Step 4 copies back.

One local tool, `tools/format_check.py`, gives one `PASS` / `HOLD` report per section. It runs when a book eBook or print PDF export lands (with the optional local watcher; see `MIGRATION_FROM_v1_3_0.md` §4) or when <AUTHOR> says "I've exported" or asks. Workbook PDFs are always run on request, never by the watcher, because the book's volume config gives them false gutter and folio HOLDs (and page-position warnings). Give each workbook section a name of its own, never the chapter's name: `python -I -B format_check.py <ChapterName>_Workbook --print-pdf <workbook PDF> --skip-tools`. Without `--volume-config`, the tool loads the book's volume config from `format_check.config.json`. A chapter name would then pick up the book's page positions, overwrite the book's `<ChapterName>_FormatCheck` report and share its accepted list. Add `--volume-config <workbook volume config>` only when the workbook has its own config that lists the section. A section with no position gets the top and bottom margins and the other PDF checks. The KDP gutter, the left and right outside margins and folio continuity are skipped (the report notes only the gutter and folio skips), so check all three by hand against the workbook's KDP trim and page count.

```
python -I -B format_check.py <Section>                       one section's print PDF, plus the wrapped tools
python -I -B format_check.py --interior <interior PDF>       the PDF checks over a whole assembled interior
python -I -B format_check.py <Section> --accept KEY --reason "why"
```

It replaces Part 0's comparison, Part 0P print QA, congruency pass 1 and the separate bold check, and it adds the checks the first volume needed at release. It calls `print_check.py`, `congruency_check.py` (pass 1) and `print_bold_check.py` as separate processes (they stay as they are), adds the PDF checks below, and writes `_BookGovernance/FormatCheck/<ChapterName>_FormatCheck.md` (+ `.json`): the verdict, the SHA-256 of every input PDF, and one table of findings (check, severity, page, detail, key). Tool paths and the volume config are set in `format_check.config.json` beside the script (`format_check.config.example.json` shows the shape). Congruency passes 2 and 3 (the Kindle text and the narration) are not part of it: Step 4 §4 and the audio check cover them. **Out of scope:** the exercise ↔ workbook comparison (the workbook's own text) is not part of the format check; the congruency tool's workbook leg is reported only as the tool returns it. `print_check.py` and `congruency_check.py` write their own report and state files when the format check calls them (with `--quiet`, so no email); `print_check`'s notify signature is updated by that run, so the old watcher will not email that section again for the same export.

**A wrapped tool that fails is a HOLD, never a clean pass.** If `print_check.py`, `congruency_check.py` or `print_bold_check.py` crashes, times out, exits non-zero or leaves no result, the report carries a HOLD with a stable key (`<check>|failed`), so <AUTHOR> can accept it once the cause is understood. The only INFO skip is a tool saying "Unknown section" (front matter and Parts that one tool does not cover); a known section with no eBook PDF to compare, for example, HOLDs.

| Check | Compares or measures | Severity |
|---|---|---|
| Manuscript ↔ eBook text (and DOCX ↔ MD, workbook titles) | `congruency_check.py` pass 1, at the hash of record (Step 2 §5). A difference that changes digits or a citation (or that the tool tags a number) is `claim/number/citation`; every other difference is a `layout edit`, except one that adds or removes a negation (not, no, never) or swaps a hedge for a certainty (may/can/might to will/does/always), which is listed as a WARN to read. The tool's own file problems (stale lock, no hash) and any leg it could not run HOLD. With `--after-final-lock`, every manuscript ↔ eBook difference is `eBook wrong` | `claim/number/citation`, file problems and `eBook wrong` HOLD; negation or modal change WARN; other `layout edit` INFO |
| eBook ↔ print text | `print_check.py`: a word-level diff of the print PDF against the eBook PDF, which reports both what the print lacks and what only the print has. Line breaks, hyphenation, running heads (letter-spaced ones too) and folios are ignored. Wording meant to stay print-only (a page reference, say) is logged in `<ChapterName>_PrintOnlyDifferences.md` and skipped. **Short-line pass, both ways:** a 1–2 word line that only the print has, or only the eBook has, is never dropped as minor; each is listed on its own row | WARN: print edits are valid and sync outward (§3) |
| Print layout | `print_check.py`: widows, orphans, runts, stranded headings, stacked hyphens, doubled words, blank pages, fonts embedded, image ppi (≥ 300), colour mode, trim and bleed | layout errors HOLD; warnings WARN, one row per kind |
| Bold terms (print) | `print_bold_check.py` on the chapter's print IDML and manuscript MD. Skipped, and recorded as skipped, when either is missing (front matter, Parts, back matter) | missing term WARN; other differences INFO |
| **KDP margins** | the text on every page, measured from the trim edges. The binding edge depends on the section's place in the assembled volume (below); the other three edges are the outside margin | gutter below `kdp.gutterIn` + 0.01 in HOLD; within a further 0.05 in WARN; outside margin below `kdp.outsideIn` HOLD |
| **Reference numbering** | the numbered entries under a References or Notes heading start at 1 and run 1..N with no gaps or repeats. The list ends at the next heading (14 pt or larger). For a chapter whose manuscript MD is found, the reference count N must equal the manuscript's count (the report says when the MD wasn't found, or when the chapter has no reference heading) | HOLD |
| **Running heads and folios** | no running head, running foot or folio appears twice on a page; every printed folio matches the folio rule (assembled page n prints `roman(n − romanOffset)` from `romanStartPage`, then `n − arabicOffset` from `arabicStartPage`); a page with no folio is fine | HOLD |
| **Running-head colour** | running heads and folios are not a colour in `format.disallowedRunningHeadColors` (sRGB hex, within `format.colorTolerance`). The list is empty unless the volume config or the tool config sets it | WARN |
| Page position | the section starts on a right-hand (recto) page; the bleed side of each page agrees with the page being recto or verso in the assembled volume; a section in the config whose position can't be worked out (volume config or an earlier section's PDF missing) says so | WARN |

**Where the section sits.** `<RELEASE_ROOT>/_build/volume_config.json` (or `--volume-config`) lists the print sections in order. A section's first assembled page is `titleBundlePages` + 1 + the page counts of every earlier section; odd assembled pages are recto, with the binding on the left. A section that isn't in the config is checked without its position (top and bottom margins, references, duplicates, colour), and the report says so. The KDP limits come from `kdp.gutterIn` and `kdp.outsideIn` in the same file; without them the tool reads the table below at the config's `estimatedPages`, or at 700 pages (gutter 0.75 in) when that is missing too, and says which it used. A PDF with no TrimBox is measured from the page edge and noted once. KDP's gutter minimums by page count, for reference: 24–150 pp 0.375 in · 151–300 0.5 · 301–500 0.625 · 501–700 0.75 · 701–828 0.875. KDP rejected text at 0.751 in against its 0.75 in minimum and accepted headings at 0.78 in, so the tool HOLDs below the minimum plus 0.01 in and only WARNs in the 0.05 in above that. Reference numbers that hang left are the usual offender.

**Verdict:** `PASS`, or `HOLD` with the open items. **`layout edit` items never affect the verdict.** They are listed for information and are always copied back at Step 4. Only these can cause a HOLD:
- `claim/number/citation` and `eBook wrong` differences, and the congruency tool's file problems;
- print layout errors;
- KDP, reference numbering and count, duplicate running head or folio, and folio continuity findings;
- a wrapped tool that failed, or a print PDF that couldn't be found.

<AUTHOR> fixes an item (and re-exports) or accepts it. Accepted items are recorded in `_BookGovernance/FormatCheck/<ChapterName>_Accepted.json` with the reason. `--accept KEY --reason TEXT` adds one; it runs only when <AUTHOR> (or Claude at <AUTHOR>'s word) asks, and nothing is accepted automatically. An accepted item isn't raised again while its key stays the same. The key is a short hash of what identifies the finding, which differs per check: KDP, the page and the first words of the text; reference numbering, the heading, the first and last number, the count and the problems found; reference count, the page and the manuscript's count; duplicate running head or folio, the page, the band and the text; folio continuity, the page, the folio printed and the folio expected; a failed tool, the check name only; text differences, the tool's own difference key (or the two texts). A different problem on the same page gets a new key. Never accept a wording difference that hasn't been read.

Print-vs-eBook text drift is a WARN, not a HOLD: the report lists it, and <AUTHOR> decides whether it syncs outward or goes in the PrintOnlyDifferences log.

**House exceptions:** workbook PART thumb tabs bleed by design, prompt-line runts and colour step buttons are expected, and figure background colour is not checked. The tool has no list for the first three: when one of them is flagged, <AUTHOR> accepts it with `--accept KEY --reason "house exception"`, and it stays accepted while the finding is unchanged.

## 6. Optional reviews

The Copilot design review and the Copilot print-PDF review are optional evidence (`COPILOT_HANDOFFS/`). Run them if you want a second opinion. They never gate anything.

## 7. Exit

The step is complete when the PDFs your `MY_PIPELINE.md` calls for (eBook always; print and workbook if on) are exported, the format check says PASS, or the reading comparison (§5) has no open HOLD (or every open item is accepted), and every figure in the FigureRegistry has its RGB and CMYK file names and `tool:` filled in. `_Pipeline/STATUS.md` gets a line. Then <AUTHOR> says "final" (Step 4).
