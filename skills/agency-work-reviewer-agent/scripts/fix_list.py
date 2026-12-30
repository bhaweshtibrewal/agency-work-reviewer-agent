#!/usr/bin/env python3
"""Turn a flags CSV into an agency fix list and a row-wise record. Standard library only.

usage: fix_list.py flags.csv [--recheck] [--pieces "A,B,C"] [--out DIR]

flags.csv columns: piece, location, tier (must|suggest|taste), category, heading, quote, why, fix, status (open|done)
piece "all" means the point applies to every piece. --pieces lists every piece so clean ones say so.
--recheck keeps only open must-fix items. Writes DIR/agency-feedback.md and DIR/review-record.csv (default: .).
"""
import csv
import pathlib
import sys

TIERS = {"must": "Must fix", "suggest": "Suggested"}


def load(path):
    try:
        with open(path, newline="", encoding="utf-8-sig") as fh:
            reader = csv.DictReader(fh)
            names = reader.fieldnames or []
            rows = [{k: v or "" for k, v in r.items() if k} for r in reader]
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
    rows = select(load(argv[0]), "--recheck" in argv)
    pieces = []
    if "--pieces" in argv:
        pieces = [p.strip() for p in argv[argv.index("--pieces") + 1].split(",") if p.strip()]
    out = pathlib.Path(argv[argv.index("--out") + 1]) if "--out" in argv else pathlib.Path(".")
    out.mkdir(parents=True, exist_ok=True)
    (out / "agency-feedback.md").write_text(render(rows, pieces), encoding="utf-8")
    cols = ["piece", "location", "tier", "category", "heading", "quote", "why", "fix", "status"]
    with open(out / "review-record.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    must = sum(r["tier"].strip().lower() == "must" for r in rows)
    print(f"fix_list: {must} must fix, {len(rows) - must} suggested")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
