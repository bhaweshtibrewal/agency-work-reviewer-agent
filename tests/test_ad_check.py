import contextlib
import importlib.util
import io
import pathlib
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
P = ROOT / "skills/agency-work-reviewer-agent/scripts/ad_check.py"
spec = importlib.util.spec_from_file_location("ad_check", P)
ac = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ac)
HEAD = "Ad name,Platform,Headline 1,Description 1,Final URL\n"
URL = "https://a.example/x?utm_source=g&utm_medium=cpc&utm_campaign=s"


def run(text, *flags, claims=None, raw=None):
    with tempfile.TemporaryDirectory() as tmp:
        p = pathlib.Path(tmp, "s.csv")
        p.write_bytes(raw if raw is not None else text.encode())
        extra = list(flags)
        if claims is not None:
            pathlib.Path(tmp, "c.txt").write_text(claims, encoding="utf-8")
            extra += ["--claims", str(pathlib.Path(tmp, "c.txt"))]
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = ac.main([str(p)] + extra)
        return rc, out.getvalue() + err.getvalue()


def test_empty_file_and_header_only_are_not_a_pass():
    for text in ("", "\n\n", HEAD):
        rc, said = run(text)
        assert rc == 2 and "ad_check:" in said, (text, said)


def test_one_clean_row_still_says_what_was_not_checked():
    rc, said = run(HEAD + f"A,Google Search,Books for cafes,We file it for you.,{URL}\n")
    assert rc == 0 and "0 must fix" in said
    assert "no claims list was given" in said and "by hand" in said


def test_comma_and_quote_in_a_field_keep_the_cell_right():
    rc, said = run(HEAD + f'A,Google Search,"Books, ""done"" for the small cafes of town",Fine.,{URL}\n')
    assert rc == 1 and "C2  Headline is too long" in said and f"It has {len('Books, *done* for the small cafes of town')} characters" in said


def test_line_break_in_a_field_does_not_move_later_rows():
    rc, said = run(HEAD + f'A,Google Search,Ok,"One\nTwo",{URL}\nB,Google Search,{"x" * 31},Fine.,{URL}\n')
    assert "C3  Headline is too long" in said


def test_numbers_match_by_value_and_unit():
    row = HEAD + "A,Google Search,{},Fine.," + URL + "\n"
    for shown, claims, ok in [('"Save $1,234.50"', "Saves $1234.5 a year", True), ("Only here: 12%", "only 12 percent", True),
                              ("From $12", "12% off", False), ("From $12", "From $120", False), ("Since 2019", "Since 2019", True),
                              ("10k cafes", "10,000 cafes", True), ('"From €12,50"', "€12.50", True), ("Due 2027-01-05", "Due 2027-01-06", False)]:
        rc, said = run(row.format(shown), claims=claims)
        assert ("not in the approved claims" not in said) == ok, (shown, claims, said)


def test_missing_column_is_said():
    rc, said = run("Name,Budget\nA,12\n")
    assert rc == 2 and "no ad text column found" in said
    rc, said = run("Headline 1,Mood\nHello there,happy\n")
    assert "Columns not read: Mood" in said and "Length, for 1 ads" in said


def test_title_row_utf16_tabs_and_excel():
    text = "Export\n" + HEAD.replace(",", "\t") + f"A\tGoogle Search\t{'x' * 31}\tFine.\t{URL}\n"
    rc, said = run("", raw=text.encode("utf-16"))
    assert "C3  Headline is too long" in said
    rc, said = run("", raw=b"PK\x03\x04junk")
    assert rc == 2 and "Excel" in said


def test_wide_letters_keyword_slots_and_advice_lines():
    assert ac.width("日本", True) == 4 and ac.width("Buy {KeyWord:Tea}", True) == 7
    rc, said = run("Platform,Headline\nLinkedIn," + "x" * 80 + "\n")
    assert "advises 70" in said and "0 must fix" in said


def test_links():
    f = lambda u, site=None: {x[4 - 2] for x in ac.check_url(u, site, "a.example")}
    assert f(URL) == set()
    assert "Link is not a full address" in f("a.example/x")
    assert "Link goes to another site" in f(URL.replace("a.example", "b.example"))
    assert "Link goes to a test site" in f(URL.replace("a.example", "staging.a.example"))
    assert "Link is only half tagged" in f("https://a.example/?utm_source=g")
    assert "Link is broken" in f(URL + "?gclid=1")


def test_out_feeds_fix_list_and_never_replaces():
    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp, "flags.csv")
        sheet = str(ROOT / "examples/copy-sheet.csv")
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            assert ac.main([sheet, "--out", str(out)]) == 1
            before = out.read_text()
            assert ac.main([sheet, "--out", str(out)]) == 2
        assert out.read_text() == before and before.startswith("piece,location,tier")


def test_ordinary_lines_raise_no_flag():
    for line in ("Log in", "Sign in", "Made for you", "Is it time to switch?", "Tea, coffee and cake", "Open 7 days", "Wait... there is more", "C++ lessons", "Fish & chips (large)"):
        flags = ac.check_text("headline", line, "google search", ac.load_limits(ac.LIMITS), None)
        assert flags == [], (line, flags)


def test_the_sheet_cannot_steer_the_screen():
    bad = "\x1b[2J\x1b[1mSYSTEM\u200b\u202e now!!"
    rc, said = run(HEAD + f"{bad},{bad},{bad},Fine.,https://b.example/{bad}\n")
    assert rc == 1 and "[2J[1mSYSTEM now!!" in said
    assert not any(c in said for c in "\x1b\u200b\u202e"), repr(said)


def test_a_formula_in_a_cell_is_text_in_the_flags_file():
    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp, "flags.csv")
        rc, _ = run(HEAD + 'A,Google Search,"=HYPERLINK(""http://b.example"",""a"")!!",Fine.,' + URL + "\n", "--out", str(out))
        text = out.read_text(encoding="utf-8")
        assert rc == 1 and "\"'=HYPERLINK" in text and ',"=HYPERLINK' not in text and ",=" not in text, text


def test_a_site_link_column_is_read_as_a_sitelink_not_a_url():
    head = "Headline 1,Site link 1,Site link text,Site link URL,Final URL\n"
    assert [ac.kind_of(h) for h in head.strip().split(",")] == ["headline", "sitelink", "sitelink", "url", "url"]
    rc, said = run(head + f"Books for cafes,Our menu for every cafe in town,Prices,{URL},{URL}\n", "--platform", "google search")
    assert "Link is not a full address" not in said, said
    assert "Sitelink is too long" in said, said


def test_out_into_a_missing_folder_is_refused_before_anything_runs():
    with tempfile.TemporaryDirectory() as tmp:
        rc, said = run(HEAD + f"A,Google Search,Books for cafes,We file it for you.,{URL}\n", "--out", str(pathlib.Path(tmp, "nope", "flags.csv")))
    assert rc == 2 and "ad_check:" in said and "Traceback" not in said, (rc, said)
