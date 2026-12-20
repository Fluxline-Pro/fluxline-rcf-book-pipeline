# PIPELINE OVERVIEW (v1.5)

The reference for v1.5: steps, records, roles, folders and house rules. `HOW_TO_RUN.md` is the operating guide; the step files hold the procedures. Tokens are explained in `PLACEHOLDERS.md`.

**Why v1.5.** The first volume ran 12 chapters through v1.3.0's 15 phases. No chapter reached a signed PHASE 7 checklist. Protected chapters ran every phase in chat. Ten of twelve chapters went through the reopen chain (`MANUSCRIPT_REVISED` → `RERUN_P1` → `RERUN_P2` → `RERUN_P2.5`). The defects that would have blocked publishing were caught at volume assembly. So v1.5 keeps the checks that catch things, merges the ones that compare the same text, moves release work to the volume, and runs in chat.

## 1. Steps at a glance

| Step | File | Who | Ends with |
|---|---|---|---|
| Book audit (once per book or edition) | v1.3.0 PHASE 0.9 Mode F (unchanged) | Claude + <AUTHOR> | `AUDIT_CLEAR.md` |
| 1 Check | `STEP 1- Check.md` | Claude runs every content check in one pass; <AUTHOR> runs the Copilot research review (on by default; off in `MY_PIPELINE.md`) | one decisions list |
| 2 Lock | `STEP 2- Lock.md` | <AUTHOR> decides and edits; Claude applies, re-checks, builds the HumanSourceCheck; <AUTHOR> signs | `MANUSCRIPT_LOCKED.md` |
| 3 Layout | `STEP 3- Layout.md` | Claude builds the eBook pages and print IDMLs; <AUTHOR> makes figures, finishes InDesign, exports | format check PASS |
| 4 Final | `STEP 4- Final.md` | <AUTHOR> says "final"; Claude copies layout edits back and builds the Kindle files and narration script | `MANUSCRIPT_SYNCED.md` `finalLock: yes` |
| Volume Release | `VOLUME- Release.md` | Claude assembles and checks every edition; <AUTHOR> makes covers, signs, uploads, records | signed volume checklist |
| Optional | `OPTIONAL- Packet, RAG, Automation, Copilot.md` | on request | (no gate) |

**Gates per chapter:** three. They are research (the Copilot review plus the HumanSourceCheck; on by default, and recorded as `off (author setting)` when switched off in `MY_PIPELINE.md`), the lock, and the format check. The final lock is a step, not a gate: it runs when the format check passes and <AUTHOR> says "final".

### Author settings: `MY_PIPELINE.md`

The author's choices live in `<BOOK_ROOT>/MY_PIPELINE.md`, made by the setup chat (`START_HERE.md` at the repository root; template `templates/MY_PIPELINE_TEMPLATE.md`; every choice explained in `CUSTOMIZE.md`). **Claude reads it at the start of every step.** Either layout works: the setup prompt's two-column table or the template's three-column one (with the options listed). The first time, Claude follows `SETUP.md`. Then:

- **No `MY_PIPELINE.md` yet?** Claude stops before the step, offers the setup chat (`SETUP.md`), and changes nothing until the file exists. A book that ran on an older version gets one built from the choices it already uses, for <AUTHOR> to confirm.
- A module that is switched off (research review, source check, workbook, a format, audiobook, AI images, automation) is skipped. Claude records it as `skipped (author setting)` in the chapter's `_Pipeline/STATUS.md` and the volume checklist, never as missing.
- **AI-use level.** At `checks only`, Claude never edits the manuscript and never builds layouts; every decisions-list row is the author's to make, and Claude still runs the checks and the format check. At `by hand`, the step files are the author's checklist, and Claude acts only when asked.
- The research review and the source check are on unless the file says otherwise. The source check can be off only when the research review is off. The lock records both settings.
- The five "Rules that never change" in the template are not settings. If the file contradicts one of them, the rule wins, and Claude says so.
- Changing a setting applies from the next step. Locked chapters keep the settings they were locked with, unless <AUTHOR> names them.

## 2. Records and control files

**Kept** (written by Claude unless noted):

| File | Where | Written at | Read by |
|---|---|---|---|
| `<ChapterName>_LockDecisions.md` (decisions by <AUTHOR>) | `Manuscript/` | Step 1, filled in Step 2 | Step 2 |
| `<ChapterName>_Manuscript_REVIEW_<date>.docx` | `Manuscript/` | Steps 1–2 | <AUTHOR> (never a gate input) |
| `DeepResearch/` folder, `COPILOT_RESEARCH_STAGE1.md` and `COPILOT_RESEARCH_REPORT.md` (saved by <AUTHOR>), `RESEARCH_RECONCILIATION.md` | `DeepResearch/` | Step 1 | Step 2 |
| `<ChapterName>_HumanSourceCheck.md` (marks and signature by <AUTHOR>) | `DeepResearch/` | Step 2 | the lock |
| `MANUSCRIPT_LOCKED.md` (hashes, research and source-check lines, `finalLock: no`) | `Manuscript/Trigger/` | Step 2 | Steps 3–4 |
| `MANUSCRIPT_REVISED.md` (one line per reopen or erratum: date, sections, reason) | `Manuscript/Trigger/` | Step 2 §6, Step 4 §6 | the next lock |
| `<ChapterName>_FigurePrompts.md`, `FigureRegistry.json`, `VersionMetadata.json`, `GlossaryNormalized.json` | `Figures/`, `Governance/` | Steps 1–3 | Steps 3–4 |
| `<ChapterName>_FormatCheck.md` + `.json`, `<ChapterName>_Accepted.json` | `_BookGovernance/FormatCheck/` | Step 3 (watcher or on request) | Step 4, the volume checklist |
| `<ChapterName>_PrintOnlyDifferences.md` (by <AUTHOR>) | `<CH_ROOT>` | Step 3 | the format check |
| `MANUSCRIPT_SYNCED.md` (`finalLock: yes`) | `Manuscript/Trigger/` | Step 4 | the volume stage; everything that must not edit a final chapter |
| `KINDLE_BUILT.md` | `Kindle/Trigger/` | Step 4 | the volume stage |
| `<ChapterName>_NarrationScript.md` | `Audiobook/` | Step 4 | recording, audio check |
| `NEXT_EDITION_LOG.md` (Status by <AUTHOR>) | `_BookGovernance/NextEdition/` | any check after the final lock | errata |
| `Copilot_Waivers.md` (by <AUTHOR>) | `Governance/Copilot/` | as needed | Steps 1–2 |
| `STATUS.md` (one line per step, and anything open) | `_Pipeline/` | every step | <AUTHOR>, Claude |
| `<Volume>_ReleaseChecklist.md` (signed by <AUTHOR>) | `<RELEASE_ROOT>/QA/`, then `_FinalizedReleases/` | Volume | — |
| `<AUTHOR>_TODO.md` | beside `<BOOK_ROOT>` | any step | <AUTHOR> |

**Retired** (v1.3.0 → v1.5; full list and mapping in `MIGRATION_FROM_v1_3_0.md`):
- `APPROVE_EDITORIAL.md`, `WORKBOOK_SELECTION.md` (now decisions rows), `GOVERNANCE_READY.md`, `RESEARCH_CLEAR.md` (now the lock's `research:` line), `WORKBOOK_MANUSCRIPT_READY.md`, `WORKBOOK_READY.md`, `DESIGN_READY.md`, `LAYOUT_VERIFIED.md`, `RUN_CONGRUENCY.md`, `P4_DECISIONS.md`, `P3W_DECISIONS.md`, `AUDIOBOOK_READY.md`, `AUDIT_FINAL_CLEAR.md`;
- every `*_INCOMPLETE.md` (now `STATUS.md` and chat);
- every `RERUN_P<n>.md`;
- the per-chapter PHASE 7 checklist and `_FinalizedReleases/<ChapterName>_...`;
- `RAG_*_READY.md` and `MARKETING_READY.md` (optional work only).

## 3. Who decides what

| | Builds / prepares | Independent review | Technical validation | Decides |
|---|---|---|---|---|
| Content | Claude (Step 1) | research review (on unless `MY_PIPELINE.md` turns it off) | `references_check.py`, Pass 4 | <AUTHOR> (decisions, HumanSourceCheck) |
| Figures | Claude (prompts), Gemini / Firefly / Copilot (images) | optional Copilot design review | Photoshop (ppi, CMYK) | <AUTHOR> |
| eBook / print / workbook | Claude (eBook pages, IDMLs), InDesign | optional Copilot print review | the format check | <AUTHOR> ("final") |
| Kindle | Claude (Step 4) | optional Copilot Kindle review | the format check, Kindle Previewer (volume) | <AUTHOR> |
| Volume editions | Claude (builds) | optional Copilot publication review | each build's checks, KDP Previewer, the retailer's EPUBCheck | <AUTHOR> (signs, uploads) |
| Audiobook | <AUTHOR> (Audition) from Claude's script | — | the audio check (ACX + script) | <AUTHOR> |

**Nothing publishes itself.** Every generated item is a draft. Copilot output is evidence, never a verdict. Nothing edits a final-locked manuscript except errata.

## 4. How it runs

- **In chat.** <AUTHOR> asks; Claude runs the step, writes the records and says what's next. Claude checks each step's entry conditions from the files, not from memory.
- **Watchers** (optional, local, report-only): with the watcher, the format check runs on any book eBook or print PDF export, the audio check on any narration MP3 export, and the RAG refresh nightly (optional), with no author action. Workbook PDFs are not watched. The format check would measure them against the book's volume config and report false gutter and folio HOLDs, so for a workbook export <AUTHOR> says "I've exported". Claude then runs the check without the book's page positions (Step 3 §5) and checks the gutter, outside margins and folios by hand against the workbook's trim and page count. Without the watcher, <AUTHOR> says "I've exported" for every export.
- **Local scripts are not shipped.** The scripts the steps name (`references_check.py`, `docx_md_sync.py`, `congruency_check.py`, `ebook_paginate.py`, `ebook_print.py`, `acx_check.py`, `script_check.py`) are the original author's local tools and aren't in this repository. Without one, Claude does the same check by reading the text, and the report says "checked by reading, no script". The format check (`tools/format_check.py`) and the volume scripts (`tools/volume/`) are shipped.
- **The n8n runner** is reduced to those watchers and their emails. The v1.3.0 Chapter Pipeline workflow and its runner task are retired (`MIGRATION_FROM_v1_3_0.md` §4 step 3). Re-importing the workflows and changing the runner need <AUTHOR>'s approval. While the v1.3.0 runner is still live, it must ignore v1.5 chapters (add them to `protectedChapterFolders`).
- **Protected chapters** (the runner's `protectedChapterFolders`) are never edited by automation. Report-only checks still cover them.

## 5. Folders

As in v1.3.0 `MASTER_PIPELINE_OVERVIEW.md` §4, with these changes:
- `_BookGovernance/FormatCheck/` (new) replaces `PrintQA/` and `CongruencyQA/`. Those stay as history.
- `_BookPublication/<VOLUME>_RELEASE/` (new): one release folder per volume (`VOLUME- Release.md`).
- `_FinalizedReleases/` holds signed **volume** checklists.
- Chapter `Marketing/`, `RAG/`, `Training/`, `Slides/`, `ReviewPacket/`, `ReferenceGuides/` and `DesignPacket/` are created only when optional work runs.
- Print IDMLs live in each chapter's `Final/InDesign/` (book) and `Final/Workbook/` (exercise). `_PrintDSM/` holds templates only.

## 6. The glossary rule

A term is defined by the chapter that fully teaches it. Earlier chapters may only prime it. The decisions go in `_BookGovernance/Glossary/Glossary_Canonical.json` (`definedIn`, `primedIn`, `removeFrom`). The master glossary holds only final-locked chapters. Each volume carries its own glossary, drawn from the master glossary, never written separately. The last volume carries the full glossary.

## 7. House rules (dated; forward only)

A house rule about the **manuscript** applies from its date to chapters **not yet locked** on that date. It is never retrofitted unless <AUTHOR> names the chapter. A rule about **how a step builds or checks a format** applies to every run from its date. Step 1 checks a chapter against the rules in force on its lock date. Add new rules here, with the date and where they start.

**These are the rules in force for *<BOOK_TITLE>*.** Several are specific to that book (its term "resonance", its Lesson / Core Value / Meta-Value labels, the chapters where rules start). A new book keeps its own rules in the house-rules table of `MY_PIPELINE.md`, and Step 1 checks against that table instead of this one, with the same forward-only principle.

| Date | Rule | From |
|---|---|---|
| 2026-10-29 | No sidebars: callouts and pull quotes only (`sidebars: off`, the default) | the whole book |
| 2026-10-31 | Hedged claim language: empirical outcomes and absolutes softened ("can", "may", "tends to", "is designed to"); framework mechanics stated as design; framework definitions not hedged twice | new wording from the date |
| 2026-11-03 | Em dashes for emphasis only (an aside or add-on takes commas or ", which"); numbered footnotes, never in-text "(Author, year)" | new wording from the date |
| 2026-11-05 | "resonance" stays lowercase as a common noun; capitals only in defined proper terms | new wording from the date |
| 2026-11-05 | A callout never sits immediately before (or after) the sentence it echoes | chapters laid out from the date |
| 2026-11-10 | Chapter Summary bullets: one sentence, two at most, about 25 words at most; from Chapter 7, no Closing Frame or anecdotes in the Summary | Chapter 6 (length), Chapter 7 (content) |
| 2026-11-10 | Callouts: no quotation marks around the book's own words; a Core Value title callout only where that Core Value is first introduced; Meta-Value callouts in blue | Chapter 7 / as corrected |
| 2026-11-11 | Workbook exercises use "Step 1, Step 2…" headings, with no how-to box | Chapter 6 |
| 2026-11-12 | Footnote markers after the punctuation (except before an em dash); lettered pointers read "(see Footnote A)" | book-wide |
| 2026-11-12 | Exercise titles: "Workbook Exercise N.N: Title" in the chapter (two-line heading, no colon in layouts); "Exercise N.N: Title" in the workbook | chapters locked from the date |
| 2026-11-13 | Workbook back-matter journal pages carry no page numbers | workbook back matter |
| 2026-11-16 | The manuscript freezes at the final lock (Step 4); house rules apply forward only | freeze chapters onward (all v1.5 chapters) |
| 2026-11-17 | Narration follows the Kindle text (Step 4 §5) | every narration script |
| 2026-11-17 | Kindle builds carry linked footnotes (Step 4 §4) | every Kindle build |
| 2026-11-17 | Every chapter opens with an attributed epigraph after the Lesson and Core Value labels, verified as a source line | chapters locked from the date |
| 2026-11-17 | Workbook PART thumb tabs bleed by design; prompt-line runts and colour step buttons are fine | every workbook check |
| 2026-11-17 | Figure backgrounds may vary; background colour is not a check item | every figure check |
| 2026-11-17 | Hands-on author items go in `<AUTHOR>_TODO.md`, batched by chapter | every step |
| 2026-11-17 | One archive per chapter, `Chapters/<ChapterName>/ARCHIVE/<YYYYMMDD>/` with `ARCHIVE_MANIFEST.md`, never `Final/ARCHIVE`; files moved, never deleted | every archive move |
| 2026-11-21 | The epigraph's book is reference 1, with no marker on the attribution line | chapters locked from the date |
| 2026-11-22 | The author's HumanSourceCheck before the lock; each item has an `Opened:` line (2026-11-24) | chapters first locked from the date |
| 2026-12-02 | Workbook exercise openers carry an attributed epigraph too | exercises locked from the date |
| 2026-12-02 | Workbook colour number circles on Reflective Questions only; step questions plain | exercises laid out from the date |
| 2026-12-02 | eBook only: framework terms styled once, at their defining sentence; print keeps the manuscript's term bold | eBook builds from the date |
| 2026-12-03 | A volume-closing chapter states the framework's and the author's claims with ownership, not hedges; evidence still governs empirical and outcome claims, and no guarantee is made through attribution | volume-closing chapters |
| 2026-12-04 | When a book releases in volumes, each volume ships in every format it has; the volume glossary and appendices go in the audiobook companion PDF, not narrated | every volume |
| 2026-12-05 | The framework's name carries ™, not ®, in print and digital until registration covers both | every build from the date |
| 2026-12-06 | Print running heads, chapter eyebrows and folios use the template's running-head swatch (dark enough to read in the B&W edition) | every print export from the date |
| 2026-12-06 | Reference numbers and anything else near the binding stay ≥ the KDP gutter + 0.05 in (Step 3 §5) | every print export from the date |
| 2026-12-07 | HumanSourceCheck: Tier 1 only, common knowledge excluded, one signature (Step 2 §4) | chapters locked from the date |
| 2026-12-15 | Headings in Title Case (workbook style: articles, conjunctions and prepositions of four letters or fewer lowercase unless first or after a colon; framework terms keep their own form) | chapters locked from the date (Ch13 onward; earlier chapters only if named) |
| 2026-12-20 | Punctuation: em dashes are kept for emphasis only, such as landing a strong point; interrupters, asides and add-ons take a comma, a new sentence, a colon or a semicolon, whichever reads best; never a double hyphen (`--`) in place of an em dash. Sharpens the 2026-11-03 rule | new wording from the date |

### The author TODO file

One file, `<AUTHOR>_TODO.md`, beside `<BOOK_ROOT>`. Hands-on items (InDesign fixes, re-exports, page checks, proofs, previews) are grouped by chapter, ordered by dependency (fixes, then re-exports, then checks), and each names the exact place and what to do. Quick yes/no questions are asked in chat and recorded once answered. One Command Center card points to the file.

### Archive

Each chapter has one archive, `Chapters/<ChapterName>/ARCHIVE/<YYYYMMDD>/`, beside `Final/`. Files go in descriptive subfolders, never a working-folder name (`eBook/`, `InDesign/`, `Kindle/`, `Audiobook/`, `Trigger/`), because watchers search those names. Each move is logged in `ARCHIVE_MANIFEST.md`, and no step reads an archived file as a working source. Front matter, Parts and back matter use `FrontMatter/ARCHIVE/`, `Parts/ARCHIVE/` and `BackMatter/ARCHIVE/`. Release folders keep only the latest files in their roots; older ones go to an `ARCHIVE/` beside them. `Governance/_Backups/` (the copy made before an edit) is separate.

**Never leave a stale record in place.** When a step writes a new `MANUSCRIPT_LOCKED.md`, `MANUSCRIPT_SYNCED.md` or `KINDLE_BUILT.md`, the older one is renamed `*_superseded_<timestamp>.md` beside it.
