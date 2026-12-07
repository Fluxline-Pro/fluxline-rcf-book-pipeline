# Volume release scripts (v1.5)

Generic builds for the **Volume Release** stage (`v_1_5/VOLUME- Release.md` §2). Everything book-specific lives in one
`volume_config.json`; the next volume writes a new config and runs the same scripts.

## Setup

1. Copy `volume_config.example.json` to `<RELEASE_ROOT>/_build/volume_config.json` and replace every placeholder
   (paths, section lists, editions and ISBNs, titles, `estimatedPages`, the sample's stopping point, the audio done list).
2. Keep one copy of the scripts for every volume (for example `<BOOK_ROOT>/_BookPublication/_VolumeTools/`). Do not copy them into each volume.
3. Needs Python 3 with `pymupdf` and `Pillow`. Tests need `pytest`.

## Running

Every script takes the same arguments and is run isolated, with no bytecode written:

```
python -I -B <script>.py --config <RELEASE_ROOT>/_build/volume_config.json [--out <dir>]
```

`--out` writes every output under `<dir>` instead of the release root and reads earlier outputs from there. Use it for a
trial run; it never touches the release folder. (Originals that only exist in the release folder, such as the eBook cover,
are still read from there.) `kindle_build.py` also needs `--write`; without it, it checks only.

Run order (after any section is re-exported, start again at 1):

| # | Script | Makes | Needs first |
|---|---|---|---|
| 1 | `release_sync.py` | `Print/` (every section's print PDF in book order), the covers, `Audiobook/Done/`, `QA/` copies, an index in `README.md` | |
| 2 | `print_interior_build.py` | `PrintInteriors/<name>.pdf`, one per edition, with `_BuildReport.json` and a README | 1 |
| 3 | `sample_build.py` | `Samples/<name>.pdf`, the retail sample | 2 |
| 4 | `ebook_build.py` | `eBook/<name>.pdf`, the storefront eBook with no ISBN and linked contents, its `_Download` copy and `_BuildReport.md` | |
| 5 | `kindle_build.py --write` | `Kindle/<stem>.epub`, an `.html` proof, `figures/`, `_BuildReport.json` | |
| 6 | `retail_epub_build.py` | `eBook/<name>.epub`, the retail EPUB (eBook ISBN, cover inside) and its `_BuildReport.json` | 5 |
| 7 | `companion_build.py` | the audiobook companion PDF (appendices, glossary, About the Author, page numbers removed), then run 1 again to copy it in | |

`release_sync.py` empties every mirrored folder except those listed in `release.keep`, so never point it at a folder whose
files are already uploaded unless that folder is in `keep`. Use `--out` for trial runs.

## Files

- `volcfg.py` loads and validates the config (missing keys, duplicate names, ISBN-13 format and check digit) and resolves paths.
- `idml_text.py` reads an IDML's text; `kindle_build.py` uses it to check back matter against print.
- `volume_config.example.json` shows every key with placeholder values.
- `tests/` has the unit tests: `python -B -m pytest -p no:cacheprovider v_1_5/tools/volume/tests`.

## Config keys

`schema`, `paths` (`bookRoot`, `releaseRoot`), `estimatedPages`, `trim`, `kdp`, `book`, `print` (`sections`, `folio`,
`titleBundlePages`, `interiorName`), `editions`, `release` (`sets`, `audioDone`, `keep`), `ebook`, `retailEpub`, `sample`,
`companion`, `kindle`. The example file shows each.

- `print.sections` is the ordered body. Each entry: `file` (name in `Print/`), `source` (relative to `bookRoot`), `section` (pipeline section or folder name).
- Folio rule: assembled page *n* prints roman(*n* − `romanOffset`) from `romanStartPage`, and *n* − `arabicOffset` from `arabicStartPage`.
- `editions[]`: `key`, `label`, `titlePage` (source path relative to `bookRoot`), `file` (its name in `Print/`), `isbn`, `covers` (relative to the release root).
