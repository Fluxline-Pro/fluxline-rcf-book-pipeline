# Pipeline v1.5 (BETA)

**BETA** until a first chapter has run through it end to end and `format_check.py` exists (`MIGRATION_FROM_v1_3_0.md` §4).

v1.5 is a simplified pipeline: 4 steps per chapter and 1 stage per volume, run in chat (#81).

| Read | For |
|---|---|
| `HOW_TO_RUN.md` | what to do, step by step (start here) |
| `PIPELINE_OVERVIEW.md` | records, roles, folders, house rules (wins if anything disagrees) |
| `STEP 1- Check.md` | every content check, one decisions list, the Copilot research review |
| `STEP 2- Lock.md` | decisions applied, the HumanSourceCheck, the lock |
| `STEP 3- Layout.md` | figures, eBook pass, print IDMLs, the format check |
| `STEP 4- Final.md` | the final lock, Kindle, the narration script, errata |
| `VOLUME- Release.md` | assembling, checking and releasing a volume; covers; platform settings; audiobook |
| `OPTIONAL- Packet, RAG, Automation, Copilot.md` | work that never gates anything |
| `MIGRATION_FROM_v1_3_0.md` | the phase and file map, chapters in progress, deploy steps |
| `PLACEHOLDERS.md` | the tokens and how to replace them |
| `COPILOT_HANDOFFS/` | the Copilot prompts (only the research review is required) |
| `templates/` | the HumanSourceCheck template, the print style-map example |

Procedures that didn't change (the lock-audit categories, the Copilot two-stage review, the print design rules, the Kindle build, the narration rules) are cited from `v_1_3_0/` by section, not copied. Where a cited section mentions RERUN or trigger files, the v1.5 step file replaces that part.
