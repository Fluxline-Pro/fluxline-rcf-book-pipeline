"""Unit tests for volcfg (config loader and validation). Run from the repo root:
    python -B -m pytest -p no:cacheprovider v_1_5/tools/volume/tests
"""
import copy
import json
import pathlib
import sys

import pytest

VOL = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(VOL))
import volcfg  # noqa: E402

EXAMPLE = VOL / "volume_config.example.json"


@pytest.fixture
def raw():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


def test_example_config_validates_cleanly(raw):
    assert volcfg.validate(raw) == []


def test_example_config_loads():
    cfg = volcfg.load(EXAMPLE)
    assert cfg["schema"] == 1 and len(cfg["editions"]) == 2


@pytest.mark.parametrize("key", ["schema", "paths.bookRoot", "paths.releaseRoot", "estimatedPages", "trim.bleedIn",
                                 "kdp.gutterIn", "print.sections", "print.folio", "editions", "book.title"])
def test_missing_required_key_is_reported(raw, key):
    cur = raw
    parts = key.split(".")
    for p in parts[:-1]:
        cur = cur[p]
    del cur[parts[-1]]
    assert f"missing key: {key}" in volcfg.validate(raw)


def test_wrong_schema_version(raw):
    raw["schema"] = 2
    assert any("schema 2" in p for p in volcfg.validate(raw))


def test_odd_page_count_rejected(raw):
    raw["estimatedPages"] = 399
    assert any("estimatedPages" in p for p in volcfg.validate(raw))


def test_folio_rule_must_be_integers(raw):
    raw["print"]["folio"]["romanOffset"] = "8"
    assert any("print.folio.romanOffset" in p for p in volcfg.validate(raw))


def test_duplicate_section_file_and_name(raw):
    raw["print"]["sections"].append(copy.deepcopy(raw["print"]["sections"][0]))
    probs = volcfg.validate(raw)
    assert any("duplicate print section file" in p for p in probs)
    assert any("duplicate print section source" in p for p in probs)
    assert any("duplicate print section name: Acknowledgments" in p for p in probs)


def test_section_without_file_is_reported(raw):
    del raw["print"]["sections"][1]["file"]
    assert any("print.sections[1] has no file" in p for p in volcfg.validate(raw))


def test_duplicate_edition_key_and_isbn(raw):
    raw["editions"][1]["key"] = raw["editions"][0]["key"]
    raw["editions"][1]["isbn"] = raw["editions"][0]["isbn"]
    probs = volcfg.validate(raw)
    assert any("duplicate edition key" in p for p in probs)
    assert any("duplicate edition isbn" in p for p in probs)
    assert any("ISBN used twice" in p for p in probs)


def test_retail_isbn_may_not_repeat_an_edition_isbn(raw):
    raw["retailEpub"]["isbn"] = raw["editions"][0]["isbn"]
    assert any("ISBN used twice" in p for p in volcfg.validate(raw))


def test_duplicate_kindle_and_ebook_keys(raw):
    raw["kindle"]["sections"].append(dict(raw["kindle"]["sections"][0]))
    raw["ebook"]["pieces"].append(dict(raw["ebook"]["pieces"][0]))
    probs = volcfg.validate(raw)
    assert any("duplicate kindle section key" in p for p in probs)
    assert any("duplicate eBook piece key" in p for p in probs)


@pytest.mark.parametrize("isbn", ["000-0-0000000-0-0", "000-0-0000000-1-7", "978-0-306-40615-7"])
def test_valid_isbns(isbn):
    assert volcfg.isbn13_ok(isbn)


@pytest.mark.parametrize("isbn", [
    "000-0-0000000-0-1",      # wrong check digit
    "0000000000000",          # no hyphens
    "000-0-000000-0",         # too few digits
    "000-0-0000000-0-00",     # too many digits
    "abc-0-0000000-0-0",      # not digits
    "", None, 9780306406157,
])
def test_invalid_isbns(isbn):
    assert not volcfg.isbn13_ok(isbn)


def test_bad_isbn_in_edition_is_reported(raw):
    raw["editions"][0]["isbn"] = "000-0-0000000-1-8"
    assert any("not a valid hyphenated ISBN-13" in p for p in volcfg.validate(raw))


def test_load_reports_invalid_json(tmp_path):
    p = tmp_path / "volume_config.json"
    p.write_text("{not json", encoding="utf-8")
    with pytest.raises(volcfg.ConfigError, match="not valid JSON"):
        volcfg.load(p)


def test_load_reports_missing_file(tmp_path):
    with pytest.raises(volcfg.ConfigError, match="not found"):
        volcfg.load(tmp_path / "nope.json")


def test_path_resolution_and_out_override(tmp_path, raw):
    raw["paths"] = {"bookRoot": str(tmp_path / "book"), "releaseRoot": str(tmp_path / "book" / "rel")}
    p = tmp_path / "c.json"
    p.write_text(json.dumps(raw), encoding="utf-8")
    cfg = volcfg.load(p)
    assert cfg.book("Chapters/a.pdf") == tmp_path / "book" / "Chapters" / "a.pdf"
    assert cfg.out_root == cfg.release_root and not cfg.redirected
    assert cfg.out("Print") == tmp_path / "book" / "rel" / "Print"
    redirected = volcfg.load(p, out=tmp_path / "scratch")
    assert redirected.redirected
    assert redirected.out("Print") == tmp_path / "scratch" / "Print"
    assert redirected.release_root == tmp_path / "book" / "rel"       # real release root is unchanged


def test_release_file_falls_back_to_real_release_root(tmp_path, raw):
    rel, scratch = tmp_path / "rel", tmp_path / "scratch"
    (rel / "Covers").mkdir(parents=True)
    (rel / "Covers" / "cover.jpg").write_bytes(b"x")
    raw["paths"] = {"bookRoot": str(tmp_path), "releaseRoot": str(rel)}
    p = tmp_path / "c.json"
    p.write_text(json.dumps(raw), encoding="utf-8")
    cfg = volcfg.load(p, out=scratch)
    assert cfg.release_file("Covers/cover.jpg") == rel / "Covers" / "cover.jpg"
    (scratch / "Covers").mkdir(parents=True)
    (scratch / "Covers" / "cover.jpg").write_bytes(b"y")
    assert cfg.release_file("Covers/cover.jpg") == scratch / "Covers" / "cover.jpg"   # an output copy wins


def test_page_size_has_one_bleed_on_width_and_two_on_height(raw):
    cfg = volcfg.Config(raw, EXAMPLE)
    assert cfg.page_w == pytest.approx(7.125 * 72)
    assert cfg.page_h == pytest.approx(10.25 * 72)


def test_require_lists_missing_files(tmp_path, raw):
    cfg = volcfg.Config(raw, EXAMPLE)
    with pytest.raises(SystemExit, match="missing input files"):
        cfg.require([tmp_path / "absent.pdf"])
    cfg.require([tmp_path])        # exists: no error


def test_edition_lookup(raw):
    cfg = volcfg.Config(raw, EXAMPLE)
    assert cfg.edition("Hardcover")["label"] == "Hardcover"
    with pytest.raises(volcfg.ConfigError, match="no edition with key 'Nope'"):
        cfg.edition("Nope")


def test_parse_args_exits_with_message_on_bad_config(tmp_path):
    p = tmp_path / "c.json"
    p.write_text("{}", encoding="utf-8")
    with pytest.raises(SystemExit, match="invalid config"):
        volcfg.parse_args("x", argv=["--config", str(p)])


def test_parse_args_returns_config_and_out(tmp_path):
    cfg, a = volcfg.parse_args("x", argv=["--config", str(EXAMPLE), "--out", str(tmp_path)])
    assert cfg.out_root == tmp_path and a.out == str(tmp_path)
