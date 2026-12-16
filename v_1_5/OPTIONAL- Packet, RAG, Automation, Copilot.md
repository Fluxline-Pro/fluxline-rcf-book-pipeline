# OPTIONAL — Packet, RAG, Automation, Copilot (v1.5)

None of this is on the publishing path. Nothing here gates a chapter or a volume, and none of it can change a locked manuscript. Run any of it whenever <AUTHOR> asks.

## Design packet (was v1.3.0 PHASE 1 Steps 1–11 artifacts and PHASE 3 Part B)

Built only on request, from the **final** text (after Step 4), so it never needs redoing:
- review packet;
- training materials;
- reference guides;
- slide deck (PPTX + PDF);
- marketing intake and seeds.

The procedures are v1.3.0 PHASE 1 and PHASE 3 Part B (packet DSM, Claude Design), unchanged. Outputs keep their v1.3.0 folders (`ReviewPacket/`, `Training/`, `ReferenceGuides/`, `Slides/`, `Marketing/`, `DesignPacket/`).

## RAG and automation (was v1.3.0 PHASE 5 and PHASE 6)

- **RAG index:** chunks from the final text, local (ChromaDB) and optionally cloud (Azure Blob), built per chapter after Step 4 or nightly. The procedure is v1.3.0 PHASE 5, unchanged (chunk rule: 500–1000 words, 100-word overlap, section name in metadata, never split a concept).
- **Automation and marketing workflows** (n8n, OpenClaw): v1.3.0 PHASE 6, with one change. Every generated item is a draft, and only <AUTHOR> approves it.
  - **Marketing drafts run on request.** `MARKETING_READY.md` is retired, so the marketing-drafts workflow has no file trigger. Start it by hand or through its webhook.
  - It finds the chapter by its `Marketing/Intake/` files, so it needs an intake.
  - It writes to `Marketing/Generated/<YYYYMMDD>/` and doesn't create new folders (n8n's file node can't). Make sure that day's folder exists before a run.

## Copilot checkpoints (optional evidence)

Only the **research review in Step 1** gates anything (on by default; `MY_PIPELINE.md` can turn it off). These are second opinions <AUTHOR> may run; a Copilot `PASS` never certifies anything:

| Review | Handoff | When it's useful |
|---|---|---|
| Concept images | `COPILOT_HANDOFFS/COPILOT_PHASE3_IMAGE_GENERATION.md` | making figures (Step 3) |
| Design review | `COPILOT_HANDOFFS/COPILOT_PHASE3_5_DESIGN_REVIEW.md` | after the eBook pass (Step 3) |
| Print PDF review | `COPILOT_HANDOFFS/COPILOT_PRINT_PDF_REVIEW.md` | before "final" (Step 3) |
| Kindle review | `COPILOT_HANDOFFS/COPILOT_KINDLE_REVIEW.md` | on the volume EPUB |
| Publication review | `COPILOT_HANDOFFS/COPILOT_PHASE6_5_PUBLICATION_QA.md` | before the volume sign-off |

Claude checks any report you save the same way as the research report: front matter, hashes, and every negative finding verified against its source. Confirmed findings become TODO items or format-check items.
