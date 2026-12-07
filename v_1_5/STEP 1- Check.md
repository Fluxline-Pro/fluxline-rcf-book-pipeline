# STEP 1 — Check (v1.5)

Replaces v1.3.0 PHASE 1 (content production), PHASE 2 (governance) and the audit half of PHASE 2.5. Started when <AUTHOR> says so in chat ("check Ch<N>"); nothing watches the drop folder.

**Goal:** every content question about the chapter and its workbook exercise is asked **once**, before the lock, in **one decisions list**. Nothing is edited in this step.

## 1. Entry

- Claude reads `<BOOK_ROOT>/MY_PIPELINE.md` (the author's settings; `PIPELINE_OVERVIEW.md` §1). Switched-off modules are skipped and recorded as `skipped (author setting)`: no workbook rows when the workbook is off, and no research folder when the research review is off. At `checks only` or `by hand`, Claude reports and never edits.
- `<PASS7_SOURCE>` holds `Ch<N>_<PascalCaseTitle>.docx` and the exercise `Ch<N>_<PascalCaseTitle>_Exercise<L.N>_Workbook.docx`. <AUTHOR> supplies only the Word files. The DOCX is canonical. Claude makes each `.md` replica from its DOCX (same name), with `docx_md_sync.py` if you have it, otherwise by reading the DOCX (`SETUP.md` part 5). Making the MD never changes the DOCX. A chapter with no exercise in the book's workbook profile records `workbook: none` in its decisions-list header.
- The book-wide audit has run: `_BookGovernance/Audit/Trigger/AUDIT_CLEAR.md` (v1.3.0 PHASE 0.9 Mode F, unchanged; once per book or edition). If it hasn't, Claude offers to run it now, or <AUTHOR> says "proceed without it". The two canonical files (`Audit_CanonicalTerms.json` and `Glossary_Canonical.json`) then start empty, and `audit: skipped` is recorded in `_Pipeline/STATUS.md` (`SETUP.md` part 4).
- The previous chapter's lock is in place, or <AUTHOR> says to proceed without it.

## 2. Set up the chapter (records later steps read)

1. Copy the manuscript and exercise DOCX into `<CH_ROOT>/Manuscript/` and `<CH_ROOT>/Workbook/`, with the MD replica Claude made beside each (§1).
2. Write `Governance/<ChapterName>_VersionMetadata.json` (`chapterVersion` 1.0.0, `revisionDate`).
3. Write `Governance/<ChapterName>_FigureRegistry.json` from the figures the text references (number, caption, RGB and CMYK file names, `tool:` blank).
4. Build the chapter glossary, `Governance/<ChapterName>_GlossaryNormalized.json`, following the defining-chapter rule (`PIPELINE_OVERVIEW.md` §6) and `_BookGovernance/Glossary/Glossary_Canonical.json`.
5. Run `references_check.py` (Crossref). Safe fixes, such as a verified DOI or a missing year, are **not applied here**: each becomes a mechanical row (step 4).

Nothing else from v1.3.0 PHASE 1 is built here. The review packet, training materials, slides, reference guides, marketing intake and the PHASE 1 RAG packet are optional and built only on request (`OPTIONAL- Packet, RAG, Automation, Copilot.md`).

## 3. The checks (one pass)

Run on the manuscript and, the same way, on the workbook exercise.

| Check | What it covers | How (unchanged tool or procedure) |
|---|---|---|
| Lock audit | DEFINITION_CONFLICT, CROSS_REF, TERM_DRIFT, LIST_COUNT, GLOSSARY_GAP, ACRONYM, HEADING_ANCHOR, FIGURE, SUMMARY_FORMAT, EQUATION, THRESHOLD, KNOWN_CORRECTION | v1.3.0 PHASE 2.5 §3.1 steps 1–4 (step 5, the Pass 3 evaluation set, is optional RAG work) and §4 (categories, severities, what is not a finding) |
| Science (Pass 4) | Science-type claims rated Low / Medium / High; every cited source exists and says what the sentence says → category SCIENCE | v1.3.0 PHASE 2.5 §3.1 step 6 (PHASE 0.9 Pass 4); writes `_BookGovernance/References/ScienceClaims/<ChapterName>_ScienceClaims.md` |
| Editorial | Clarity, flow, structure, repetition, the chapter's promise kept. Voice and style are **not** findings | read-through; replaces PHASE 1's Editorial Suggestions file |
| Hedges | Outcome promises and absolutes in empirical claims are softened; framework definitions keep their claim and are not hedged twice | read-through |
| Citations and footnote form | Every marker resolves to one reference; numbered footnotes, never in-text "(Author, year)"; markers after punctuation; the epigraph's book is reference 1 with no marker | `references_check.py`, then a read-through |
| Glossary casing and term forms | Framework terms match the terminology lock and `Glossary_Canonical.json` | lock audit, then a read-through |
| House form and house rules | The rules in force on the lock date (`PIPELINE_OVERVIEW.md` §7) | `v_1_5/check_summary_format.py`, then the dated list |
| Callouts and pull quotes | Recommended callouts (each with its exact source sentence), the callout rules in force, none right before the sentence it echoes | read-through |
| Epigraph | Present and attributed after the chapter's opening labels (chapter and workbook exercise opener); verified as a source line | read-through, then the research checks |
| Figures | Every figure referenced and captioned; figure suggestions offered | read-through |
| Typos and grammar | Spelling, agreement, doubled words, dangling clauses | read-through |
| Workbook selection | Extra exercise candidates, each flagged if it belongs to a later chapter | listed as rows with Decision `Include` / `Skip` |

Scripts named in this table that you don't have: Claude does the check by reading, and the report says "checked by reading, no script" (`PIPELINE_OVERVIEW.md` §4).

**Confirm before reporting.** Open the other chapter for every cross-chapter finding. A finding that rests on a chapter that isn't locked yet is marked `needs_author_review` and names that chapter.

## 4. The decisions list

One file: `<CH_ROOT>/Manuscript/<ChapterName>_LockDecisions.md`. A summary block at the top gives counts by category and severity, and says what couldn't be checked and why. Then one row per finding, of every severity and from every check, the workbook included:

| # | Category | Severity | Location (heading › paragraph) [DOCX ¶] | Current | Suggested (why) | Type (mechanical / voice) | Decision | Applied |
|---|---|---|---|---|---|---|---|---|

- **Type `mechanical`:** marker position, pointer form, casing, a verified DOI. <AUTHOR> can answer `Apply for me`.
- **Type `voice`:** <AUTHOR> words it in Word.
- Leave Decision and Applied blank.

Claude also writes a **review copy** of each DOCX, `Manuscript/<ChapterName>_Manuscript_REVIEW_<YYYYMMDD>.docx`, with each row's spot highlighted and commented (row number and suggestion). It is never a gate input. An older review copy moves to the archive.

Then it tells <AUTHOR> how many rows there are and offers to walk through them in chat, one at a time.

## 5. Research review (on unless `MY_PIPELINE.md` turns it off)

The independent research review is on by default, independent review included. With `Research review: off`, skip this section, and the lock records `research: off (author setting)`. Otherwise it runs unchanged from v1.3.0 PHASE 2.5 §3.1 step 7 and §3.2b, with the handoff in `COPILOT_HANDOFFS/COPILOT_PHASE2_5_RESEARCH_REVIEW.md`:

1. Claude builds `DeepResearch/`: `START_HERE.md`, `PROMPT_PasteIntoCopilot.md`, `Copilot_Research_Handoff.md` (hashes), `1_Upload_First/` (DOCX and glossary snapshots) and `2_Upload_Second/` (ScienceClaims, Deep Researcher evidence, claims registry).
2. <AUTHOR> runs it in Copilot in two stages. Stage 1 returns Copilot's own claim inventory before it sees anything of Claude's. <AUTHOR> saves `COPILOT_RESEARCH_STAGE1.md` and `COPILOT_RESEARCH_REPORT.md` in `DeepResearch/`.
3. Claude validates the report: hashes, independence, and coverage, so every Stage 1 claim ID is ruled. It verifies each negative Copilot ruling against the named source, writes `RESEARCH_RECONCILIATION.md`, and adds a SCIENCE row to the decisions list for each claim that needs a decision.

The blocking and non-blocking table in v1.3.0 §3.2b still applies. A research finding is never closed on an AI verdict alone. A chapter is waived only by a `research: waived — <reason> (<initials> <date>)` line in `Governance/Copilot/Copilot_Waivers.md`.

## 6. Exit

The step is complete when the decisions list holds every finding, the Copilot report is reconciled (or waived), and <AUTHOR> has the list and the review copies. `_Pipeline/STATUS.md` gets one line: `Step 1 done <date>: <n> rows (<b> blocking), research reconciled`.

**No editing in this step.** The DOCX, the MD and the exercise are untouched until Step 2.
