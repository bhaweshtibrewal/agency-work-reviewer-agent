#!/usr/bin/env python3
"""Turn a flags CSV into an agency fix list and a row-wise record. Standard library only.

usage: fix_list.py flags.csv [--recheck] [--pieces "A,B,C"] [--out DIR]

flags.csv columns: piece, location, tier (must|suggest|taste), category, heading, quote, why, fix, status (open|done)
piece "all" means the point applies to every piece. --pieces lists every piece so clean ones say so.
--recheck keeps only open must-fix items. Writes DIR/agency-feedback.md and DIR/review-record.csv (default: .).
It never writes over either file: give a new folder for each round. Exit code: 0 written, 2 nothing written.
"""
import csv
import pathlib
import sys

TIERS = {"must": "Must fix", "suggest": "Suggested"}


def plain_cell(text):
    """A cell a spreadsheet shows as text: one that starts like a formula gets an apostrophe in front."""
    return "'" + text if text.startswith(("=", "+", "-", "@", "\t", "\r")) else text


def as_typed(text):
    """The cell without the apostrophe that plain_cell put in front."""
    return text[1:] if text[:1] == "'" and plain_cell(text[1:]) != text[1:] else text


def load(path):
    try:
        with open(path, newline="", encoding="utf-8-sig") as fh:
            reader = csv.DictReader(fh)
            names = reader.fieldnames or []
            rows = [{k: as_typed(v or "") for k, v in r.items() if k} for r in reader]
    except (OSError, UnicodeDecodeError) as e:
        raise SystemExit(f"fix_list: cannot read {path}: {e}")
    gone = [c for c in ("piece", "tier", "heading", "quote", "why", "fix") if c not in names]
    if gone:
        raise SystemExit(f"fix_list: {path} has no column named " + ", ".join(gone))
    return rows


def select(rows, recheck=False):
    keep = []
    for r in rows:
        tier = (r.get("tier") or "").strip().lower()
        if tier not in TIERS:
            continue
        if recheck and (tier != "must" or (r.get("status") or "open").strip().lower() == "done"):
            continue
        keep.append(r)
    return keep


def item(n, r):
    return (f"{n}. {r['heading'].strip()} ({TIERS[r['tier'].strip().lower()]})\n"
            f"   What is wrong: \"{r['quote'].strip()}\"" + (f" ({r['location'].strip()})" if r.get("location", "").strip() else "") + "\n"
            f"   Why: {r['why'].strip()}\n"
            f"   Fix: {r['fix'].strip()}\n")


def render(rows, pieces=()):
    order = lambda r: (0 if r["tier"].strip().lower() == "must" else 1)
    out = ["# Feedback\n"]
    general = sorted([r for r in rows if r["piece"].strip().lower() == "all"], key=order)
    if general:
        out.append("## Applies to every piece\n")
        out += [item(i, r) for i, r in enumerate(general, 1)]
    names = list(dict.fromkeys(list(pieces) + [r["piece"].strip() for r in rows if r["piece"].strip().lower() != "all"]))
    for name in names:
        mine = sorted([r for r in rows if r["piece"].strip() == name], key=order)
        out.append(f"## {name}\n")
        out += [item(i, r) for i, r in enumerate(mine, 1)] or ["Nothing else to change.\n"]
    return "\n".join(out)


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    try:
        rows = select(load(argv[0]), "--recheck" in argv)
    except SystemExit as e:
        print(e, file=sys.stderr)
        return 2
    pieces = []
    if "--pieces" in argv:
        pieces = [p.strip() for p in argv[argv.index("--pieces") + 1].split(",") if p.strip()]
    out = pathlib.Path(argv[argv.index("--out") + 1]) if "--out" in argv else pathlib.Path(".")
    feedback, record = out / "agency-feedback.md", out / "review-record.csv"
    for p in (feedback, record):
        if p.exists() or p.is_symlink():
            print(f"fix_list: {p} exists. Give a new folder, for example --out round-2. Nothing was written", file=sys.stderr)
            return 2
    out.mkdir(parents=True, exist_ok=True)
    with open(feedback, "x", encoding="utf-8") as fh:
        fh.write(render(rows, pieces))
    cols = ["piece", "location", "tier", "category", "heading", "quote", "why", "fix", "status"]
    with open(record, "x", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows({k: plain_cell(r.get(k) or "") for k in cols} for r in rows)
    must = sum(r["tier"].strip().lower() == "must" for r in rows)
    print(f"fix_list: {must} must fix, {len(rows) - must} suggested")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
