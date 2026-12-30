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
