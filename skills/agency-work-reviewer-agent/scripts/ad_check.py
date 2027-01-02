#!/usr/bin/env python3
"""Read an ad copy sheet cell by cell and flag what an eye misses. Standard library only, no network.

usage: ad_check.py copy.csv [--platform "google search"] [--claims approved-claims.txt] [--site example.com]
                   [--sheet Ads] [--limits ad-limits.csv] [--out flags.csv]

copy.csv   the agency's sheet, saved as CSV, one ad per row. Columns are found by name: Headline 1, Description 2,
           Path 1, Long headline, Primary text, Sitelink, Callout, Final URL. Optional: Platform, Ad name.
--claims   one approved claim per line. Every price, percentage and number in the ads must be in it.
--site     the domain the ads must land on.
--out      writes the flags in the format fix_list.py reads. It never replaces a file that exists.
Links are read, never opened. Exit code: 0 nothing found, 1 flags found, 2 the sheet could not be read.
"""
import argparse
import csv
import io
import pathlib
import re
import sys
import unicodedata
from collections import Counter
from urllib.parse import parse_qsl, urlsplit

LIMITS = pathlib.Path(__file__).resolve().parent.parent / "references" / "ad-limits.csv"
FIELDS = [  # the first pattern that matches a column name wins
    ("url", r"\b(url|(?<!site )link|landing page|destination)\b"), ("long headline", r"\blong (headline|title)"),
    ("headline", r"\b(headline|title)\b|^h ?\d+$"), ("description", r"\bdescription\b|^d ?\d+$"),
    ("path", r"\b(display )?path\b"), ("sitelink", r"\bsite ?link\b"), ("callout", r"\bcallout\b"),
    ("primary text", r"\b(primary text|intro(ductory)? text|body|main text)\b"),
    ("platform", r"\b(platform|channel|network)\b"), ("name", r"\b(ad|creative|ad group|piece)( name| id)?$")]
SKIP = r"\b(count|length|chars?|characters?|len|notes?|comments?|status|approved|position|pin)\b"
TEXT = {"long headline", "headline", "description", "path", "sitelink", "callout", "primary text"}
ALIAS = [("google display", r"display|gdn"), ("microsoft search", r"microsoft|bing"), ("linkedin", r"linkedin"),
         ("meta", r"meta|facebook|instagram"), ("google search", r"google|search|adwords")]
PLACEHOLDER = re.compile(r"lorem ipsum|\b(TBC|TBD|TODO|X{2,6})\b|\[[^\]]+\]|<[^>]+>|\binsert (?:\w+ )?here\b|"
                         r"\b(?:headline|description|text|copy) (?:goes )?here\b|\{\{[^}]*\}\}", re.I)
KEYWORD = re.compile(r"\{(?:keyword|param\d):([^}]*)\}", re.I)
RISKY = re.compile(r"\b(guaranteed?|risk[- ]free|free|best|cheapest|lowest price|fastest|certified|official|award[- ]winning|"
                   r"no\.? ?1|number one|leading|only)\b|#1\b", re.I)
NUMBER = re.compile(r"(?P<cur>[$€£₹]|\b(?:USD|EUR|GBP|INR|Rs\.?)\s?)?\s?(?P<num>\d[\d,]*(?:\.\d+)?)\s?(?P<unit>%|percent\b|x\b|k\b|m\b)?", re.I)
CURRENCY = {"usd": "$", "eur": "€", "gbp": "£", "inr": "₹", "rs": "₹", "rs.": "₹"}
CUT = re.compile(r"(,|(?<!sign )(?<!log )(?<!check )(?<!opt )\b(?:and|or|the|a|an|to|for|with|of|in|your|our|by|from))$", re.I)
COLS = ["piece", "location", "tier", "category", "heading", "quote", "why", "fix", "status"]


class Bad(Exception):
    """The input cannot be read. The message goes to the user as it is."""


def show(text, most=500):
    """Text from the sheet, safe on a screen: one line, no control codes, no hidden characters, not endless."""
    flat = "".join(c for c in " ".join(text.split()) if unicodedata.category(c) not in ("Cc", "Cf"))
    return flat if len(flat) <= most else flat[:most] + "..."


def plain_cell(text):
    """A cell a spreadsheet shows as text: one that starts like a formula gets an apostrophe in front."""
    return "'" + text if text.startswith(("=", "+", "-", "@", "\t", "\r")) else text


def read_rows(path):
    """Every record of a CSV or tab file as a list of cells. UTF-8, UTF-16 and Windows files all open."""
    try:
        raw = pathlib.Path(path).read_bytes()
    except OSError as e:
        raise Bad(f"cannot open {path}: {e.strerror}")
    if raw[:4] == b"PK\x03\x04":
        raise Bad(f"{path} is an Excel file. Save the tab as CSV first")
    codecs = ("utf-16",) if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else ("utf-8-sig", "cp1252")
    for codec in codecs:
        try:
            text = raw.decode(codec)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise Bad(f"{path} is not readable text")
    if not text.strip():
        raise Bad(f"{path} is empty")
    head = "\n".join(text.splitlines()[:5])
    return list(csv.reader(io.StringIO(text, newline=""), delimiter=max(",\t;", key=head.count)))


def kind_of(header):
    h = re.sub(r"[_\-]+", " ", header.strip().lower())
    if not h or re.search(SKIP, h):
        return None
    return next((k for k, pat in FIELDS if re.search(pat, h)), None)


def find_header(rows):
    """The first of the top ten records that names at least one ad text column."""
    for i, r in enumerate(rows[:10]):
        kinds = [kind_of(c) if len(c) < 40 else None for c in r]
        if any(k in TEXT for k in kinds):
            return i, kinds
    raise Bad("no ad text column found. Name the columns like this: Headline 1, Description 1, Final URL")


def cell(col, row):
    name, col = "", col + 1
    while col:
        col, rest = divmod(col - 1, 26)
        name = chr(65 + rest) + name
    return f"{name}{row + 1}"


def width(text, double):
    shown = KEYWORD.sub(lambda m: m.group(1), text)  # a keyword slot counts as its default text
    return sum(2 if double and unicodedata.east_asian_width(c) in "WF" else 1 for c in shown)


def value(num, unit):
    if re.fullmatch(r"\d+,\d{2}", num):  # 12,50 is a decimal comma, 1,250 is a thousands comma
        num = num.replace(",", ".")
    return float(num.replace(",", "")) * {"k": 1e3, "m": 1e6}.get(unit, 1)


def numbers(text):
    out = []
    for m in NUMBER.finditer(text):
        cur = (m.group("cur") or "").strip().lower()
        unit = (m.group("unit") or "").lower().replace("percent", "%")
        out.append((CURRENCY.get(cur, cur), value(m.group("num"), unit), "" if unit in ("k", "m") else unit, m.group(0).strip()))
    return out


def load_limits(path):
    rows = read_rows(path)
    if not {"platform", "field", "recommended", "max"} <= set(rows[0]):
        raise Bad(f"{path} needs the columns platform, field, recommended, max")
    return {(r["platform"], r["field"]): r for r in (dict(zip(rows[0], x)) for x in rows[1:] if any(x))}


def platform_of(text):
    return next((name for name, pat in ALIAS if re.search(pat, text or "", re.I)), None)


def check_text(kind, text, platform, limits, claims):
    """Flags for one cell: (tier, category, heading, quote, why, fix)."""
    out, lim = [], limits.get((platform, kind))
    if lim:
        n = width(text, lim.get("wide_counts_double") == "yes")
        top, rec = int(lim["max"] or 0), int(lim["recommended"] or 0)
        if top and n > top:
            out.append(("must", "length", f"{kind.capitalize()} is too long", text,
                        f"It has {n} characters and {platform} takes {top}.", f"Cut {n - top} or more."))
        elif rec and n > rec:
            out.append(("suggest", "length", f"{kind.capitalize()} may be cut off on screen", text,
                        f"It has {n} characters. {platform} advises {rec}.", f"Cut {n - rec} characters or put the key words first."))
    for m in PLACEHOLDER.finditer(KEYWORD.sub("", text)):
        out.append(("must", "breakage", "Placeholder left in", m.group(0), "It would show in the live ad.", "Replace it with the final words."))
    if re.search(r"[!?.,]{2,}", text.replace("...", "")) :
        out.append(("must", "breakage", "Repeated punctuation", text, "It reads as a mistake and Google's ad policy does not allow it.", "Keep one mark."))
    if (platform or "").startswith("google") and any(unicodedata.category(c) == "So" for c in text):
        out.append(("must", "policy", "Emoji or symbol in the text", text, "Google's punctuation and symbols policy lists emoji as not allowed.", "Take it out."))
    if text != text.strip() or "  " in text or "\n" in text:
        out.append(("suggest", "breakage", "Stray space or line break", text, "It uses up characters and can break the upload.", " ".join(text.split())))
    if CUT.search(text.strip()):
        out.append(("suggest", "breakage", "Line may be cut short", text, "It ends in the middle of a thought.", "Finish the sentence or say it continues in the next line."))
    if text.count('"') % 2 or text.count("(") != text.count(")"):
        out.append(("must", "breakage", "Quote mark or bracket not closed", text, "It would show in the live ad.", "Close it or take it out."))
    if claims is not None:
        known = {n[:3] for n in numbers(claims)}
        for cur, val, unit, raw in numbers(text):
            if (cur, val, unit) not in known:
                out.append(("must", "claim", "Number is not in the approved claims", text, f"\"{raw}\" is not in the claims list.", "Use the approved figure or ask the client to approve this one."))
        for m in RISKY.finditer(text):
            if not re.search(rf"(?<!\w){re.escape(m.group(0))}(?!\w)", claims, re.I):
                out.append(("must", "claim", "Strong word is not in the approved claims", text, f"\"{m.group(0)}\" is not in the claims list.", "Take the word out or ask the client to approve it."))
    return out


def check_url(url, site, main_host):
    out, u = [], url.strip()
    if not re.match(r"https?://", u, re.I):
        return [("must", "link", "Link is not a full address", url, "It has no https:// at the start.", "Write the full address.")]
    try:
        parts = urlsplit(u)
        host = (parts.hostname or "").lower().removeprefix("www.")
    except ValueError:
        return [("must", "link", "Link cannot be read", url, "The address is broken.", "Copy it again from the live page.")]
    want = (site or main_host or "").lower().removeprefix("www.")
    if re.search(r"\s", u) or u.count("?") > 1:
        out.append(("must", "link", "Link is broken", url, "It has a space in it or a second question mark, so tags or the page can fail.", "Use one ? and join the rest with &."))
    if parts.scheme.lower() == "http":
        out.append(("suggest", "link", "Link is not secure", url, "It starts with http.", "Use https."))
    if re.search(r"(^|\.)(localhost|staging|dev|test|preview)(\.|$)", host):
        out.append(("must", "link", "Link goes to a test site", url, "Buyers would land on an unfinished page.", "Use the live address."))
    elif want and host != want and not host.endswith("." + want):
        out.append(("must", "link", "Link goes to another site", url, f"The other ads go to {want}." if not site else f"The ads must land on {want}.", f"Use the page on {want} or say why this one differs."))
    tags = {k.lower(): v for k, v in parse_qsl(parts.query, keep_blank_values=True)}
    have = [k for k in ("utm_source", "utm_medium", "utm_campaign") if tags.get(k, "").strip()]
    if not have:
        out.append(("suggest", "tracking", "Link has no tags", url, "You could not tell which ad brought the visit. Google Ads can tag by itself when auto-tagging is on.", "Add utm_source, utm_medium and utm_campaign. Or confirm auto-tagging."))
    elif len(have) < 3:
        gone = [k for k in ("utm_source", "utm_medium", "utm_campaign") if k not in have]
        out.append(("must", "tracking", "Link is only half tagged", url, "Google Analytics asks for source, medium and campaign together.", "Add " + " and ".join(gone) + "."))
    return out


def check(rows, limits, platform=None, claims=None, site=None, sheet=""):
    top, kinds = find_header(rows)
    body = [(i, r) for i, r in enumerate(rows) if i > top and any(c.strip() for c in r)]
    if not body:
        raise Bad("the sheet has a header and no ads under it")
    flags, urls, unknown, read = [], [], Counter(), 0
    hosts = Counter()
    for _, r in body:
        for c, k in zip(r, kinds):
            m = re.match(r"\s*https?://(?:www\.)?([^/?#\s:]+)", c, re.I) if k == "url" else None
            if m:
                hosts[m.group(1).lower()] += 1
    main_host = hosts.most_common(1)[0][0] if hosts and hosts.most_common(1)[0][1] * 2 > sum(hosts.values()) else None
    seen_ads, seen_names = {}, []
    for i, r in body:
        pick = lambda k: next((c.strip() for c, kk in zip(r, kinds) if kk == k and c.strip()), "")
        plat = platform_of(pick("platform")) or platform_of(platform)
        name = pick("name") or f"Row {i + 1}"
        seen_names.append(name)
        if not plat:
            unknown[pick("platform") or "no platform given"] += 1
        used, words = {}, []
        for j, (c, k) in enumerate(zip(r, kinds)):
            if not c.strip() or k not in TEXT | {"url"}:
                continue
            read += 1
            at = (sheet + "!" if sheet else "") + cell(j, i)
            if k == "url":
                urls.append((c.strip(), at))
                found = check_url(c, site, main_host)
            else:
                found = check_text(k, c, plat, limits, claims)
                key = (k, " ".join(c.lower().split()))
                words.append(key[1])
                if key in used and k != "path":
                    found.append(("must", "breakage", "Same line twice in one ad", c, f"It repeats {used[key]}.", "Write a different line."))
                used.setdefault(key, at)
            flags += [dict(zip(COLS, (name, at) + f + ("open",))) for f in found]
        if words and tuple(words) in seen_ads:
            flags.append(dict(zip(COLS, (name, cell(0, i), "suggest", "breakage", "Two ads are the same", name, f"Every line repeats {seen_ads[tuple(words)]}.", "Drop one or change it.", "open"))))
        seen_ads.setdefault(tuple(words), name)
    ignored = [h for h, k in zip(rows[top], kinds) if h.strip() and k is None]
    dirty = {f["piece"] for f in flags}
    clean = [n for n in seen_names if n not in dirty]
    return {"clean": clean, "ads": len(body), "cells": read, "flags": flags, "urls": urls, "unknown": unknown, "ignored": ignored,
            "short": [i + 1 for i, r in body if len(r) > len(kinds)]}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv")
    for flag in ("--platform", "--claims", "--site", "--out"):
        ap.add_argument(flag)
    ap.add_argument("--sheet", default="")
    ap.add_argument("--limits", default=str(LIMITS))
    a = ap.parse_args(argv)
    try:
        claims = "\n".join(",".join(r) for r in read_rows(a.claims)) if a.claims else None
        limits = load_limits(a.limits)
        if a.platform and not platform_of(a.platform):
            raise Bad(f"no limits for \"{a.platform}\". Known: " + ", ".join(sorted({p for p, _ in limits})))
        res = check(read_rows(a.csv), limits, a.platform, claims, a.site, a.sheet)
        if a.out and pathlib.Path(a.out).exists():
            raise Bad(f"{a.out} exists. Give another name, nothing was written")
        if a.out and not pathlib.Path(a.out).resolve().parent.is_dir():
            raise Bad(f"the folder for {a.out} does not exist. Make it first, nothing was written")
    except Bad as e:
        print(f"ad_check: {e}", file=sys.stderr)
        return 2
    flags = sorted(res["flags"], key=lambda f: f["tier"] != "must")
    must = sum(f["tier"] == "must" for f in flags)
    print(f"Read {res['ads']} ads, {res['cells']} cells: {must} must fix, {len(flags) - must} suggested\n")
    for f in flags:
        print(f"{'MUST' if f['tier'] == 'must' else 'look'}  {show(f['location'])}  {f['heading']}: \"{show(f['quote'])}\"\n      {show(f['why'])} {show(f['fix'])}")
    if res["clean"]:
        print("\nNo flag on: " + ", ".join(map(show, res["clean"])))
    print("\nNot checked:")
    if claims is None:
        print("- Prices, numbers and strong words: no claims list was given. Run again with --claims.")
    if res["unknown"]:
        print("- Length, for " + ", ".join(f"{n} ads ({show(p)})" for p, n in res["unknown"].items()) + ". Give --platform.")
    if res["ignored"]:
        print("- Columns not read: " + ", ".join(map(show, res["ignored"])))
    if res["short"]:
        print("- Rows with more cells than the header (a stray comma?): " + ", ".join(map(str, res["short"])))
    if res["urls"]:
        pages = sorted({u.split("?")[0] for u, _ in res["urls"]})
        print(f"- If the links open. Open {len(pages)} by hand: " + ", ".join(map(show, pages)))
    print("- Pictures, tone and the platform's current ad policy. A person reads those.")
    if a.out:
        with open(a.out, "x", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=COLS)
            w.writeheader()
            w.writerows({k: plain_cell(v) for k, v in f.items()} for f in flags)
        print(f"\nWrote {a.out}")
    return 1 if flags else 0


if __name__ == "__main__":
    sys.exit(main())
