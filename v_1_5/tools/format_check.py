#!/usr/bin/env python
"""format_check.py: one PASS/HOLD format report per section (pipeline v1.5, Step 3 section 5).

Replaces the separate print QA, congruency and bold checks. It calls the existing tools as subprocesses (it never
imports or edits them) and adds the PDF checks the first volume needed at release:

  wrapped      print_check.py <section> --quiet      print vs eBook text drift and print layout
               congruency_check.py <section> --quiet manuscript / eBook / numbers (pass 1; the eBook<->print leg is
                                                     skipped because print_check covers it)
               print_bold_check.py --idml --md       bold terms (only when the section's IDML and manuscript MD exist)
  built in     KDP margins, reference numbering 1..N, duplicate running heads and folios, folio continuity,
               running-head colour (PyMuPDF, on the section's print PDF)

Severity: HOLD, WARN or INFO. The verdict is HOLD when a HOLD finding is neither accepted nor listed as accepted
in <Section>_Accepted.json. Layout-only differences never HOLD; a difference that changes digits or a citation does;
print text drift is WARN (print edits are valid and sync outward).

Usage:
  python -I -B format_check.py <Section> [--print-pdf FILE] [--volume-config FILE] [--config FILE]
                                         [--skip-tools] [--after-final-lock]
  python -I -B format_check.py --interior <assembled interior PDF> [--name NAME] [--volume-config FILE]
  python -I -B format_check.py <Section> --accept KEY[,KEY] --reason "why"     (appends to <Section>_Accepted.json)

Report: <outputDir>/<Section>_FormatCheck.md and .json (outputDir comes from format_check.config.json).
Exit code: 0 PASS, 1 HOLD, 2 the tool could not run.
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys

try:
    import pymupdf
except ImportError:  # older PyMuPDF
    import fitz as pymupdf  # type: ignore

HERE = pathlib.Path(__file__).resolve().parent
EPS = 1e-6
BAND_IN = 0.75           # header / footer band, measured in from the trim edge
MAX_RUNNING_SIZE = 11.5  # running heads, feet and folios are small text
KDP_GUTTER_TABLE = [(150, 0.375), (300, 0.5), (500, 0.625), (700, 0.75), (828, 0.875)]   # pages -> gutter (in)
REF_HEADINGS = {"REFERENCES", "NOTES", "ENDNOTES", "REFERENCES AND NOTES"}
TOOL_BOOTSTRAP = ("import os, runpy, sys; p = sys.argv[1]; sys.path.insert(0, os.path.dirname(p)); "
                  "sys.argv = sys.argv[1:]; runpy.run_path(p, run_name='__main__')")


# ─── config ──────────────────────────────────────────────────────────────────

def load_json(path: pathlib.Path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))


def load_tool_config(path: str | None) -> dict:
    p = pathlib.Path(path) if path else HERE / "format_check.config.json"
    if not p.exists():
        raise SystemExit(f"Tool config not found: {p}. Copy format_check.config.example.json to format_check.config.json and fill it in.")
    cfg = load_json(p)
    book = pathlib.Path(cfg["bookRoot"])
    gov = book / "_BookGovernance"
    cfg.setdefault("outputDir", str(gov / "FormatCheck"))
    cfg.setdefault("printQaDir", str(gov / "PrintQA"))
    cfg.setdefault("congruencyQaDir", str(gov / "CongruencyQA"))
    cfg.setdefault("format", {})
    cfg.setdefault("python", sys.executable)
    cfg.setdefault("toolTimeoutSec", 1800)
    return cfg


def load_volume_config(path: str | None, tool_cfg: dict) -> tuple[dict | None, str]:
    p = pathlib.Path(path or tool_cfg.get("volumeConfig") or "")
    if not str(p) or not p.exists():
        return None, f"volume config not found ({p}); position-dependent checks (KDP gutter, folio continuity) skipped"
    return load_json(p), ""


def format_settings(vol: dict | None, tool_cfg: dict) -> dict:
    s = {"disallowedRunningHeadColors": [], "colorTolerance": 12}
    s.update(tool_cfg.get("format", {}))
    if vol:
        s.update(vol.get("format", {}))
    return s


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.strip().lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def kdp_limits(vol: dict | None) -> tuple[float, float, str]:
    """(gutter in, outside in, source note). Without a volume config the KDP table is read at the estimated
    page count, or at 700 pages when that is missing too (gutter 0.75 in)."""
    if vol and "kdp" in vol:
        return float(vol["kdp"]["gutterIn"]), float(vol["kdp"]["outsideIn"]), "volume config"
    n = (vol or {}).get("estimatedPages") or 700
    for upto, g in KDP_GUTTER_TABLE:
        if n <= upto:
            return g, 0.25, f"KDP table for {n} pages (estimate)"
    return 0.875, 0.25, f"KDP table for {n} pages (estimate)"


# ─── findings ────────────────────────────────────────────────────────────────

def key_for(*parts) -> str:
    return hashlib.sha1("|".join(str(p) for p in parts).encode("utf-8")).hexdigest()[:10]


def finding(check: str, severity: str, page, detail: str, key: str | None = None, **extra) -> dict:
    f = {"check": check, "severity": severity, "page": page, "detail": detail,
         "key": key or key_for(check, page, detail)}
    f.update(extra)
    return f


def sha256_of(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def roman(n: int) -> str:
    out = ""
    for v, s in ((1000, "m"), (900, "cm"), (500, "d"), (400, "cd"), (100, "c"), (90, "xc"), (50, "l"), (40, "xl"),
                 (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")):
        while n >= v:
            out += s
            n -= v
    return out


# ─── PDF reading ─────────────────────────────────────────────────────────────

class PageInfo:
    """Lines of one page (text, bbox, size, colour) plus its trim box."""

    def __init__(self, page, index: int):
        self.index = index                   # 0-based within the file
        t = page.trimbox
        self.has_trim = tuple(t) != tuple(page.mediabox)
        self.trim = (t.x0, t.y0, t.x1, t.y1)
        self.lines: list[dict] = []
        for b in page.get_text("dict")["blocks"]:
            if b.get("type") != 0:
                continue
            for ln in b["lines"]:
                spans = [s for s in ln["spans"] if clean(s["text"])]
                if not spans:
                    continue
                self.lines.append({
                    "text": clean("".join(s["text"] for s in ln["spans"])),
                    "bbox": tuple(ln["bbox"]),
                    "size": max(s["size"] for s in spans),
                    "color": spans[0]["color"],
                    "spans": spans,
                })

    def band(self, line: dict) -> str | None:
        """'header', 'footer' or None, by the line's position relative to the trim box."""
        x0, y0, x1, y1 = self.trim
        if line["bbox"][3] <= y0 + BAND_IN * 72:
            return "header"
        if line["bbox"][1] >= y1 - BAND_IN * 72:
            return "footer"
        return None


def clean(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("﻿", "").replace("​", "")).strip()


def read_pages(doc) -> list[PageInfo]:
    return [PageInfo(doc[i], i) for i in range(doc.page_count)]


# ─── checks ──────────────────────────────────────────────────────────────────

def check_kdp(pages: list[PageInfo], first_page: int | None, gutter_in: float, outside_in: float) -> list[dict]:
    """Text spans inside the trim box: gutter from the binding edge, outside margin on the other three edges."""
    out = []
    for pg in pages:
        x0t, y0t, x1t, y1t = pg.trim
        n = None if first_page is None else first_page + pg.index
        recto = None if n is None else (n % 2 == 1)    # recto: binding on the left
        worst_g = worst_o = None
        for ln in pg.lines:
            for s in ln["spans"]:
                bx0, by0, bx1, by1 = s["bbox"]
                if bx1 <= x0t or bx0 >= x1t or by1 <= y0t or by0 >= y1t:
                    continue                             # outside the trim box
                txt = clean(s["text"])
                tb = min(by0 - y0t, y1t - by1) / 72
                if recto is None:
                    o = tb
                    edge = "top/bottom"
                else:
                    gutter = ((bx0 - x0t) if recto else (x1t - bx1)) / 72
                    outer = ((x1t - bx1) if recto else (bx0 - x0t)) / 72
                    if worst_g is None or gutter < worst_g[0]:
                        worst_g = (gutter, txt)
                    o = min(outer, tb)
                    edge = "outside/top/bottom"
                if worst_o is None or o < worst_o[0]:
                    worst_o = (o, txt, edge)
        label = f"p.{n}" if n else f"file p.{pg.index + 1}"
        if worst_g is not None:
            g, txt = worst_g
            if g < gutter_in + 0.01 - EPS:
                out.append(finding("kdp-gutter", "HOLD", n or pg.index + 1,
                                   f"{label}: text {g:.3f} in from the binding edge, below the KDP minimum {gutter_in:.3f} in "
                                   f"(+0.01 in): \"{txt[:40]}\"", key_for("kdp-gutter", n or f"file{pg.index + 1}", txt[:40])))
            elif g < gutter_in + 0.06 - EPS:
                out.append(finding("kdp-gutter", "WARN", n or pg.index + 1,
                                   f"{label}: text {g:.3f} in from the binding edge, within 0.05 in of the limit "
                                   f"{gutter_in + 0.01:.3f} in: \"{txt[:40]}\"", key_for("kdp-gutter", n or f"file{pg.index + 1}", txt[:40])))
        if worst_o is not None and worst_o[0] < outside_in - EPS:
            o, txt, edge = worst_o
            out.append(finding("kdp-outside", "HOLD", n or pg.index + 1,
                               f"{label}: text {o:.3f} in from the trim ({edge}), below {outside_in:.3f} in: \"{txt[:40]}\"",
                               key_for("kdp-outside", n or f"file{pg.index + 1}", txt[:40])))
    return out


QUOTE_STARTS = ("“", "‘", '"', "'")


def entry_beside(pg: PageInfo, num: dict) -> bool:
    """A hanging reference number shares its top with the first line of its entry, which starts to its right."""
    for l in pg.lines:
        if l is num or not (9 <= l["size"] <= 12.5) or re.fullmatch(r"\d{1,3}[.)]?", l["text"]):
            continue
        if abs(l["bbox"][1] - num["bbox"][1]) <= 4 and l["bbox"][0] >= num["bbox"][2] - 0.5:
            return True
    return False


def collect_reference_lists(pages: list[PageInfo]) -> list[dict]:
    """Every References / Notes heading with the hanging or inline entry numbers after it, up to the next heading
    (any line of 14 pt or more that is not a pull quote)."""
    sections: list[dict] = []
    cur = None
    for pg in pages:
        x0t = pg.trim[0]
        for ln in sorted(pg.lines, key=lambda l: (l["bbox"][1], l["bbox"][0])):
            txt = ln["text"]
            if ln["size"] >= 14 and txt.upper() in REF_HEADINGS:
                cur = {"page": pg.index, "nums": [], "title": txt}
                sections.append(cur)
                continue
            if cur is None:
                continue
            if ln["size"] >= 14 and not txt.startswith(QUOTE_STARTS):
                cur = None                                 # the next heading ends the list
                continue
            if pg.band(ln) or ln["size"] > 12:
                continue                                   # folios, running heads, pull quotes
            m = re.fullmatch(r"(\d{1,3})[.)]?", txt)
            if m:                                          # a number hanging beside the first line of an entry
                m = m if entry_beside(pg, ln) else None
            else:
                m2 = re.match(r"(\d{1,3})[.)]\s+[A-Z]", txt)  # "12. Author (2020)..." on one line
                m = m2 if m2 and ln["bbox"][0] < x0t + 1.5 * 72 else None
            if m:
                cur["nums"].append((pg.index, ln["bbox"][1], int(m.group(1))))
    return sections


def manuscript_reference_count(md: pathlib.Path) -> int | None:
    """Numbered entries under the manuscript's References heading (None when there is no such heading)."""
    count, inside = 0, False
    for line in md.read_text(encoding="utf-8", errors="replace").splitlines():
        if re.match(r"#{1,3}\s*(references|notes|endnotes)\s*$", line.strip(), re.I):
            inside, count = True, 0
            continue
        if inside and re.match(r"#{1,6}\s", line):
            break
        if inside and re.match(r"\s*\d{1,3}\.\s+\S", line):
            count += 1
    return count if inside else None


def check_reference_numbering(pages: list[PageInfo], first_page: int | None, md_count: int | None = None,
                              expect_refs: bool = False, notes: list[str] | None = None) -> list[dict]:
    """Numbered entries after a References / Notes heading start at 1 and run 1..N with no gaps or repeats, and
    N equals the manuscript's reference count when the manuscript is known."""
    out = []
    notes = notes if notes is not None else []
    sections = collect_reference_lists(pages)
    pnum = lambda i: (first_page + i) if first_page else i + 1
    numbered = [s for s in sections if s["nums"]]
    if expect_refs and not sections:
        notes.append("no References or Notes heading found in this section's print PDF")
    for sec in numbered:
        nums = sec["nums"]
        seq = [n for _, _, n in nums]
        problems = []
        if seq[0] != 1:
            problems.append(f"starts at {seq[0]} (expected 1)")
        for (pa, _, a), (pb, _, b) in zip(nums, nums[1:]):
            if b == a:
                problems.append(f"{a} repeats on p.{pnum(pb)}")
            elif b != a + 1:
                problems.append(f"{a} is followed by {b} on p.{pnum(pb)}")
        if problems:
            out.append(finding("reference-numbering", "HOLD", pnum(nums[0][0]),
                               f"{sec['title'].title()} list ({len(seq)} numbers, {seq[0]}..{seq[-1]}): " + "; ".join(problems[:4]),
                               key_for("reference-numbering", sec["title"], seq[0], seq[-1], len(seq), "; ".join(problems))))
    if md_count is not None and len(numbered) == 1:
        n = len(numbered[0]["nums"])
        if n != md_count:
            out.append(finding("reference-count", "HOLD", pnum(numbered[0]["nums"][0][0]),
                               f"the print References list has {n} numbered entries, the manuscript has {md_count}",
                               key_for("reference-count", n, md_count)))
    elif md_count is not None and len(numbered) > 1:
        notes.append("reference count not compared: more than one numbered References list in the PDF")
    elif md_count is None and expect_refs:
        notes.append("manuscript MD (or its References heading) not found; the reference count was not compared")
    return out


def norm_running(txt: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", " ", txt).strip().upper()


def folio_candidates(pg: PageInfo) -> list[str]:
    c = []
    for ln in pg.lines:
        if (pg.band(ln) and ln["size"] <= MAX_RUNNING_SIZE and re.fullmatch(r"\d{1,4}|[ivxlcdm]{1,7}", ln["text"], re.I)
                and not entry_beside(pg, ln)):
            c.append(ln["text"].lower())
    return c


def check_running_heads(pages: list[PageInfo], first_page: int | None) -> list[dict]:
    """The same running-head, running-foot or folio text twice on one page."""
    out = []
    for pg in pages:
        n = (first_page + pg.index) if first_page else pg.index + 1
        counts = collections.Counter()
        for ln in pg.lines:
            if pg.band(ln) and ln["size"] <= MAX_RUNNING_SIZE:
                t = norm_running(ln["text"])
                if t:
                    counts[(pg.band(ln), t)] += 1
        for (band, t), c in counts.items():
            if c >= 2:
                out.append(finding("duplicate-running-head", "HOLD", n,
                                   f"p.{n}: the {band} text \"{t[:50]}\" appears {c} times", key_for("dup", n, band, t)))
        folios = {f for f in folio_candidates(pg)}
        if len(folios) >= 2:
            out.append(finding("duplicate-running-head", "HOLD", n,
                               f"p.{n}: more than one folio on the page ({', '.join(sorted(folios))})",
                               key_for("dup-folio", n, ",".join(sorted(folios)))))
    return out


def expected_folio(n: int, rule: dict) -> str | None:
    a_start, r_start = rule.get("arabicStartPage"), rule.get("romanStartPage")
    if a_start and n >= a_start:
        return str(n - rule["arabicOffset"])
    if r_start and n >= r_start:
        return roman(n - rule["romanOffset"])
    return None


def check_folios(pages: list[PageInfo], first_page: int, rule: dict) -> list[dict]:
    out = []
    for pg in pages:
        n = first_page + pg.index
        exp = expected_folio(n, rule)
        cands = folio_candidates(pg)
        if exp is None or not cands:
            continue                                       # no folio is fine
        if exp.lower() not in cands:
            out.append(finding("folio-continuity", "HOLD", n,
                               f"p.{n}: prints {', '.join(cands)}, expected {exp}", key_for("folio", n, ",".join(cands), exp)))
    return out


def check_running_colour(pages: list[PageInfo], first_page: int | None, disallowed: list[str], tol: float) -> list[dict]:
    if not disallowed:
        return []
    bad = [(h, hex_to_rgb(h)) for h in disallowed]
    out = []
    for pg in pages:
        n = (first_page + pg.index) if first_page else pg.index + 1
        hit = None
        for ln in pg.lines:
            if not pg.band(ln) or ln["size"] > MAX_RUNNING_SIZE:
                continue
            for s in ln["spans"]:
                c = s["color"]
                rgb = ((c >> 16) & 255, (c >> 8) & 255, c & 255)
                for h, ref in bad:
                    if sum((a - b) ** 2 for a, b in zip(rgb, ref)) ** 0.5 <= tol:
                        hit = (clean(s["text"])[:30], "#%02X%02X%02X" % rgb, h)
                        break
                if hit:
                    break
            if hit:
                break
        if hit:
            out.append(finding("running-head-colour", "WARN", n,
                               f"p.{n}: running head or folio \"{hit[0]}\" is {hit[1]}, a disallowed light colour ({hit[2]})",
                               key_for("colour", n, hit[0], hit[1])))
    return out


def check_bleed_side(pages: list[PageInfo], first_page: int) -> list[dict]:
    """Recto pages have their bleed on the right (trim x0 = 0); verso pages on the left."""
    out = []
    for pg in pages:
        if not pg.has_trim:
            continue
        n = first_page + pg.index
        trim_left = pg.trim[0] > 1.0                      # bleed on the left
        if trim_left == (n % 2 == 1):
            out.append(finding("page-position", "WARN", n,
                               f"p.{n}: the bleed is on the {'left' if trim_left else 'right'}, but an assembled page {n} is "
                               f"{'recto (bleed right)' if n % 2 else 'verso (bleed left)'}; check the section's position",
                               key_for("bleedside", n)))
    return out


def run_pdf_checks(path: pathlib.Path, first_page: int | None, vol: dict | None, fmt: dict, notes: list[str],
                   md_refs: int | None = None, expect_refs: bool = False) -> tuple[list[dict], int]:
    doc = pymupdf.open(path)
    pages = read_pages(doc)
    n_pages = doc.page_count
    doc.close()
    findings: list[dict] = []
    gutter, outside, src = kdp_limits(vol)
    notes.append(f"KDP limits: gutter {gutter:.3f} in (HOLD below {gutter + 0.01:.3f}, WARN below {gutter + 0.06:.3f}), outside {outside:.3f} in ({src})")
    no_trim = [pg.index + 1 for pg in pages if not pg.has_trim]
    if no_trim:
        findings.append(finding("page-geometry", "INFO", None,
                                f"{len(no_trim)} page(s) have no TrimBox (first: file p.{no_trim[0]}); margins are measured from the page edge, which includes the bleed",
                                key_for("no-trimbox", len(no_trim))))
    findings += check_kdp(pages, first_page, gutter, outside)
    findings += check_reference_numbering(pages, first_page, md_refs, expect_refs, notes)
    findings += check_running_heads(pages, first_page)
    rule = ((vol or {}).get("print") or {}).get("folio")
    if first_page is not None and rule:
        findings += check_folios(pages, first_page, rule)
        findings += check_bleed_side(pages, first_page)
    else:
        notes.append("folio continuity skipped (no section position or no folio rule)")
    findings += check_running_colour(pages, first_page, fmt.get("disallowedRunningHeadColors", []), float(fmt.get("colorTolerance", 12)))
    return findings, n_pages


# ─── section position in the assembled volume ────────────────────────────────

def resolve_section_pdf(vol: dict, entry: dict) -> pathlib.Path | None:
    paths = vol.get("paths", {})
    for cand in (pathlib.Path(paths.get("bookRoot", "")) / entry.get("source", "") if entry.get("source") else None,
                 pathlib.Path(paths.get("releaseRoot", "")) / "Print" / entry.get("file", "")):
        if cand and cand.is_file():
            return cand
    return None


def section_position(vol: dict | None, section: str, notes: list[str], findings: list[dict] | None = None) -> tuple[int | None, dict | None]:
    """First assembled page of `section` = titleBundlePages + 1 + the page counts of every earlier print section.
    A section that is in the config but whose position cannot be computed adds a WARN to `findings`."""
    if not vol:
        return None, None
    secs = (vol.get("print") or {}).get("sections", [])
    idx = next((i for i, s in enumerate(secs) if s.get("section", "").lower() == section.lower()), None)
    if idx is None:
        notes.append(f"section \"{section}\" is not in the volume config; position-dependent checks (KDP gutter, folio continuity) skipped")
        return None, None
    first = int(vol["print"].get("titleBundlePages", 0)) + 1
    for s in secs[:idx]:
        p = resolve_section_pdf(vol, s)
        if p is None:
            msg = f"position unknown: the earlier section file {s.get('file')} was not found, so the KDP gutter and folio checks did not run"
            notes.append(msg)
            if findings is not None:
                findings.append(finding("page-position", "WARN", None, msg, key_for("position-unknown", section, s.get("file"))))
            return None, secs[idx]
        with pymupdf.open(p) as d:
            first += d.page_count
    notes.append(f"section starts at assembled page {first} ({'recto, binding on the left' if first % 2 else 'verso, binding on the right'})")
    return first, secs[idx]


# ─── wrapped tools ───────────────────────────────────────────────────────────

def run_tool(cfg: dict, script: str, args: list[str]) -> subprocess.CompletedProcess:
    """Run one of the existing tools as its own process. -X utf8 keeps its output readable under -I."""
    cmd = [cfg["python"], "-X", "utf8", "-I", "-B", "-c", TOOL_BOOTSTRAP, script, *args]
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                          timeout=int(cfg["toolTimeoutSec"]))


def fresh(path: pathlib.Path, started: float) -> bool:
    return path.exists() and path.stat().st_mtime >= started - 2


def tail(s: str, n: int = 300) -> str:
    s = (s or "").strip().replace("\n", " ")
    return s[-n:]


def tool_unset(cfg: dict, key: str, check: str, tool: str) -> dict | None:
    """A tool left empty in the config is not installed: one INFO, never a HOLD. (A path that is set but wrong still HOLDs.)"""
    if (cfg.get("tools") or {}).get(key):
        return None
    return finding(check, "INFO", None, f"{tool} not installed (set tools.{key} in the config to use it), so this part was skipped", key_for(check, "not-installed"))


def tool_failed(tool: str, check: str, why: str) -> dict:
    """A wrapped tool that did not produce a result means part of the check did not run: HOLD, never a clean pass.
    The key is stable (check|failed) so the author can accept it."""
    return finding(check, "HOLD", None, f"{tool} failed, so this part of the check did not run: {why}", key_for(check, "failed"))


def tool_outcome(tool: str, check: str, r: subprocess.CompletedProcess, js: pathlib.Path, started: float) -> dict | None:
    """None when the tool wrote a fresh result. INFO when the tool says it does not know the section (its final
    stderr line is 'Unknown section ...'). Anything else (crash, non-zero exit, no result file) is a HOLD."""
    if r.returncode == 0 and fresh(js, started):
        return None
    lines = [l for l in (r.stderr or "").strip().splitlines() if l.strip()]
    if lines and lines[-1].startswith("Unknown section"):
        return finding(check, "INFO", None, f"{tool} skipped, it does not know this section: {tail(lines[-1], 120)}", key_for(check, "skipped"))
    why = f"exit {r.returncode}" if r.returncode else "no fresh result file"
    return tool_failed(tool, check, f"{why}: {tail(r.stderr or r.stdout)}")


def letter_spaced(text: str) -> bool:
    """True for text like "c h a p t e r 2 t h e b o d y": mostly single-character tokens (a letter-spaced running head)."""
    toks = (text or "").split()
    return len(toks) >= 3 and sum(1 for t in toks if len(t) == 1) / len(toks) >= 0.6


def short_line_diff(t: dict) -> bool:
    """A 1-2 word line that only one side has (the both-ways short-line pass): never dropped as minor."""
    side = t.get("print") if t.get("type") == "insert" else t.get("ebook") if t.get("type") == "delete" else None
    toks = (side or "").split()
    return 1 <= len(toks) <= 2 and all(len(x) >= 2 for x in toks)


def wrap_print_check(cfg: dict, section: str) -> tuple[list[dict], dict, dict]:
    """-> (findings, info, json). info carries the print PDF and the eBook PDFs the tool compared."""
    if (u := tool_unset(cfg, "printCheck", "print-check", "print_check.py")):
        return [u], {}, {}
    script = cfg["tools"]["printCheck"]
    started = dt.datetime.now().timestamp()
    try:
        r = run_tool(cfg, script, [section, "--quiet"])
    except (OSError, subprocess.TimeoutExpired) as e:
        return [tool_failed("print_check.py", "print-check", str(e))], {}, {}
    js = pathlib.Path(cfg["printQaDir"]) / f"{section}_PrintQA.json"
    bad = tool_outcome("print_check.py", "print-check", r, js, started)
    if bad:
        return [bad], {}, {}
    d = load_json(js)
    out = []
    minor = spaced = 0
    for t in d.get("textDiffs", []):
        a, b = t.get("ebook", ""), t.get("print", "")
        if letter_spaced(a) or letter_spaced(b):           # the eBook's letter-spaced running heads and eyebrows
            spaced += 1
            continue
        if t.get("severity") == "minor" and not short_line_diff(t):
            minor += 1
            continue
        side = "print-only" if t.get("type") == "insert" else "eBook-only" if t.get("type") == "delete" else t.get("type")
        kind = "print-short-line" if t.get("severity") == "minor" else "print-text-drift"
        det = f"print p.{t.get('printPage')}: {side} (eBook p.{t.get('ebookPage')}) eBook \"{a[:70]}\" vs print \"{b[:70]}\""
        out.append(finding(kind, "WARN", t.get("printPage"), det, key_for(kind, a, b)))
    if minor or spaced:
        out.append(finding("print-text-drift", "INFO", None,
                           f"{minor} minor and {spaced} letter-spaced running-head difference(s) ignored (see the PrintQA report)",
                           key_for("print-text-minor", section)))
    by_kind: dict[tuple, list] = collections.defaultdict(list)
    for l in d.get("layout", []):
        by_kind[(l["severity"], l["kind"])].append(l)
    for (sev, kind), items in sorted(by_kind.items()):
        pages = sorted({i["page"] for i in items})
        severity = {"error": "HOLD", "warn": "WARN"}.get(sev, "INFO")
        out.append(finding("print-layout", severity, pages[0],
                           f"{kind}: {len(items)} on page(s) {', '.join(map(str, pages[:25]))}{' ...' if len(pages) > 25 else ''}",
                           key_for("print-layout", kind, len(items), pages[0])))
    info = {"print": d.get("print"), "ebooks": d.get("ebooks", []), "counts": d.get("counts")}
    return out, info, d


CITATION = re.compile(r"\bet al\b|\bdoi\b|https?:|\bibid\b|\bpp?\. ?\d|\bjournal\b", re.I)
DIGITS = re.compile(r"\d+(?:[.,]\d+)*")
NEGATIONS = {"not", "no", "never", "cannot", "none", "nor", "neither"}
SOFT_MODALS = {"may", "can", "might", "could", "often", "sometimes", "tends", "tend", "designed"}
HARD_MODALS = {"will", "does", "do", "always", "must", "guarantees", "guarantee", "ensures", "ensure"}


def wording_flip(a: str, b: str) -> bool:
    """A negation added or removed, or a hedge swapped for a certainty (may/can/might <-> will/does/always)."""
    ta, tb = set((a or "").lower().split()), set((b or "").lower().split())
    if a and b or len((a or b).split()) <= 6:
        if (ta & NEGATIONS) != (tb & NEGATIONS):
            return True
        if (ta & SOFT_MODALS and tb & HARD_MODALS and not ta & HARD_MODALS) or (tb & SOFT_MODALS and ta & HARD_MODALS and not tb & HARD_MODALS):
            return True
    return False


def classify(a: str, b: str, tag: str | None = None) -> str:
    """'claim' when digits or a citation differ (or congruency tagged the difference a number); 'layout-wording'
    when a layout edit adds or removes a negation or changes a modal; otherwise 'layout'."""
    if tag == "number" or sorted(DIGITS.findall(a or "")) != sorted(DIGITS.findall(b or "")):
        return "claim"
    if (CITATION.search(a or "") or CITATION.search(b or "")) and (a or "").strip() != (b or "").strip():
        return "claim"
    return "layout-wording" if wording_flip(a, b) else "layout"


CLASS_LABEL = {"claim": "claim/number/citation", "layout": "layout edit", "layout-wording": "layout edit (negation or modal changed: read it)"}
CLASS_SEVERITY = {"claim": "HOLD", "layout": "INFO", "layout-wording": "WARN"}


def wrap_congruency(cfg: dict, section: str, after_final_lock: bool) -> tuple[list[dict], list[str]]:
    """-> (findings, PDFs the tool compared)."""
    if (u := tool_unset(cfg, "congruencyCheck", "congruency", "congruency_check.py")):
        return [u], []
    script = cfg["tools"]["congruencyCheck"]
    started = dt.datetime.now().timestamp()
    try:
        r = run_tool(cfg, script, [section, "--quiet"])
    except (OSError, subprocess.TimeoutExpired) as e:
        return [tool_failed("congruency_check.py", "congruency", str(e))], []
    js = pathlib.Path(cfg["congruencyQaDir"]) / f"{section}_Congruency.json"
    bad = tool_outcome("congruency_check.py", "congruency", r, js, started)
    if bad:
        return [bad], []
    d = load_json(js)
    pdfs = [v for k, v in d.get("files", {}).items() if isinstance(v, str) and v.lower().endswith(".pdf")]
    out = []
    covered = set()
    legs = d.get("legs", {})
    for p in legs.get("files", {}).get("problems", []):    # stale lock, no manuscript hash, no lock or synced file
        covered.add(p)
        out.append(finding("congruency-files", "HOLD", None, p, key_for("cg-files", p)))
    for name, leg in legs.items():
        if name in ("files", "ebook-print"):               # ebook<->print is print_check's job
            continue
        if leg.get("status") in ("missing", "error"):
            note = f"{name}: {leg.get('note', leg['status'])}"
            covered.add(note)
            out.append(finding("congruency", "HOLD", None, note, key_for("cg-leg", name, leg["status"])))
        for df in leg.get("diffs", []):
            cls = "eBook wrong" if (after_final_lock and name == "md-ebook") else classify(df.get("a", ""), df.get("b", ""), df.get("tag"))
            sev = "HOLD" if cls == "eBook wrong" else CLASS_SEVERITY[cls]
            label = CLASS_LABEL.get(cls, cls)
            det = f"{name}: {label}: {df.get('kind')}: \"{str(df.get('a'))[:70]}\" vs \"{str(df.get('b'))[:70]}\" ({df.get('where') or df.get('whereA') or ''})"
            f = finding("manuscript-text", sev, None, det, "cg-" + str(df["key"]), classification=label)
            if df.get("accepted"):
                f["accepted"] = True
                f["reason"] = "accepted in CongruencyQA"
            out.append(f)
    for reason in d.get("holdReasons", []):                # the tool's own HOLD reasons that nothing above covers
        if reason in covered or "unreviewed difference" in reason or reason.startswith("ebook-print"):
            continue
        out.append(finding("congruency", "HOLD", None, f"congruency_check.py HOLD: {reason}", key_for("cg-hold", reason)))
    return out, pdfs


def find_bold_inputs(book: pathlib.Path, section: str) -> tuple[pathlib.Path | None, pathlib.Path | None, pathlib.Path | None]:
    final = book / "Chapters" / section / "Final"
    idmls = [p for p in (final / "InDesign").glob("*.idml") if not re.search(r"(?i)superseded|backup|bak", p.name)] if (final / "InDesign").is_dir() else []
    md = final / "Manuscript" / f"{section}_Manuscript.md"
    terms = [t for t in final.glob("**/*TermStyling_CONFIRMED.md") if "_Backups" not in t.parts and "ARCHIVE" not in t.parts]
    idml = max(idmls, key=lambda p: p.stat().st_mtime) if idmls else None
    term = max(terms, key=lambda p: p.stat().st_mtime) if terms else None
    return idml, (md if md.exists() else None), term


def wrap_bold(cfg: dict, section: str) -> list[dict]:
    if (u := tool_unset(cfg, "printBoldCheck", "bold-terms", "print_bold_check.py")):
        return [u]
    idml, md, terms = find_bold_inputs(pathlib.Path(cfg["bookRoot"]), section)
    if not idml or not md:
        return [finding("bold-terms", "INFO", None, "bold check skipped (inputs not found: needs the chapter's print IDML and manuscript MD)", key_for("bold-skip", section))]
    out_json = pathlib.Path(cfg["outputDir"]) / f"{section}_BoldCheck.json"
    started = dt.datetime.now().timestamp()
    args = ["--idml", str(idml), "--md", str(md), "--json", str(out_json)]
    if terms:
        args += ["--term-styling", str(terms)]
    try:
        r = run_tool(cfg, cfg["tools"]["printBoldCheck"], args)
    except (OSError, subprocess.TimeoutExpired) as e:
        return [tool_failed("print_bold_check.py", "bold-terms", str(e))]
    if r.returncode != 0 or not fresh(out_json, started):
        return [tool_failed("print_bold_check.py", "bold-terms", f"exit {r.returncode}: {tail(r.stderr or r.stdout)}")]
    d = load_json(out_json)
    out = []
    for m in d.get("missing", []):
        sev = "WARN" if m.get("term") else "INFO"
        out.append(finding("bold-terms", sev, None, f"{'TERM ' if m.get('term') else ''}bold in the manuscript, plain in print: \"{m['span'][:60]}\" (para {m.get('para')})",
                           key_for("bold-missing", m["span"], m.get("context", "")[:40])))
    extra = len(d.get("extra", []))
    if extra:
        out.append(finding("bold-terms", "INFO", None, f"{extra} span(s) bold in print but plain in the manuscript (see {out_json.name})", key_for("bold-extra", section)))
    return out


# ─── accepted items ──────────────────────────────────────────────────────────

def accepted_path(cfg: dict, name: str) -> pathlib.Path:
    return pathlib.Path(cfg["outputDir"]) / f"{name}_Accepted.json"


def load_accepted(cfg: dict, name: str) -> dict[str, dict]:
    p = accepted_path(cfg, name)
    if not p.exists():
        return {}
    d = load_json(p)
    items = d.get("accepted", d) if isinstance(d, dict) else d
    if isinstance(items, dict):
        return {k: (v if isinstance(v, dict) else {"key": k, "reason": str(v)}) for k, v in items.items() if k not in ("section",)}
    return {(a["key"] if isinstance(a, dict) else a): (a if isinstance(a, dict) else {"key": a}) for a in items}


def accept(cfg: dict, name: str, keys: list[str], reason: str) -> int:
    if not reason.strip():
        print("--accept needs --reason TEXT", file=sys.stderr)
        return 2
    rep = pathlib.Path(cfg["outputDir"]) / f"{name}_FormatCheck.json"
    have_report = rep.exists()
    known = {f["key"]: f for f in load_json(rep)["findings"]} if have_report else {}
    cur = load_accepted(cfg, name)
    for k in keys:
        if have_report and k not in known:
            print(f"key {k} is not in the last report for {name}", file=sys.stderr)
            return 2
        cur[k] = {"key": k, "reason": reason, "accepted": dt.date.today().isoformat(),
                  "check": known.get(k, {}).get("check"), "detail": known.get(k, {}).get("detail", "")[:200]}
    p = accepted_path(cfg, name)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"section": name, "accepted": list(cur.values())}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"accepted {len(keys)} key(s) for {name}: {p}")
    return 0


# ─── report ──────────────────────────────────────────────────────────────────

SEV_ORDER = {"HOLD": 0, "WARN": 1, "INFO": 2}


def cell(s) -> str:
    return str(s if s is not None else "").replace("|", "/").replace("\n", " ")


def write_report(cfg: dict, r: dict) -> pathlib.Path:
    out = pathlib.Path(cfg["outputDir"])
    out.mkdir(parents=True, exist_ok=True)
    name = r["section"]
    c = r["counts"]
    L = [f"# Format check: {name}", "",
         f"- **Verdict: {r['verdict']}**",
         f"- **Checked:** {r['generated'].replace('T', ' ')}",
         f"- **Open:** {c['HOLD']} HOLD, {c['WARN']} WARN, {c['INFO']} INFO; accepted: {c['accepted']}",
         "- Report-only: nothing in the manuscript, the layouts or the PDFs was changed.", ""]
    if r["notes"]:
        L += ["## Notes", ""] + [f"- {n}" for n in r["notes"]] + [""]
    L += ["## Input PDFs", "", "| Role | File | Pages | SHA-256 |", "|---|---|---|---|"]
    for i in r["inputs"]:
        L.append(f"| {i['role']} | {cell(i['path'])} | {i.get('pages', '')} | `{i['sha256']}` |")
    L += ["", "## Findings", ""]
    shown = sorted(r["findings"], key=lambda f: (f.get("accepted", False), SEV_ORDER[f["severity"]], f["check"], f["page"] or 0))
    if not shown:
        L.append("No findings.")
    else:
        L += ["| Check | Severity | Page | Detail | Key |", "|---|---|---|---|---|"]
        per_check = collections.Counter()
        for f in shown:
            per_check[(f["check"], f["severity"])] += 1
            if f["severity"] != "HOLD" and per_check[(f["check"], f["severity"])] > 60:
                continue
            sev = f["severity"] + (" (accepted)" if f.get("accepted") else "")
            L.append(f"| {f['check']} | {sev} | {cell(f['page'])} | {cell(f['detail'])[:260]} | {f['key']} |")
        for (chk, sev), n in per_check.items():
            if sev != "HOLD" and n > 60:
                L.append(f"| {chk} | {sev} | | ... {n - 60} more not shown (all are in the .json) | |")
    L += ["", "---", "Accept an item with `format_check.py <Section> --accept KEY --reason \"why\"`. Never accept a wording difference that has not been read."]
    p = out / f"{name}_FormatCheck.md"
    p.write_text("\n".join(L) + "\n", encoding="utf-8")
    (out / f"{name}_FormatCheck.json").write_text(json.dumps(r, indent=1, ensure_ascii=False), encoding="utf-8")
    return p


def finish(cfg: dict, name: str, findings: list[dict], inputs: list[dict], notes: list[str], extra: dict) -> int:
    acc = load_accepted(cfg, name)
    for f in findings:
        if f["key"] in acc and not f.get("accepted"):
            f["accepted"] = True
            f["reason"] = acc[f["key"]].get("reason", "")
    open_ = [f for f in findings if not f.get("accepted")]
    counts = {s: sum(1 for f in open_ if f["severity"] == s) for s in ("HOLD", "WARN", "INFO")}
    counts["accepted"] = sum(1 for f in findings if f.get("accepted"))
    verdict = "HOLD" if counts["HOLD"] else "PASS"
    r = {"section": name, "generated": dt.datetime.now().isoformat(timespec="seconds"), "verdict": verdict,
         "counts": counts, "notes": notes, "inputs": inputs, "findings": findings, **extra}
    p = write_report(cfg, r)
    print(f"{name}: {verdict} ({counts['HOLD']} HOLD, {counts['WARN']} WARN, {counts['INFO']} INFO, {counts['accepted']} accepted) -> {p}")
    return 0 if verdict == "PASS" else 1


# ─── main ────────────────────────────────────────────────────────────────────

def pdf_input(role: str, path: pathlib.Path) -> dict:
    d = {"role": role, "path": str(path), "sha256": sha256_of(path)}
    try:
        with pymupdf.open(path) as doc:
            d["pages"] = doc.page_count
    except Exception:                                     # noqa: BLE001
        d["pages"] = None
    return d


CTX: dict = {}      # what main() knows when something unexpected happens: the config and the report name


def write_error_report(exc: BaseException) -> None:
    """An uncaught error must not leave a stale PASS behind: overwrite the report with a HOLD that says what failed."""
    cfg, name = CTX.get("cfg"), CTX.get("name")
    if not cfg or not name:
        return
    f = finding("tool-error", "HOLD", None, f"format_check.py stopped with {type(exc).__name__}: {exc}", key_for("tool-error"))
    write_report(cfg, {"section": name, "generated": dt.datetime.now().isoformat(timespec="seconds"), "verdict": "HOLD",
                       "counts": {"HOLD": 1, "WARN": 0, "INFO": 0, "accepted": 0}, "notes": ["ERROR: the check did not complete"],
                       "inputs": [], "findings": [f], "mode": "error"})


def main(argv: list[str] | None = None) -> int:
    """Exit codes: 0 PASS, 1 HOLD, 2 the tool could not run (a report with verdict HOLD is written when it can be)."""
    CTX.clear()
    try:
        return run(argv)
    except SystemExit as e:
        if isinstance(e.code, str):                       # a message, e.g. a missing config
            print(e.code, file=sys.stderr)
            return 2
        return int(e.code or 0)
    except Exception as e:                                # noqa: BLE001
        import traceback
        traceback.print_exc()
        try:
            write_error_report(e)
        except Exception:                                 # noqa: BLE001
            pass
        return 2


def run(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("section", nargs="?", help="section name as the other tools know it, e.g. Ch<N>_<Title> or Introduction")
    ap.add_argument("--interior", metavar="PDF", help="run the PDF checks over a whole assembled interior")
    ap.add_argument("--name", help="report name for --interior (default: the PDF's file name)")
    ap.add_argument("--print-pdf", metavar="PDF", help="check this print PDF instead of the one the config or print_check names")
    ap.add_argument("--volume-config", metavar="FILE")
    ap.add_argument("--config", metavar="FILE", help="tool config (default: format_check.config.json beside this script)")
    ap.add_argument("--skip-tools", action="store_true", help="PDF checks only; do not run print_check, congruency or the bold check")
    ap.add_argument("--after-final-lock", action="store_true", help="any manuscript <-> eBook difference is 'eBook wrong' (HOLD)")
    ap.add_argument("--accept", metavar="KEY[,KEY]", help="record finding keys as accepted (needs --reason)")
    ap.add_argument("--reason", default="")
    a = ap.parse_args(argv)
    cfg = load_tool_config(a.config)
    CTX["cfg"] = cfg

    if a.accept:
        if not a.section:
            ap.error("--accept needs the section name")
        return accept(cfg, a.section, [k.strip() for k in a.accept.split(",") if k.strip()], a.reason)

    vol, vnote = load_volume_config(a.volume_config, cfg)
    notes: list[str] = [vnote] if vnote else []
    fmt = format_settings(vol, cfg)
    findings: list[dict] = []
    inputs: list[dict] = []

    if a.interior:
        pdf = pathlib.Path(a.interior)
        if not pdf.is_file():
            print(f"interior PDF not found: {pdf}", file=sys.stderr)
            return 2
        name = a.name or pdf.stem
        CTX["name"] = name
        inputs.append(pdf_input("assembled interior", pdf))
        fs, n = run_pdf_checks(pdf, 1, vol, fmt, notes)
        findings += fs
        notes.append(f"assembled interior, {n} pages; page 1 is recto")
        return finish(cfg, name, findings, inputs, notes, {"mode": "interior"})

    if not a.section:
        ap.error("give a section name or --interior")
    name = a.section
    CTX["name"] = name
    print_pdf = pathlib.Path(a.print_pdf) if a.print_pdf else None
    if vol is None:
        findings.append(finding("page-position", "WARN", None, "volume config not found, so the KDP gutter, folio and right-hand-page checks did not run",
                                key_for("no-volume-config")))
    first, entry = section_position(vol, name, notes, findings)
    if first is not None and first % 2 == 0:
        findings.append(finding("page-position", "WARN", first, f"the section starts on assembled page {first}, a left-hand page",
                                key_for("starts-left", first)))
    info: dict = {}
    cg_pdfs: list[str] = []
    if not a.skip_tools:
        fs, info, _ = wrap_print_check(cfg, name)
        findings += fs
        fs, cg_pdfs = wrap_congruency(cfg, name, a.after_final_lock)
        findings += fs
        findings += wrap_bold(cfg, name)
    else:
        notes.append("wrapped tools skipped (--skip-tools)")
    if print_pdf is None and vol and entry:
        print_pdf = resolve_section_pdf(vol, entry)
    if print_pdf is None and info.get("print"):
        print_pdf = pathlib.Path(info["print"])
    is_chapter = bool(re.match(r"Ch\d+_", name))
    md_refs = None
    if is_chapter:
        md = find_bold_inputs(pathlib.Path(cfg["bookRoot"]), name)[1]
        md_refs = manuscript_reference_count(md) if md else None
    if print_pdf is None or not print_pdf.is_file():
        findings.append(finding("print-pdf", "HOLD", None, f"no print PDF found for {name}; the PDF checks could not run", key_for("no-pdf", name)))
    else:
        inputs.append(pdf_input("print", print_pdf))
        fs, n = run_pdf_checks(print_pdf, first, vol, fmt, notes, md_refs, is_chapter)
        findings += fs
    seen = {i["path"] for i in inputs}
    extra = [("print_check compared", e) for e in ([info["print"]] if info.get("print") else []) + list(info.get("ebooks", []))]
    extra += [("congruency_check compared", e) for e in cg_pdfs]
    for role, e in extra:
        if e not in seen and pathlib.Path(e).is_file():
            inputs.append(pdf_input(role, pathlib.Path(e)))
            seen.add(e)
            if role == "print_check compared" and print_pdf is not None and str(print_pdf) != e:
                notes.append(f"print_check compared a different print PDF ({e}) from the one the PDF checks ran on ({print_pdf})")
    return finish(cfg, name, findings, inputs, notes, {"mode": "section", "afterFinalLock": a.after_final_lock})


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
