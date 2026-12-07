# STEP 4 — Final (v1.5)

Replaces v1.3.0 PHASE 4 Step 0V (`LAYOUT_VERIFIED.md`), Part 0 (manuscript sync and final lock), 0R, 0G, Part A (Kindle), congruency pass 2, and the narration-script half of PHASE 6.9. Started when <AUTHOR> says "Ch<N> is final", which is the layout sign-off. There is no file to create.

## 1. Entry (Claude checks, then says what's open)

- Claude reads `MY_PIPELINE.md`. Kindle off and audiobook `none`: skip §4–§5. Kindle off but an audiobook wanted: §4 still makes the Kindle-ready text (no Kindle file is shipped), because §5 builds the narration script from it. Audiobook `none`: skip §5.
- The hash of record is current (Step 2 §5): `MANUSCRIPT_LOCKED.md` before the final lock, or `MANUSCRIPT_SYNCED.md` on a re-run.
- The format check (Step 3 §5) says PASS, or every open HOLD item is accepted. `layout edit` items don't count; they are what this step copies back.
- The format check ran on the current exports. Its report records each PDF's SHA-256, and those hashes match the files now in place. File dates don't decide this (#48).
- Any print wording edit has been carried into the eBook (Step 3 §3).

If something is open, Claude lists it in chat and in `_Pipeline/STATUS.md`, and adds any hands-on items to `<AUTHOR>_TODO.md`. Nothing is built until it's closed.

## 2. Copy the layout edits back (the final lock)

The procedure is v1.3.0 PHASE 4 Part 0 (§0.2–§0.8). The manuscript is compared against the final eBook PDF:
1. **Layout edits** (the format check's `layout edit` items: wording <AUTHOR> changed in the layouts after the lock) are applied to the DOCX, run by run, and the MD is brought in line with `docx_md_sync.py`, following the same three-run rule as Step 2.
2. A difference that adds or strengthens a claim, changes a number or changes a citation is **not** copied. It goes to <AUTHOR> as a decision: reopen (Step 2 §6), or put the layout back.
3. Bump `chapterVersion` (patch) with a `majorChanges` line. Write `Manuscript/Trigger/MANUSCRIPT_SYNCED.md` with the new hashes, the edits applied, and **`finalLock: yes`**. Do the same for the workbook exercise (its lines in the same file).

From here on, **the manuscript is read-only.** If the eBook PDF is re-exported later (a layout fix), the format check must find no wording difference. One means the layout is wrong.

## 3. Glossary and references (report-only)

- **Glossary lock** (v1.3.0 0G, unchanged): refresh the chapter glossary from the final text and rebuild the master glossary and its drift report. The master glossary holds only final-locked chapters.
- **References re-check** (v1.3.0 0R, unchanged): report-only. A finding goes to the next-edition log, unless it's a broken citation (a major error, §6).

## 4. Kindle

Build the chapter's Kindle files from the final text. This is v1.3.0 PHASE 4 Part A steps 0–9, unchanged:
- the Kindle DOCX, HTML and metadata;
- figures;
- **linked footnotes**: each citation links to its reference and back, and each lettered note to its note and back, with chapter-prefixed ids;
- `Kindle/Trigger/KINDLE_BUILT.md` with the Kindle DOCX hash.

**What v1.5 changes in the cited procedure:**
- **Part A §0 (the dependency check) is replaced by §1 of this step.** It no longer requires `DESIGN_READY.md`, congruency pass 1, `LAYOUT_VERIFIED.md`, the 0P report or LearningMetadata.
- **Inputs (Part A §1):**

| Input | v1.5 source |
|---|---|
| Text | the manuscript at its hash of record |
| Structure (headings, anchors, TOC entries) | the chapter's eBook page, `<EBOOK_DSM_ROOT>/Chapter<N>_eBook.dc.html` |
| Figures | `Figures/RGB/`, numbered and captioned from the FigureRegistry, not `DesignPacket/figures_export/` |
| Pull quotes | the callouts placed in the eBook page |
| Practice section | the locked workbook exercise |
| Glossary and version | `Governance/` (Step 1 §2) |

- **Build profile:** `includeConceptCards` and `includeFurtherExploration` are **off** unless the optional packet was built from the final text. `includeInstructorNotes` stays off.

The Kindle text is then compared with the manuscript by `congruency_check.py <Section> --pass 2` (not part of `format_check.py`). It must match the manuscript.

Kindle Previewer is checked once, on the assembled volume EPUB (Volume stage), not per chapter.

## 5. Narration script

Build the narration script from the Kindle output, as in v1.3.0 PHASE 6.9 step 1. **What v1.5 changes in the cited procedure:**
- PHASE 6.9 §0 (the entry check) is replaced by this step's §1 and §4. There is no PHASE 6.5 report, and none is needed.
- There is no PHASE 1 narration prep. Claude writes the pronunciation guide, segment markers and pacing notes in this step, from the final text.
- The rest of 6.9 (recording, audiobook QA, its congruency pass, `AUDIOBOOK_READY.md`, book mode) is replaced by the volume stage's audio check (`VOLUME- Release.md` §6).

The narration rules are unchanged:
- **narration follows the Kindle text**, so audio = Kindle = manuscript (Whispersync);
- print-only boxes and quotes are never read;
- short spoken figure descriptions stay;
- running Part labels are not read;
- callouts are read where the Kindle places them;
- footnote labels are read as the Kindle has them;
- the reference list is replaced by a short spoken pointer.

Write it to `Audiobook/<ChapterName>_NarrationScript.md`, with the pronunciation list and any part split for files that would run past 120 minutes. An XTTS pacing draft is optional.

Record that the script is ready in `<RELEASE_ROOT>/Audiobook/TODO.md` (the volume's recording list) and in `_Pipeline/STATUS.md`.

## 6. After the final lock: the next-edition log and errata

As v1.3.0 PHASE 2.5 §9, unchanged in substance:
- **A content finding** from any later check or read goes to `_BookGovernance/NextEdition/NEXT_EDITION_LOG.md` (append-only), with a Status <AUTHOR> sets: `next edition`, `errata <date>`, or `closed — <reason>`.
- **Only a major error reopens a chapter:** factual, safety, legal, or a broken claim or citation. <AUTHOR> says "errata Ch<N>: NE-<nnn>, <criterion>". Claude records an `Errata — <criterion>: NE-<nnn>` section in `MANUSCRIPT_REVISED.md`, <AUTHOR> makes the edit in Word, and Claude runs Step 2 on that change (delta re-check and a new lock). <AUTHOR> then carries it into the layouts and re-exports, and this step runs again (a new final lock, Kindle and narration script). If narrated text changed, the chapter's recording is redone in full.

## 7. Exit

The step is complete when the following exist:
- `MANUSCRIPT_SYNCED.md` with `finalLock: yes`;
- `KINDLE_BUILT.md`;
- the narration script;
- a congruency pass 2 that passes with the Kindle text included, and a format check that still passes.

The chapter is **Final**. It is released with its volume (`VOLUME- Release.md`), and there is no per-chapter release checklist.
