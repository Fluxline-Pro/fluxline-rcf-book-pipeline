# STEP 2 — Lock (v1.5)

Replaces the apply, confirm and lock half of v1.3.0 PHASE 2.5, the PHASE 3W workbook manuscript gate, `RESEARCH_CLEAR.md`, `GOVERNANCE_READY.md` and `WORKBOOK_MANUSCRIPT_READY.md`. Started in chat ("I've made my edits", "lock it").

**Goal:** every decision applied, DOCX = MD, the author's source check signed, and one lock file covering the chapter and its workbook exercise.

## 0. Entry

- **AI-use level** (`MY_PIPELINE.md`). At `checks only`, Claude lists the edits for <AUTHOR> and makes no DOCX change; <AUTHOR> applies every row, and Claude runs only the re-check and the lock. At `by hand`, Claude acts only when asked.
- **AI-use level** (`MY_PIPELINE.md`). At `checks only`, Claude lists the edits for <AUTHOR> and makes no DOCX change; <AUTHOR> applies every row, and Claude runs only the re-check and the lock. At `by hand`, Claude acts only when asked.
- Step 1's exit is met: every finding is in the decisions list, and the research report is **reconciled** (or the research step is waived, or off in `MY_PIPELINE.md`).
- **No report, no fixes** (v1.3.0 PHASE 2.5 §3.2b step 4): Claude applies nothing to the DOCX, and <AUTHOR> is asked not to start the voice edits, until the report is reconciled. That way the report always describes the text it reviewed.

## 1. Decisions

<AUTHOR> fills in the Decision column, in the file or in chat (Claude records answers given in chat in the file):

| Decision | Meaning |
|---|---|
| `Fix` | Apply the suggestion as written |
| `Fix: <wording>` | Apply <AUTHOR>'s wording, verbatim |
| `Apply for me` | A mechanical row; Claude applies it |
| `Edited by author` | <AUTHOR> changed the passage in Word |
| `Keep — <reason>` | The text stands; the same finding isn't raised again for this chapter |
| `Canonical: <form or definition>` | A book-wide choice, recorded in `Audit_CanonicalTerms.json`. Locked chapters that differ are listed as follow-ups, not edited |
| `Defer — <chapter>` | Only for a cross-chapter finding whose other side isn't locked yet |
| `Cite: <source>` | Add or replace the source a sentence relies on (opened and checked before applying) |
| `Reviewer — <who>` | Send a SCIENCE claim to an outside reviewer; can't stay open at the lock if blocking |
| `Include` / `Skip` | Workbook candidate rows |

A group row such as `All minor: Fix` covers its group; individual rows override it. **Blank rows block the lock.** A blocking row closes only with `Fix`, `Fix: …`, `Apply for me` (once applied), `Edited by author` (once the re-check is clean), `Canonical: …`, or `Keep — <reason>` with initials.

## 2. Apply: DOCX first, then the MD

As v1.3.0 PHASE 2.5 §3.4 (unchanged):
1. Back up the DOCX and MD to `Governance/_Backups/<YYYYMMDD_HHMM>_lock/`.
2. Claude edits only the `Apply for me` rows, and any `Fix` rows <AUTHOR> asks it to apply, **in the DOCX**, changing only the runs that differ. <AUTHOR> edits the voice rows in Word.
3. Bring the MD in line: `docx_md_sync.py <docx> <md>` dry run (every rewritten block is a decided row, 0 dropped), then `--apply`. A third dry run must show 0 rewritten, 0 dropped.
4. Fill **Applied** (before → after, 25 words or fewer each side, date). Bump `chapterVersion` (patch) with a `majorChanges` line. Write any changed caption to the FigureRegistry and any changed definition to the chapter glossary.
5. Do the same for the workbook exercise DOCX and MD.

## 3. Re-check

Run the Step 1 checks again on the **changed paragraphs only**. A new finding is a new row, and the lock waits for it. An author rewrite beyond the listed rows gets the same re-check. Sentences in it that state or attribute a source, claim or number go to a **scoped Copilot re-review** (its own `Copilot_Research_Handoff_<n>.md`), unless they are human-verified corrections (§4).

Search the chapter's records for any **verbatim** quotation of old wording (pull-quote and callout recommendations, figure captions, the glossary) and update it, with a backup. Nothing else downstream exists yet, because design starts after the lock.

## 4. The HumanSourceCheck (simplified)

Skipped when `My own source check: off` in `MY_PIPELINE.md` (allowed only when the research review is off too); the lock records `humanSourceCheck: off (author setting)`. Otherwise it is built after every decision is applied and DOCX = MD, from `templates/HUMAN_SOURCE_CHECK_TEMPLATE.md`, as `DeepResearch/<ChapterName>_HumanSourceCheck.md`.

**Tier 1 only, with common knowledge excluded** (author decision, 2026-12-07). An item goes on the sheet when the sentence:
- quotes a person or work (the epigraph included; its book is reference 1);
- gives a specific number, statistic or date range tied to research;
- says what a named researcher, study or thinker found;
- states a brain or body mechanism beyond textbook basics;
- is safety-relevant (health, crisis, medication, trauma);
- rests on a weak or off-topic source.

**Not on the sheet (common knowledge):**
- widely known facts and definitions ("the amygdala is part of the brain", "cortisol is a stress hormone");
- well-known historical facts and dates;
- general consensus phrased with a hedge ("research suggests sleep affects mood");
- standard terms of art used in their ordinary sense;
- the book's own framework constructs, stories, exercises and encouragement.

If Pass 4 and Copilot both rated a claim Low and agreed, it is common knowledge unless it gives a number or names a study. There is **no Tier 2 skim list and no Tier 3 list**. The sheet states how many claims were left out as common knowledge, so <AUTHOR> can ask to see them.

**Each item:** the sentence exactly as it reads (with its `^n^` markers), the reference and its DOI or URL copied from the reference list, a `Check:` line, the Pass 4 and Copilot ruling labelled a hint, one row of boxes, and `Opened:`, `Notes:`, `AI notes:` and `Initials/date:` lines. Only <AUTHOR> fills those four lines. The box sets are `Says it / Says less / Doesn't say it / Source too weak`, `Source found / Reword / Label as illustration` (an uncited number), and `Keep / Replace with a stronger source / Drop` (source quality). `Opened: none — <why>` is the only allowed form when there was nothing to open.

**Signed** means, after HTML comments are stripped:
- every item has exactly one box ticked;
- every item has an `Opened:` value (a value starting with `none` must read `none — <why>`) and an `Initials/date:` value;
- the last non-blank line matches `Signed: <2–3 capital initials> <YYYY-MM-DD>`.

`builtFrom:` records the hashes the sheet was **built from**. The lock does not compare it with the current files, because corrections are expected to change the DOCX after the sheet is built.

**One signature, no second round:**
1. <AUTHOR> marks every item and signs the last line once: `Signed: <initials> <YYYY-MM-DD>`.
2. Items not marked *Says it*, *Source found* or *Keep* become SCIENCE rows tagged `human-verified: item <n>`. Claude drafts each fix in <AUTHOR>'s voice from the item's `Notes:` line only (never from `AI notes:`), as a tracked change in a review copy.
3. <AUTHOR> accepts or edits the changes in Word, or answers `Keep — <reason>`. Claude syncs the MD and re-checks the changed sentences (§3).
4. The signature stands. Claude records each corrected item on the sheet as `Corrected by author <date>: "<new sentence>"`, and nothing is cleared or re-marked. A correction made with the source open needs no Copilot re-run. The one exception is a **newly added source** (one not in the reference list Copilot reviewed): it gets a scoped Copilot re-review of the sentence it supports.
5. **New Tier 1 content.** A correction, an author rewrite or a reopen (§6) can bring in a number, quotation, named study or mechanism that wasn't on the sheet. Claude adds it as an **addendum item**, numbered after the last item, under "Corrections after signing". <AUTHOR> marks and initials just that item. The original signature covers everything else, and the lock waits only for the addendum items to be marked.

Waiver: a `human-source-check: waived — <reason> (<initials> <date>)` line in `Governance/Copilot/Copilot_Waivers.md`.

## 5. The lock

When every row is decided and applied, the re-check is clean, DOCX = MD (manuscript and exercise), the research review is reconciled (or waived), and the HumanSourceCheck is signed (or waived), with every item not marked *Says it*, *Source found* or *Keep* closed in the decisions list and every addendum item marked, Claude writes `Manuscript/Trigger/MANUSCRIPT_LOCKED.md`:

```
lockedAt: <ISO time>
chapterVersion: <x.y.z>
docxSha256: <hash>
mdSha256: <hash>
workbookDocxSha256: <hash or none>
workbookMdSha256: <hash or none>
decisions: <n> rows (<f> fixed, <k> kept, <d> deferred)
research: clear (report <file>, reconciled <n>, human-verified <n>) | waived — <line> | off (author setting)
humanSourceCheck: signed <initials> <date> (<n> items, <c> corrected) | waived — <line> | off (author setting)
houseRules: as of <lock date>
finalLock: no
```

If something is open, Claude says what in chat and records it in `_Pipeline/STATUS.md`. There is no `*_INCOMPLETE.md` file.

A lock-time snapshot of the DOCX and MD goes to `Manuscript/_Locked/`.

**The hash of record** (as in v1.3.0 PHASE 2.5 §0, and the #79 lesson). Every step that asks for "a current lock" compares these hashes with the files:
- If a standing (not superseded) `MANUSCRIPT_SYNCED.md` exists and its hashes still match the files, **its** hashes are the record. The supersede rule keeps only the latest record standing. Step 4's copy-back changes the DOCX on purpose, and that doesn't make the lock stale.
- Otherwise, `MANUSCRIPT_LOCKED.md`'s hashes are the record.
- **The chapter and the workbook exercise are separate pairs.** A workbook-only edit stales only the workbook's record, never the chapter's, and the other way round.
- **During errata** (Step 4 §6), the new lock is newer and has `finalLock: no`, so its hashes are the record. The older `MANUSCRIPT_SYNCED.md` is renamed `MANUSCRIPT_SYNCED_superseded_<timestamp>.md`. Step 4 then writes a new one with `finalLock: yes`.

A record is **stale** when its hashes no longer match the files. File dates never decide this (#48).

## 6. Changing the text after the lock (before the final lock)

There are two ways:
- **A small wording edit** goes into the eBook or print layout during Step 3. Step 4 copies it back once.
- **A change to a claim, number or citation**, or a larger rewrite: <AUTHOR> says "reopen Ch<N>: <sections>, <reason>". Claude adds one line to `Manuscript/Trigger/MANUSCRIPT_REVISED.md`: date, sections, reason. The chat request is the approval, so there is no approval line. It then runs Step 1's checks on those sections, **including a scoped Copilot re-review** (Step 1 §5) of any sentence whose claim, number or citation changed. Their decisions go through Step 2, any new Tier 1 content becomes HumanSourceCheck addendum items (§4 step 5), and Claude writes a new lock. Layouts already built from the old text get the change carried in by hand (a TODO item). This one request replaces v1.3.0's `RERUN_P1` → `RERUN_P2` → `RERUN_P2.5` chain.
