#!/usr/bin/env python3
"""Merge the word lists into the game page.

    python3 tools/build.py                 # writes index.html (for GitHub Pages)
    python3 tools/build.py --fragment OUT  # also writes a head/body-less copy (for embedding)

Checks every target word: lowercase a–z, right length, no duplicates across tiers
(a word is kept in the lowest tier it appears in), clue does not give the word away,
example sentence uses the word. Problems are printed; the build stops on errors.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TIERS = "LMU"
LENGTHS = ["3", "4", "5", "6"]
LICENCE = ("<!-- The accepted-guess list (GAME_DATA.allowed) is derived from the en_GB Hunspell dictionary by Kevin Atkinson, "
           "David Bartlett, Brian Kelk, Andrew Brown, Marco A.G. Pinto and others. Licence: GNU LGPL 2.1, "
           "https://www.gnu.org/licenses/old-licenses/lgpl-2.1.html ; "
           "source and changes: https://github.com/hzhan7/guess-lah -->\n")


def main():
    errors, notes = [], []
    seen, words = {}, {}
    for tier in TIERS:
        raw = json.loads((ROOT / "data" / f"tier_{tier}.json").read_text(encoding="utf-8"))
        words[tier] = {}
        for n in LENGTHS:
            out = []
            for e in raw.get(n, []):
                w = e["w"].strip().lower()
                c, ex = e["c"].strip(), e["e"].strip()
                if not re.fullmatch(r"[a-z]+", w) or len(w) != int(n):
                    errors.append(f"{tier}{n}: bad word {w!r}")
                    continue
                if w in seen:
                    notes.append(f"duplicate {w}: kept in {seen[w]}, dropped from {tier}{n}")
                    continue
                stem = w if len(w) < 5 else w[:4]
                if re.search(rf"\b{stem}", c, re.I):
                    errors.append(f"{tier}{n}: clue gives away {w!r}: {c}")
                if not re.search(rf"\b{w}\b", ex, re.I):
                    errors.append(f"{tier}{n}: example lacks {w!r}: {ex}")
                seen[w] = tier + n
                item = {"w": w, "c": c, "e": ex}
                if e.get("i"):
                    item["i"] = e["i"]
                out.append(item)
            words[tier][n] = out

    allowed = {}
    for line in (ROOT / "data" / "allowed.txt").read_text(encoding="utf-8").splitlines():
        n, ws = line.split(":", 1)
        allowed[n] = ws
    sets = {n: set(ws.split()) for n, ws in allowed.items()}
    missing = sorted(f"{w}({t})" for w, t in seen.items() if w not in sets[str(len(w))])
    if missing:
        notes.append("targets not in the en_GB list (still accepted as guesses): " + ", ".join(missing))

    for line in notes:
        print("note:", line)
    if errors:
        for line in errors:
            print("ERROR:", line)
        sys.exit(1)

    data = json.dumps({"words": words, "allowed": allowed}, ensure_ascii=False, separators=(",", ":"))
    data = data.replace("</", "<\\/")
    page = (ROOT / "src" / "template.html").read_text(encoding="utf-8").replace("__GAME_DATA__", data)
    # the accepted-guess list is LGPL: every copy of the page has to say so
    page = page.replace("<script>window.GAME_DATA", LICENCE + "<script>window.GAME_DATA", 1)
    assert LICENCE in page
    head = ('<!doctype html>\n<html lang="en-GB">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n')
    (ROOT / "index.html").write_text(head + page, encoding="utf-8")
    if "--fragment" in sys.argv:
        Path(sys.argv[sys.argv.index("--fragment") + 1]).write_text(page, encoding="utf-8")

    counts = {t: {n: len(words[t][n]) for n in LENGTHS} for t in TIERS}
    print("words:", counts, "total", sum(sum(v.values()) for v in counts.values()))
    print("index.html", round((ROOT / "index.html").stat().st_size / 1024), "KB")


if __name__ == "__main__":
    main()
