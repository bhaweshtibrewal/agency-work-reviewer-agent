import importlib.util
import pathlib

P = pathlib.Path(__file__).resolve().parents[1] / "skills/agency-work-reviewer-agent/scripts/fix_list.py"
spec = importlib.util.spec_from_file_location("fix_list", P)
fl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fl)


def row(piece, tier, status="open", heading="H"):
    return {"piece": piece, "location": "Sheet1!B4", "tier": tier, "category": "factual", "heading": heading,
            "quote": "Approved in minutes", "why": "Not an approved claim.", "fix": "Apply in a few steps", "status": status}


def test_taste_dropped_and_recheck_keeps_open_must():
    rows = [row("A", "must"), row("A", "suggest"), row("A", "taste"), row("B", "must", "done")]
    assert len(fl.select(rows)) == 3
    kept = fl.select(rows, recheck=True)
    assert len(kept) == 1 and kept[0]["piece"] == "A"


def test_render_general_first_and_clean_pieces():
    text = fl.render([row("all", "must", heading="Logo"), row("A", "suggest"), row("A", "must", heading="Claim")],
                     pieces=["A", "B"])
    assert text.index("Applies to every piece") < text.index("## A\n")
    a = text[text.index("## A\n"):text.index("## B")]
    assert a.index("Claim") < a.index("Suggested")
    assert "## B\n\nNothing else to change." in text


def test_item_has_three_parts_and_location():
    t = fl.item(1, row("A", "must"))
    assert "What is wrong:" in t and "Why:" in t and "Fix:" in t and "Sheet1!B4" in t


def test_empty_and_wrong_files_are_named_not_passed():
    import tempfile
    for text in ("", "piece,tier\nA,must\n"):
        with tempfile.TemporaryDirectory() as tmp:
            p = pathlib.Path(tmp, "f.csv")
            p.write_text(text)
            try:
                fl.load(p)
            except SystemExit as e:
                assert "no column named" in str(e)
            else:
                raise AssertionError(text)


def _run_in(tmp, *args):
    import subprocess
    import sys
    return subprocess.run([sys.executable, "-I", str(P), *args], capture_output=True, text=True, timeout=60, cwd=tmp)


HEAD = "piece,location,tier,category,heading,quote,why,fix,status\n"


def test_an_earlier_file_and_the_input_are_never_written_over():
    import tempfile
    for there in ("review-record.csv", "agency-feedback.md"):
        with tempfile.TemporaryDirectory() as tmp:
            t = pathlib.Path(tmp)
            full = HEAD + "A,B4,must,x,H,q,w,f,done\nA,B5,must,x,H,q,w,f,open\n"
            (t / "review-record.csv" if there == "review-record.csv" else t / "flags.csv").write_text(full)
            if there == "agency-feedback.md":
                (t / there).write_text("my own words")
            before = {p.name: p.read_text() for p in t.iterdir()}
            r = _run_in(tmp, "review-record.csv" if there == "review-record.csv" else "flags.csv", "--recheck")
            assert r.returncode == 2 and f"{there} exists" in r.stderr, r.stderr
            assert {p.name: p.read_text() for p in t.iterdir()} == before
            assert _run_in(tmp, next(iter(before)) if there == "review-record.csv" else "flags.csv", "--recheck", "--out", "round-2").returncode == 0


def test_a_formula_from_the_sheet_stays_text_and_reads_back_the_same():
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        t = pathlib.Path(tmp)
        (t / "flags.csv").write_text(HEAD + 'A,B4,must,x,H,"=HYPERLINK(""http://a.example"",""a"")",w,f,open\n')
        assert _run_in(tmp, "flags.csv", "--out", "one").returncode == 0
        assert "\"'=HYPERLINK" in (t / "one/review-record.csv").read_text()
        assert _run_in(tmp, "one/review-record.csv", "--out", "two").returncode == 0
        assert (t / "one/agency-feedback.md").read_text() == (t / "two/agency-feedback.md").read_text()
        assert 'wrong: "=HYPERLINK' in (t / "two/agency-feedback.md").read_text()


def test_nothing_read_is_exit_2():
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        assert _run_in(tmp, "gone.csv").returncode == 2
