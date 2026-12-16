"""Release mirror: copies the finished section files into <releaseRoot> in book order so the whole volume can be seen
in one place. The working files stay where the pipeline expects them; the release folder is a mirror. Re-run after any
re-export or rebuild:
    python -I -B release_sync.py --config <releaseRoot>/_build/volume_config.json [--out <dir>]
It replaces each mirrored folder's contents (except the Covers and Audiobook folders and any release.keep folder, whose
files are only refreshed), so never edit files inside the release folder; edit the originals.
Every source and folder name is checked before anything is deleted; any problem exits with status 1 and changes nothing."""
import datetime
import pathlib
import shutil
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import volcfg


def plan(cfg):
    """(sets, keep): folder -> [(name, source Path)], and the set of never-wiped folders."""
    B, rel = cfg.book_root, cfg["release"]
    sets = {"Print": [(e["file"], B / e["titlePage"]) for e in cfg["editions"]] + [(s["file"], B / s["source"]) for s in cfg["print"]["sections"]]}
    for folder, items in rel["sets"].items():
        sets[folder] = [(i["name"], B / i["source"]) for i in items]
    # Finished audiobook files (passed the ACX and script checks), listed in release.audioDone; rebuilt on every run so
    # this folder only ever holds approved takes. Originals stay in each section's Audiobook folder.
    sets["Audiobook/Done"] = [(pathlib.Path(p).name, B / p) for p in rel.get("audioDone", [])]
    keep = set(volcfg.ALWAYS_KEEP) | set(rel.get("keep", []))
    return sets, keep


def check(cfg, sets, keep):
    """All problems found before any change: bad folder names, sources missing or outside the book root."""
    probs = volcfg.release_set_problems(cfg["release"]["sets"], cfg.out_root, keep)
    book = cfg.book_root.resolve()
    for folder, items in sets.items():
        for name, src in items:
            if not src.exists():
                probs.append(f"missing source: {folder}/{name} <- {src}")
                continue
            try:
                src.resolve().relative_to(book)
            except ValueError:
                probs.append(f"source outside the book root: {folder}/{name} <- {src}")
            if pathlib.Path(name).name != name:
                probs.append(f"{folder}/{name}: file name must not contain a path")
    return probs


def main(argv=None):
    cfg, _ = volcfg.parse_args("Mirror the volume's finished files into the release folder.", argv=argv)
    B, OUT = cfg.book_root, cfg.out_root
    sets, keep = plan(cfg)
    probs = check(cfg, sets, keep)
    if probs:
        print("release_sync stopped before changing anything:\n  " + "\n  ".join(probs))
        return 1
    rows = []
    for folder, items in sets.items():
        d = OUT / folder
        if folder not in keep and d.exists():
            p = volcfg.folder_problem(folder, OUT, keep, script_owned=folder in volcfg.SCRIPT_OWNED)
            if p:
                print(f"refusing to delete {d}: {p}")
                return 1
            shutil.rmtree(d)
        d.mkdir(parents=True, exist_ok=True)
        for name, src in items:
            shutil.copy2(src, d / name)
            rows.append((folder, name, src.relative_to(B), datetime.datetime.fromtimestamp(src.stat().st_mtime).strftime("%Y-%m-%d %H:%M")))
    (OUT / "Kindle").mkdir(exist_ok=True)
    (OUT / "Kindle/README.md").write_text(
        "# Kindle\n\nThe Kindle edition (EPUB for KDP), built here directly by `kindle_build.py` from the per-section Kindle builds "
        "(never wiped by `release_sync.py`). Open the .epub in Kindle Previewer to check it. No cover inside: KDP takes the cover as a separate upload.\n",
        encoding="utf-8")
    pages, nprint, book = cfg["estimatedPages"], len(cfg["editions"]), cfg["book"]
    L = [f"# {book['title']}: {book['volumeLine']} release files", "",
         f"Refreshed {datetime.datetime.now():%Y-%m-%d %H:%M} by `release_sync.py`.",
         "These are **copies**. Edit the originals (paths below) and re-run the script; anything changed in here is overwritten.", "",
         "- **Print/**: every print PDF in book order. The 01 files are the title and copyright pages, one per edition.",
         f"- **PrintInteriors/**: the {nprint} upload-ready {pages}-page interiors, built here directly by `print_interior_build.py` from Print/ (never wiped by this script). Re-run it after this script whenever a section is re-exported.",
         "- **Samples/**: the unwatermarked retail sample, built by `sample_build.py` from the interior (never wiped by this script).",
         "- **eBook/**: the assembled eBook PDF (master) and its storefront download copy, both built by `ebook_build.py`, and the retail EPUB, built by `retail_epub_build.py` from the Kindle EPUB. None is wiped by this script; rebuild the EPUB after any Kindle rebuild.",
         "- **Covers/**: the eBook and audiobook cover art (originals, not copies) and the cover dimensions. **Covers/Print/** holds copies of the print covers; their originals are in the book root.",
         "- **Audiobook/**: `TODO.md` (the recording checklist, edited here directly), the companion PDF, the recording plan, and **Done/** with the finished MP3s that passed the ACX and script checks (listed in `release.audioDone` in the config).",
         "- **Kindle/**: the Kindle EPUB, built here directly by `kindle_build.py` (never wiped by this script).",
         "- **QA/**: the print QA summary and the build reports.", "",
         "| Folder | File | Original | Original modified |", "|---|---|---|---|"]
    L += [f"| {a} | {b} | `{c}` | {t} |" for a, b, c, t in rows]
    (OUT / "README.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{len(rows)} files copied to {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
