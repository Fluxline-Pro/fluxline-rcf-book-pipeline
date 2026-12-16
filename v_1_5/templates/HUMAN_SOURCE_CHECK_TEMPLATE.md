# Ch<N> "<Chapter title>": human source check

<!-- Template: v_1_5/templates/HUMAN_SOURCE_CHECK_TEMPLATE.md (STEP 2 §4). Claude fills it in after every decision is applied
     and DOCX = MD. Save as <CH_ROOT>/DeepResearch/<ChapterName>_HumanSourceCheck.md.
     Rules for Claude:
     - Tier 1 only. Leave out common knowledge (STEP 2 §4): widely known facts and definitions, well-known historical facts,
       hedged general consensus, ordinary terms of art, and the book's own framework, stories, exercises and encouragement.
       A claim both Pass 4 and Copilot rated Low and agreed on is common knowledge unless it gives a number or names a study.
     - Quote each sentence exactly as it reads now, with its ^n^ markers.
     - Copy DOIs and URLs from the reference list, never from memory.
     - Label every AI ruling a hint. Write a fact as verified only if you read the source on the page in this run, and say where.
     - Invent no page, DOI or quotation. List only what a human has to check.
     - Leave Opened:, Notes:, AI notes: and Initials/date: blank. Only the author fills them.
     - After the author signs, never clear marks or the signature. Record each correction as "Corrected by author <date>".
     - New Tier 1 content from a correction, rewrite or reopen is an addendum item (STEP 2 §4 step 5): the full item block,
       numbered after the last item, under "Corrections after signing". The author marks and initials just that item. -->

builtFrom: docxSha256 <hash> · mdSha256 <hash>
Prepared by Claude, <YYYY-MM-DD>, for author verification (STEP 2 §4). Checked by: <AUTHOR> (<initials>).

**What this is.** The AI checks are done: Pass 4, the Copilot research review and your decisions. This sheet is the part only you can do: **open each source and confirm it says what the sentence says.** The AI rulings are hints, not verdicts.

**What's left out.** <n> statements were treated as common knowledge and aren't listed here. Ask Claude to show them if you want to look.

**How to mark each item.**
- `[x] Says it`: the source states it, or clearly supports it at this strength.
- `[x] Says less`: the source supports a weaker or narrower version. Note what it actually says.
- `[x] Doesn't say it`: you couldn't find support. Note where you looked.
- `[x] Source too weak`: it's true, but the source isn't good enough for this book.

**For each item you mark:**
- **Opened:** name what you read yourself, for example `Opened: <Author year>, ch. 6` or `Opened: DOI page, abstract only`. If there was nothing to open, write `Opened: none — <why>`.
- **AI notes:** paste anything an AI tool told you here, not in Notes. Only your **Notes** become fixes.
- **Initials/date:** add `<initials> <YYYY-MM-DD>` when you finish the item.
- **Notes:** write any fix you want here.

When every item is marked, sign once at the bottom. Claude turns your Notes into tracked changes for you to accept in Word, and your signature stands. There's no second round. A correction you make with the source open needs no new Copilot review. Only a newly added source does.

**Time.** <n> items, probably <estimate>.

**Access.** Journal articles: the DOI links (note which are open access). Books: your copy, a library, or a preview (<list the books>).

---

## Open the source

### A. Quotes and named works

**1. Epigraph.** "<quotation>" — <attribution>
- **Check:** the exact wording in the named work (page); whether it's the author's own line or a quotation of someone else; whether the book is reference 1 (no marker on the attribution line).
- **Hint:** <Pass 4 / Copilot ruling, short>
- [ ] Says it  [ ] Says less  [ ] Doesn't say it  [ ] Source too weak
- Opened:
- Notes:
- AI notes:
- Initials/date:

### B. Numbers

**<n>. <short label> (ref <n>).** "<sentence, exactly, with ^n^>"
- **Check:** <the figure, its unit and scope, and whether the source states it or it was derived>.
- **Link:** <DOI or URL from the reference list>
- **Hint:** <ruling>
- [ ] Says it  [ ] Says less  [ ] Doesn't say it  [ ] Source too weak
- Opened:
- Notes:
- AI notes:
- Initials/date:

*(For an uncited number, use this box set instead:)* `- [ ] Source found  [ ] Reword  [ ] Label as illustration`

### C. Named research (what X found)

**<n>. <Author year> (ref <n>).** "<sentence>"
- **Check:** <study or review; what it actually reports; whether the sentence is stronger than the paper>.
- The same lines as above: Link, Hint, the boxes, Opened, Notes, AI notes, Initials/date.

### D. Mechanisms beyond textbook basics, and safety-relevant lines

**<n>. <label>.** "<sentence>"
- **Check:** <whether the cited source covers it; any simplification that crosses into being wrong; for a safety line, that it is present and accurate>.
- The same lines as above.

### E. Source quality (box set: Keep / Replace with a stronger source / Drop)

**<n>. Refs <n>.** <why the source may be weak or off-topic for its claim>
- [ ] Keep  [ ] Replace with a stronger source  [ ] Drop (other refs cover it)
- Opened:
- Notes:
- AI notes:
- Initials/date:

---

## Corrections after signing

<!-- Claude appends one line per corrected item: "Item <n>: Corrected by author <date>: "<new sentence>"", and the full block of any addendum item (numbered after the last item). Never clears the signature. -->

<!-- Sign once every item is marked: "Signed: <initials> <YYYY-MM-DD>". -->
Signed:
