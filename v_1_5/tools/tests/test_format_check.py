"""Unit tests for format_check.py, on synthetic PDFs made with PyMuPDF (no book files needed).

    python -m pytest v_1_5/tools/tests
"""
import json
import pathlib
import subprocess
import sys

import pytest

pymupdf = pytest.importorskip("pymupdf")
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import format_check as fc  # noqa: E402

W, H, BLEED, TW, TH = 7.125 * 72, 10.25 * 72, 0.125 * 72, 7 * 72, 10 * 72
GREY = (0.2, 0.2, 0.2)


def make_pdf(path, pages, first_page=1):
    """pages: list of lists of (x, y, text, size, rgb). x, y are points from the page's top-left."""
    doc = pymupdf.open()
    for i, items in enumerate(pages):
        n = first_page + i
        pg = doc.new_page(width=W, height=H)
        x0 = 0 if n % 2 == 1 else BLEED          # recto: bleed on the right, so the trim starts at 0
        pg.set_trimbox(pymupdf.Rect(x0, BLEED, x0 + TW, BLEED + TH))
        for x, y, text, size, rgb in items:
            pg.insert_text((x, y), text, fontsize=size, color=rgb or GREY)
    doc.save(path)
    doc.close()
    return pathlib.Path(path)


def body(x=72, y=150, text="Body text of the page"):
    return (x, y, text, 10.5, None)


def body_ending_at(x_right, y=150, text="Body text of the page"):
    """Body text whose right end sits at x_right."""
    return (x_right - pymupdf.get_text_length(text, "helv", 10.5), y, text, 10.5, None)


def foot(folio, side="right", running=True):
    """A running foot and a folio, 0.45 in above the trim bottom."""
    y = BLEED + TH - 32
    items = [(430 if side == "right" else 60, y, folio, 10, None)]
    if running:
        items.append((220, y, "THE BOOK TITLE", 9, None))
    return items


@pytest.fixture
def vol(tmp_path):
    """A volume of two sections: A (3 pages, first_page 6) and B (our section, first_page 9)."""
    book = tmp_path / "book"
    book.mkdir()
    make_pdf(book / "A.pdf", [[body()], [body()], [body()]], first_page=6)
    return {"schema": 1, "paths": {"bookRoot": str(book), "releaseRoot": str(book)},
            "estimatedPages": 698, "kdp": {"gutterIn": 0.75, "outsideIn": 0.25},
            "print": {"titleBundlePages": 5,
                      "sections": [{"file": "A.pdf", "source": "A.pdf", "section": "A"},
                                   {"file": "B.pdf", "source": "B.pdf", "section": "B"}],
                      "folio": {"romanStartPage": 9, "romanOffset": 8, "arabicStartPage": 41, "arabicOffset": 40}}}


def run(vol, pdf, fmt=None, section="B"):
    notes = []
    first, _ = fc.section_position(vol, section, notes)
    findings, _ = fc.run_pdf_checks(pathlib.Path(pdf), first, vol, fmt or {"disallowedRunningHeadColors": []}, notes)
    return first, findings


def kinds(findings, severity=None):
    return sorted(f["check"] for f in findings if severity in (None, f["severity"]))


def test_position_is_title_bundle_plus_earlier_sections(vol):
    first, _ = fc.section_position(vol, "B", [])
    assert first == 5 + 3 + 1


def test_clean_file_has_no_findings(tmp_path, vol):
    # page 9 is recto (binding left) with folio "i"; page 10 is verso with folio "ii"
    pdf = make_pdf(tmp_path / "B.pdf", [[body(72), *foot("i")], [body(80, 150), *foot("ii", "left")]], first_page=9)
    _, findings = run(vol, pdf)
    assert findings == []


def test_gutter_below_minimum_holds(tmp_path, vol):
    # trim starts at 0 on a recto page; 0.751 in = 54.07 pt from the binding edge
    pdf = make_pdf(tmp_path / "B.pdf", [[body(0.751 * 72, 150), *foot("i")]], first_page=9)
    _, findings = run(vol, pdf)
    hold = [f for f in findings if f["severity"] == "HOLD"]
    assert [f["check"] for f in hold] == ["kdp-gutter"]
    assert "0.75" in hold[0]["detail"]


def test_gutter_within_safety_band_warns(tmp_path, vol):
    pdf = make_pdf(tmp_path / "B.pdf", [[body(0.78 * 72, 150), *foot("i")]], first_page=9)
    _, findings = run(vol, pdf)
    assert kinds(findings, "HOLD") == []
    assert kinds(findings, "WARN") == ["kdp-gutter"]


def test_gutter_at_limit_passes(tmp_path, vol):
    pdf = make_pdf(tmp_path / "B.pdf", [[body(0.82 * 72, 150), *foot("i")]], first_page=9)
    _, findings = run(vol, pdf)
    assert findings == []


def test_binding_edge_flips_on_verso_pages(tmp_path, vol):
    # page 10 is verso: the binding is on the right, so text near the right trim edge is the gutter problem
    right_edge = BLEED + TW
    pdf = make_pdf(tmp_path / "B.pdf", [[body(72), *foot("i")], [body_ending_at(right_edge - 0.7 * 72), *foot("ii", "left")]], first_page=9)
    _, findings = run(vol, pdf)
    assert [f["page"] for f in findings if f["check"] == "kdp-gutter" and f["severity"] == "HOLD"] == [10]


def test_outside_margin_below_minimum_holds(tmp_path, vol):
    # recto: the outside edge is the right trim edge (x = 504); end the text 0.15 in from it
    pdf = make_pdf(tmp_path / "B.pdf", [[body_ending_at(504 - 0.15 * 72), *foot("i")]], first_page=9)
    _, findings = run(vol, pdf)
    assert [f["check"] for f in findings if f["severity"] == "HOLD"] == ["kdp-outside"]


def test_section_not_in_config_skips_position_checks(tmp_path, vol):
    pdf = make_pdf(tmp_path / "X.pdf", [[body(0.2 * 72, 150), *foot("99")]], first_page=9)
    notes = []
    first, _ = fc.section_position(vol, "NotThere", notes)
    assert first is None and "not in the volume config" in notes[0]
    findings, _ = fc.run_pdf_checks(pdf, first, vol, {}, notes)
    assert kinds(findings) == []           # no gutter, no folio verdicts without a position
    assert any("folio continuity skipped" in n for n in notes)


def refs_page(start, count=3, heading=True):
    items = [(63, 60, "REFERENCES", 24, None)] if heading else []
    y = 110
    for k in range(count):
        items.append((63, y, str(start + k), 10, None))
        items.append((90, y, f"Author {k}. (2020). A title. Journal.", 10.5, None))
        y += 40
    return items


def test_references_starting_at_11_hold(tmp_path, vol):
    pdf = make_pdf(tmp_path / "B.pdf", [[*refs_page(11), *foot("i")]], first_page=9)
    _, findings = run(vol, pdf)
    hold = [f for f in findings if f["check"] == "reference-numbering"]
    assert len(hold) == 1 and hold[0]["severity"] == "HOLD" and "starts at 11" in hold[0]["detail"]


def test_references_1_to_n_pass_across_pages(tmp_path, vol):
    pdf = make_pdf(tmp_path / "B.pdf", [[*refs_page(1, 3), *foot("i")], [*refs_page(4, 3, heading=False), *foot("ii", "left")]], first_page=9)
    _, findings = run(vol, pdf)
    assert findings == []


def test_reference_gap_and_repeat_hold(tmp_path, vol):
    pdf = make_pdf(tmp_path / "B.pdf", [[(63, 60, "REFERENCES", 24, None), (63, 110, "1", 10, None), (90, 110, "Entry one.", 10.5, None),
                                         (63, 150, "3", 10, None), (90, 150, "Entry three.", 10.5, None),
                                         (63, 190, "3", 10, None), (90, 190, "Entry three again.", 10.5, None), *foot("i")]], first_page=9)
    _, findings = run(vol, pdf)
    d = [f for f in findings if f["check"] == "reference-numbering"][0]["detail"]
    assert "1 is followed by 3" in d and "3 repeats" in d


def test_stray_number_in_a_continuation_line_is_not_an_entry(tmp_path, vol):
    items = refs_page(1, 2) + [(90, 190, "986.", 10.5, None)]
    pdf = make_pdf(tmp_path / "B.pdf", [[*items, *foot("i")]], first_page=9)
    _, findings = run(vol, pdf)
    assert findings == []


def test_doubled_footer_holds(tmp_path, vol):
    pdf = make_pdf(tmp_path / "B.pdf", [[body(), *foot("i"), (221, BLEED + TH - 32, "THE BOOK TITLE", 9, None)]], first_page=9)
    _, findings = run(vol, pdf)
    assert [f["check"] for f in findings if f["severity"] == "HOLD"] == ["duplicate-running-head"]


def test_doubled_folio_holds(tmp_path, vol):
    pdf = make_pdf(tmp_path / "B.pdf", [[body(), *foot("i"), (431, BLEED + TH - 32, "i", 10, None)]], first_page=9)
    _, findings = run(vol, pdf)
    assert "duplicate-running-head" in kinds(findings, "HOLD")


def test_wrong_folio_holds(tmp_path, vol):
    pdf = make_pdf(tmp_path / "B.pdf", [[body(), *foot("610")]], first_page=9)
    _, findings = run(vol, pdf)
    hold = [f for f in findings if f["severity"] == "HOLD"]
    assert [f["check"] for f in hold] == ["folio-continuity"]
    assert "prints 610, expected i" in hold[0]["detail"]


def test_missing_folio_is_fine(tmp_path, vol):
    pdf = make_pdf(tmp_path / "B.pdf", [[body(), *foot("", running=True)[1:]]], first_page=9)
    _, findings = run(vol, pdf)
    assert findings == []


def test_arabic_folio_rule():
    rule = {"romanStartPage": 9, "romanOffset": 8, "arabicStartPage": 41, "arabicOffset": 40}
    assert [fc.expected_folio(n, rule) for n in (6, 9, 12, 40, 41, 91)] == [None, "i", "iv", "xxxii", "1", "51"]


def test_running_head_colour_warns_only_when_configured(tmp_path, vol):
    light = (0xDC / 255, 0xD1 / 255, 0xC4 / 255)
    items = [body(), (336, BLEED + 36, "A CHAPTER EYEBROW", 8.5, light), *foot("i")]
    pdf = make_pdf(tmp_path / "B.pdf", [items], first_page=9)
    _, none_configured = run(vol, pdf)
    assert none_configured == []
    _, findings = run(vol, pdf, {"disallowedRunningHeadColors": ["#DCD1C4"], "colorTolerance": 12})
    assert [(f["check"], f["severity"]) for f in findings] == [("running-head-colour", "WARN")]


def test_classify_digits_and_citations_are_claims():
    assert fc.classify("the rate is 12 percent", "the rate is 21 percent") == "claim"
    assert fc.classify("smith et al 2019 found", "smith found") == "claim"
    assert fc.classify("a quoted author name", "") == "layout"
    assert fc.classify("a", "tm") == "layout"


def test_classify_number_tag_is_a_claim_and_wording_flips_warn():
    assert fc.classify("first ten", "first 10", tag="number") == "claim"
    assert fc.classify("it may help", "it will help") == "layout-wording"
    assert fc.classify("this is safe", "this is not safe") == "layout-wording"
    assert fc.classify("the plain text", "the plain words") == "layout"
    assert fc.CLASS_SEVERITY["layout-wording"] == "WARN" and fc.CLASS_SEVERITY["claim"] == "HOLD"


def test_letter_spaced_running_heads_are_recognised():
    assert fc.letter_spaced("c h a p t e r 2 t h e b o d y")
    assert not fc.letter_spaced("a regulated window of tolerance")


def write_config(tmp_path, vol, fmt=None):
    vc = tmp_path / "volume_config.json"
    vc.write_text(json.dumps(vol), encoding="utf-8")
    cfg = {"bookRoot": str(tmp_path / "book"), "outputDir": str(tmp_path / "out"), "volumeConfig": str(vc), "tools": {},
           "format": fmt or {}}
    cp = tmp_path / "format_check.config.json"
    cp.write_text(json.dumps(cfg), encoding="utf-8")
    return cp


def test_cli_report_accept_and_rerun(tmp_path, vol):
    pdf = make_pdf(tmp_path / "B.pdf", [[body(), *foot("610")]], first_page=9)
    cp = write_config(tmp_path, vol)
    argv = ["B", "--config", str(cp), "--skip-tools", "--print-pdf", str(pdf)]
    assert fc.main(argv) == 1                                   # HOLD
    rep = json.loads((tmp_path / "out" / "B_FormatCheck.json").read_text(encoding="utf-8"))
    assert rep["verdict"] == "HOLD" and rep["inputs"][0]["sha256"] == fc.sha256_of(pdf)
    assert (tmp_path / "out" / "B_FormatCheck.md").read_text(encoding="utf-8").startswith("# Format check: B")
    key = next(f["key"] for f in rep["findings"] if f["check"] == "folio-continuity")
    assert not (tmp_path / "out" / "B_Accepted.json").exists()   # nothing is accepted unless asked
    assert fc.main(["B", "--config", str(cp), "--accept", key, "--reason", "author checked the page"]) == 0
    acc = json.loads((tmp_path / "out" / "B_Accepted.json").read_text(encoding="utf-8"))
    assert acc["accepted"][0]["key"] == key and acc["accepted"][0]["reason"] == "author checked the page"
    assert fc.main(argv) == 0                                    # accepted: PASS
    rep = json.loads((tmp_path / "out" / "B_FormatCheck.json").read_text(encoding="utf-8"))
    assert rep["verdict"] == "PASS" and rep["counts"]["accepted"] == 1


def test_accept_refuses_unknown_key_and_missing_reason(tmp_path, vol):
    pdf = make_pdf(tmp_path / "B.pdf", [[body(), *foot("i")]], first_page=9)
    cp = write_config(tmp_path, vol)
    fc.main(["B", "--config", str(cp), "--skip-tools", "--print-pdf", str(pdf)])
    assert fc.main(["B", "--config", str(cp), "--accept", "nope", "--reason", "x"]) == 2
    assert fc.main(["B", "--config", str(cp), "--accept", "nope", "--reason", ""]) == 2
    assert not (tmp_path / "out" / "B_Accepted.json").exists()


def test_interior_mode_runs_checks_over_the_whole_file(tmp_path, vol):
    # an assembled "interior": page 1 recto. The margin violation sits on page 3 (recto).
    pages = [[body(), *foot("")[1:]], [body(80), *foot("")[1:]], [body(0.70 * 72, 150), *foot("")[1:]]]
    pdf = make_pdf(tmp_path / "int.pdf", pages, first_page=1)
    cp = write_config(tmp_path, vol)
    assert fc.main(["--interior", str(pdf), "--config", str(cp)]) == 1
    rep = json.loads((tmp_path / "out" / "int_FormatCheck.json").read_text(encoding="utf-8"))
    assert [(f["check"], f["page"]) for f in rep["findings"] if f["severity"] == "HOLD"] == [("kdp-gutter", 3)]


def completed(code, err="", out=""):
    return subprocess.CompletedProcess(["x"], code, out, err)


def test_a_crashed_wrapped_tool_holds_with_a_stable_key(tmp_path):
    js = tmp_path / "result.json"
    crash = completed(1, "Traceback (most recent call last):\n  File x\nKeyError: 'boom'")
    f = fc.tool_outcome("print_check.py", "print-check", crash, js, 0)
    assert f["severity"] == "HOLD" and "failed" in f["detail"]
    stale = completed(0)                                   # exit 0 but no result file
    g = fc.tool_outcome("print_check.py", "print-check", stale, js, 0)
    assert g["severity"] == "HOLD" and g["key"] == f["key"]   # same key, so one acceptance covers either failure


def test_only_an_unknown_section_is_an_info_skip(tmp_path):
    js = tmp_path / "result.json"
    unknown = completed(1, "Unknown section 'Table_of_Contents'. Known: Ch1")
    assert fc.tool_outcome("congruency_check.py", "congruency", unknown, js, 0)["severity"] == "INFO"
    no_ebook = completed(1, "Traceback...\nFileNotFoundError: No eBook PDF to compare 002_X.pdf against (book: ...")
    assert fc.tool_outcome("print_check.py", "print-check", no_ebook, js, 0)["severity"] == "HOLD"
    # the phrase elsewhere in the output does not make a crash a skip
    buried = completed(1, "Traceback...\nValueError: boom", "Unknown section")
    assert fc.tool_outcome("print_check.py", "print-check", buried, js, 0)["severity"] == "HOLD"


def test_a_fresh_result_is_not_a_finding(tmp_path):
    js = tmp_path / "result.json"
    js.write_text("{}", encoding="utf-8")
    assert fc.tool_outcome("print_check.py", "print-check", completed(0), js, 0) is None


def test_hanging_reference_number_near_the_foot_is_not_a_folio(tmp_path, vol):
    y = BLEED + TH - 40                                    # inside the footer band
    items = [body(), (63, y, "7", 10, None), (90, y, "Author. (2020). A title near the foot of the page.", 10.5, None), *foot("i")]
    pdf = make_pdf(tmp_path / "B.pdf", [items], first_page=9)
    _, findings = run(vol, pdf)
    assert findings == []


def test_reference_count_must_match_the_manuscript(tmp_path, vol):
    pdf = make_pdf(tmp_path / "B.pdf", [[*refs_page(1, 3), *foot("i")]], first_page=9)
    pages = fc.read_pages(pymupdf.open(pdf))
    assert fc.check_reference_numbering(pages, 9, 3, True, []) == []
    f = fc.check_reference_numbering(pages, 9, 5, True, [])
    assert [(x["check"], x["severity"]) for x in f] == [("reference-count", "HOLD")]
    notes = []
    assert fc.check_reference_numbering(pages, 9, None, True, notes) == []
    assert any("manuscript" in n for n in notes)           # MD not found: said, not guessed


def test_chapter_without_a_reference_heading_is_noted(tmp_path, vol):
    pdf = make_pdf(tmp_path / "B.pdf", [[body(), *foot("i")]], first_page=9)
    pages = fc.read_pages(pymupdf.open(pdf))
    notes = []
    assert fc.check_reference_numbering(pages, 9, None, True, notes) == []
    assert any("no reference" in n.lower() for n in notes)


def test_manuscript_reference_count(tmp_path):
    md = tmp_path / "m.md"
    md.write_text("# Title\n\ntext\n\n## References\n\n1. First.\n2. Second.\n3. Third.\n", encoding="utf-8")
    assert fc.manuscript_reference_count(md) == 3


def test_section_on_a_left_hand_page_warns(tmp_path, vol):
    book = pathlib.Path(vol["paths"]["bookRoot"])
    make_pdf(book / "A.pdf", [[body()], [body()]], first_page=6)       # B now starts on assembled page 8
    pdf = make_pdf(tmp_path / "B.pdf", [[body(), *foot("", running=True)[1:]]], first_page=8)
    cp = write_config(tmp_path, vol)
    assert fc.main(["B", "--config", str(cp), "--skip-tools", "--print-pdf", str(pdf)]) == 0
    rep = json.loads((tmp_path / "out" / "B_FormatCheck.json").read_text(encoding="utf-8"))
    assert [(f["check"], f["severity"]) for f in rep["findings"] if "left-hand" in f["detail"]] == [("page-position", "WARN")]


def test_unknown_position_for_a_listed_section_is_a_warning(tmp_path, vol):
    (pathlib.Path(vol["paths"]["bookRoot"]) / "A.pdf").unlink()
    notes, findings = [], []
    first, _ = fc.section_position(vol, "B", notes, findings)
    assert first is None
    assert [(f["check"], f["severity"]) for f in findings] == [("page-position", "WARN")]


def test_uncaught_error_writes_a_hold_report_and_exits_2(tmp_path, vol, monkeypatch):
    pdf = make_pdf(tmp_path / "B.pdf", [[body(), *foot("i")]], first_page=9)
    cp = write_config(tmp_path, vol)
    argv = ["B", "--config", str(cp), "--skip-tools", "--print-pdf", str(pdf)]
    assert fc.main(argv) == 0                              # a clean PASS report exists
    monkeypatch.setattr(fc, "run_pdf_checks", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("boom")))
    assert fc.main(argv) == 2
    rep = json.loads((tmp_path / "out" / "B_FormatCheck.json").read_text(encoding="utf-8"))
    assert rep["verdict"] == "HOLD" and "boom" in rep["findings"][0]["detail"]


def test_missing_config_exits_2(tmp_path):
    assert fc.main(["B", "--config", str(tmp_path / "nope.json"), "--skip-tools"]) == 2


def tool_cfg(tmp_path):
    return {"python": sys.executable, "toolTimeoutSec": 5, "tools": {"printCheck": "pc.py", "congruencyCheck": "cg.py"},
            "printQaDir": str(tmp_path), "congruencyQaDir": str(tmp_path), "bookRoot": str(tmp_path), "outputDir": str(tmp_path)}


def fake_tool(monkeypatch, tmp_path, name, payload, code=0):
    def fake(cfg, script, args):
        (tmp_path / name).write_text(json.dumps(payload), encoding="utf-8")
        return completed(code)
    monkeypatch.setattr(fc, "run_tool", fake)


def test_print_check_json_maps_to_findings_including_short_lines(tmp_path, monkeypatch):
    d = {"print": "p.pdf", "ebooks": ["e.pdf"], "textDiffs": [
        {"type": "insert", "ebook": "", "print": "Part One", "ebookPage": 3, "printPage": 12, "severity": "minor"},
        {"type": "replace", "ebook": "a small tweak", "print": "a small tweaks", "ebookPage": 4, "printPage": 13, "severity": "minor"},
        {"type": "replace", "ebook": "c h a p t e r 2 t h e", "print": "x", "ebookPage": 4, "printPage": 13, "severity": "check"},
        {"type": "replace", "ebook": "one sentence here", "print": "another sentence here", "ebookPage": 5, "printPage": 14, "severity": "check"}],
         "layout": [{"page": 9, "kind": "tiny-runt", "severity": "warn", "detail": "x"}, {"page": 2, "kind": "edge", "severity": "error", "detail": "y"}]}
    fake_tool(monkeypatch, tmp_path, "B_PrintQA.json", d)
    findings, info, _ = fc.wrap_print_check(tool_cfg(tmp_path), "B")
    by = {(f["check"], f["severity"]) for f in findings}
    assert ("print-short-line", "WARN") in by and ("print-text-drift", "WARN") in by and ("print-layout", "HOLD") in by
    assert ("print-text-drift", "INFO") in by              # the summary of the ignored minor / letter-spaced ones
    assert info["print"] == "p.pdf"


def test_congruency_json_maps_to_findings(tmp_path, monkeypatch):
    d = {"files": {"print": "p.pdf"}, "holdReasons": ["no lock file", "1 unreviewed difference(s)"],
         "legs": {"files": {"status": "hold", "problems": ["no lock file"]},
                  "md-ebook": {"status": "ok", "diffs": [
                      {"kind": "replace", "tag": "number", "a": "first ten", "b": "first 10", "key": "k1"},
                      {"kind": "replace", "tag": "word", "a": "plain text", "b": "plain words", "key": "k2"},
                      {"kind": "replace", "tag": "word", "a": "it may help", "b": "it will help", "key": "k3"},
                      {"kind": "replace", "tag": "word", "a": "old", "b": "new", "key": "k4", "accepted": True}]},
                  "workbook": {"status": "missing", "note": "no workbook file"}}}
    fake_tool(monkeypatch, tmp_path, "B_Congruency.json", d)
    findings, pdfs = fc.wrap_congruency(tool_cfg(tmp_path), "B", False)
    sev = {f["key"]: f["severity"] for f in findings}
    assert sev["cg-k1"] == "HOLD" and sev["cg-k2"] == "INFO" and sev["cg-k3"] == "WARN"
    assert next(f for f in findings if f["key"] == "cg-k4").get("accepted") is True
    assert any(f["check"] == "congruency-files" and f["severity"] == "HOLD" for f in findings)
    assert any(f["check"] == "congruency" and f["severity"] == "HOLD" and "workbook" in f["detail"] for f in findings)
    assert pdfs == ["p.pdf"]
    assert not any("unreviewed" in f["detail"] for f in findings)
    after, _ = fc.wrap_congruency(tool_cfg(tmp_path), "B", True)
    assert {f["key"]: f["severity"] for f in after}["cg-k2"] == "HOLD"      # --after-final-lock: eBook wrong


def test_accepted_findings_pass_through_the_report(tmp_path, vol, monkeypatch):
    pdf = make_pdf(tmp_path / "B.pdf", [[body(), *foot("i")]], first_page=9)
    cp = write_config(tmp_path, vol)
    cfg = json.loads(cp.read_text(encoding="utf-8"))
    cfg.update({"python": sys.executable, "toolTimeoutSec": 5, "printQaDir": str(tmp_path), "congruencyQaDir": str(tmp_path),
                "tools": {"printCheck": "pc.py", "congruencyCheck": "cg.py", "printBoldCheck": "pb.py"}})
    cp.write_text(json.dumps(cfg), encoding="utf-8")
    crash = completed(1, "Traceback\nKeyError: x")
    monkeypatch.setattr(fc, "run_tool", lambda *a, **k: crash)
    argv = ["B", "--config", str(cp), "--print-pdf", str(pdf)]
    assert fc.main(argv) == 1                              # both wrapped tools failed: HOLD, never PASS
    rep = json.loads((tmp_path / "out" / "B_FormatCheck.json").read_text(encoding="utf-8"))
    keys = [f["key"] for f in rep["findings"] if f["severity"] == "HOLD"]
    assert keys
    assert fc.main(["B", "--config", str(cp), "--accept", ",".join(keys), "--reason", "tools down, checked by hand"]) == 0
    assert fc.main(argv) == 0


def test_an_unset_tool_is_an_info_not_installed():
    cfg = {"tools": {"printCheck": "", "congruencyCheck": None}}
    for key, check, tool in (("printCheck", "print-check", "print_check.py"), ("congruencyCheck", "congruency", "congruency_check.py"), ("printBoldCheck", "bold-terms", "print_bold_check.py")):
        f = fc.tool_unset(cfg, key, check, tool)
        assert f and f["severity"] == "INFO" and "not installed" in f["detail"]
    assert fc.tool_unset({"tools": {"printCheck": "x.py"}}, "printCheck", "print-check", "print_check.py") is None


def test_all_tools_unset_gives_three_info_and_no_hold(tmp_path, vol):
    """An author with none of the three wrapped tools: the run passes, with one INFO per skipped tool (#87)."""
    pdf = make_pdf(tmp_path / "B.pdf", [[body(72), *foot("i")], [body(80, 150), *foot("ii", "left")]], first_page=9)
    cp = write_config(tmp_path, vol)
    cfg = json.loads(cp.read_text(encoding="utf-8"))
    cfg["tools"] = {"printCheck": "", "congruencyCheck": "", "printBoldCheck": ""}
    cp.write_text(json.dumps(cfg), encoding="utf-8")
    assert fc.main(["B", "--config", str(cp), "--print-pdf", str(pdf)]) == 0
    rep = json.loads((tmp_path / "out" / "B_FormatCheck.json").read_text(encoding="utf-8"))
    assert rep["verdict"] == "PASS"
    assert not [f for f in rep["findings"] if f["severity"] == "HOLD"]
    info = [f for f in rep["findings"] if f["severity"] == "INFO" and "not installed" in f["detail"]]
    assert len(info) == 3
    assert sorted(f["check"] for f in info) == ["bold-terms", "congruency", "print-check"]
