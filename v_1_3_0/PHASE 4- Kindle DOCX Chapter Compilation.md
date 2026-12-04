# PHASE 4: Final-Wording Builds — Manuscript Sync, Print QA, Kindle DOCX (v3.4)

> **Pipeline position:** PHASE 4 of 7 (Kindle) · **Upstream gate:** a current `Manuscript/Trigger/MANUSCRIPT_LOCKED.md` (PHASE 2.5, release v1.2.5) **and** the final eBook PDF is uploaded, which completes PHASE 3.5 (v3.3); `DESIGN_READY.md` is written by PHASE 3.5 or, if absent, attested by the upload · **Downstream:** PHASE 5 RAG Rebuild
> **Canonical paths, status ladder, triggers, and deliverables:** see `MASTER_PIPELINE_OVERVIEW.md`.

**2026-11-16 (<AUTHOR>'s decision; unreleased): the audiobook leaves PHASE 4.** Part C (narration script, XTTS draft, recording, audiobook QA) and the book-level audiobook set (B4b) moved to **PHASE 6.9** (`PHASE 6.9- Audiobook (Narration Script + Recording).md`), after PHASE 6.5, so the audio is recorded once, in full, from text that no later check changes. Congruency pass 2 now runs after Part A and no longer includes the narration script or the audio. The release notes below are kept as history.

**2026-12-03 (#79; unreleased): an author-decided sync no longer stales the layout sign-off.** Part 0 marks its `MANUSCRIPT_SYNCED.md` `layoutNeutral: yes` when the sync was `NO_DIFFERENCES` or applied only <AUTHOR>'s `Accept PDF` rows (0.8). Step 0V then accepts a `LAYOUT_VERIFIED.md` that is older than that file, as long as it's newer than every PDF. Before this, Ch10 and Ch11 each needed a second sign-off and run just because Part 0 wrote the sync file in the same run.

**2026-12-03 (<AUTHOR>'s decision, #77; unreleased): Step 0F is retired.** The Copilot final eBook review no longer gates Part 0 for any chapter. The PHASE 3 / 3.5 design QA, <AUTHOR>'s layout sign-off (Step 0V) and the congruency passes already cover the final eBook PDF, and every chapter that reached 0F closed it with a waiver. Part 0 starts as soon as 0.1 passes. Its research-clearance safeguard now sits in 0.3. Old `Final_eBook_Handoff.md`, `COPILOT_FINAL_EBOOK_REVIEW_*`, `Final_eBook_Gate_*` and `final-ebook` waiver lines stay in the chapter folders as history. Nothing reads them.

**2026-11-16 (<AUTHOR>'s decision, #42; unreleased): for a freeze chapter, Part 0 is the final lock.** A freeze chapter is one whose `MANUSCRIPT_LOCKED.md` carries a `freezePilot:` line (PHASE 2.5 §5). Its content checks all ran before the lock (PHASE 2.5 §3.1b). Part 0 syncs <AUTHOR>'s small PHASE 3 / 3.5 layout edits back to the manuscript **once**, and writes `MANUSCRIPT_SYNCED.md` with `finalLock: yes` (0.8). Kindle builds from that text. From then on the manuscript is read-only: a Part 0 re-run only confirms (0.8), 0R and B0 findings go to the next-edition log, and only a major error reopens the chapter, through the errata step (PHASE 2.5 §9). Chapters without the line keep the rules below unchanged.

**Release v1.2.6 (2026-10-26): Step 0C, the congruency check.**
- **New Step 0C** (section 0C below), after Part 0, 0R, 0G and 0P and before Part A. One deterministic report says whether the manuscript, the eBook PDF, the print PDF, the narration script and the workbook say the same thing, and whether every file is current against `MANUSCRIPT_LOCKED.md`. Verdict **PASS** or **HOLD**. Part A starts only on PASS (pass 1).
- **Pass 2** runs after Part C. It adds the Kindle DOCX and the audiobook QA, and gates PHASE 5 and 6.5. (From 2026-11-16 it runs after Part A and adds the Kindle DOCX only; the script and audio checks moved to PHASE 6.9.)
- **Why:** each pair of formats was already checked on its own (Part 0: eBook against manuscript; 0P: print against eBook; Part C: audio against script). Nothing put them in one result, and three things were not checked at all: the narration script against the locked manuscript, the freshness of every file against the lock, and the book's exercise numbers and titles against the workbook.
- Chapters that predate the lock (Ch1 to Ch5 of the first book) get the report only; it never gates them. (2026-11-16: Ch1 to Ch5 now have locks, so the check covers them in full. They are still protected, so the runner never processes them, and <AUTHOR> acts on a HOLD with Claude in chat.)

**Release v1.2.5 (2026-10-24): the manuscript is locked before design (PHASE 2.5), and B0 is reduced.**
- **Order of work (v1.3.0, author decision).** Everything is made solid first, then the derived formats: (1) the manuscript DOCX and MD in sync and locked; (2) the **eBook** and the **print book**, for the chapter **and its workbook**, verified by <AUTHOR> in InDesign (Step 0V); (3) only then **Kindle** (Part A); (4) PHASE 5, 6 and 6.5; (5) the **audiobook** last of all, in PHASE 6.9 (2026-11-16), from the Kindle output. Kindle and the audiobook never start on a layout that is still changing.
- **The lock gates Part 0 and Part A** (and, from 2026-11-16, PHASE 6.9). Each needs `Manuscript/Trigger/MANUSCRIPT_LOCKED.md`. Part 0 checks it is current (0.1); Step 0 and PHASE 6.9 check the hashes again.
- **Part 0 expects no differences.** Any difference between the final eBook PDF and the locked manuscript is a post-lock change, so S1 and S2 differences now need <AUTHOR>'s decision too, in `_Pipeline/P4_DECISIONS.md` (0.3–0.5).
- **B0 (PHASE 0.9 Mode D) is a consistency and delta check,** not a full content audit: a cross-chapter consistency pass over the whole book, plus a check of what changed in each chapter since its lock. It doesn't reopen a manuscript except for a genuine cross-chapter conflict, and then only with <AUTHOR>'s approval.
- **The audiobook is recorded last:** after the lock and, from 2026-11-16, after PHASE 6.5 too (PHASE 6.9), so it is never recorded from text that a later check could still change.

**Release v1.1.3 (2026-10-21):** Part 0 has a new stop in 0.1. If `Manuscript/Trigger/MANUSCRIPT_REVISED.md` is newer than the eBook PDF, Part 0 asks for a re-export instead of syncing, which would undo the revision. There is also a note on the PHASE 3.5A print build.

**v3.4 changes (2026-10-03, release v1.1.2):**
- **New Part 0P, print vs. eBook QA (report-only):** <AUTHOR> uploads each finished section's print PDF (7×10, exported from the print InDesign book) to `<CH_ROOT>/InDesign/<ChapterName>_Print7x10.pdf`. A deterministic check (no LLM) compares its text with the final eBook PDF and flags print-layout problems. It doesn't block Part A, but it must be closed before PHASE 6.5 and PHASE 7.
- **The print cross-check in 0.6 is now evidenced by the 0P report.** <AUTHOR> still confirms the print-only differences, and logs them in `<ChapterName>_PrintOnlyDifferences.md`.
- The print *InDesign book* still lives outside `<BOOK_ROOT>`; only its exported PDF is uploaded.
- The same check covers the print workbook (PHASE 3W W2b), when the book ships one.

**v3.3 changes (2026-10-02, release v1.1):**
- **The upload is the gate.** <AUTHOR>'s upload of the final eBook PDF completes PHASE 3.5 and starts PHASE 4, after 30 quiet minutes. If `DESIGN_READY.md` is missing, Part 0 writes it as attested by the upload, but only if no figure in the FigureRegistry has `aiGenerated: true` with `approval: pending` or an unrefined `RGB concept` file (PHASE 3.5 §15); otherwise Part 0 stops with `MANUSCRIPT_SYNC_INCOMPLETE.md` naming the figures, and <AUTHOR> approves or replaces them first (v1.3.0).
  - The PDF may be named `<ChapterName>_eBook.pdf` (preferred) or `<ChapterName>_eBookPDF.pdf`.
- **New step 0R, references re-check (report-only):** after the sync, the chapter's citations and references are checked again. The manuscript is already locked (PHASE 2.5), so nothing is auto-fixed. Findings go to <AUTHOR>; a fix is a `MANUSCRIPT_REVISED.md` change (DOCX first, delta audit, new lock), then the layouts carry it and the eBook PDF is re-exported.
- **New step 0G, glossary lock:** the locked manuscript is the moment the chapter's glossary is finalised.
  - The chapter's `GlossaryNormalized.json` is refreshed from the synced text, applying the defining-chapter rules in `_BookGovernance/Glossary/Glossary_Canonical.json`.
  - The book-level master glossary and drift report are rebuilt. Only **locked** chapters enter the official master.
  - Both new steps come before Step 0 and Part A.

**v3.2 changes (2026-09-30 workbook track):** the Kindle workbook (B5) is removed; the workbook ships as an eBook PDF and a print book from `PHASE 3W- Workbook Track (eBook + Print).md`. The Part 0 downstream impact list also checks exercise IDs against the workbook exercise registry.

**v3.1 changes (2026-09-27 book audit + audiobook timing):**
- Part 0 gains step **0.7**, a PHASE 0.9 spot check (Mode P) of the chapter's synced text. `MANUSCRIPT_SYNCED.md` now requires that no blocking audit finding is open for the chapter.
- Part B opens with step **B0**, the PHASE 0.9 final delta audit, and waits for `AUDIT_FINAL_CLEAR.md`.
- **The final eBook PDF is the trigger** for the chapter's final-wording chain: Part 0 sync → 0.7 spot check → Part A Kindle build → Part C audiobook → PHASE 5 onward.
- **New Part C: Audiobook**, moved here from PHASE 3 and run **after Part A**, because the audiobook is recorded from the Kindle output. The narration script is rebuilt from the Kindle build. XTTS makes an optional draft for pacing, and <AUTHOR> records the final narration in Adobe Audition. The book-level `<BOOK>_AUDIOBOOK` set is now assembled in Part B.

**v3 changes (2026-09-22 pipeline alignment):**
- One path root: `<CH_ROOT>` = `<BOOK_ROOT>/Chapters/<ChapterName>/Final/` (the old file mixed three different roots).
- The three PHASE 4 deliverables are now separate files (DOCX, HTML blocks, metadata) instead of "HTML embedded in DOCX", matching the files already in Chapters 1–3.
- The eBook-folder section was merged into Step 1 and Step 2 so the steps are no longer duplicated.
- Optional sections (Instructor Notes, Further Exploration) now use a build profile. Marketing seeds may appear only if <AUTHOR> has approved them.
- Adds front matter, Part, and back matter handling, plus the exit gate.
- **Kindle decision (2026-09-22):** PHASE 4 is now the **only** place Kindle files are made. PHASE 3 no longer produces a Kindle edition. Adds Step 0 (dependency check), figure images from `DesignPacket/figures_export/`, and Part B (book-level `<BOOK>_KINDLE_EBOOK` assembly from the per-chapter builds).
- **Manuscript sync patch (2026-09-23):** adds **Part 0**, which runs before anything else in PHASE 4. <AUTHOR> makes small wording changes while laying out the eBook and print InDesign books, so the manuscript (MD and DOCX) is brought into line with the final eBook PDF before the Kindle build reads it. If the eBook PDF is not uploaded, PHASE 4 stops, and so does everything after it.

---

**Purpose:**
Transform the governed, design-validated PHASE 1–3.5 chapter outputs into a **Kindle-ready DOCX** for *that chapter only*, plus its Kindle HTML blocks and Kindle metadata. The `Final/` folder is the only source of truth.

## Deliverables

### Part 0 — manuscript sync (per chapter, before Part A)

| Deliverable | Path |
|---|---|
| Updated manuscript (Markdown) | `<CH_ROOT>/Manuscript/<ChapterName>_Manuscript.md` |
| Updated manuscript (Word) | `<CH_ROOT>/Manuscript/<ChapterName>_Manuscript.docx` |
| Sync report (every difference, what was applied, what was flagged) | `<CH_ROOT>/Manuscript/<ChapterName>_ManuscriptSync_<YYYYMMDD_HHMM>.md` |
| Sync trigger | `<CH_ROOT>/Manuscript/Trigger/MANUSCRIPT_SYNCED.md` or `<CH_ROOT>/Manuscript/Trigger/MANUSCRIPT_SYNC_INCOMPLETE.md` |

### Part 0P — print vs. eBook QA (per chapter or section, whenever the print PDF is uploaded; v3.4)

| Deliverable | Path |
|---|---|
| Print PDF (<AUTHOR>'s upload, the input) | `<CH_ROOT>/InDesign/<ChapterName>_Print7x10.pdf` |
| Print-only differences (<AUTHOR>) | `<CH_ROOT>/<ChapterName>_PrintOnlyDifferences.md` |
| Print QA report | `<BOOK_ROOT>/_BookGovernance/PrintQA/<ChapterName>_PrintQA.md` + `.json` |

### Step 0C — congruency check (per chapter or section; v1.2.6)

| Deliverable | Path |
|---|---|
| Congruency report, pass 1 (before Part A) | `<BOOK_ROOT>/_BookGovernance/CongruencyQA/<ChapterName>_Congruency.md` + `.json` |
| Congruency report, pass 2 (after Part A) | `<BOOK_ROOT>/_BookGovernance/CongruencyQA/<ChapterName>_Congruency_Pass2.md` + `.json` |
| Differences <AUTHOR> has reviewed | `<BOOK_ROOT>/_BookGovernance/CongruencyQA/<ChapterName>_Accepted.json` |
| Manual trigger (optional) | `<CH_ROOT>/Manuscript/Trigger/RUN_CONGRUENCY.md` (Parts and Lessons: `<PART_DIR>/Trigger/RUN_CONGRUENCY.md`) |

### Part A — per chapter (run chapter by chapter)

| Deliverable | Path |
|---|---|
| Kindle DOCX per chapter | `<CH_ROOT>/Kindle/<ChapterName>_Kindle.docx` |
| Kindle-ready HTML blocks | `<CH_ROOT>/Kindle/<ChapterName>_Kindle.html` |
| Kindle-ready metadata | `<CH_ROOT>/Kindle/<ChapterName>_KindleMetadata.json` |
| Kindle figure images (Kindle-sized copies) | `<CH_ROOT>/Kindle/figures/<ChapterName>_Fig<#>_<Name>.jpg` |
| PHASE 4 checklist | `<CH_ROOT>/<ChapterName>_PHASE4_KindleChecklist.md` |

### Part C — moved to PHASE 6.9 (2026-11-16)

The narration script, XTTS draft, final narration and audiobook check are PHASE 6.9 deliverables.

### Part B — book level (once every chapter has passed Part A)

| Deliverable | Path |
|---|---|
| Cross-chapter consistency + since-lock delta check (PHASE 0.9 Mode D, reduced in v1.2.5) | `<BOOK_ROOT>/_BookGovernance/Audit/<RUN_ID>/` + `Audit/Trigger/AUDIT_FINAL_CLEAR.md` |
| **<BOOK>_KINDLE_EBOOK** | `<BOOK_ROOT>/_BookPublication/<BOOK>_KINDLE_EBOOK/` |

---

# PART 0 — MANUSCRIPT SYNC FROM THE FINAL eBook PDF (run first)

**Why:** <AUTHOR> refines wording while laying out the eBook and the print InDesign books. Those edits land in the layouts, not in the manuscript. Everything from here on (Kindle, RAG, automation, marketing grounding) reads the manuscript, so it has to say what the published eBook says before any of it runs.

**Reference text:** the final eBook PDF. Part 0 syncs the manuscript to it alone. The print InDesign book is kept in <AUTHOR>'s separate print folders (INDB and template dependencies), outside `<BOOK_ROOT>`, and PHASE 4 never reads those folders. Its exported print PDF is uploaded to `<CH_ROOT>/InDesign/<ChapterName>_Print7x10.pdf` (v3.4), where Part 0P compares it with the eBook PDF. The print PDF is never a sync source. Part 0 doesn't wait for it, but Part A does (Step 0V, v1.3.0).

**This is the one sanctioned manuscript edit after the lock (PHASE 2.5), besides an approved `MANUSCRIPT_REVISED.md` revision.** It records <AUTHOR>'s own layout-stage wording back into the manuscript. It never introduces new wording, and it follows the same paper trail as a governance fix: back up, log, version, and escalate anything uncertain.

**For a freeze chapter (#42), this sync is the final lock.** It is the one time <AUTHOR>'s small PHASE 3 / 3.5 edits reach the manuscript. Print edits reach it through the eBook: <AUTHOR> carries an edit made in the print IDML into the eBook before the final eBook export, and 0P's drift report checks that the two say the same. Before the sync, run PHASE 3.5B's bold check (`print_bold_check.py`) on <AUTHOR>'s finished chapter IDML: bold <AUTHOR> added in print is carried like any other print edit, and a term bolded in a different sentence from the manuscript keeps the manuscript's sentence (#72). A print-only layout difference ("on the next page", a moved marker) stays in `<ChapterName>_PrintOnlyDifferences.md`. The chapter's workbook manuscript freezes too (2026-11-17), but its sync stays in PHASE 3W W3, whose `WORKBOOK_READY.md` carries the workbook's own `finalLock:` line; Step 0V needs it current before Part A, so both final locks stand before Kindle.

**The manuscript is final before PHASE 1 (release v1.1.3).** (For a freeze chapter, #42, Part 0 is instead the routine way <AUTHOR>'s small layout edits reach the manuscript, as above, so it may find differences.) <AUTHOR> settles the wording in the DOCX before PHASE 1, and the eBook (Claude Design) and print (InDesign, from the PHASE 3.5A import) are built from it. Part 0 therefore expects **no differences**. It still runs as the safety check, and any difference it finds is reported and classified as before, so a layout-time edit can't slip past unrecorded.

**Revisions and the print build (release v1.1.3).** Before the eBook lock, <AUTHOR> may revise the DOCX through `Manuscript/Trigger/MANUSCRIPT_REVISED.md` (PHASE 1, "Revision trigger"). The eBook PDF must already carry such a revision, so check it first (0.1). Part 0 still syncs the MD and the DOCX to the eBook PDF; that sync is the only time the pipeline writes to the manuscript, and the print build (PHASE 3.5A) never does. If Part 0 changes the DOCX after a 3.5A build, the build's manifest no longer matches: re-run 3.5A if print layout hasn't started, otherwise carry the change into the print document (Part 0P catches anything missed).

## 0.1 Hard stop: the eBook PDF must be uploaded

Look for `<CH_ROOT>/eBook/<ChapterName>_eBook.pdf` (or `<ChapterName>_eBookPDF.pdf`), the final PDF exported from <AUTHOR>'s eBook InDesign book. (If the eBook is exported as one book-level PDF, save this chapter's pages under that name.) Its upload completes PHASE 3.5: if `DesignPacket/Trigger/DESIGN_READY.md` is missing, write it now, stating "PHASE 3.5 complete: attested by <AUTHOR>'s upload of <file> on <date>" and citing the latest DesignQA report, if any.

If the file is **missing**, empty, cannot be opened, or has no extractable text (image-only export):

1. Do **not** continue Part 0, Step 0, Part A, or Part B for this chapter.
2. Write `Manuscript/Trigger/MANUSCRIPT_SYNC_INCOMPLETE.md` stating `Blocked: final eBook PDF not uploaded` (or the specific problem) and the exact path expected.
3. Write the PHASE 4 checklist with `gateStatus: FAIL` and the same blocker.
4. Tell <AUTHOR> the path to upload to, and stop.

PHASE 5, 6, 6.5, and 7 cannot start for a chapter without a PHASE 4 `PASS`, so a missing PDF halts the chapter from PHASE 4 onward. Part B cannot start while any chapter is blocked here.

**Also a hard stop: the manuscript must be locked (release v1.2.5).** `Manuscript/Trigger/MANUSCRIPT_LOCKED.md` must exist, the DOCX and MD SHA-256 hashes of record (PHASE 2.5 section 0: the lock's, or those of a `MANUSCRIPT_SYNCED.md` newer than the lock that an earlier Part 0 run wrote with <AUTHOR>'s decisions) must match the files. A `MANUSCRIPT_REVISED.md` newer than the lock is informational on its own; only the hashes make the lock stale (#48), so an identical-content restore or a status-word tidy of that file does not make the lock stale. (The separate stop below, a revision newer than the eBook PDF, still goes by the file's time.) If any of these fails, write `MANUSCRIPT_SYNC_INCOMPLETE.md` stating `Blocked: manuscript not locked (PHASE 2.5)` or `Blocked: manuscript changed after its lock`, with the hashes found, set `gateStatus: FAIL`, and stop. The fix is PHASE 2.5 (or its delta audit after an approved revision), never a hand edit here.

Also stop, and ask, if:
- **`Manuscript/Trigger/MANUSCRIPT_REVISED.md` is newer than the eBook PDF** (v1.1.3). The manuscript was revised after this eBook was exported, so the PDF doesn't carry the revision, and syncing to it would undo the revision. Write `MANUSCRIPT_SYNC_INCOMPLETE.md` with `Blocked: manuscript revised after the eBook export (<revision date>) — re-export the eBook PDF`, list the revised sections from the trigger file, and ask <AUTHOR> to bring them into the eBook InDesign book and re-export. Part 0 runs again when the new PDF lands.
- `<CH_ROOT>/Manuscript/<ChapterName>_Manuscript.md` or `_Manuscript.docx` is missing. Both are kept in sync; do not create the DOCX from scratch without <AUTHOR>'s go-ahead.
- The PDF looks like a draft rather than the final layout: a Claude Design export, a watermark, placeholder figures, or a chapter title or number that does not match.

Record in the sync report: the PDF path, file size, modified date, page count, and <AUTHOR>'s confirmation that it is the final eBook export.

## 0.2 Extract and normalize

Extract the PDF's reading-order text, then drop layout artifacts **before** comparing, so they never show up as changes:

- running headers and footers, page numbers, folios, crop and bleed marks
- end-of-line hyphenation (rejoin `trans-` + `formation`; keep real hyphens such as `self-aware`)
- line breaks and column breaks inside a paragraph
- ligatures (`ﬁ` `ﬂ`), soft hyphens, non-breaking and thin spaces, discretionary breaks
- smart versus straight quotes and apostrophes, en/em dash spacing; follow the manuscript's convention
- figure images, figure labels, and captions (captions are checked against `Governance/<ChapterName>_FigureRegistry.json` in 0.3, not as body text)
- pull quotes, callouts and (if used) sidebars repeated from the body (compare those against `InDesign/` prep, not as body text)

Normalize the manuscript the same way (strip Markdown syntax for comparison only). Keep a map from each normalized paragraph back to its source location in the MD and the DOCX.

## 0.3 Compare and classify

Align paragraph by paragraph using headings as anchors, then diff at the word level. Classify every difference:

| Class | What it is | Action |
|---|---|---|
| **S1 — Wording** | Changed, added, or removed words, punctuation, or sentence order inside an existing paragraph | Apply to MD and DOCX |
| **S2 — Structure** | Paragraph split or merged, heading reworded, list re-itemized, emphasis (italic/bold) changed | Apply, matching the PDF, if unambiguous; otherwise flag |
| **S3 — Needs <AUTHOR>** | Changes a term in `GlossaryNormalized` or the TerminologyLock, a figure or chapter number, a quotation or citation, a factual claim, statistic, or credential; adds or removes a whole paragraph or section; or looks like a layout error (new typo, doubled word, text cut off at a frame edge, overset text) | **Do not apply.** List for <AUTHOR> with both versions and a recommendation |
| **S4 — Extraction noise** | Anything that survives 0.2 but is not a real change | Ignore; list in an appendix so it can be spot-checked |

Figure captions: compare PDF captions with `Governance/<ChapterName>_FigureRegistry.json`. A caption difference is S3; the FigureRegistry is updated only after <AUTHOR> confirms.

**Research clearance (moved here from the retired Step 0F, #77).** Check **every** difference (S1, S2 and S3) against `DeepResearch/RESEARCH_CLEAR.md`. A difference whose PDF wording adds or strengthens an empirical claim, a number, a causal or absolute statement (for example "may help" → "helps", or an added "always"), or changes a citation is classed **S3 (research)** whatever its size. It is never decided as part of an `All S1` group. Part 0 does **not** apply it, even if <AUTHOR> writes `Accept PDF`; mark the row `held: research delta`. To take that wording, <AUTHOR> writes the `MANUSCRIPT_REVISED.md` section and PHASE 2.5 runs its delta audit (which re-runs the research review on those sections). For a freeze chapter after its final lock (#42), it goes through errata only if it meets the major-error criteria (PHASE 2.5 §9), and to the next-edition log otherwise. Until then the PDF is not the wording source for those pages. Say so in the row's recommendation.

**After the lock (release v1.2.5), every S1 and S2 difference needs <AUTHOR> too.** The manuscript was locked in PHASE 2.5 and the eBook was built from it, so a difference is a post-lock change. Keep the class (S1, S2, S3) in the report, but list every S1 and S2 item in `_Pipeline/P4_DECISIONS.md` alongside the S3 items (0.5), and apply it only when <AUTHOR> writes `Accept PDF`. <AUTHOR> may decide the S1 rows as a group (`All S1: Accept PDF`). The decision file is the approval; Part 0 doesn't write `MANUSCRIPT_REVISED.md` (that would trip the 0.1 stop).

If more than roughly 5% of paragraphs differ, or alignment fails for a whole section, stop and ask <AUTHOR> before applying anything. That usually means the wrong PDF, the wrong manuscript version, or a failed extraction.

## 0.4 Apply S1 and S2 changes

From release v1.2.5, apply only the S1 and S2 rows <AUTHOR> accepted in `_Pipeline/P4_DECISIONS.md` (0.3). Never apply a row marked `held: research delta` (0.3, #77).

1. Back up both files to `<CH_ROOT>/Governance/_Backups/<YYYYMMDD_HHMM>/Manuscript/` before the first edit.
2. **Markdown:** edit the affected text in place. Keep headings, anchors, figure references, and front-matter fields intact.
3. **DOCX:** edit the same text in place, keeping the existing paragraph and character styles, comments, and section breaks. Change only the runs that differ. Do not regenerate the DOCX from the Markdown.
4. Re-run the comparison. The only remaining differences must be S3 items (pending) and S4 noise. The MD and the DOCX must also match each other.

## 0.5 Resolve S3 items with <AUTHOR>

Present the S3 list (location, manuscript text, PDF text, why it is flagged, recommendation).

**The decision file (v1.1).** When <AUTHOR> isn't present, which is always the case in automated runs, write the list to `<CH_ROOT>/_Pipeline/P4_DECISIONS.md` as a table:

| # | Location (heading › paragraph) | Manuscript text | eBook PDF text | Why flagged | Recommendation | **Decision** |
|---|---|---|---|---|---|---|

- Leave **Decision** blank. <AUTHOR> writes `Accept PDF`, `Keep manuscript`, or `Defer — <initials>`, then requests a re-run.
- On every run, read this file first if it exists:
  - Apply each decided row as below, and carry blank rows forward.
  - Rename the file to `P4_DECISIONS_applied_<YYYYMMDD_HHMM>.md` once every row is decided and applied.
  - Rows whose PDF text no longer matches (because the PDF was re-exported) are re-evaluated, not applied.
- `MANUSCRIPT_SYNCED.md` can't be written while a row is blank.

For each item <AUTHOR> chooses:
- **Accept the PDF wording** → apply it to MD and DOCX (and the Glossary or FigureRegistry, if affected). **Exception (#77):** a row marked `held: research delta` is not applied. It stays in the decision file, and Part 0 writes `MANUSCRIPT_SYNC_INCOMPLETE.md` with `Waiting: research delta (MANUSCRIPT_REVISED + PHASE 2.5)` until the delta audit re-locks the manuscript with that wording (or <AUTHOR> changes the decision to `Keep manuscript`). A held row counts as decided but not applied, so the file is not renamed while one remains.
- **Keep the manuscript wording** → the eBook layout is wrong; list it as a layout fix for the eBook InDesign book (and the print book, if it carries the same text). The PDF must be re-exported and Part 0 re-run for the chapter before the gate passes.
- **Defer** → allowed only for non-substantive items, recorded with <AUTHOR>'s initials. A deferred item blocks nothing, but it is carried into the PHASE 7 release checklist.

## 0.6 Version and impact

- Increment `chapterVersion` in `Governance/<ChapterName>_VersionMetadata.json` (patch level: e.g. `1.0` → `1.0.1`), set `revisionDate`, and add a `majorChanges` entry: `"Manuscript synced to final eBook PDF: <n> wording changes, <n> structural"`. If nothing changed, leave the version alone and record `no differences`.
- Update the manuscript entries in `Governance/<ChapterName>_ArtifactManifest.json`.
- **Downstream impact list.** Search the chapter's derived artifacts for the old wording of every applied change and list each hit in the sync report: ReviewPacket, ReferenceGuides, Workbook (the exercise DOCX, and every exercise ID the manuscript mentions against `_BookGovernance/Workbook/Workbook_ExerciseRegistry.json`; see PHASE 3W §3. If the registry, or this chapter's entries, don't exist yet, record **"exercise-ID check pending (no registry)"** in the sync report. That is non-blocking here, because PHASE 3W W3 must create the entries and run the check before `WORKBOOK_READY.md` is written), Training, Slides, InDesign prep (pull quotes, sidebars), Audiobook narration script, eBook HTML blocks, Marketing Intake (claims registry, terminology lock, voice samples), and the PHASE 1 RAG packet. Do **not** edit them here. PHASE 4 Part A reads the updated manuscript, and PHASE 5 rebuilds RAG from it; the others go to <AUTHOR> as proposed follow-ups. Mark verbatim quotations (pull quotes, voice samples, claims) as **must fix before release**; they are checked again in PHASE 6.5 and PHASE 7. Narration items are cleared when PHASE 6.9 rebuilds the script from the Kindle output. **Freeze chapters (#42): one refresh, after the final lock.** Files that quote the manuscript word for word (training materials, reference guides, marketing intake, callouts and pull quotes, the design packet's copies) are brought in line once, from the final lock Part A builds from (0.8), before PHASE 5. That is their last wording update, so they are not refreshed after each small layout edit between the lock and Part 0.
- **Print cross-check (<AUTHOR>, evidenced by Part 0P; v3.4).** Cite the latest `_BookGovernance/PrintQA/<ChapterName>_PrintQA.md`. Its text drift section shows whether the print PDF carries the same wording as the eBook PDF. <AUTHOR> confirms each remaining difference as print-only, and logs it in `<CH_ROOT>/<ChapterName>_PrintOnlyDifferences.md`, or has it fixed in the print InDesign book. If no print PDF is uploaded yet, record "print cross-check pending (no print PDF)". Part 0 does not block on print; Part A does, for a chapter with a lock (Step 0V). The answer is recorded.

## 0.7 Chapter audit spot check (PHASE 0.9, Mode P)

Run this before writing the sync report. If Part 0 changed any wording, run PHASE 0.9 Pass 1 → Pass 2 on the synced manuscript against the book ledger and `Audit_CanonicalTerms.json`, update the ledger with this chapter's entries, and add the result to the sync report (counts by severity, run ID). If nothing changed, record "spot check not needed".

A **blocking** finding is handled like an S3 item: <AUTHOR> decides; a wording fix is a `MANUSCRIPT_REVISED.md` change (PHASE 2.5 section 0, path 2); then the layouts carry it, the PDF is re-exported, and Part 0 re-runs. Major and minor findings are carried into the Mode D final delta. For a freeze chapter (#42) this check runs before the final lock is written, so <AUTHOR> decides major and minor findings here too; anything left over goes to the next-edition log (PHASE 2.5 §9), not to Mode D.

## 0.8 Sync report and trigger

Save `<CH_ROOT>/Manuscript/<ChapterName>_ManuscriptSync_<YYYYMMDD_HHMM>.md`:

- PDF source details and <AUTHOR>'s confirmation that it is final
- Counts by class (S1 / S2 / S3 / S4)
- Change log table: `# | Class | Location (heading › paragraph) | Manuscript (before) | eBook PDF (after) | Applied to MD | Applied to DOCX | Decision`
- S3 decisions, with any layout fixes sent back to the eBook (and print) InDesign book
- Version before → after, backup path
- Downstream impact list
- Print cross-check answer: the 0P report used (date, counts), and the print-only differences <AUTHOR> confirmed
- Audit spot check (0.7): run ID and counts by severity, or "not needed"
- `syncStatus: SYNCED | NO_DIFFERENCES | BLOCKED`

Then write the trigger (renaming any older one to `*_superseded_<timestamp>.md`):
- `Manuscript/Trigger/MANUSCRIPT_SYNCED.md` when `syncStatus` is `SYNCED` or `NO_DIFFERENCES`: no S3 item is pending, no blocking step-0.7 audit finding is open, MD and DOCX match the PDF and each other, and the version is recorded. From release v1.2.5 it also records the DOCX and MD SHA-256 hashes after the sync, the `MANUSCRIPT_LOCKED.md` it started from, and the post-lock changes <AUTHOR> accepted (count and decision file). With `NO_DIFFERENCES`, the hashes equal the lock's. Step 0 and PHASE 6.9 accept hashes that match either the lock or this file.
  - **`layoutNeutral: yes | no` (#79), on a line of its own.** `yes` when this sync was `NO_DIFFERENCES`, or applied **only** rows <AUTHOR> marked `Accept PDF` in `_Pipeline/P4_DECISIONS.md`. In both cases the manuscript only moved toward the PDFs <AUTHOR> verified in InDesign. `NO_DIFFERENCES` is always `yes`, including the re-sync after an errata or `MANUSCRIPT_REVISED.md` re-lock: those cases come with a re-exported PDF, which stales an older sign-off on its own. (A `held: research delta` row is never applied, and while one remains, Part 0 writes `MANUSCRIPT_SYNC_INCOMPLETE.md`, not this file.) `no` when Part 0 changed the MD or DOCX in any other way. Step 0V reads this line.
- `Manuscript/Trigger/MANUSCRIPT_SYNC_INCOMPLETE.md` otherwise, listing what is blocking.

**The final-lock line (freeze chapters, 2026-11-16, #42).** Tools read `MANUSCRIPT_SYNCED.md` line by line, so `docxSha256:`, `mdSha256:` and `hashesEqualLock:` each stay on a line of their own. When the chapter's lock carries `freezePilot:`, the first `MANUSCRIPT_SYNCED.md` Part 0 writes for it also carries:

```
finalLock: yes — <ISO date-time>, PHASE 4 Part 0 (#42); read-only from here, errata only (PHASE 2.5 §9)
```

That line is the final lock; there is no separate file. **"Once" means once before Kindle** (confirmed by <AUTHOR>, 2026-11-17). "Part A has built Kindle from it" means `Kindle/<ChapterName>_Kindle.docx` exists and is newer than the standing `MANUSCRIPT_SYNCED.md`. Until then: Step 0V is <AUTHOR>'s last look at the layouts, so a re-export made during 0V, before Part A has run, is still part of this Part 0. It may carry small edits, and Part 0 then writes a new final-lock file that supersedes the first. The final lock Part A builds Kindle from is the one that stands. After that, a confirm-only re-run keeps its date and adds `(confirmed <date>)`. An errata re-sync writes a new date and `errata NE-<nnn>`. A chapter without `freezePilot:` writes no `finalLock:` line.

**Re-run rule:** if <AUTHOR> re-exports the eBook PDF after further edits, at any point up to PHASE 7, Part 0 runs again for that chapter, PHASE 4 Part A is rebuilt from the updated manuscript, and PHASE 6.9's stale rule applies (a chapter already recorded is recorded again in full there).

**After Part A has built Kindle from the final lock (#42), a re-run only confirms.** A re-exported eBook PDF (a layout fix, a repaired figure) re-runs Part 0, which must find `NO_DIFFERENCES`. It accepts no wording: a difference is either a layout error (`Keep manuscript`: fix the layout and re-export) or, for a major error, the errata step (PHASE 2.5 §9). `Accept PDF` is not offered.

## 0R. References re-check (report-only, v3.3)

Right after `MANUSCRIPT_SYNCED.md` is written, re-run the references check (PHASE 1 Step 10b) **without fixes**.
- **Output:** `_BookGovernance/References/<ChapterName>_ReferencesCheck.md`.
- **Findings:** each critical or major finding goes to <AUTHOR>.
  - A fix is a `MANUSCRIPT_REVISED.md` change (DOCX first, delta audit, new lock; PHASE 2.5 section 0, path 2). The layouts then carry it, the PDF is re-exported, and Part 0 re-runs.
  - **Freeze chapters (#42):** 0R runs after the final lock is written, and the references were finished before the lock, so a finding goes to the next-edition log. A citation that doesn't exist, doesn't resolve or doesn't support its sentence is a major error: errata step (PHASE 2.5 §9).
  - Findings don't block Part A. They are carried to PHASE 6.5 and PHASE 7.
  - Record the counts in the sync report.

## 0G. Glossary lock (v3.3)

The chapter's manuscript is now locked to its final eBook, so its glossary is finalised here, before Step 0:

1. **Back up** `Governance/<ChapterName>_GlossaryNormalized.json` to `Governance/_Backups/<YYYYMMDD_HHMM>/`.
2. **Refresh it from the synced manuscript:**
   - add terms the locked text now defines
   - update definitions whose wording changed
   - drop terms the manuscript no longer uses
   - keep the PHASE 2 fields (aliases, relatedTerms, References: Ch N)
   - add `"lockedFrom": "MANUSCRIPT_SYNCED <date>, version <chapterVersion>"`
3. **Apply the author's defining-chapter rules** in `_BookGovernance/Glossary/Glossary_Canonical.json` (`definedIn` / `primedIn` / `removeFrom`). See PHASE 2, Glossary Normalization. Never edit that file; <AUTHOR> owns it.
4. **Rebuild the book-level glossary** in `_BookGovernance/Glossary/` (reference implementation: `glossary_rollup.py` in `<LOCAL_TOOLS_ROOT>`):
   - `Master_Glossary.json` / `.md`: the **official** glossary. It holds only **locked** chapters (`MANUSCRIPT_SYNCED.md` newer than the eBook PDF), each term with its defining chapter's definition.
   - `Glossary_DriftReport.md`: an early warning across *all* chapters, covering:
     - the same term defined differently
     - name variants
     - alias collisions
     - terms to remove
     - terms not yet in the back-matter glossary, and back-matter definitions that differ
5. **Send every new conflict involving this chapter to <AUTHOR>,** with a recommendation of which chapter should define the term. These don't block Part A.
6. **Record the glossary lock in the PHASE 4 checklist:** terms added, changed, and removed, plus conflicts raised.

The back-matter glossary (e.g. `BackMatter/Glossary/GLOSSARY.docx`) is <AUTHOR>'s document. The drift report lists what it is missing or where it differs; nothing writes to it automatically.

## 0P. Print vs. eBook QA (report-only, v3.4)

> **v1.3.0: optional independent review.** After 0P's own deterministic check, <AUTHOR> may run `COPILOT_HANDOFFS/COPILOT_PRINT_PDF_REVIEW.md` and save `Governance/Copilot/COPILOT_PRINT_PDF_REVIEW_<YYYYMMDD>.md`. Claude verifies each finding against the print PDF and adds the confirmed ones to the 0P drift list, which must be closed before Part A for a chapter with a lock (Step 0V). It is a semantic and visible-artifact check; it does not replace 0P, InDesign preflight, the printer's specification check, embedded-font and colour-space inspection, bleed and trim checks, or a physical proof.

**Why:** <AUTHOR> lays out the print book in its own InDesign book. Wording can drift between the print and eBook layouts, and print has layout problems the eBook doesn't. This check catches both before release. It is deterministic (no LLM), and the reference implementation is `print_check.py` in `<LOCAL_TOOLS_ROOT>`.

**Hard input: the print PDF.** When a section's print layout is finished, <AUTHOR> exports it from the print InDesign book as a high-fidelity print PDF: 7×10 in trim, with bleed on the top, bottom, and outside edge (0.125 in), no printer's marks. Upload it to:
- **Chapters:** `<CH_ROOT>/InDesign/<ChapterName>_Print7x10.pdf`
- **Front matter:** `<BOOK_ROOT>/FrontMatter/Final/<Section>/InDesign/<Section>_Print7x10.pdf`

Keep one print PDF per folder. Rename an older export to `*_superseded_<timestamp>.pdf`, which the check skips. The matching final eBook PDF must also be present: for chapters `<CH_ROOT>/eBook/<ChapterName>_eBook.pdf` (or `_eBookPDF.pdf`; 0.1), for front matter the section-local `<BOOK_ROOT>/FrontMatter/Final/<Section>/eBook/*.pdf`. Without both PDFs, 0P doesn't run. Without a print PDF, 0P is **pending**, not failed.

**What is checked:**

1. **Text drift (eBook → print):** the print text inside the trim is compared word by word with the final eBook PDF.
   - Ignored: line breaks, hyphenation, and spacing (wording falls differently on print spreads), plus running heads and folios.
   - Skipped: print-only differences <AUTHOR> has logged in `<ChapterName>_PrintOnlyDifferences.md` (next to the section's folders, e.g. `<CH_ROOT>/<ChapterName>_PrintOnlyDifferences.md`). Log each one as a quoted phrase, e.g. `"see the facing page"`.
2. **Layout (print PDF only):**
   - widows, orphans, runts (one-word last lines), and headings stranded at a page bottom
   - 3+ stacked hyphens, and doubled words
   - text inside the 0.25 in safe zone or across the trim
   - trim size (7×10 in) and bleed (at least 0.125 in at the top, bottom, and outside edge; none is needed at the spine), and no printer's marks (the page must not be larger than the bleed)
   - fonts that aren't embedded, or are Type3
   - images under 300 ppi effective, and RGB images
   - blank pages

**Report:** `<BOOK_ROOT>/_BookGovernance/PrintQA/<ChapterName>_PrintQA.md` + `.json`: counts, text similarity, the text drift table (eBook page, print page, both texts), and the layout findings by page. It is written at book level, so it covers protected chapters too.

**Severity:**

| Severity | Meaning | Examples |
|---|---|---|
| **Text: check** | A difference of 3+ words | Reworded sentence, added or dropped line |
| **Text: minor** | A difference of 1–2 words | One changed, added, or dropped word |
| **Layout: error** | A print blocker | Wrong trim size, text across the trim, font not embedded, image under 200 ppi |
| **Layout: warn** | Look at it, then fix or accept | Widow, orphan, runt, stranded heading, stacked hyphens, doubled word, safe zone, bleed under 0.125 in at the top, bottom, or outside edge, printer's marks exported, Type3 font, image at 200–299 ppi |
| **Layout: info** | Observation only | RGB image (check the printer's spec), blank page (intentional?) |

The layout checks are heuristics: they point at places to look, not at certain faults.

**Expected flags (workbook print, 2026-11-16/17, #47; MASTER section 10).** This applies to the workbook print PDF only, not the chapter print book. The workbook's PART thumb tabs bleed by design, so safe-zone warnings on them are expected and count as accepted by house rule, with no per-item note; so are runts in prompt lines and the colour step-number buttons. The check still flags them; they are recorded as expected, not open (PHASE 3W W2b). A layout error (for example text across the trim) is never covered, and any other layout problem is still raised.

**What to do with findings:**
- **Text difference, print is wrong:** fix the print InDesign book and re-export the print PDF.
- **Text difference, print is right** (the wording should reach the manuscript): fix the eBook InDesign book and re-export the eBook PDF. Part 0 re-syncs the manuscript (0.5's "Accept the PDF wording" path), and 0P re-runs. For a freeze chapter (#42) this works only before Kindle (0.8); after Part A has built from the final lock, the manuscript is the reference, so the print is the one fixed, unless the difference shows a major error (errata, PHASE 2.5 §9).
- **Text difference that belongs only in print** (e.g. a page reference): <AUTHOR> logs it in `<ChapterName>_PrintOnlyDifferences.md`, and the next run skips it.
- **Layout error or warning:** fix it in the print InDesign book and re-export, or, for a warning, <AUTHOR> accepts it in writing (in the PHASE 7 checklist, beside the item).

Nothing in 0P edits a layout or a manuscript.

**Re-run rule:** 0P re-runs automatically whenever the print PDF or the eBook PDF changes, once both have been quiet for 5 minutes. <AUTHOR> is emailed when the findings change (and if the check fails to run). Run it by hand with `print_check.py <ChapterName>` (or `--all`).

**Workbook variant:** the same check covers the print workbook, when the workbook profile ships print (PHASE 3W W2b), in either profile location:
- `book-root`: print PDFs go to `<WORKBOOK_BOOK_ROOT>/InDesign/`. `<eBook stem>_Print7x10.pdf` is checked against that section's workbook eBook PDF; any other `*Print*.pdf` there is checked against the assembled workbook eBook (the assembled export at `<WORKBOOK_BOOK_ROOT>` if present, else `_BookPublication/<BOOK>_WORKBOOK_EBOOK/<BOOK>_Workbook_eBook.pdf`).
- `chapter`: `<CH_ROOT>/Workbook/<ChapterName>_Workbook_Print*.pdf` is checked against `<CH_ROOT>/Workbook/<ChapterName>_Workbook_eBook.pdf`.

Reports: `_BookGovernance/PrintQA/Workbook_<eBook stem>_PrintQA.md` or `Workbook_PrintQA.md` (`book-root`), `<ChapterName>_Workbook_PrintQA.md` (`chapter`). The workbook eBook is 8.5×11 in and its print is 7×10 in; that is expected, not drift. Workbook findings are closed in PHASE 3W, not here.

**Gate:** 0P is non-blocking for Part 0. From v1.3.0 it must be **closed before Part A** for a chapter that has a lock (Step 0V below), and, for every section, before PHASE 6.5 and PHASE 7 (a later print re-export re-opens it):
- the latest report is newer than both PDFs;
- it shows **0** text differences to check and **0** layout errors;
- every minor text difference and every warning is fixed, logged as print-only, or accepted by <AUTHOR> (the thumb-tab, prompt-line runt and step-button warnings W2b records as expected count as accepted, 2026-11-16/17, #47).

Record the latest 0P counts in the PHASE 4 checklist.

## Part 0 exit gate

Part 0 itself needs only the final eBook PDF and the manuscript (MD and DOCX); it writes `MANUSCRIPT_SYNCED.md` above, then runs 0R and 0G. 0P runs on its own trigger (the print PDF, paired with the chapter's eBook PDF or, for front matter, `FrontMatter/Final/<Section>/eBook/*.pdf`) and doesn't gate Part 0; for a chapter with a lock it gates Step 0 and Part A through Step 0V. Step 0 may begin only when that trigger exists and is newer than the eBook PDF (`eBook/<ChapterName>_eBook.pdf`, or `_eBookPDF.pdf`).

---

## 0V. Author layout verification (v1.3.0; chapters with a lock)

**Why:** <AUTHOR> is the graphic designer and checks the eBook and the print book (chapter and workbook) in InDesign for final anomalies before anything is derived from them. The Kindle build (and, in PHASE 6.9, the audiobook) comes from the same words, so it waits until the manuscript (DOCX and MD), the eBook and the print book (and the workbook's) agree and are final. Nothing in this step edits a layout or a manuscript; <AUTHOR> makes any change in InDesign (or in the DOCX, through `MANUSCRIPT_REVISED.md`) and re-exports. For a freeze chapter (#42), a small wording edit is made in the layouts only, and the re-export's Part 0 run syncs it (this is still before Kindle, 0.8); a claim, number or citation problem found now goes through errata if it meets the major-error criteria (PHASE 2.5 §9), and to the next-edition log otherwise.

**What <AUTHOR> does:**
1. Check the chapter's eBook and print layouts, and the workbook's eBook and print layouts if the chapter has a workbook, and fix what needs fixing. If you ran the optional Copilot print review, use its confirmed findings as a checklist; it is not a substitute for your eye.
2. Re-export the PDFs (eBook PDF to `eBook/`; print PDF to `InDesign/<ChapterName>_Print7x10.pdf`; workbook PDFs as PHASE 3W W2 says). Part 0 and 0P re-run by themselves.
3. When you are satisfied, **create `Manuscript/Trigger/LAYOUT_VERIFIED.md` yourself**. Claude never writes it.

```
# LAYOUT_VERIFIED — <ChapterName>
verifiedOn: <date>
verifiedBy: <initials>
ebookPdf: eBook/<file>
printPdf: InDesign/<ChapterName>_Print7x10.pdf
workbookEbookPdf: <path> | N/A (no workbook for this chapter)
workbookPrintPdf: <path> | N/A (workbook ships eBook only)
printOnlyDifferences: logged in <ChapterName>_PrintOnlyDifferences.md | none
acceptedWarnings: <listed in the PHASE 7 checklist> | none
statement: I checked the eBook and print layouts (chapter and workbook) in InDesign. The wording is final, and the DOCX, MD, eBook and print agree.
```

**What the pipeline checks before Part A starts** (any failure writes `Manuscript/Trigger/LAYOUT_VERIFY_INCOMPLETE.md` naming it, and Part A and PHASE 5 do not start):
- `LAYOUT_VERIFIED.md` exists and is **newer than** the eBook PDF, the print PDF, the workbook PDFs and `MANUSCRIPT_SYNCED.md`; a later export, or a manuscript change not marked `layoutNeutral: yes` (below), makes it stale (rename it `LAYOUT_VERIFIED_superseded_<timestamp>.md`; <AUTHOR> confirms again). **Exception (#79):** the sync file may be newer than the sign-off when **every** `MANUSCRIPT_SYNCED*.md` written after the sign-off, including superseded copies, says `layoutNeutral: yes` (0.8): a `NO_DIFFERENCES` confirmation, or only <AUTHOR>'s own `Accept PDF` rows. The sign-off must still be newer than every PDF. A file written before #79 has no such line. Read it as `yes` only when its own `syncStatus:` is `NO_DIFFERENCES`, or its sync report shows that only `Accept PDF` rows were applied. Otherwise it counts as `no`, and <AUTHOR> signs again.
- Part 0's `syncStatus` is `SYNCED` or `NO_DIFFERENCES`, with no S3 item pending.
- DOCX = MD (`docx_md_sync.py` dry run: 0 rewritten, 0 dropped).
- **0P is closed** (latest report newer than both PDFs; 0 text differences to check; 0 layout errors; every minor difference and warning fixed, logged as print-only, or accepted by <AUTHOR>).
- **The workbook is solid:** `Workbook/Trigger/WORKBOOK_READY.md` is current (not superseded, and the PDF hashes it records match the uploaded workbook PDFs, per PHASE 3W) or `WORKBOOK_NOT_APPLICABLE.md` exists, and the workbook's print QA (PHASE 3W W2b) is closed when the workbook ships print.
**Then, in order:** Step 0C congruency pass 1 → Part A (Kindle) → congruency pass 2 → PHASE 5. The audiobook comes last of all, in PHASE 6.9, after PHASE 6.5. Protected sections (Ch1 to Ch5) are run with Claude in chat; the runner never processes them.

---

## 0C. Congruency check (Step 0C, pass 1; report-only; v1.2.6)

**When:** after Part 0 (with 0R, 0G and 0P) and Step 0V have finished and before Part A. It needs the sections' inputs to exist: the manuscript (DOCX and MD), the final eBook PDF, and the print PDF. Passes 1 and 2 leave out the narration script: it is rebuilt from the Kindle output in PHASE 6.9, so it is not current before then. PHASE 6.9's pass checks it.

**What it does** (deterministic, no LLM; `<LOCAL_TOOLS_ROOT>/congruency_check.py <ChapterName> --pass 1`). It reuses the Part 0 text comparison, the 0P print QA result, and the audiobook QA text rules:

| Check | Compares | Reported as |
|---|---|---|
| Manuscript DOCX ↔ MD | the canonical DOCX with its replica | differences with the text on each side, and changed numbers |
| Manuscript ↔ eBook PDF | the same wording as Part 0, normalised | differences with the page |
| eBook PDF ↔ print PDF | the latest 0P result (0P is re-run if it is older than either PDF) | differences with both page numbers, and the layout error count |
| Manuscript ↔ narration script (**pass 3 only**, PHASE 6.9, 2026-11-16; pass 2 in v1.3.0) | what the narrator is told to read | differences with the segment id; narration-only descriptions (figures, the spoken pointer in place of references) show up here and are accepted once |
| Manuscript ↔ workbook | exercise number and title in the manuscript heading, the exercise registry, the workbook DOCX/MD and the print IDML | any number or title that disagrees |
| Freshness | every file against `MANUSCRIPT_LOCKED.md` (both hashes; a newer `MANUSCRIPT_REVISED.md` is an informational row, #48), or against a newer `MANUSCRIPT_SYNCED.md` when Part 0 changed the manuscript after the lock with <AUTHOR>'s decision and the manuscript still matches its hashes (the file dates only for a sync with no hash lines); a derived file older than the manuscript is listed, as information when the lock has hashes (the text legs decide) and as a hold only when it has none (passes 1 and 2 do not list the narration script; the PHASE 6.9 pass does) | the stale-file list |

Folios, footnote numbers, figure labels, pull quotes that repeat body text, and text that only moved are not differences.

**Output:** `<BOOK_ROOT>/_BookGovernance/CongruencyQA/<ChapterName>_Congruency.md` and `.json`: a status row for each format, every difference with its page or segment, the stale-file list, and the verdict:
- **PASS:** no stale file, no missing input, and every difference is either gone or accepted.
- **HOLD:** anything else. The report says why.

**Deciding a HOLD.** <AUTHOR> reads the report and, for each difference, either fixes the file that is wrong (the manuscript through `MANUSCRIPT_REVISED.md`; a layout in InDesign; the script in the Audiobook folder) and re-exports, or accepts it as intended. For a freeze chapter (#42) the final-locked manuscript is the reference, so the file that is wrong is the format, unless the difference shows a major error (errata, PHASE 2.5 §9). Accepting is `congruency_check.py <ChapterName> --accept "<reason>"`, which records the currently reported differences in `CongruencyQA/<ChapterName>_Accepted.json`; it applies only to the differences shown in the report, never with `--all`. To accept only some, add `--keys K1,K2` (the Key column of the report). Read each difference first: a wording difference between formats is a real error until you have decided otherwise.

**Numbers.** Each text check also compares numbers by value ("three", "3" and "3rd" agree; "three" and "4" do not). A number that differs while the words around it match is reported as "number differs", with the words before and after. Numbers in the reference list are left to the references check, and in the narration script numbers above 100 (years, page ranges) are skipped, because they are read aloud differently. The check re-runs on its own when an input changes (HOW_TO_RUN, Step 5c).

**Gate:** Part A starts only when the latest pass 1 report for the chapter is PASS and is newer than every input. A section without a lock is checked and reported, and is never held by it. Ch1 to Ch5 of the first book are locked now (2026-11-16), so the gate applies to them; they are protected, so the runner never processes them, and <AUTHOR> runs Part A for them with Claude in chat.

**Pass 2** (after Part A, step 9b) is the same check plus the Kindle DOCX against the manuscript. PHASE 5 and PHASE 6.5 start only on a pass 2 PASS. From 2026-11-16 it no longer includes the narration script or the audiobook QA result; PHASE 6.9's pass checks those.

---

## 0. Dependency check (right after Step 0C, before anything else in Part A)

PHASE 4 depends on finished design work, because Kindle content is built from the eBook structure and the exported figures — not from the design HTML. Confirm, and stop if any item fails:

| Dependency | Source | Produced by |
|---|---|---|
| **`MANUSCRIPT_LOCKED.md` exists, and the DOCX and MD hashes match it or the newer `MANUSCRIPT_SYNCED.md`** (release v1.2.5) | `Manuscript/Trigger/` | PHASE 2.5 / PHASE 4 Part 0 |
| **Step 0C (congruency check, pass 1) is PASS and newer than every input** (v1.2.6; not required for a section without a lock) | `_BookGovernance/CongruencyQA/` | PHASE 4 Step 0C |
| **`MANUSCRIPT_SYNCED.md` exists and is newer than the eBook PDF** | `Manuscript/Trigger/` | PHASE 4 Part 0 |
| `DESIGN_READY.md` exists: written by PHASE 3.5 with its Kindle Readiness section checked, or attested by the final eBook upload (v3.3), in which case confirm the §13 items here and that every `aiGenerated: true` figure is `approved` and finished (v1.3.0) | `DesignPacket/Trigger/` | PHASE 3.5 §13 / upload |
| Final manuscript text and version (synced to the eBook PDF) | `Manuscript/`, `Governance/<ChapterName>_VersionMetadata.json` | PHASE 1 / 2, updated in Part 0 |
| Final eBook HTML + metadata (structural backbone) | `eBook/` | PHASE 1, designed in PHASE 3 |
| Final FigureRegistry (numbering, captions, alt text) | `Governance/` | PHASE 2, reconciled in PHASE 3 |
| **Exported figure images, no placeholders** | `DesignPacket/figures_export/` | PHASE 3 (Claude Design + <AUTHOR>'s manual work) |
| Pull quotes | `InDesign/` | PHASE 1, final after PHASE 3 |
| eBook layout complete; final eBook PDF uploaded | `DesignPacket/`, `eBook/` | PHASE 3 (manual) |
| **Print layout verified by <AUTHOR> in InDesign (Step 0V, v1.3.0)**: `Manuscript/Trigger/LAYOUT_VERIFIED.md` is current, the print PDF is uploaded, and 0P is closed. The print InDesign book lives in separate print folders; the uploaded print PDF and its 0P report are the evidence. Not required for a section without a lock | <AUTHOR>'s print folders; `InDesign/<ChapterName>_Print7x10.pdf`; `Manuscript/Trigger/LAYOUT_VERIFIED.md` | <AUTHOR> (PHASE 4 Step 0V); 0P |
| Glossary, Learning Metadata, Manifest | `Governance/` | PHASE 2 |

If a figure is still a placeholder, or the print/eBook work for the chapter is not finished, **do not build the Kindle files**. Record the blocker in the checklist with `gateStatus: FAIL` and return the chapter to PHASE 3.

## Build profile (declare before starting)

| Toggle | Default | Notes |
|---|---|---|
| `includeConceptCards` (Reference Guides) | on | |
| `includePracticeSection` (Workbook exercise) | on | Exercise text only. The workbook itself is an eBook PDF + print book with no Kindle edition (PHASE 3W). |
| `includeInstructorNotes` | **off** | Reader edition. Turn on only for a facilitator edition. |
| `includeFurtherExploration` (Marketing seeds) | **off** | Allowed only for seeds whose frontmatter shows `status: approved` and `voiceCheck: passed`. Seeds with `status: draft` are never published. |

---

## 1. Gather all final chapter assets (PHASE 1–3.5)

Pull ONLY from `<CH_ROOT>`:

- `Manuscript/` (authoritative text)
- `eBook/` (**structural backbone**: HTML blocks, EPUB formatting, TOC entries, section anchors, eBook metadata. For legacy chapters whose PHASE 1 HTML sits in `Kindle/`, use that file and note it in the checklist.)
- `ReviewPacket/` (summary, definitions, glossary terms)
- `ReferenceGuides/` (concept breakdowns)
- `Workbook/` (exercise text only, no DOCX formatting)
- `Training/` (only if `includeInstructorNotes` is on)
- `Slides/` (semantic outline, not images)
- `Audiobook/` (segment markers, used for anchor cross-check only)
- `InDesign/` (pull quotes, section headers; not the print PDF)
- `DesignPacket/` (figure files, figure prompts, layout notes, DSM-derived components)
- `Marketing/Seeds/` (only if `includeFurtherExploration` is on and the seeds are approved)
- `Governance/` (GlossaryNormalized, LearningMetadata, FigureRegistry, VersionMetadata)

These are the **final, locked** assets. Do not edit them.

## 2. Map eBook HTML to DOCX styles (global style map)

| HTML | DOCX style |
|---|---|
| `<h1>` | Heading 1 (Chapter Title) |
| `<h2>` | Heading 2 (Major Section) |
| `<h3>` | Heading 3 (Subsection) |
| `<p>` | Body |
| `<blockquote>` | Quote |
| `<figure>` / `<figcaption>` | Figure placeholder or image + Caption |
| `<aside>` | Callout (or Sidebar, if the book uses sidebars) |
| DSM callouts (`callout-info`, `tip-card`, `summary-box`, …) | Callout |

Preserve semantic hierarchy, inline emphasis, paragraph spacing, indentation, lists, and section breaks. Everything must be EPUB-safe and Kindle-friendly (no fixed widths, no floating text boxes, no tables used for layout).

## 3. Insert chapter front matter

- Chapter title and number
- Part / Lesson / Core Value
- Short chapter summary (ReviewPacket)
- Optional: 1–2 pull quotes (InDesign prep; verbatim, with no quotation marks around the book's own words; the Quote and Callout styles must not add marks)

## 4. Insert main manuscript body

- The manuscript text is authoritative (after Part 0, it matches the final eBook PDF); the eBook HTML supplies structure only. If they differ, the manuscript wins, and the difference is logged in the checklist for PHASE 2's owner.
- Insert figure placeholders or images wherever the FigureRegistry places a figure.
- Captions come from the Governance FigureRegistry (titles, descriptions).
- **Linked footnotes (<AUTHOR>, 2026-11-16/17, #47; MASTER section 10).** Every citation marker links to its entry in the chapter's References and the entry links back; every lettered note pointer ("(see Footnote A)") links to its note and back.
  - Build them as DOCX bookmarks plus internal hyperlinks, never as Word footnote objects.
  - Ids are chapter-prefixed (for example `ch7-ref-12`, `ch7-ref-12-back`, `ch7-note-a`), so the book package (B2) has no collisions.
  - A link wraps the existing marker or label and adds no visible text, so the congruency check and the narrated text are unchanged. A rebuild that only adds links changes only `kindleDocxSha256` in the PHASE 6.9 script line, never its build time (PHASE 6.9 step 1).
  - Until the Kindle builder supports this natively (#46, #49), the links are added after the build, before step 9b (congruency pass 2), and the checklist says so.

## 5. Insert supporting materials (per build profile)

- **5A. Concept Cards:** Reference Guides as end-of-chapter cards.
- **5B. Practice Section:** the chapter's main workbook exercise.
- **5C. Instructor Notes:** appendix, only if toggled on.
- **5D. Further Exploration:** 1–2 pull-lines, 1 framework card, and a shortened newsletter excerpt, only if toggled on and approved.

## 6. Insert figures and images

Figures come from `DesignPacket/figures_export/` (PHASE 3), never from the `.dc.html` design files:

1. For each FigureRegistry entry, take `<ChapterName>_Fig<#>_<Name>.png`.
2. Convert to a Kindle-safe copy in `<CH_ROOT>/Kindle/figures/`: JPEG (or PNG where transparency matters), long edge 1600–2560 px, sRGB, under ~5 MB, no text smaller than roughly 9 pt at final size.
3. Insert it at the figure anchor from the eBook HTML, with the caption and alt text from the FigureRegistry.
4. Keep figure numbering identical to the FigureRegistry and the print edition.

A placeholder may be inserted **only** with <AUTHOR>'s explicit approval for that figure; record the approval in the checklist. Otherwise a missing figure is a `gateStatus: FAIL` (see Step 0).

## 7. Apply global DOCX styles

Title · Heading 1 · Heading 2 · Heading 3 · Body · Quote · Caption · Callout (· Sidebar, if the book uses sidebars). Styles must be Kindle-friendly.

## 8. Generate the Kindle HTML and metadata files

- `<ChapterName>_Kindle.html`: clean Kindle-safe HTML of the compiled chapter (same content and order as the DOCX), with the linked footnotes as `#` anchors using the same chapter-prefixed ids (2026-11-16/17, step 4)
- `<ChapterName>_KindleMetadata.json`: chapterNumber, chapterTitle, part, lesson, coreValue, TOC entries, section anchors, figure anchors, footnote and note anchors (2026-11-16/17), alt text, language, version (from VersionMetadata), buildProfile

## 9. Save outputs

Save all three deliverables to `<CH_ROOT>/Kindle/`. If a file of the same name exists, back it up to `<CH_ROOT>/Governance/_Backups/<YYYYMMDD_HHMM>/Kindle/` first, and increment the version in `Governance/<ChapterName>_ArtifactManifest.json`.

## 9b. Congruency check, pass 2 (after Part A)

Once the Kindle files are saved, run `congruency_check.py <ChapterName> --pass 2` (the local watcher also runs it by itself once its inputs exist). It repeats the pass 1 checks and adds the Kindle DOCX against the manuscript. PHASE 5 and PHASE 6.5 start only on PASS. Record the verdict in the checklist.

## 10. Produce PHASE 4 checklist

Save as `<CH_ROOT>/<ChapterName>_PHASE4_KindleChecklist.md`. Include:

- Part 0 manuscript sync: eBook PDF used, `syncStatus`, change counts, version before → after, link to the sync report (a missing PDF is recorded here as the blocker, with `gateStatus: FAIL`)
- PHASE 3.5 completion: `DESIGN_READY.md` from PHASE 3.5, or attested by the upload (v3.3)
- 0R references re-check: counts by severity, open critical/major findings (non-blocking)
- 0G glossary lock: terms added / changed / removed; conflicts raised for <AUTHOR> (non-blocking)
- 0P print QA: print PDF used, report date, counts (text check / minor, layout error / warn), or "pending (no print PDF)" (blocking for a chapter with a lock, Step 0V; otherwise must be closed before PHASE 6.5)
- All assets gathered (list any legacy-path substitutions)
- Build profile used
- All sections included
- Step 0 dependency check result (list anything missing)
- Figures inserted, with the source image for each (list any approved placeholder)
- Linked footnotes (2026-11-16/17): citations ↔ References and lettered notes ↔ notes, counts linked both ways, any unlinked marker, and whether the links were added natively or after the build (#46, #49)
- Styles applied
- TOC generated
- Metadata added
- Deliverables saved (DOCX, HTML, metadata, `Kindle/figures/`) and manifest updated
- Any missing elements
- Recommendations for PHASE 5 (RAG rebuild)
- Part 0 step 0.7 audit spot check result
- Step 9b: congruency pass 2 verdict and report date
- `gateStatus: PASS | FAIL`

---

# PART C — AUDIOBOOK: moved to PHASE 6.9 (2026-11-16)

The narration script, XTTS draft, <AUTHOR>'s recording, the audiobook QA and the congruency check that covers them now run in **PHASE 6.9** (`PHASE 6.9- Audiobook (Narration Script + Recording).md`), after PHASE 6.5. Each chapter is recorded in full there; there are no pickup re-records.

## Front matter, Parts, and back matter

Sections outside `/Chapters/` follow the same process with fewer inputs (manuscript + eBook only), writing to their existing folders:
- `/FrontMatter/Final/<Section>/Kindle/<Section>_Kindle.docx`
- `/Parts/<NNN>_<PartName>/Kindle/<PartName>_Kindle.docx`
- `/BackMatter/<Section>/Kindle/<Section>_Kindle.docx`

They must exist before Part B, since the book Kindle file needs front matter, Part openers, and back matter in reading order.

## PHASE 4 Part A exit gate

PHASE 5 may start for the chapter when `Manuscript/Trigger/MANUSCRIPT_SYNCED.md` exists, the pass 2 congruency report is PASS (v1.2.6; not required for a section without a lock), `Manuscript/Trigger/LAYOUT_VERIFIED.md` is current (v1.3.0; chapters with a lock), the PHASE 4 checklist shows `gateStatus: PASS`, and the chapter's Kindle deliverables exist.

---

# PART B — BOOK-LEVEL ASSEMBLY (<BOOK>_KINDLE_EBOOK)

Run once, when every chapter, front matter section, Part opener, and back matter section has a PHASE 4 Part A `PASS`. Output folder: `<BOOK_ROOT>/_BookPublication/<BOOK>_KINDLE_EBOOK/`.

## B0. Cross-chapter consistency and since-lock delta check (PHASE 0.9, Mode D; reduced in release v1.2.5)

**What B0 is now.** Each chapter's full content audit ran before design, in PHASE 2.5, and <AUTHOR> decided every finding. B0 doesn't repeat it. It checks two things only:

1. **Cross-chapter consistency.** Once every chapter has `MANUSCRIPT_LOCKED.md` and `MANUSCRIPT_SYNCED.md`, run PHASE 0.9's Consolidation over the whole book, using the latest ledger (the newest lock-audit run folder) and `Audit_CanonicalTerms.json`. It looks only for conflicts **between** chapters that were locked at different times: a definition, term form, list, threshold, equation, or figure number that two chapters now state differently, and cross-references between chapters that no longer resolve. Findings `Defer`red in a lock audit are closed here.
2. **What changed since each chapter's lock.** Compare each chapter's current DOCX and MD with its lock snapshot (`Manuscript/_Locked/`, hashes in `MANUSCRIPT_LOCKED.md`). For a chapter with no change, record "unchanged since lock". For a chapter that changed (an accepted Part 0 change, or an approved `MANUSCRIPT_REVISED.md` revision with its delta lock), run Pass 1 → Pass 2 on the changed paragraphs only, and confirm each change has its approval (the `P4_DECISIONS` row or the revision's approval line). An unapproved change is a blocking finding.

**Freeze chapters (#42): B0 never reopens them.** A final-locked chapter is read-only. A cross-chapter conflict that involves one goes to the next-edition log; the other chapter, if it is not final-locked yet, conforms to it through its own lock audit or REVISED section. Only a major error (PHASE 2.5 §9) reopens a final-locked chapter, through the errata step. The paragraph below applies to chapters without `freezePilot:`.

**B0 doesn't reopen the manuscript.** It is not a content audit, so a single-chapter finding (a style point, a minor term variant inside one chapter) is recorded, not fixed. A manuscript change is allowed only for a **genuine cross-chapter conflict**, and only with <AUTHOR>'s approval: <AUTHOR> chooses the version, the chapter that changes gets a `MANUSCRIPT_REVISED.md` section with the approval line, PHASE 2.5 re-locks it (delta audit), and the change goes through the eBook (re-export → Part 0 → Part A → PHASE 5 for that chapter). Then re-run B0. Never patch a synced manuscript by hand.

- Continue to B1 only when `_BookGovernance/Audit/Trigger/AUDIT_FINAL_CLEAR.md` exists and is newer than every chapter's `MANUSCRIPT_SYNCED.md`. It records the run ID, the chapters checked for consistency, and, per chapter, "unchanged since lock" or the approved changes checked.

## B1. Confirm the assembly inputs

- [ ] Every chapter has `Manuscript/Trigger/MANUSCRIPT_SYNCED.md`, still newer than its eBook PDF (re-run Part 0 and Part A for any chapter whose PDF was re-exported; for a freeze chapter that re-run only confirms, 0.8)
- [ ] Every chapter has `Kindle/<ChapterName>_Kindle.docx`, `_Kindle.html`, `_KindleMetadata.json`, and `Kindle/figures/`
- [ ] FrontMatter, Parts, and BackMatter Kindle DOCX files exist
- [ ] Reading order confirmed against the book TOC (front matter → Part I → its chapters → Part II → … → back matter)
- [ ] Every chapter is at the same edition version (VersionMetadata)
- [ ] `AUDIT_FINAL_CLEAR.md` exists and is newer than every chapter's `MANUSCRIPT_SYNCED.md` (B0)
- [ ] Every chapter has `MANUSCRIPT_LOCKED.md`, and every change since its lock is approved (B0, v1.2.5)

## B2. Build the manuscript

1. Concatenate in reading order into `<BOOK>_Kindle.docx`, keeping one consistent style set (Title, Heading 1–3, Body, Quote, Caption, Callout).
2. Rebuild a single book-level TOC from the chapter TOC entries; heading levels drive the Kindle navigation.
3. Renumber nothing: chapter and figure numbers stay as governed. Flag any collision instead of fixing it silently.
4. Resolve cross-chapter links to the book-level anchors. The footnote and note links keep their chapter-prefixed ids (step 4, 2026-11-17), so every link still resolves inside its own chapter; flag any id collision.

## B3. Build the book metadata

`<BOOK>_KindleMetadata.json`: title, subtitle, author (<AUTHOR>), publisher, language, edition, version, ISBN (if assigned), categories, keywords, description, cover file, reading order, and the full anchor map.

## B4. Produce the upload package

- `<BOOK>_Kindle.docx` — the KDP upload source
- `<BOOK>_Kindle.epub` — reflowable EPUB converted from the same DOCX, for validation and as an alternate upload
- `<BOOK>_Kindle.azw3` — Kindle Previewer proof copy
- `<BOOK>_KindleMetadata.json`
- `cover/<BOOK>_Kindle_Cover.jpg` (1600 × 2560 recommended)
- `<BOOK>_Kindle_AssemblyReport.md` — source files used, per-chapter versions, TOC depth, figure count, warnings

## B4b. Audiobook set: moved to PHASE 6.9 (2026-11-16)

`<BOOK>_AUDIOBOOK` is assembled in PHASE 6.9 book mode, once every narrated section has passed PHASE 6.9.

## B5. Workbook (not built here)

There is no Kindle workbook. Once B0 writes `AUDIT_FINAL_CLEAR.md`, the workbook's book-level eBook and print deliverables are assembled in PHASE 3W (W4–W5).

## B6. Hand off

> **v1.3.0: optional independent review.** After the Kindle files are built, <AUTHOR> may run `COPILOT_HANDOFFS/COPILOT_KINDLE_REVIEW.md` (the DOCX and a PDF of the Kindle Previewer view are the upload forms; EPUB is not a documented Copilot upload type) and save `Governance/Copilot/COPILOT_KINDLE_REVIEW_<YYYYMMDD>.md` (book level: `_BookGovernance/Copilot/`). Claude verifies each finding and records confirmed blocking ones in the assembly report; they must be fixed or accepted in writing before Part B passes. It does not replace EPUB validation (EPUBCheck), Kindle Previewer, or review on representative devices, which remain required.

PHASE 6.5 validates this package (EPUB, Kindle, metadata, figures, accessibility). Nothing is uploaded to KDP until <AUTHOR> signs off in PHASE 7.

## PHASE 4 Part B exit gate

- [ ] `<BOOK>_Kindle.docx`, `.epub`, `.azw3`, metadata, cover, and assembly report exist
- [ ] Kindle Previewer opens the proof with a working TOC and correct reflow
- [ ] Assembly report lists no unresolved warnings
- [ ] Assembly report records the final audit run ID
