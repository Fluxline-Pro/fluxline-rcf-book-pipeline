"""Shared loader, validator and safety helpers for volume_config.json (schema 1).

Every volume build script calls `volcfg.parse_args(...)` and works only from the returned `Config`.

Roots:
- `book_root`    the book's working tree (read-only inputs: section PDFs, eBook PDFs, IDML, Markdown).
- `release_root` the real release folder (read-only when `--out` is given).
- `out_root`     where outputs are written: `--out` if given, otherwise `release_root`.
Outputs of earlier builds (Print/, PrintInteriors/, Kindle/ ...) are read from `out_root`; originals that
only exist in the real release folder (such as the eBook cover) are read with `release_file()`.

Output-root guard (`Config.check_output_root`, run by `parse_args`):
- a normal run needs the config at <releaseRoot>/_build/<file>;
- with `--out` the folder must be new, empty, or carry the marker file `.volume_tools_out` (written on first use),
  and may not be the real release folder or inside or around it;
- on any run the output root may not equal or contain the book root.
"""
import argparse
import json
import pathlib
import re
import sys

SCHEMA = 1
ISBN_RE = re.compile(r"^\d{3}-\d{1,5}-\d{1,7}-\d{1,7}-\d$")
MARKER = ".volume_tools_out"
ALWAYS_KEEP = ("Covers", "Audiobook")                      # refreshed, never wiped
BUILD_OUTPUTS = ("PrintInteriors", "Kindle", "eBook", "Samples")   # written by their own scripts, never by release_sync
SCRIPT_OWNED = ("Print", "Audiobook/Done")                 # release_sync's own mirrors (wiped and rebuilt)
KEY_RE = re.compile(r"^[a-z0-9]+$")


class ConfigError(ValueError):
    pass


# ---------------------------------------------------------------- pure helpers
def isbn13_ok(isbn):
    """Hyphenated ISBN-13 with a correct check digit."""
    if not isinstance(isbn, str) or not ISBN_RE.match(isbn):
        return False
    d = [int(c) for c in isbn if c.isdigit()]
    if len(d) != 13:
        return False
    total = sum(x * (1 if i % 2 == 0 else 3) for i, x in enumerate(d[:12]))
    return (10 - total % 10) % 10 == d[12]


def roman(n):
    """Lower-case roman numeral for 1..3999 ('' for n < 1)."""
    out = ""
    for v, s in ((1000, "m"), (900, "cm"), (500, "d"), (400, "cd"), (100, "c"), (90, "xc"), (50, "l"), (40, "xl"),
                 (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")):
        while n >= v:
            out += s
            n -= v
    return out


def expected_folio(n, folio):
    """Assembled page n -> the folio it prints: roman from romanStartPage, arabic from arabicStartPage, none before."""
    if n >= folio["arabicStartPage"]:
        return str(n - folio["arabicOffset"])
    if n >= folio["romanStartPage"]:
        return roman(n - folio["romanOffset"])
    return None


def sample_pages(folio, sample):
    """0-based page indices in the interior: (index of the last kept body page, index of the first About page).
    Body page 1 is PDF page arabicOffset + 1, so book page f is index arabicOffset + f - 1."""
    off = folio["arabicOffset"]
    return off + sample["lastBodyFolio"] - 1, off + sample["aboutFolio"] - 1


def _parts(key):
    return [p for p in re.split(r"[\\/]", key)]


def set_key_problem(key):
    """Lexical problems with a release.sets folder key (None if fine)."""
    if not isinstance(key, str) or not key.strip():
        return "empty folder name"
    if re.match(r"^([A-Za-z]:|[\\/])", key) or pathlib.PureWindowsPath(key).is_absolute() or pathlib.PurePosixPath(key).is_absolute():
        return "absolute path"
    parts = _parts(key)
    if any(p in ("", ".", "..") for p in parts):
        return "must be a clean relative path (no '..', '.', or empty parts)"
    if any(c in key for c in ':*?"<>|'):
        return "invalid characters"
    low = "/".join(parts).lower()
    if parts[0].lower() in (b.lower() for b in BUILD_OUTPUTS):
        return f"{parts[0]} is written by its own build script"
    for o in SCRIPT_OWNED:
        if o != "Print" and (low == o.lower() or low.startswith(o.lower() + "/")):
            return f"{o} is written by release.audioDone"
    if low == "print" or low.startswith("print/"):
        return "Print is release_sync's own mirror"
    return None


def folder_problem(key, out_root, keep, script_owned=False):
    """Problems with wiping/creating <out_root>/<key> (None if safe). Run right before rmtree."""
    if script_owned:
        if key not in SCRIPT_OWNED:
            return f"{key} is not a script-owned folder"
    else:
        p = set_key_problem(key)
        if p:
            return p
    root = pathlib.Path(out_root).resolve()
    target = (root / key).resolve()
    try:
        target.relative_to(root)
    except ValueError:
        return f"{key} resolves outside the output root"
    if target == root:
        return f"{key} is the output root"
    low = "/".join(_parts(key)).lower()
    for k in keep:
        kl = "/".join(_parts(k)).lower()
        if kl.startswith(low + "/"):                       # wiping an ancestor of a kept folder would delete it
            return f"{key} contains the kept folder {k}"
    return None


def release_set_problems(sets, out_root, keep):
    probs = []
    for key in sets:
        p = folder_problem(key, out_root, keep)
        if p:
            probs.append(f"release.sets[{key!r}]: {p}")
    return probs


def root_problems(config_path, release_root, book_root, out_root, redirected):
    """Pure check of the output-root guard. Returns a list of problems."""
    probs = []
    cp = pathlib.Path(config_path).resolve()
    rel, book, out = (pathlib.Path(x).resolve() for x in (release_root, book_root, out_root))
    if not redirected:
        if cp.parent.name != "_build" or cp.parent.parent != rel:
            probs.append(f"the config must sit in <releaseRoot>/_build/ ({rel / '_build'}); it is {cp}")
    else:
        for a, b in ((out, rel), (rel, out)):
            if a == b or a in b.parents:
                probs.append(f"--out {out} is, or is inside or around, the real release folder {rel}")
                break
        if out.exists() and any(out.iterdir()) and not (out / MARKER).exists():
            probs.append(f"--out {out} is not empty and has no {MARKER} marker; use a new or empty folder")
    if out == book or out in book.parents:
        probs.append(f"the output root {out} equals or contains the book root {book}")
    return probs


# ---------------------------------------------------------------- validation
def _get(d, dotted):
    cur = d
    for k in dotted.split("."):
        if not isinstance(cur, dict) or k not in cur:
            return None
        cur = cur[k]
    return cur


REQUIRED = ["schema", "paths.bookRoot", "paths.releaseRoot", "estimatedPages", "trim.widthIn", "trim.heightIn",
            "trim.bleedIn", "kdp.gutterIn", "kdp.outsideIn", "book.title", "book.subtitle", "book.volumeLine",
            "book.author", "book.publisher", "book.noRegisteredMarkPattern", "print.titleBundlePages",
            "print.interiorName", "print.sections", "print.folio", "editions", "release.sets"]
FOLIO_KEYS = ("romanStartPage", "romanOffset", "arabicStartPage", "arabicOffset")
SECTION_KEYS = {
    "ebook": ("outputName", "tocJson", "metaTitle", "metaSubject", "metaKeywords", "metaCreator", "pieces", "downloadCopy"),
    "retailEpub": ("outputName", "isbn", "subtitle", "cover", "coverAlt"),
    "sample": ("outputName", "interiorEdition", "cover", "spineIn", "lastBodyFolio", "stopAfterText", "nextHeading",
               "aboutFolio", "metaSubject", "bookmarks"),
    "companion": ("outputName", "output", "metaSubject", "pieces"),
    "kindle": ("stem", "uuidSeed", "sections"),
}


def _dicts(lst):
    return isinstance(lst, list) and all(isinstance(x, dict) for x in lst)


def _dupes(vals):
    vals = [v for v in vals if v]
    return sorted({v for v in vals if vals.count(v) > 1})


def validate(raw):
    """Return a list of every problem found (empty = valid). Pure: touches no files."""
    if not isinstance(raw, dict):
        return ["config must be a JSON object"]
    probs = [f"missing key: {k}" for k in REQUIRED if _get(raw, k) is None]
    if raw.get("schema") is not None and raw["schema"] != SCHEMA:
        probs.append(f"schema {raw['schema']} not supported (expected {SCHEMA})")
    ep = raw.get("estimatedPages")
    if ep is not None and (not isinstance(ep, int) or isinstance(ep, bool) or ep <= 0 or ep % 2):
        probs.append("estimatedPages must be a positive even integer")
    folio = _get(raw, "print.folio")
    if folio is not None:
        if not isinstance(folio, dict):
            probs.append("print.folio must be an object")
        else:
            for k in FOLIO_KEYS:
                if not isinstance(folio.get(k), int):
                    probs.append(f"print.folio.{k} must be an integer")
    secs = _get(raw, "print.sections")
    if secs is not None:
        if not _dicts(secs) or not secs:
            probs.append("print.sections must be a non-empty list of objects")
        else:
            for key in ("file", "source"):
                for i, s in enumerate(secs):
                    if not s.get(key):
                        probs.append(f"print.sections[{i}] has no {key}")
                for v in _dupes([s.get(key) for s in secs]):
                    probs.append(f"duplicate print section {key}: {v}")
            for n in _dupes([s.get("section") for s in secs]):
                probs.append(f"duplicate print section name: {n}")
    eds = raw.get("editions")
    if eds is not None:
        if not _dicts(eds) or not eds:
            probs.append("editions must be a non-empty list of objects")
            eds = []
        for field in ("key", "isbn", "file"):
            for v in _dupes([e.get(field) for e in eds]):
                probs.append(f"duplicate edition {field}: {v}")
        for i, e in enumerate(eds):
            for f in ("key", "label", "titlePage", "file", "isbn", "covers"):
                if f not in e:
                    probs.append(f"editions[{i}] missing {f}")
            if "isbn" in e and not isbn13_ok(e["isbn"]):
                probs.append(f"editions[{i}] ({e.get('key')}) ISBN not a valid hyphenated ISBN-13: {e['isbn']}")
    else:
        eds = []
    # sections the scripts index directly: required keys when the section is present
    for name, keys in SECTION_KEYS.items():
        sec = raw.get(name)
        if sec is None:
            continue
        if not isinstance(sec, dict):
            probs.append(f"{name} must be an object")
            continue
        probs += [f"missing key: {name}.{k}" for k in keys if k not in sec]
    rel = raw.get("release")
    if rel is not None:
        if not isinstance(rel, dict):
            probs.append("release must be an object")
        else:
            sets = rel.get("sets")
            if isinstance(sets, dict):
                for key, items in sets.items():
                    p = set_key_problem(key)
                    if p:
                        probs.append(f"release.sets[{key!r}]: {p}")
                    if not _dicts(items) or any("name" not in i or "source" not in i for i in items):
                        probs.append(f"release.sets[{key!r}] must be a list of {{name, source}}")
            elif sets is not None:
                probs.append("release.sets must be an object")
            if not isinstance(rel.get("keep", []), list) or not isinstance(rel.get("audioDone", []), list):
                probs.append("release.keep and release.audioDone must be lists")
    r = raw.get("retailEpub")
    isbns = [e.get("isbn") for e in eds]
    if isinstance(r, dict) and r.get("isbn") is not None:
        if not isbn13_ok(r["isbn"]):
            probs.append(f"retailEpub.isbn not a valid hyphenated ISBN-13: {r['isbn']}")
        isbns.append(r["isbn"])
    for v in _dupes(isbns):
        probs.append(f"ISBN used twice: {v}")
    sm = raw.get("sample")
    if isinstance(sm, dict):
        if sm.get("interiorEdition") not in [e.get("key") for e in eds]:
            probs.append(f"sample.interiorEdition {sm.get('interiorEdition')!r} is not an edition key")
        for k in ("lastBodyFolio", "aboutFolio"):
            if k in sm and not isinstance(sm[k], int):
                probs.append(f"sample.{k} must be an integer")
        if "spineIn" in sm and not isinstance(sm["spineIn"], (int, float)):
            probs.append("sample.spineIn must be a number")
        if "bookmarks" in sm and not _dicts(sm["bookmarks"]):
            probs.append("sample.bookmarks must be a list of objects")
    kd = raw.get("kindle")
    if isinstance(kd, dict) and "sections" in kd:
        ks = kd["sections"]
        if not _dicts(ks):
            probs.append("kindle.sections must be a list of objects")
        else:
            keys = [s.get("key") for s in ks]
            for i, k in enumerate(keys):
                if not isinstance(k, str) or not KEY_RE.match(k):
                    probs.append(f"kindle.sections[{i}] key {k!r} must match [a-z0-9]+")
            for k in _dupes(keys):
                probs.append(f"duplicate kindle section key: {k}")
            if any("package" in s for s in ks) and not kd.get("package"):
                probs.append("kindle.package is required because a section uses `package`")
    eb = raw.get("ebook")
    if isinstance(eb, dict) and "pieces" in eb:
        pcs = eb["pieces"]
        if not _dicts(pcs):
            probs.append("ebook.pieces must be a list of objects")
        else:
            keys = [p.get("key") for p in pcs]
            for k in _dupes(keys):
                probs.append(f"duplicate eBook piece key: {k}")
            if "toc" not in keys:
                probs.append("ebook.pieces needs an entry with key `toc` (the Contents piece)")
            for i, p in enumerate(pcs):
                for f in ("key", "title", "source"):
                    if f not in p:
                        probs.append(f"ebook.pieces[{i}] missing {f}")
    co = raw.get("companion")
    if isinstance(co, dict) and "pieces" in co and not _dicts(co["pieces"]):
        probs.append("companion.pieces must be a list of objects")
    return probs


# ---------------------------------------------------------------- Config
class Config:
    def __init__(self, raw, path, out=None):
        self.raw, self.path = raw, pathlib.Path(path)
        self.book_root = pathlib.Path(raw["paths"]["bookRoot"])
        self.release_root = pathlib.Path(raw["paths"]["releaseRoot"])
        self.out_root = pathlib.Path(out) if out else self.release_root
        self.redirected = out is not None

    def __getitem__(self, k):
        return self.raw[k]

    def get(self, k, default=None):
        return self.raw.get(k, default)

    def need(self, section):
        """The config section a script depends on, or a clear exit if the config doesn't have it."""
        if section not in self.raw:
            raise SystemExit(f"{self.path}: this script needs a `{section}` section")
        return self.raw[section]

    def book(self, rel):
        """Path under the book root (absolute paths pass through)."""
        return self.book_root / rel

    def out(self, rel):
        """Path under the output root (where this run writes and where earlier outputs are read)."""
        return self.out_root / rel

    def release_file(self, rel):
        """An original that lives in the real release folder: the output root if it is there, else the real one."""
        p = self.out_root / rel
        return p if p.exists() else self.release_root / rel

    def edition(self, key):
        for e in self.raw["editions"]:
            if e["key"] == key:
                return e
        raise ConfigError(f"no edition with key {key!r} (have {[e['key'] for e in self.raw['editions']]})")

    def require(self, paths):
        missing = [str(p) for p in paths if not pathlib.Path(p).exists()]
        if missing:
            raise SystemExit("missing input files:\n  " + "\n  ".join(missing))

    def check_output_root(self):
        """Refuse unsafe output roots (see module docstring); on a first `--out` use, write the marker."""
        probs = root_problems(self.path, self.release_root, self.book_root, self.out_root, self.redirected)
        if probs:
            raise SystemExit("refusing to run:\n  " + "\n  ".join(probs))
        if self.redirected:
            self.out_root.mkdir(parents=True, exist_ok=True)
            (self.out_root / MARKER).write_text("Output folder of volume build scripts (--out). Safe to delete.\n", encoding="utf-8")

    @property
    def page_w(self):
        t = self.raw["trim"]
        return (t["widthIn"] + t["bleedIn"]) * 72        # bleed on the outside edge only

    @property
    def page_h(self):
        t = self.raw["trim"]
        return (t["heightIn"] + 2 * t["bleedIn"]) * 72   # bleed top and bottom


def load(path, out=None):
    path = pathlib.Path(path)
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ConfigError(f"config not found: {path}")
    except json.JSONDecodeError as e:
        raise ConfigError(f"{path}: not valid JSON: {e}")
    probs = validate(raw)
    if probs:
        raise ConfigError(f"{path}: invalid config:\n  " + "\n  ".join(probs))
    return Config(raw, path, out)


def parse_args(description, extra=None, argv=None, guard=True):
    """Common command line: --config <volume_config.json> [--out <dir>]. Returns (Config, args)."""
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=description)
    ap.add_argument("--config", required=True, help="path to volume_config.json (in <releaseRoot>/_build/)")
    ap.add_argument("--out", help="write outputs under this new or empty folder instead of the release root")
    if extra:
        extra(ap)
    a = ap.parse_args(argv)
    try:
        cfg = load(a.config, a.out)
    except ConfigError as e:
        raise SystemExit(str(e))
    if guard:
        cfg.check_output_root()
    return cfg, a
