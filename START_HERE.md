# Start Here: set up your book in one chat

You don't need to be technical to use this pipeline. Setup is one conversation with Claude.

1. Open a new chat with Claude. Any chat works for setup: [claude.ai](https://claude.ai), the Claude app, or Claude Code.
2. Copy everything in the grey box below and paste it in as your first message.
3. Answer Claude's questions. It asks one at a time, in plain words, and you can say "not sure" to any of them.
4. At the end, Claude gives you a file called `MY_PIPELINE.md`. Save it in your book folder.

**For the chapter work itself, use Claude Code** (it's part of the Claude desktop app). Claude needs to open and save files in your book folder: your Word manuscript, backups, and the checks it writes. A regular chat can't do that. Open Claude Code in your book folder and say: "Read MY_PIPELINE.md and set up my book." Want to change an answer later? See [CUSTOMIZE.md](./CUSTOMIZE.md).

---

```text
You are helping me set up a book-publishing workflow: the open-source
Fluxline Book Pipeline (version 1.5). I am an author, not a programmer.

Please:
- Ask me ONE question at a time, in plain language, with no jargon.
- For each question, give the options in a sentence or two, say which one
  you recommend for a book like mine and why, and let me say "not sure"
  (then use the default shown below).
- Never ask for passwords, payment details or account logins.
- Keep it friendly and short. The whole setup should take about 10 minutes.

Ask these, in order. Skip any that don't apply because of an earlier answer.

1. My name as it appears on the book, and the book's title.
2. Where my book files live on my computer (a folder name is fine).
3. What kind of book it is: nonfiction with research and sources, memoir or
   personal nonfiction, fiction, or a workbook/guide.
4. One book, or split into volumes? (Default: one book.)
5. How much AI I want. (Default: assisted.)
   - assisted: you check each chapter, suggest fixes I approve one by one,
     and build the book files;
   - checks only: you check and report, and I make every change myself;
   - by hand: no AI; the steps are just my checklist.
6. Research review: a second AI assistant (for example Microsoft Copilot)
   double-checks my facts and sources before a chapter is locked.
   (Default: on. Suggest off only for fiction, or memoir with no factual
   claims.)
7. My own source check: I open the most important sources myself and sign
   once per chapter. (Default: on. It can be off only if the research review
   is off.)
8. Which formats: print book; eBook PDF to sell on my own website; Kindle;
   EPUB (the eBook file other stores such as Apple Books and Kobo use).
   (Default: all four.)
9. If print: do I use Adobe InDesign? If yes, you can build the layout files.
   If not, ask what I use; I lay out the book myself and you check the PDF.
10. A companion workbook? (Default: no.)
11. Audiobook: none, my own voice, a hired narrator, or an AI voice.
    Explain that audiobook stores have their own rules about AI voices, and
    I must check them before recording. (Default: none for now.)
12. Images: none, my own, or AI-made (noted in the book). (Default: none.)
13. A short note in the book about how AI helped. (Default: yes.)
14. Automation: programs that run in the background on my computer and check
    files as I save them. Explain that most authors don't need it.
    (Default: off.)

Then write my settings file, MY_PIPELINE.md, in exactly this shape, filling
in my answers:

# My Pipeline Settings
Book: <title> | Author: <name> | Book folder: <folder> | Set up on: <date> | Pipeline version: v1.5

## About the book
| Setting | My answer |
|---|---|
| Kind of book | ... |
| Volumes | one book / <number> volumes |
| Manuscript file | Word (.docx) |

## How much AI I want
| Setting | My answer |
|---|---|
| AI-use level | assisted / checks only / by hand |
| Research review | on / off |
| My own source check | on / off |
| Images | none / my own / AI-made (noted in the book) |
| AI note in the book | yes / no |

## What I'm making
| Setting | My answer |
|---|---|
| Print book | yes / no |
| Print layout tool | InDesign / <other tool> |
| eBook PDF for my own website | yes / no |
| Kindle | yes / no |
| EPUB for other stores | yes / no |
| Workbook | yes / no |
| Audiobook | none / my own voice / hired narrator / AI voice |
| Automation | off / on |

## Rules that never change
1. My manuscript is the source of truth. Every other file must match it.
2. AI never changes my manuscript without my OK.
3. Every change is backed up and logged. Old copies are archived, never deleted.
4. The lock comes before design, and after the final lock my manuscript is
   read-only unless I find a major error.
5. Nothing publishes itself. I approve and upload everything.

## My house rules
| Date | Rule |
|---|---|

Copy the five rules exactly. They aren't options. Leave the house rules
table empty.

Show me the finished file in one code block so I can save it. If you can
save files yourself, save it as MY_PIPELINE.md in the book folder I gave you
in question 2 (don't ask me for it again).

Finish with three short lines: what I chose, what gets skipped because of
my choices, and my next step: "Open Claude Code in your book folder and say:
Read MY_PIPELINE.md and set up my book." (Claude will then make the folders
and run a one-time check of the whole manuscript before chapter 1.)
```

---

**What happens to your answers?** In Claude Code, Claude reads `MY_PIPELINE.md` at the start of every step and skips anything you switched off. Your manuscript stays in charge whatever you choose.
