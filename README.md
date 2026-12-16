# Fluxline Book Pipeline

**A free, step-by-step way to take your finished manuscript to a published book (print, eBook, Kindle and audiobook) with AI help you control.**

It was built to publish *The Resonance Core Framework™* by Terence Waters ([Fluxline.pro](https://fluxline.pro)). It's shared for indie authors who want a reliable process without hiring a production team or learning to code.

> **Current version: v1.5 (BETA).** It works, and it has already taken a full-length book volume to print. "BETA" means it's still being refined as new chapters run through it. The format check and the volume release scripts are in `v_1_5/tools/`. Some other helper scripts the steps use (the manuscript sync, the text comparisons, and the reference and audio checks) aren't published in this repository yet. Without them, the format check still checks your PDFs, and Claude does the other checks by reading the files, which is slower.

## The one idea behind it: your manuscript is king

A book that ships in several formats has the same words living in many files, and each copy drifts: a fix made in the print layout never reaches the Kindle file, or a sentence changes in the audiobook script. This pipeline keeps **your manuscript as the single source of truth**. Every other file has to match it, and AI never changes it without your OK.

## How it works

You work with Claude in an ordinary chat. You say what you want next, and Claude does the checking and building. You make the decisions.

**For each chapter, four steps:**

| Step | You say | What happens |
|---|---|---|
| **1. Check** | "Check chapter 3" | Claude reads the chapter for errors, inconsistencies and unsupported claims, and gives you one list of findings. A second AI assistant double-checks your facts and sources (on by default; you can turn it off). |
| **2. Lock** | "I've made my edits, lock it" | You decide each finding and make your own edits in Word. Claude applies the small fixes you approve, then locks the chapter so it can't drift. |
| **3. Layout** | "Build the eBook", then "build print" | Claude builds the eBook and print layouts from the locked text, then runs the *format check*: margins, page numbers, references, and whether the layout still matches your manuscript. You review the layouts. |
| **4. Final** | "It's final" | The text from your finished layout becomes the final manuscript. Claude builds the Kindle file and, if you want one, the audiobook script. |

**When a book (or volume) is done, one release stage:** Claude assembles the print interiors, eBook, Kindle and EPUB files and a sample, checks them, and gives you a single upload checklist for Amazon KDP, IngramSpark or your own store.

## You choose how much AI

The pipeline is modular. In the setup chat you pick:

- **How much AI:** *assisted* (Claude suggests and builds, and you approve), *checks only* (Claude reports, and you make every change), or *by hand* (no AI at all; the steps become your checklist).
- **Fact checking:** an independent research review plus your own quick source check. Both are on by default, and you can turn them off for fiction.
- **What you're making:** print, eBook, Kindle, EPUB, a companion workbook, an audiobook. Keep what you want and skip the rest.
- **Extras** such as AI-made images, an AI-voice audiobook or background automation. All are off unless you turn them on, and disclosed when used.

## Get started in about 10 minutes

1. **Open [START_HERE.md](./START_HERE.md)** and copy the setup prompt into a Claude chat.
2. **Answer Claude's questions.** It makes your settings file, `MY_PIPELINE.md`.
3. **Open Claude Code in your book folder** and say: "Read MY_PIPELINE.md and set up my book." Claude makes the folders and runs a one-time check of the whole manuscript. Then put your first chapter (a Word file) where it tells you and say: "Check chapter 1."

To change your choices later, see [CUSTOMIZE.md](./CUSTOMIZE.md).

### What you need

- A **Claude** account ([claude.ai](https://claude.ai)). Any chat works for setup. For the chapter work, use **Claude Code** (part of the Claude desktop app), because Claude needs to open and save files in your book folder.
- Your manuscript in **Microsoft Word** (.docx). Google Docs works if you download it as Word.
- **Optional:** Adobe InDesign, if you want Claude to build your print layout files. Without it, you lay out the book in your own tool and Claude checks the PDF.
- **For the research review** (on by default): Microsoft Copilot or another AI assistant.

## What's in this repository

| Folder or file | What it is |
|---|---|
| [`START_HERE.md`](./START_HERE.md) | the setup prompt, so start here |
| [`CUSTOMIZE.md`](./CUSTOMIZE.md) | every choice explained, and how to change it |
| [`v_1_5/`](./v_1_5) | the current pipeline: the step files Claude follows, templates and tools |
| [`v_1_5/HOW_TO_RUN.md`](./v_1_5/HOW_TO_RUN.md) | the steps in detail, if you want to read along |
| [`CHANGELOG.md`](./CHANGELOG.md) | what changed in each version, and why |
| `v_1_3_0/` and older | earlier versions, kept for books already in progress on them ([version history](./archived-versions/README_through_v1_5_BETA.md)) |

## Contributing

Issues and pull requests are welcome, especially from authors who have used this on a different kind of book or with different tools. If you adapt a step for another layout tool or store, a pull request adding it is more useful than a fork nobody finds.

## License

GPL-3.0. See [LICENSE](./LICENSE). The pipeline is free to use and adapt. The book it was built for is not part of this repository.
