# Migrating from v1.3.0 to v1.5

v1.3.0 stays intact in `v_1_3_0/`. A chapter that has already finished under it keeps its records exactly as they are. v1.5 applies to new chapters, from the next volume's first chapter on, and to any chapter <AUTHOR> moves across (§3).

## 1. Phase map

| v1.3.0 | v1.5 | What changed |
|---|---|---|
| PHASE 0.9 (book audit, Mode F) | unchanged, once per book or edition | — |
| PHASE 1 (content production) | Step 1 §2 (records only) + OPTIONAL (packet) | the derived artifacts (packet, training, slides, guides, marketing, RAG packet) are on request only |
| PHASE 1 Editorial Suggestions | Step 1 decisions list | one list instead of two |
| PHASE 2 (governance) | Step 1 §2–§3 | glossary and records built in Step 1; artifact validation dropped with the artifacts |
| PHASE 2.5 audit, Pass 4, Copilot research | Step 1 §3–§5 | unchanged checks, one pass; Copilot research on by default |
| PHASE 2.5 apply, confirm, lock, HumanSourceCheck | Step 2 | the HumanSourceCheck is Tier 1 only, with common knowledge excluded and one signature |
| PHASE 3W W0–W3 (workbook manuscript gate, sync, lock) | Steps 1–4 | the exercise is checked, locked, laid out and final-locked with its chapter |
| PHASE 3 A0 (figure prompts) | Step 3 §1 | unchanged |
| PHASE 3 Part B (design packet) | OPTIONAL | off the path |
| PHASE 3.5 (design QA) | Step 3 §5 (format check) + optional Copilot design review | report folded into the format check |
| PHASE 3.5A (tagged-text import) | retired | v1.3.0 keeps it as a fallback |
| PHASE 3.5B (eBook pass, print IDMLs) | Step 3 §2–§3 | unchanged procedure; no `ebook`/`idml` first-line switches |
| PHASE 4 Part 0 (sync) | Step 4 §2 | runs once, at "final"; its comparison moved into the format check |
| PHASE 4 Part 0P (print QA) | Step 3 §5 | part of the format check; running-head noise ignored |
| PHASE 4 Step 0V (`LAYOUT_VERIFIED.md`) | Step 4 §1 | "final" in chat is the sign-off |
| PHASE 4 Step 0C, congruency passes 1–3 | Step 3 §5, Step 4 §4 | one format check; audio is checked by the audio check |
| PHASE 4 0G | Step 4 §3 | unchanged |
| PHASE 4 0R (references re-check) | dropped | the copy-back refuses citation changes, and the format check compares the reference count |
| PHASE 4 Part A (Kindle) | Step 4 §4 | unchanged procedure |
| PHASE 4 Part B, B0 | Volume §1–§2 | volume EPUB build; reduced cross-chapter check |
| PHASE 5, PHASE 6 (RAG, automation) | OPTIONAL | off the path |
| PHASE 6.5 (publication QA) | Volume §2 builds + §5 checklist | per volume, not per chapter |
| PHASE 6.9 (audiobook) | Step 4 §5 (script) + Volume §6 (recording, audio check) | gates nothing |
| PHASE 7 (per-chapter release checklist) | Volume §5 | one signed checklist per volume |
| Errata, next-edition log (PHASE 2.5 §9) | Step 4 §6 | unchanged |

## 2. Retired files and what replaces them

| Retired | Replaced by |
|---|---|
| `APPROVE_EDITORIAL.md` | <AUTHOR> answering the decisions list |
| `WORKBOOK_SELECTION.md` | `Include` / `Skip` rows in the decisions list |
| `GOVERNANCE_READY.md`, `WORKBOOK_MANUSCRIPT_READY.md` | nothing (internal to Step 1) |
| `RESEARCH_CLEAR.md`, `RESEARCH_INCOMPLETE.md` | the `research:` line in `MANUSCRIPT_LOCKED.md`; open items in `STATUS.md` |
| `MANUSCRIPT_LOCK_INCOMPLETE.md`, `MANUSCRIPT_SYNC_INCOMPLETE.md`, every `*_INCOMPLETE.md` | `STATUS.md` and chat |
| `RERUN_P<n>.md` (all) | asking Claude in chat |
| `MANUSCRIPT_REVISED.md` → `RERUN_P1` → `RERUN_P2` → `RERUN_P2.5` | "reopen Ch<N>": Claude runs the chain; `MANUSCRIPT_REVISED.md` stays as the record |
| `DESIGN_READY.md` | nothing (the eBook PDF export plus the format check) |
| `WORKBOOK_READY.md`, `P3W_DECISIONS.md` | the exercise lines in `MANUSCRIPT_LOCKED.md` and `MANUSCRIPT_SYNCED.md`; format-check items |
| `P4_DECISIONS.md` | format-check items and Step 4 questions in chat |
| `LAYOUT_VERIFIED.md`, `LAYOUT_VERIFY_INCOMPLETE.md` | "final" in chat (Step 4 §1) |
| `RUN_CONGRUENCY.md`, `CongruencyQA/` reports | the format check (`FormatCheck/`) |
| `PrintQA/` reports | the format check |
| `AUDIOBOOK_READY.md`, `AUDIOBOOK_INCOMPLETE.md` | the audio check report; the `release.audioDone` list in the volume's `volume_config.json` |
| `AUDIT_FINAL_CLEAR.md` | the cross-chapter line on the volume checklist |
| `RAG_*_READY.md`, `MARKETING_READY.md` | optional work only |
| `<ChapterName>_PHASE7_ReleaseChecklist.md` | `<Volume>_ReleaseChecklist.md` |
| HumanSourceCheck Tier 2 and Tier 3 lists, the rebuild-and-re-sign round | Step 2 §4 (Tier 1 only, a common-knowledge count, one signature) |

Existing copies of retired files are history. Don't delete them, and don't create new ones.

## 3. Chapters already in progress

| Where a chapter is under v1.3.0 | In v1.5 |
|---|---|
| Released with its volume (uploaded) but PHASE 7 / 6.9 never signed | Recorded **Published at volume level** (the volume checklist, or a `STATUS.md` line `Published with <Volume> <date>`). Its PHASE 7 wait and `AUDIOBOOK_READY` requirement are dropped; its audiobook continues under the volume's `Audiobook/TODO.md` |
| Locked (`MANUSCRIPT_LOCKED.md`), not yet final | Continues at **Step 3**. Its v1.3.0 HumanSourceCheck signature stands, and nothing is re-signed. A lock with no `workbookDocxSha256` line takes its workbook hashes from v1.3.0's `WORKBOOK_READY.md` (or `WORKBOOK_MANUSCRIPT_READY.md`), which Step 4 then writes into `MANUSCRIPT_SYNCED.md`. A lock with no `humanSourceCheck:` line (chapters checked after their lock under v1.3.0) is accepted as it is |
| Final (`finalLock: yes`) but not released | Waits for the **Volume** stage; nothing per chapter remains |
| Not yet locked | Restart at **Step 1** with the decisions it already has carried into the new list |

Protected chapters stay protected. Report-only checks still cover them.

## 4. Deploy steps (each needs <AUTHOR>'s approval)

0. **Before the first v1.5 chapter is dropped:** the live v1.3.0 runner watches `<PASS7_SOURCE>` and would start its PHASE 1 on any new chapter. Do one of these:
   - pause the Chapter Pipeline workflow in n8n (the watchers keep running);
   - or give the manuscript to Claude in chat, and Claude copies it straight into the chapter folder. Add that folder to `protectedChapterFolders` before anything else touches it.

   Once step 3 is done (Chapter Pipeline unpublished, runner task disabled), step 0 no longer applies.

1. **Live instructions.** After this PR is merged, copy `v_1_5/` into `<BOOK_ROOT>/_ClaudeInstructions/`. The v1.3.0 files there move to `_ClaudeInstructions/_Superseded/v1_3_0/`.
2. **Runner.** Until the n8n workflows are changed, add every v1.5 chapter folder to the runner's `protectedChapterFolders`, so the v1.3.0 phase triggers never fire on it.
3. **n8n.** Retire the Chapter Pipeline phase triggers. Keep the watchers: print QA becomes the format check, plus audiobook QA, the RAG refresh (optional; see below) and error alerts. Re-import only with approval. **As first deployed (2026-12-15), each step approved:**
   - Unpublish the Chapter Pipeline workflow and rename it `[RETIRED v1.3]`, then disable the runner's scheduled task. Nothing is deleted, so rollback is a republish plus re-enabling the task. Back up the exported workflows, the task XML and the watcher script first.
   - The local watcher calls `format_check.py` (as a separate `python -I -B` process) for each chapter whose eBook or print PDF changed and has been quiet for 5 minutes, and emails the verdict.
     - Its first pass only records a baseline, so already-shipped volumes don't send a flood of reports.
     - The older print-QA and congruency watchers may keep running alongside it.
     - Workbook PDFs are left out (Step 3 §5).
   - The marketing-drafts workflow loses its `MARKETING_READY.md` trigger (`OPTIONAL- Packet, RAG, Automation, Copilot.md`). Other workflows that only mention the old phases get wording fixes; inactive duplicates are labelled.
   - No nightly RAG refresh is required. A sync that runs when a chapter's chunk file changes is enough.
4. ~~**Format check tool** (#83)~~ **Done:** `tools/format_check.py` runs `print_check.py`, `congruency_check.py` (pass 1), `print_bold_check.py` and the new checks (KDP margins by section position, reference numbering 1..N, duplicate running heads and folios, folio continuity, running-head colour), and writes the one report to `_BookGovernance/FormatCheck/`. The existing tools stay as they are. To deploy it, copy `tools/format_check.py` to `<BOOK_ROOT>/_BookAutomation/phase4_tools/` and write a `format_check.config.json` beside it (see `format_check.config.example.json`). Pointing the print-QA watcher at it is part of step 3.
5. **Volume scripts** (#84): make the first volume's `_build` scripts read a small volume config (sections, ISBNs, page-count constants) instead of having them written in.
6. **GitHub backup** (#85, done): the nightly book sync skips `ARCHIVE/`, `_archived/` and `_review_copies_archived/` folders (any case) and the runner log folders. In `_ToolChain/github-sync/config.json` these are `excludeDirNames` entries plus the log paths in `excludeAlwaysRelative`. Archive manifests sit inside those folders, so they stay local too. The first run after the change removes the excluded files from the repo in its first sync PRs (one for the book, one for the workbook). The sync scripts have no deletion limit, so the PRs merge as usual. The files stay on the local drive.
