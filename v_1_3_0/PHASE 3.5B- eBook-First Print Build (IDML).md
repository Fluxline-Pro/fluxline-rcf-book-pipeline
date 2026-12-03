# PHASE 3.5B: eBook-First Print Build (IDML) (v1.0)

> **Pipeline position:** per chapter, after PHASE 3 has produced the chapter's eBook page and before <AUTHOR>'s print finish in InDesign · **Upstream gate:** §1 below · **Downstream:** <AUTHOR>'s print finish in InDesign → the print PDF → PHASE 4 Part 0P print QA; workbook → PHASE 3W W2 / W2b
> **Canonical paths, status ladder, triggers, and deliverables:** see `MASTER_PIPELINE_OVERVIEW.md`. If this file and the Overview disagree, the Overview wins and the discrepancy is logged.

**New in release v1.2 (2026-10-22).** PHASE 3.5A (v1.1.3) gave the print track a styled text import, but layout, figures, and callouts were still placed by hand. PHASE 3.5B builds the print documents themselves:
- the **chapter's print IDML** (7×10, the book);
- the **exercise's print IDML** (7×10, the workbook).

Both are built from the finished **eBook** pages, so print copies the eBook's design: the same blocks in the same order, the same callouts and pull quotes, the same figures and captions. The print styling comes from the print templates and <AUTHOR>'s own finished print documents. <AUTHOR> opens the IDML in InDesign, checks fonts and layout, and exports the print PDF.

**Order: the eBook comes first, then print.** The eBook is built and reviewed first (§3). The print IDMLs then replicate it (§4, §5), for this chapter and every chapter after it.

**Relationship to 3.5A.** 3.5B is the default print build from v1.2. PHASE 3.5A still works and stays available:
- for a chapter whose eBook isn't built yet;
- when <AUTHOR> wants a plain styled import to lay out from scratch.

Neither phase blocks the other. **3.5B is the default, 3.5A is the fallback, and neither is the final print authority: <AUTHOR> in InDesign is.** The generated file is a starting point that <AUTHOR> reviews, edits and passes off; the print book is required.

**Reference implementations** (in `<LOCAL_TOOLS_ROOT>`; deterministic; no LLM):

| Tool | Does |
|---|---|
| `ebook_paginate.py` | Fits the eBook's content blocks into fixed 8.5×11 `<doc-page>` pages, measured in headless Edge |
| `ebook_print.py` | Prints an eBook page file to PDF once fonts, images, and pages are ready, and checks the fonts |
| `idml_chapter_build.py` | Builds the chapter's print IDML from the eBook page file, with the manuscript's term bold (`--manuscript-md`) |
| `idml_workbook_build.py` | Builds the exercise's print IDML by cloning the previous exercise's IDML |
| `booktools/print_bold_check.py` | Compares the print IDML's bold with the manuscript MD, paragraph by paragraph (read-only) |

The IDML tools need the Python standard library, plus Pillow and the fonts' TTF files for text measurement. The eBook tools also need `websocket-client` and Edge or Chrome.

---

## 1. Entry gate

All of these must hold. If any fails, write nothing and tell <AUTHOR> which one.

1. **The manuscript is final and locked.** The chapter DOCX is in `<CH_ROOT>/Manuscript/` and the MD isn't newer than it (as in 3.5A §1). From release v1.2.5, `<CH_ROOT>/Manuscript/Trigger/MANUSCRIPT_LOCKED.md` (PHASE 2.5) must be current: it exists, and the DOCX and MD hashes of record (the lock's, or a newer `MANUSCRIPT_SYNCED.md`'s) match the files. A newer `MANUSCRIPT_REVISED.md` is informational on its own; the hashes decide (#48). The eBook page and both IDMLs are built from the locked text only. For the workbook, the exercise DOCX is in `<CH_ROOT>/Workbook/`, `WORKBOOK_MANUSCRIPT_READY.md` exists, and the chapter's lock is current.
2. **The figures are finished:**
   - the RGB masters (PNG or JPG) are in `Figures/RGB/`, for the eBook only;
   - the CMYK TIFFs are in `Figures/CMYK/`, for print only.
3. **The print sources exist:**
   - the template IDML, in `<PRINT_DSM_ROOT>` (book) or the workbook's own `_PrintDSM/`;
   - <AUTHOR>'s most recent finished chapter IDML (in the previous chapter's `InDesign/` folder), or exercise IDML (in the previous chapter's `Workbook/` folder), which the build starts from (§4, §5). Finished IDMLs live in their chapter's folders, not in `_PrintDSM` (<AUTHOR>, 2026-11-20).
4. **The eBook page is built and reviewed** (§3) before the print build starts. "Reviewed" means <AUTHOR> has looked at the eBook review PDF and either its notes are applied (layout notes to the eBook page; wording changes through `MANUSCRIPT_REVISED.md`, DOCX first, with a new lock) or <AUTHOR> has said there are none. For a freeze chapter (#42), a small wording note is applied to the eBook page like a layout note, and PHASE 4 Part 0 syncs it back to the manuscript once; only a change to a claim, a number or a citation still goes through `MANUSCRIPT_REVISED.md` and a new lock. The print IDML is built from the eBook **after** those notes, so it replicates the final eBook. Request it as a second step: `_Pipeline/RERUN_P3.5B.md` with `idml` on the first line. **Anything other than `idml` on the first line (including an empty file) builds only the eBook page and its review PDF**; `idml` is refused until the eBook is reviewed.

## 2. Design rules (<AUTHOR>, 2026-10-22)

These rules apply to every print build from this release on.

**Sources: print uses `_PrintDSM` and the finished print IDMLs, the eBook uses `_eBookDSM`:**
- Print styling, masters, swatches, callouts, tables, and ruled lines come only from `<PRINT_DSM_ROOT>` (and the workbook's `_PrintDSM/`) and from <AUTHOR>'s finished print IDMLs in the chapter folders (the build base, §4, §5).
- `<EBOOK_DSM_ROOT>` is read for content and structure only: which blocks, in which order, with which callouts. Its colors, components, and CSS are never copied into print.

**Image formats:**
- Print uses only the CMYK TIFFs from `Figures/CMYK/`.
- The eBook uses only the RGB PNG or JPG files from `Figures/RGB/`.
- A format is never substituted for the other, in either direction.

**One column only.** The templates contain 1-column and 2-column designs. Use only the 1-column masters and frames, in both the book and the workbook. Never create 2-column spreads.

**Print replicates the eBook:**
- It matches the eBook's overall design, without its heavy use of color. Black, white, and gold are preferred.
- Callouts are kept as they are in the eBook, including their content and spacing.

**Motifs and color:**
- Leave out the eBook's motifs, diamonds, ornaments, and extra colors.
- **Quote callouts** (pull quotes) are the exception: they are kept, in the print template's pull-quote style. Quote marks follow the rule in the Callouts check (no marks around the book's own words).
- **Multi-color callouts** are also kept, using the **print template's** versions (for example Green Insight, Blue Coherence, Violet Expansion). The eBook versions are never used.

**Margins and spacing:**
- Use the page from margin to margin. Text frames span the full live area, and nothing is narrowed or inset without a reason.
- Spacing above and below headings, callouts, figures, and captions is the same everywhere. It comes from the paragraph styles, not from manual nudges.

**Figures and captions:**
- Figures are anchored in the text, full column width, and link the CMYK TIFF. Each caption uses the template's caption styles.
- A figure is resized to fit the column when necessary.
- **In-text figure references** (<AUTHOR>, 2026-10-22). In "(see Figure N)", the words "Figure N" take the character style "Captions: Caption Figure Roboto Mono" in print, and `<span class="figure-text">` in the eBook (the book eBook design system's `.figure-text`). The chapter builder applies the print style even when the eBook source has no span, but wrap new references in the eBook anyway.
- Compute each figure's **effective ppi** at its placed size. Below 300 ppi, flag it as too small for print. A figure taller than the live area also gets a flag. Never upscale silently.

**Workbook pieces:**
- Tables, ruled lines (writing lines), and the circular badges and markers may be copied as they are from the workbook template or the previous exercise's IDML.
- Callouts and their content may also be copied and re-worded.
- These copying rules apply **only to the workbook**. The book builds its callouts from the print styles.

**Quoted speech is emphasized (<AUTHOR>, 2026-10-22).** Words in quotation marks that someone says, thinks, or might ask themselves are always set in italics, whether the quote is real or hypothetical ("I am experiencing chest tightening." "How might I do this action?"):
- in the eBook, as `<em>`;
- in print, through the template's italic character style, or Italic applied directly where the paragraph style has none.

This applies to the eBook and print layouts, in the book and the workbook. It is styling only: the wording, the quotation marks, and the DOCX stay as they are.

Not covered by this rule:
- pull quotes and epigraphs, which already have their own styles;
- titles of works;
- single terms in quotation marks (scare quotes);
- citations.

A quote that is already italic in an italic paragraph is set roman, so it still stands out.

**Print pagination and spacing (<AUTHOR>, 2026-10-22, after the Chapter 3 build).** These rules apply to print only, not the eBook:
- **No widows or orphans.** A heading never ends a page; it stays with the paragraph after it. No paragraph leaves a single line at the bottom or top of a page. White space at the bottom of a page is acceptable when this happens.
- **Facing pages align top and bottom where possible.** The last lines of a spread's left and right pages sit at the same depth. When that isn't possible (a heading that must move to the next page, as with "The Mind Is the Interpreter" in Chapter 3), white space or uneven pages are acceptable. Never stretch spacing or tracking to force it.
- **Keep callouts and paragraphs whole** when splitting them would leave a widowed or orphaned line. A callout is never split across pages.
- **Separate callouts and figures, preferably on different pages,** for visual interest. If a figure and a callout would share a page, move the callout to the page before (for example, Chapter 3's Figure 1 and its green callout).
- **One pica (12 pt) of space before and after** every callout, figure, and caption.
- **Every chapter starts on a right-hand (odd) page.** A chapter with an odd page count would push the next chapter onto a left page. To prevent that, <AUTHOR> moves a closing element onto the last left page; in Chapter 4, the closing pull quote was set as italic text there.
- **Red callouts (pull quotes) and italic paragraphs** (centered italic lines, italic asides) take no space from the paragraph before them: set that paragraph's space after to 0, so the callout's own spacing is the only gap.

The builder applies what the styles can carry:
- keep-with-next on headings;
- keep-together on callouts and short paragraphs;
- at least 2 lines at the start and end of split paragraphs;
- the 12 pt spacing;
- space after set to 0 before red callouts and italic paragraphs.

It reports figure/callout pairs that land close together. <AUTHOR> settles facing-page alignment and any remaining moves in the finish (§9).

**Never write to `_PrintDSM`.** It holds the shared design files only (templates, style maps, tokens), and they are read-only. <AUTHOR>'s finished chapter and exercise IDMLs, which the builders also only read, live in the chapter folders (<AUTHOR>, 2026-11-20). The builders open them as zips and write somewhere else (§7).

## 3. eBook first (8.5×11, Claude Design)

**Goal:** the chapter's eBook page file, `<EBOOK_DSM_ROOT>/Chapter<N>_eBook.dc.html` (one `<doc-page>` per page), and the exercise's page file in the workbook's `_eBookDSM/`. Both follow the eBook DSM and use the RGB figures.

1. **Content.** Start from the manuscript DOCX. If PHASE 3 produced a Claude Design draft, start from it, but update its wording from the DOCX. Keep the callouts and pull quotes <AUTHOR> approved (PHASE 1 recommendations, validated in PHASE 2).
   - Check every pull quote word for word against the DOCX, and set callouts and pull quotes without quotation marks around the book's own words (marks stay on an outside source or another person; from Chapter 7 on (rule dated 2026-11-10); earlier chapters are not retrofitted unless the author asks).
   - Back up the draft to `<EBOOK_DSM_ROOT>/_Backups/` before replacing it.
2. **Paginate** with `ebook_paginate.py`. The rules:
   - pages fill from top to bottom, using the page end to end;
   - a block never splits;
   - a heading never ends a page;
   - footnotes stay on the page of the block they belong to.

   Then check the paginated file in a real render and fix the first overflow on each pass, until no page overflows.
3. **Book-level pages.** Update the eBook's contents page and the page numbers of the pages that follow:
   - the book's `startPage` values;
   - for the workbook, `WB - Contents` and the master workbook file's imports, with the later pages renumbered.

   A contents page that is nearly full gets a flag before the next chapter is added.
4. **Review copy.**
   - Print a PDF with `ebook_print.py`. Its check confirms the brand fonts are embedded.
   - With <AUTHOR>'s permission, publish the page as a **private** artifact for review.
   - Compare the eBook's words with the DOCX: the only differences allowed are design elements (running heads, callout eyebrows, captions).

### 3a. Design system alignment (release v1.2.2)

Every eBook page, book and workbook, takes its tokens and component styles from its **design system artifact**. The design systems are the source of truth; a page never carries its own copy of a token or a component style.

| Pages | Design system |
|---|---|
| Book chapter pages (`<EBOOK_DSM_ROOT>/Chapter<N>_eBook.dc.html`) | `<EBOOK_DESIGN_SYSTEM>` |
| Workbook exercise pages (the workbook's `_eBookDSM/WB - Chapter <N> Exercises.dc.html`) | `<WORKBOOK_EBOOK_DESIGN_SYSTEM>` |

**For each build, and whenever a design system changes:**
1. Read the system's `project/README.md` first, then fetch `project/tokens.json`, `project/components/bundle.css`, and the font files. Use the Artifact tool's read action.
2. Run `dsm_css.py` (`<LOCAL_TOOLS_ROOT>`) to write `<eBook root>/dsm/<slug>/`, which holds:
   - `tokens.css` (custom properties and `@font-face`);
   - `bundle.css`;
   - `fonts/`;
   - `DSM.json`, recording the system's URL, version, and source hashes.
3. Link the system on every page, after the page's own stylesheets, so the system wins:
   - the `<meta name="rcf:design-system" content="<name> · <url> · v<version>">` tag;
   - `dsm/<slug>/tokens.css`;
   - `dsm/<slug>/bundle.css`.
4. Re-export: the review PDF (`ebook_print.py`) and the private artifact. Update the artifact at its existing link, and publish the `dsm/<slug>/` files with it.
5. **Check:** render the page before and after a design-system update and compare. A change in the rendered pages must come from a change in the system, never from the alignment itself.

**New components** a chapter needs (a new callout kind, a new grid) are added to the design system first, with <AUTHOR>'s approval. The page doesn't get page-local CSS for them.

The first alignment was 2026-10-22: Chapter 3 and Exercise 1.3. Both re-exports were pixel-identical to the earlier exports, as expected, since the systems were built from those pages.

## 4. Book: chapter print IDML (`idml_chapter_build.py`)

**Base:** <AUTHOR>'s most recent **finished** chapter IDML, in that chapter's `<CH_ROOT>/InDesign/` (for example `Chapters/Ch2_<Name>/Final/InDesign/004_Chapter2_<Title>.idml` for Chapter 3). The build keeps its:
- masters, styles, swatches, and fonts;
- preferences and the chapter-opener page.

So the result opens exactly like the chapters already laid out. Use the template IDML only when no chapter has been finished yet.

**What it writes:**
- **Opener page:** the chapter number word, title, and epigraph.
- **Body:** **one main story** threaded through full-page, 1-column body frames. Everything is in the text flow:
  - **Paragraphs, headings, lists, and pull quotes** get the paragraph styles <AUTHOR>'s finished chapter uses.
  - **Callouts are separate objects, never inline in the body story** (<AUTHOR>, 2026-10-22). This applies to print only, book and workbook; the eBook is unaffected. Callouts built inline in the text don't format correctly in InDesign. The workbook builder already places its callouts (safety, how-to box, reflection box) as separate frames cloned from the previous exercise, and that must stay so.
    - Copy each callout's component as it stands from the book template's **Body Page Spread C** master (`<PRINT_TEMPLATE_BOOK>`): the text frame with its Callout paragraph style, eyebrow character style, and circular badge group (Green Insight, Blue Coherence, Violet Expansion, Yellow Did You Know?, Red or Black Pullquote).
    - Place the copy on the body page and edit it in place, replacing only the eyebrow text and the body text.
    - The component's first line is the eyebrow, then a line break, then a small spacer character. **Never delete that spacer.** The callout's body text starts immediately after it.
    - The body story flows around the callout (text wrap), so the callout keeps the 1-pica spacing rule.
  - **Figures** are anchored frames (above the line, full column width) linking the CMYK TIFF, with the caption in the caption style. Alt text comes from the eBook.
  - **Footnotes and references** use the footnote and reference styles: the red footnote marker, the hanging-indent reference list, and the footnote paragraph.
- **Running heads:** set through the document's text variables (chapter number and title).
- **Smart Text Reflow:** adds pages at the end of the story and deletes empty pages, so the page count follows <AUTHOR>'s edits.

```
python <LOCAL_TOOLS_ROOT>/idml_chapter_build.py ^
  --base "<BOOK_ROOT>/Chapters/<PreviousChapterName>/Final/InDesign/<NNN>_Chapter<N-1>_<Title>.idml" ^
  --ebook "<EBOOK_DSM_ROOT>/Chapter<N>_eBook.dc.html" ^
  --out "<CH_ROOT>/InDesign/<NNN>_Chapter<N>_<Title>.idml" ^
  --chapter-number <N> --chapter-word <WORD> --title "<Chapter Title>" ^
  --epigraph "<epigraph>" [--attribution "<name>"] ^
  --figures-dir "<CH_ROOT>/Figures/CMYK" --body-pages <estimate> --first-page-number <first body page> ^
  --manuscript-md "<CH_ROOT>/Manuscript/<ChapterName>_Manuscript.md"
```

**`--manuscript-md` is required** (2026-12-02). The eBook page shows each RCF term in violet small caps once in the whole book and plain everywhere else, so a print build from the eBook page alone loses the manuscript's term bold. In Ch8 all 22 term bolds were missing and <AUTHOR> had to bold them by hand. With the flag, the builder bolds an RCF term wherever the manuscript bolds it (the term's first introduction), so print keeps the manuscript's sentence. The list of terms comes from `<ChapterName>_TermStyling_CONFIRMED.md`, which the builder looks for in `<CH_ROOT>/Governance/`, then `<CH_ROOT>/Manuscript/`; pass `--term-styling` if it is elsewhere. If it finds none, it warns and uses only the eBook's term spans: treat that warning as a stop and find the file. Without `--manuscript-md`, the build still runs but warns that the term bold will be missing.

It prints a JSON report covering:
- pages;
- paragraphs by style;
- figures, with their effective ppi;
- callouts;
- warnings.

**Bold check (required before hand-off).** Compare the new IDML's bold with the manuscript:

```
python -I <LOCAL_TOOLS_ROOT>/booktools/print_bold_check.py ^
  --idml "<CH_ROOT>/InDesign/<NNN>_Chapter<N>_<Title>.idml" ^
  --md "<CH_ROOT>/Manuscript/<ChapterName>_Manuscript.md" ^
  --ebook "<EBOOK_DSM_ROOT>/Chapter<N>_eBook.dc.html" ^
  --md-out "<CH_ROOT>/InDesign/<ChapterName>_PrintBoldCheck_<YYYYMMDD>.md"
```

- It is read-only and exits 0 whenever it runs (it never fails on findings), so read the counts. Expect **0 missing and 0 extra term spots** (marked `TERM`).
- A spot is tagged `TERM` from the TermStyling file and the eBook's term spans. Always pass `--ebook`: it has no fallback. The TermStyling file is found from `--md` (in `<CH_ROOT>/Governance/`, then `<CH_ROOT>/Manuscript/`); add `--term-styling <path>` only when it is elsewhere. If no terms are found, "0 TERM" proves nothing: with `--json`, check that `termStyling` names the file, and check that the untagged missing spots look plausible.
- A missing `TERM` spot means the build is wrong: rebuild with `--manuscript-md`. Don't hand the IDML to <AUTHOR> until it shows 0.
- Bold that the manuscript has on something that isn't an RCF term is reported but not added automatically. List it in the print build note for <AUTHOR> to decide.
- Run it again after any later IDML patch, and on <AUTHOR>'s finished IDML before PHASE 4 Part 0 syncs print edits back. When print and manuscript bold the same term in different sentences, use the manuscript's sentence (<AUTHOR>, 2026-12-02).
- Record the result (counts and the report path) in the chapter's print build note, `<CH_ROOT>/InDesign/<ChapterName>_PrintBuild_<YYYYMMDD>.md`: the build's summary for <AUTHOR> (base IDML, JSON report highlights, warnings, page count).

## 5. Workbook: exercise print IDML (`idml_workbook_build.py`)

**Base:** <AUTHOR>'s previous finished **exercise** IDML, in that chapter's `<CH_ROOT>/Workbook/` (for example `Chapters/Ch2_<Name>/Final/Workbook/02-2_Exercise_1_2_<Name>.idml` for Exercise 1.3). The build clones its page designs piece by piece:
- the opener and the PART tab;
- the title and running header;
- field labels, body text, and prompts with ruled lines;
- step heads and step chips;
- the safety callout and gray example panels;
- the how-to box and the self-reflection box;
- log grids and field cards;
- the Codex and closing pages.

Each piece is positioned to mirror the exercise's eBook pages.

**Wording:**
- The wording comes from the exercise's workbook DOCX (canonical), word for word.
- Text heights are measured with the real fonts, so ruled lines and cards never overrun a page.
- The opener's frames keep their ids, so the master's text stays overridden.

**Per-exercise page plan.** The page plan (which pieces go on which page) is specific to each exercise:
- it lives in the builder;
- it is updated from the previous exercise's plan each time, matching the new exercise's eBook pages.

The component layer (cloning, measurement, callouts, cards, grids) is shared.

```
python <LOCAL_TOOLS_ROOT>/idml_workbook_build.py ^
  --base "<BOOK_ROOT>/Chapters/<PreviousChapterName>/Final/Workbook/<NN>-<n>_Exercise_<L>_<n>_<Name>.idml" ^
  --docx "<CH_ROOT>/Workbook/<ChapterName>_Exercise<L.N>_Workbook.docx" ^
  --out "<CH_ROOT>/Workbook/<NN>-<n+1>_Exercise_<L>_<N>_<Name>.idml"
```

**Page count.** Print may run a few pages longer than the eBook, because writing lines and cards need room at 7×10. Report the difference.

## 6. Proof (optional, with <AUTHOR>'s permission)

A structural proof can be rendered through Adobe's InDesign rendering service. That service uploads the IDML to <AUTHOR>'s Creative Cloud storage, so ask first, once per session.

**What the proof checks:**
- the structure and the content;
- that no text is missing.

**Fonts.** The render server substitutes fonts it doesn't have (Myriad Pro for Merriweather and Montserrat). Line breaks and the page count will differ from <AUTHOR>'s InDesign, where the fonts load from Adobe Fonts and Creative Cloud Desktop. Linked TIFFs render as gray boxes, because the server can't reach the local links.

**Look for:**
- overset or cut-off text;
- callout eyebrows that overlap their badges;
- crowded field labels;
- a complete reference list;
- footnotes on the right page.

**Where proofs go:** save them as `<CH_ROOT>/InDesign/_Proofs/<stem>_AdobeProof_<YYYYMMDD>.pdf` and `<CH_ROOT>/Workbook/_Proofs/…`.

## 7. Outputs and placement

| File | Location |
|---|---|
| Chapter print IDML | `<CH_ROOT>/InDesign/<NNN>_Chapter<N>_<Title_Words>.idml`. `<NNN>` continues the print book's document order (Chapter 2 = `004`, Chapter 3 = `005`) |
| Exercise print IDML | `<CH_ROOT>/Workbook/<NN>-<n>_Exercise_<L>_<N>_<PascalName>.idml`. The prefix continues the workbook's document order (Exercise 1.2 = `02-2`, Exercise 1.3 = `02-3`) |
| Structural proofs (optional) | `InDesign/_Proofs/` and `Workbook/_Proofs/` |
| eBook page files | `<EBOOK_DSM_ROOT>/Chapter<N>_eBook.dc.html`; the workbook's `_eBookDSM/WB - Chapter <N> Exercises.dc.html` |

**Report to <AUTHOR>:**
- the artifact links;
- the page counts (eBook against print);
- each figure's effective ppi, flagging any below 300 or too tall;
- anything left to check by hand.

## 8. Checks

| Check | Pass when |
|---|---|
| One column | No 2-column master, frame, or spread is used |
| Text complete | Every eBook block (book) or DOCX paragraph (workbook) is in the IDML, word for word. Pull quotes match the DOCX |
| Figures | Every figure links a CMYK TIFF in `Figures/CMYK/`; no RGB file is linked; effective ppi ≥ 300 or flagged |
| Callouts | Each callout uses the print template's style for its kind; no eBook color or motif is used; no quotation marks around the book's own words (outside sources and other people keep theirs) |
| Footnotes and references | Every footnote is in the text; the reference list ends with the manuscript's last reference |
| Opener | The chapter or exercise title and epigraph are correct; the master's text is overridden, not showing through |
| Pagination (print) | No heading ends a page; no single-line widow or orphan; no callout split across pages (checked in the proof; fixed in the finish) |
| Spacing (print) | 12 pt before and after callouts, figures, and captions; 0 pt after the paragraph before a red callout or italic paragraph |
| Figures vs. callouts | No figure and callout share a page where it can be avoided; pairs listed in the report |
| Figure references | Each "(see Figure N)" has "Figure N" in Caption Figure Roboto Mono (print) and `figure-text` (eBook) |
| Chapter parity (print) | The chapter's page count is even, so the next chapter opens on a right-hand page |
| Design system (eBook) | Every eBook page links its design system (`rcf:design-system` meta, `dsm/<slug>/tokens.css` and `bundle.css`) at the system's current version (`DSM.json`) |
| Valid IDML | Every XML part parses; the IDML opens in InDesign (or renders in the proof) |

## 9. Manual finish (<AUTHOR>, InDesign)

1. Open the IDML. Re-apply or activate fonts where InDesign reports missing ones (Adobe Fonts).
2. Relink the figures if the links moved, then check the anchored figures and captions.
3. Check the callout badges, opener, spacing, and page breaks: align facing pages top and bottom where possible, and move a callout off a figure's page, and confirm the chapter's page count is even so the next chapter opens on a right-hand page (§2, "Print pagination and spacing"). Smart Text Reflow adds or removes pages at the end.
4. Save it as INDD beside the print book (INDB), outside `<BOOK_ROOT>` (for example, OneDrive), add it to the book, and export the print PDF to:
   - the book: `<CH_ROOT>/InDesign/<ChapterName>_Print7x10.pdf`;
   - the workbook: the W2 location.

   Both are 7×10 in, with 0.125 in bleed and no printer's marks. PHASE 4 Part 0P (book) and PHASE 3W W2b (workbook) check the PDFs as before.
5. **Export the finished document as IDML into the chapter's own folder** (<AUTHOR>, 2026-11-20; the INDD stays with the INDB, with no second copy here): the chapter in `<CH_ROOT>/InDesign/`, the exercise in `<CH_ROOT>/Workbook/`. Book-level pieces (title pages, front- and back-matter journals, Lesson and Part openers) go beside their PDFs. The next chapter or exercise is built on it, so it carries your latest styling and fixes. Only refreshed templates go to `<PRINT_DSM_ROOT>` or the workbook's `_PrintDSM/`, whenever they change. (Replaces the 2026-10-22 rule of exporting finished IDMLs into `_PrintDSM`.)

## 10. Rules

- **Never edit the DOCX or the MD.** The builds only read them.
- **Never write to `<PRINT_DSM_ROOT>`** or the workbook's `_PrintDSM/`. They are read-only and hold shared design files only.
- **`_eBookDSM` is for reference only on the print side.** Its styling never reaches print.
- **TIFF for print, RGB for the eBook.** Never one for the other.
- **One column only.** Never create 2-column spreads.
- **Ask before uploading anything** (proofs, artifacts). Artifacts are private.
- **Flag instead of guessing.** Flag a figure that is too small or too large, a page that runs over, or a callout with no print style.
