# How to Run the Pipeline (v1.5)

**For:** <AUTHOR> · **Book:** *<BOOK_TITLE>* — <EDITION> · **Pipeline:** v1.5 (replaces v1.3.0 for new chapters; see `MIGRATION_FROM_v1_3_0.md`)

v1.5 is the v1.3.0 pipeline with everything that didn't earn its place removed. The first volume showed that the per-chapter gates after layout never finished (no chapter reached a signed PHASE 7), that protected chapters ran in chat anyway, and that the problems that mattered were caught when the volume was assembled. So:

- **Four steps per chapter:** Check → Lock → Layout → Final.
- **One stage per volume:** Release.
- **You run it in chat.** You tell Claude what you want next ("check Ch13", "build the eBook", "it's final"). There are no RERUN files and no trigger files to create. A few checks run when you export (below), and they only report.

The step files hold the rules: `STEP 1- Check.md`, `STEP 2- Lock.md`, `STEP 3- Layout.md`, `STEP 4- Final.md`, `VOLUME- Release.md`. `PIPELINE_OVERVIEW.md` holds paths, records and the house rules, and wins if anything here disagrees.

**Your settings.** `MY_PIPELINE.md` in your book folder holds your choices: how much AI, the research review, which formats, workbook, audiobook and so on. The setup chat in `START_HERE.md` (repository root) makes it, `SETUP.md` is what Claude follows to set up your book folder from it, and `CUSTOMIZE.md` explains each choice. Claude reads it at every step and skips what you switched off. The steps below show everything switched on.

## The golden rules

1. **The lock comes before design.** Nothing is laid out from text that isn't locked (Step 2).
2. **After the final lock the manuscript is read-only.** Later findings go to the next-edition log; only a major error reopens a chapter (Step 4).
3. **Nothing publishes itself.** Claude drafts and checks; you decide, approve and upload.
4. **One decisions list per chapter.** Every finding, from every check, is a row in `Manuscript/<ChapterName>_LockDecisions.md`. You answer in the file or in chat.
5. **Hands-on work goes in `<AUTHOR>_TODO.md`** (InDesign fixes, re-exports, page checks, proofs), batched by chapter. One Command Center card points to it.
6. **Old copies go to the chapter's archive** (`Chapters/<ChapterName>/ARCHIVE/<YYYYMMDD>/`), never deleted.

## Checks that run when you export

| When you… | It runs | You get |
|---|---|---|
| export an eBook or print PDF | the **format check** (Step 3) | `_BookGovernance/FormatCheck/<ChapterName>_FormatCheck.md` (one verdict, one findings table, and an email, with the watcher) |
| export a workbook PDF | the **format check**, without the book's page positions; say "I've exported" (the watcher skips workbook PDFs) | `<ChapterName>_Workbook_FormatCheck.md`, plus a hand check of the gutter, outside margins and folios against the workbook's trim and page count |
| export a narration MP3 | the **audio check** (ACX specs + script comparison) | a report beside the MP3 (and an email, with the watcher) |
| (nightly) | the RAG refresh, if you use it (`OPTIONAL- Packet, RAG, Automation, Copilot.md`) | nothing unless it fails |

With the optional watcher installed, the eBook, print and MP3 checks run by themselves and only report. For workbook PDFs, and for every export when there's no watcher, say "I've exported" and Claude runs them.

---

## Per chapter

### Step 1 — Check (say: "check Ch<N>")

🧑 Drop the chapter's Word file (`Ch<N>_<Title>.docx`) and its workbook exercise (`..._Exercise<L.N>_Workbook.docx`) in `<PASS7_SOURCE>`, with the finished figures if you have them. Then tell Claude. You supply only the Word files: Claude makes the `.md` copies.

🤖 Claude runs **every content check in one pass** (editorial, references, Pass 4 science verification, the lock audit, house rules, the workbook exercise) and writes **one decisions list**. It also builds the Copilot research folder, `DeepResearch/`.

🧑 **Copilot research review (on by default; off in `MY_PIPELINE.md`).** Open Microsoft Copilot, follow `DeepResearch/START_HERE.md` (two stages), and save the report there. Claude reconciles it and adds any research rows to the decisions list.

✅ The decisions list is complete, including the research rows.

### Step 2 — Lock (say: "I've made my edits" / "lock it")

🧑 Answer every row: `Fix`, `Fix: <your wording>`, `Keep — <reason>`, `Apply for me` (mechanical), `Edited by author`, `Canonical: …`, `Defer — <chapter>`, `Cite: <source>`. Make the voice edits yourself in Word, using the highlighted review copy Claude gives you.

🤖 Claude applies the mechanical rows, syncs the MD from the DOCX, re-checks what changed, and builds your **HumanSourceCheck**: Tier 1 claims only, with common knowledge left out.

🧑 Open each Tier 1 source, tick a box, fill `Opened:`, initial it, and sign the sheet **once**.

🤖 Claude turns your notes into tracked changes. You accept them in Word, and Claude writes the lock, `Manuscript/Trigger/MANUSCRIPT_LOCKED.md`. The manuscript and the workbook exercise lock together.

✅ `MANUSCRIPT_LOCKED.md`.

### Step 3 — Layout (say: "build the eBook", then "build print")

🤖 Claude writes the figure prompts and builds the chapter's and the exercise's eBook pages and review PDFs.
🧑 Make the figures (RGB + CMYK), review the eBook, and give your notes. Small wording edits go straight into the layout; Step 4 copies them back once.
🤖 Claude builds the print IDMLs (chapter and exercise) from the reviewed eBook.
🧑 Finish them in InDesign and export the eBook, print and workbook PDFs.
🤖 Each export gets the **format check**: one report, one verdict. The eBook and print PDFs get it by themselves with the optional watcher. For the workbook PDF, or when there's no watcher, say "I've exported".

✅ The format check says **PASS** (or every open item is accepted by you).

### Step 4 — Final (say: "Ch<N> is final")

🤖 Claude checks that the format check passes and that every PDF is newer than your last edit. It then copies your small layout wording edits back to the manuscript once (the **final lock**), and builds the Kindle files and the narration script from the final text.

✅ `MANUSCRIPT_SYNCED.md` with `finalLock: yes`, the Kindle files, and the narration script. The chapter is done until the volume is released.

**Reopening a chapter** (say: "reopen Ch<N> for <reason>"): before the final lock, Claude runs the changed sections back through Steps 1–2 for you. After it, only a major error (factual, safety, legal, or a broken claim or citation) reopens a chapter, as errata. Anything else goes to `_BookGovernance/NextEdition/NEXT_EDITION_LOG.md`.

---

## Per volume — Release (say: "assemble Volume <N>")

Once every section of the volume is final:

🤖 Claude assembles everything in `<RELEASE_ROOT>` (`<BOOK_ROOT>/_BookPublication/<VOLUME>_RELEASE/`):
- the three print interiors;
- the Kindle EPUB;
- the retail EPUB (with its ISBN);
- the storefront eBook PDF and its download copy;
- the retail sample;
- the audiobook companion PDF.

Each build runs its checks, KDP's margin rules included. Then Claude fills in the **one volume release checklist**.

🧑 Make the covers (one file per platform and binding), confirm the checklist's 👤 items, sign it, upload, and order proofs.

🎙️ **Audiobook:** record whenever a chapter's narration script exists. Each MP3 is checked as you export it, and approved files are collected in `<RELEASE_ROOT>/Audiobook/Done/`. The audiobook gates nothing.

✅ The signed volume checklist is in `_FinalizedReleases/`, and the editions are uploaded.

---

## What you'll be asked for, in one list

| Step | You |
|---|---|
| 1 | Drop the Word files · run the Copilot research review (unless it's off) |
| 2 | Answer the decisions · edit in Word · do the HumanSourceCheck and sign once |
| 3 | Make the figures · give eBook notes · finish the IDMLs in InDesign · export the PDFs · fix or accept format-check items |
| 4 | Say "final" |
| Volume | Covers · sign the checklist · upload · proofs · record the audiobook |

No `APPROVE_EDITORIAL.md`, `RERUN_P*.md`, `LAYOUT_VERIFIED.md` or `RUN_CONGRUENCY.md` chains, and `MANUSCRIPT_REVISED.md` survives only as a one-line reopen note. The decisions list, the HumanSourceCheck signature and your word in chat are the only inputs.
