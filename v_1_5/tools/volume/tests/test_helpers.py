"""Tests for volcfg's strict validation, the pure helpers and the release_sync safety checks."""
import json
import pathlib
import sys

import pytest

VOL = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(VOL))
import volcfg  # noqa: E402

EXAMPLE = VOL / "volume_config.example.json"
FOLIO = {"romanStartPage": 9, "romanOffset": 8, "arabicStartPage": 41, "arabicOffset": 40}


@pytest.fixture
def raw():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


def _setpath(raw, path, value=None, delete=False):
    cur = raw
    parts = path.split(".")
    for p in parts[:-1]:
        cur = cur[p]
    if delete:
        del cur[parts[-1]]
    else:
        cur[parts[-1]] = value


def _config_file(tmp_path, raw, book=None, rel=None):
    raw["paths"] = {"bookRoot": str(book or tmp_path), "releaseRoot": str(rel or tmp_path / "rel")}
    p = tmp_path / "c.json"
    p.write_text(json.dumps(raw), encoding="utf-8")
    return p


# ---- validate collects everything and survives wrong types
def test_validate_collects_every_problem_at_once(tmp_path, raw):
    _setpath(raw, "trim.bleedIn", delete=True)
    _setpath(raw, "book.author", delete=True)
    raw["editions"][0]["isbn"] = "bad"
    raw["estimatedPages"] = 3
    probs = volcfg.validate(raw)
    assert "missing key: trim.bleedIn" in probs and "missing key: book.author" in probs
    assert any("ISBN not a valid" in p for p in probs) and any("estimatedPages" in p for p in probs)
    p = tmp_path / "c.json"
    p.write_text(json.dumps(raw), encoding="utf-8")
    with pytest.raises(volcfg.ConfigError) as e:
        volcfg.load(p)
    assert "trim.bleedIn" in str(e.value) and "book.author" in str(e.value)


def test_a_bad_isbn_alone_is_the_only_problem(raw):
    raw["editions"][1]["isbn"] = "000-0-0000000-2-5"
    probs = volcfg.validate(raw)
    assert len(probs) == 1 and "ISBN not a valid" in probs[0]


@pytest.mark.parametrize("path,value", [
    ("print.folio", 5), ("print.folio", "x"), ("print.sections", {"a": 1}), ("print.sections", ["x"]), ("editions", "x"),
    ("editions", [1]), ("release", 3), ("release.sets", []), ("kindle", []), ("kindle.sections", "x"), ("ebook.pieces", 4),
    ("sample.bookmarks", [1]), ("companion.pieces", "x"), ("retailEpub", "x"), ("sample.lastBodyFolio", "21"), ("estimatedPages", "400"),
])
def test_wrong_types_give_problems_not_exceptions(raw, path, value):
    _setpath(raw, path, value)
    assert volcfg.validate(raw)


def test_non_object_config():
    assert volcfg.validate([]) == ["config must be a JSON object"]


@pytest.mark.parametrize("path", ["print.interiorName", "release.sets", "book.noRegisteredMarkPattern", "sample.outputName",
                                  "sample.aboutFolio", "retailEpub.isbn", "kindle.stem", "ebook.tocJson", "companion.output"])
def test_keys_the_scripts_index_are_required(raw, path):
    _setpath(raw, path, delete=True)
    assert any(path in p for p in volcfg.validate(raw))


def test_sample_edition_must_exist(raw):
    raw["sample"]["interiorEdition"] = "Nope"
    assert any("not an edition key" in p for p in volcfg.validate(raw))


def test_ebook_needs_a_toc_piece(raw):
    raw["ebook"]["pieces"] = [p for p in raw["ebook"]["pieces"] if p["key"] != "toc"]
    assert any("key `toc`" in p for p in volcfg.validate(raw))


@pytest.mark.parametrize("key", ["Intro", "a-b", "a b", "", "ch_1"])
def test_kindle_keys_must_be_lowercase_alphanumeric(raw, key):
    raw["kindle"]["sections"][0]["key"] = key
    assert any("must match [a-z0-9]+" in p for p in volcfg.validate(raw))


def test_kindle_package_required_only_when_used(raw):
    del raw["kindle"]["package"]
    assert any("kindle.package" in p for p in volcfg.validate(raw))
    raw["kindle"]["sections"] = [s for s in raw["kindle"]["sections"] if "package" not in s]
    assert volcfg.validate(raw) == []


# ---- pure helpers
def test_roman_numerals():
    got = [volcfg.roman(n) for n in (1, 2, 3, 4, 5, 9, 14, 19, 24, 39, 40, 49, 50, 90, 99, 100, 101, 400, 1994)]
    assert got == ["i", "ii", "iii", "iv", "v", "ix", "xiv", "xix", "xxiv", "xxxix", "xl", "xlix", "l", "xc", "xcix", "c", "ci", "cd", "mcmxciv"]
    assert volcfg.roman(0) == ""


def test_roman_matches_a_reference_for_1_to_150():
    def ref(n):
        out = ""
        for v, s in zip((100, 90, 50, 40, 10, 9, 5, 4, 1), ("c", "xc", "l", "xl", "x", "ix", "v", "iv", "i")):
            out += s * (n // v)
            n %= v
        return out
    assert all(volcfg.roman(n) == ref(n) for n in range(1, 151))


def test_expected_folio_rule():
    f = volcfg.expected_folio
    assert [f(n, FOLIO) for n in (1, 8)] == [None, None]
    assert f(9, FOLIO) == "i" and f(40, FOLIO) == "xxxii"
    assert f(41, FOLIO) == "1" and f(698, FOLIO) == "658"


def test_sample_pages_are_zero_based_indices():
    last, about = volcfg.sample_pages(FOLIO, {"lastBodyFolio": 21, "aboutFolio": 656})
    assert last == 60            # book page 21 is PDF page 61
    assert about == 695          # book page 656 is PDF page 696


# ---- release_sync safety
@pytest.mark.parametrize("key", ["", " ", "..", "../x", "a/../b", "/abs", "C:/x", "C:x", "a//b", "./a", "PrintInteriors",
                                 "PrintInteriors/x", "Kindle", "eBook/y", "Samples", "Audiobook/Done", "audiobook/done/x",
                                 "Print", "Print/x", "a:b"])
def test_unsafe_release_set_keys(key):
    assert volcfg.set_key_problem(key)


def test_non_string_key_is_unsafe():
    assert volcfg.set_key_problem(None)


@pytest.mark.parametrize("key", ["Covers", "Covers/Print", "Audiobook", "QA", "Notes/Extra"])
def test_ok_release_set_keys(key):
    assert volcfg.set_key_problem(key) is None


def test_validate_rejects_unsafe_set_key(raw):
    raw["release"]["sets"]["../escape"] = []
    assert any("release.sets['../escape']" in p for p in volcfg.validate(raw))


def test_folder_problem_resolves_inside_output_root(tmp_path):
    keep = {"Covers", "Audiobook"}
    assert volcfg.folder_problem("QA", tmp_path, keep) is None
    assert volcfg.folder_problem("..", tmp_path, keep)
    assert volcfg.folder_problem("Print", tmp_path, keep, script_owned=True) is None
    assert volcfg.folder_problem("QA", tmp_path, keep, script_owned=True)         # not a script-owned folder


def test_folder_problem_refuses_to_wipe_an_ancestor_of_a_kept_folder(tmp_path):
    assert volcfg.folder_problem("Notes", tmp_path, {"Notes/Keep"})
    assert volcfg.folder_problem("Notes/Other", tmp_path, {"Notes/Keep"}) is None


def test_release_set_problems_lists_each_bad_key(tmp_path):
    probs = volcfg.release_set_problems({"QA": [], "../x": [], "Kindle": []}, tmp_path, {"Covers"})
    assert len(probs) == 2


def test_root_guard_normal_run(tmp_path):
    rel, book = tmp_path / "rel", tmp_path / "book"
    (rel / "_build").mkdir(parents=True)
    book.mkdir()
    assert volcfg.root_problems(rel / "_build" / "volume_config.json", rel, book, rel, False) == []
    assert any("must sit in" in p for p in volcfg.root_problems(tmp_path / "volume_config.json", rel, book, rel, False))
    assert any("must sit in" in p for p in volcfg.root_problems(rel / "other" / "volume_config.json", rel, book, rel, False))


def test_root_guard_out_folder(tmp_path):
    rel, book, cfgp = tmp_path / "rel", tmp_path / "book", tmp_path / "c.json"
    rel.mkdir()
    book.mkdir()
    new = tmp_path / "scratch"
    assert volcfg.root_problems(cfgp, rel, book, new, True) == []              # new folder
    new.mkdir()
    assert volcfg.root_problems(cfgp, rel, book, new, True) == []              # empty folder
    (new / "x.pdf").write_bytes(b"x")
    assert any("marker" in p for p in volcfg.root_problems(cfgp, rel, book, new, True))
    (new / volcfg.MARKER).write_text("m")
    assert volcfg.root_problems(cfgp, rel, book, new, True) == []              # marked folder


def test_root_guard_refuses_release_root_and_book_root(tmp_path):
    book = tmp_path / "book"
    rel = book / "rel"
    cfgp = tmp_path / "c.json"
    rel.mkdir(parents=True)
    assert any("real release folder" in p for p in volcfg.root_problems(cfgp, rel, book, rel, True))
    assert any("real release folder" in p for p in volcfg.root_problems(cfgp, rel, book, rel / "sub", True))
    assert any("real release folder" in p for p in volcfg.root_problems(cfgp, rel, book, tmp_path, True))
    assert any("book root" in p for p in volcfg.root_problems(cfgp, rel, book, book, True))
    assert any("book root" in p for p in volcfg.root_problems(cfgp, rel, book, tmp_path, True))
    (rel / "_build").mkdir()
    assert any("book root" in p for p in volcfg.root_problems(rel / "_build" / "c.json", rel, rel / "b", rel, False))


def test_check_output_root_writes_marker_and_refuses(tmp_path, raw):
    cfgp = _config_file(tmp_path, raw, book=tmp_path / "book")
    volcfg.load(cfgp, out=tmp_path / "scratch").check_output_root()
    assert (tmp_path / "scratch" / volcfg.MARKER).exists()
    with pytest.raises(SystemExit, match="must sit in"):
        volcfg.load(cfgp).check_output_root()                  # normal run, config not in <releaseRoot>/_build


def test_release_sync_always_keeps_covers_and_audiobook(tmp_path, raw):
    import release_sync
    raw["release"]["keep"] = []
    cfg = volcfg.load(_config_file(tmp_path, raw), out=tmp_path / "o")
    _sets, keep = release_sync.plan(cfg)
    assert {"Covers", "Audiobook"} <= keep


def test_release_sync_check_reports_missing_sources_and_touches_nothing(tmp_path, raw):
    import release_sync
    cfg = volcfg.load(_config_file(tmp_path, raw), out=tmp_path / "o")
    sets, keep = release_sync.plan(cfg)
    assert any(p.startswith("missing source") for p in release_sync.check(cfg, sets, keep))
    assert not (tmp_path / "o").exists()
