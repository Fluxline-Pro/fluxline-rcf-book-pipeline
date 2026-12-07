# Customize the Pipeline

Your choices live in one file, `MY_PIPELINE.md`, in your book folder. The [setup chat](./START_HERE.md) makes it for you. To change a choice later, edit the file (it's plain text) or tell Claude, for example "turn the audiobook on" or "switch me to checks only". Claude updates the file and goes by the new answer from the next step on. Chapters already locked keep the choices they were locked with, unless you say otherwise.

## What never changes

Whatever you choose, these five rules hold. They are what keeps the book yours.

1. **Your manuscript is the source of truth.** The eBook, print book, Kindle file and audiobook script must all match it.
2. **AI never changes your manuscript without your OK.** It suggests, and you decide. Changes to how your writing sounds (your voice) are yours to make, in Word.
3. **Every change is backed up and logged.** Old copies go to an archive folder. Nothing is deleted.
4. **The lock comes before design.** After the final lock, the manuscript is read-only unless you find a major error.
5. **Nothing publishes itself.** You approve and upload everything.

## Your choices, and what each one changes

### How much AI

| Choice | What Claude does | What you do |
|---|---|---|
| **Assisted** (recommended) | Checks each chapter, lists every finding in one decisions list, makes the small fixes you approve (typos, punctuation, reference formatting), and builds the eBook, print and Kindle files | Answer the decisions list, make your voice edits, check the layouts, upload |
| **Checks only** | Checks and reports, builds the decisions list, and runs the format check on your files. It never edits the manuscript and never builds layouts, Kindle files or audiobook scripts | Make every change, layout and export yourself |
| **By hand** | Nothing, unless you ask. Use the step files as your checklist | Everything |

### Research review and source check (Step 1 and Step 2)

- **Independent research review**, on by default. A second AI assistant, such as Microsoft Copilot, checks your facts and sources before the chapter is locked, using a folder Claude prepares. Each finding becomes a row in your decisions list. With it **off**, Step 1 skips the research folder, and the chapter's lock record notes that you turned it off.
- **Your own source check**, on by default. Claude lists only the important claims, such as statistics, study results and quotes (common knowledge is left out). You open each source, tick it, and sign the sheet once. It can only be off when the research review is off too. A book that makes factual claims should keep both.
- Good reasons to turn both off: fiction, poetry, or memoir with no factual claims.

### What you're making (Step 3, Step 4 and the release)

| Setting | Off means |
|---|---|
| **Print book** | Step 3 skips the print layout and the print checks. The release has no print editions or print covers |
| **Print layout tool: not InDesign** | Claude can't build the layout files. You lay out the book in your own tool (Affinity Publisher, Vellum, Atticus, Word and so on), export a PDF, and Claude runs the format check on it: margins, page numbers, references, and whether the text still matches your manuscript |
| **eBook PDF for your own website** | No eBook PDF to sell yourself. Claude still builds the eBook pages, because every other format is checked against them |
| **Kindle** | Step 4 skips the Kindle file. If you want an audiobook, Claude still makes the Kindle-ready text the narration script is built from. If you want the EPUB for other stores, Claude still builds a Kindle EPUB at release as a stepping stone, because the EPUB is made from it; it just isn't shipped |
| **EPUB for other stores** | The release skips the EPUB, the eBook file stores such as Apple Books and Kobo use |
| **Workbook** | Steps 1–3 skip the workbook exercise that otherwise travels with each chapter |
| **Audiobook** | Step 4 skips the narration script, and the release skips the audio checks and the audiobook companion PDF. Planning an **AI voice**? Audiobook stores have their own rules about AI narration, so check them before you record |
| **Images** | *None* or *my own*: Claude only checks that each figure is placed and labelled. *AI-made*: Claude also writes the prompts for the image tool at Step 3, and the book's AI note mentions them |
| **AI note in the book** | Off means no note. On, Claude drafts a short AI-use note for your copyright or front matter page, and you approve the wording before it goes in. Many stores and readers expect one, so we recommend keeping it |
| **Automation** | No background programs. Claude runs the checks when you ask. This is the right choice for most authors |

### Volumes

If your book comes out in volumes, each volume gets its own release: print, eBook, Kindle and audiobook. Claude keeps a small settings file per volume listing its chapters, editions and ISBNs, so each new volume reuses the same release process.

### House rules

Over time you'll make style decisions, such as "numbered footnotes, not in-text citations" or "em dashes only for emphasis". Tell Claude, and it adds the rule to the table at the bottom of `MY_PIPELINE.md` with the date. A rule applies to chapters not yet locked from that date on. Locked chapters stay as they are, unless you name them.

## Where the details are

You don't need to read these to use the pipeline, since Claude does. They're here if you're curious, or want to change how a step works.

- [`v_1_5/SETUP.md`](./v_1_5/SETUP.md): what Claude does when you say "Read MY_PIPELINE.md and set up my book"
- [`v_1_5/HOW_TO_RUN.md`](./v_1_5/HOW_TO_RUN.md): the steps, in order
- [`v_1_5/PIPELINE_OVERVIEW.md`](./v_1_5/PIPELINE_OVERVIEW.md): folders, records and roles
- `v_1_5/STEP 1- Check.md` to `STEP 4- Final.md`, and `VOLUME- Release.md`: the full rules for each step
- [`v_1_5/PLACEHOLDERS.md`](./v_1_5/PLACEHOLDERS.md): the blanks in the step files, such as your book's title and folder, if you set things up by hand
