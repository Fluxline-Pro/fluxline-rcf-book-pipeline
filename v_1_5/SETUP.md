# Setup: what Claude does when you say "Read MY_PIPELINE.md and set up my book"

You do this once per book. You make `MY_PIPELINE.md` in the setup chat (`../START_HERE.md`), put it in your book folder, open Claude Code there, and say the line above. Claude then follows the five parts below, in order, and tells you what it did. It asks you only when it needs something it can't work out.

## 1. Make the folders

Claude creates these under your book folder (`<BOOK_ROOT>`). The full map is in `PIPELINE_OVERVIEW.md` §5.

| Folder | What it holds |
|---|---|
| `Chapters/` | one folder per chapter. Step 1 makes each chapter's subfolders when you start it |
| `_BookGovernance/` | the book's checks and records: `Audit/`, `FormatCheck/`, `Glossary/`, `NextEdition/` |
| `_BookPublication/` | one release folder per volume, made at the release stage |
| `_FinalizedReleases/` | each signed volume checklist |
| `_Pipeline/` | `STATUS.md`, one line per step and anything still open |
| `<PASS7_SOURCE>` | where you drop each finished chapter's Word file |
| `<DRAFT_SOURCE>` | the full draft, for the book audit (part 4) |
| `_eBookDSM/` | the eBook design files. The eBook is always built, because every other format is checked against it |
| `_PrintDSM/` | print templates. Only with **Print book: yes** and an InDesign layout |

Your to-do file, `<AUTHOR>_TODO.md`, sits beside the book folder. Claude starts it the first time there is something for you to do by hand.

## 2. Fill in the blanks

The step files use placeholders such as `<BOOK_TITLE>` and `<BOOK_ROOT>` (`PLACEHOLDERS.md` lists them all). Claude replaces them with your answers from `MY_PIPELINE.md`: your name, the title, the book folder and a short name for the book. It makes the replacement in your copy of `v_1_5/`, and in `v_1_3_0/`, because v1.5 points to some v1.3.0 procedures by section.

It leaves the rest alone until a step needs them (design-system links, print template files, the volume's release folder), and then it asks you.

## 3. The format check settings

Claude copies `tools/format_check.config.example.json` to `format_check.config.json`, beside `format_check.py`, and fills in your book folder. The three `tools` entries stay **empty** unless you have those three helper tools. The format check then shows each missing one as "not installed" (information only, never a hold) and still runs its own PDF checks.

## 4. The one-time book audit

Before chapter 1, Claude offers a read-only audit of your whole draft: the v1.3.0 `PHASE 0.9` audit in **Mode F**. It looks for terms that drift, definitions that disagree and numbers that don't match across chapters, then lists what you need to decide. Your answers become the book's two canonical files: `_BookGovernance/Audit/Audit_CanonicalTerms.json` and `_BookGovernance/Glossary/Glossary_Canonical.json`. The finished audit leaves `_BookGovernance/Audit/Trigger/AUDIT_CLEAR.md`.

You can also say **"proceed without it."** Claude then writes `audit: skipped` in `_Pipeline/STATUS.md` and starts the two canonical files empty. They fill up as you decide findings chapter by chapter. Nothing else is blocked.

## 5. Your Word file is all you supply

You give Claude each chapter as a Word file (`.docx`). The Word file is the canonical one. Claude makes the matching `.md` copy from it: with `docx_md_sync.py` if you have it, otherwise by reading the Word file and writing the text out itself (`PIPELINE_OVERVIEW.md` §4). Making the copy never changes your Word file.

## When it's done

Claude writes `Setup done <date>` in `_Pipeline/STATUS.md` and tells you what was skipped because of your choices. Your next step is to put chapter 1's Word file in `<PASS7_SOURCE>` and say "check Ch1".
