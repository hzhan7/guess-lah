#!/usr/bin/env python3
"""Expand a Hunspell en_GB dictionary into the plain lists of 3–6 letter words
the game uses to check that a guess is a real word.

Usage: python3 tools/build_dict.py path/to/en_GB.dic path/to/en_GB.aff data/allowed.txt
Writes one line per length: "3:word word ...". Proper nouns, words with
apostrophes/hyphens/accents and anything outside 3–6 letters are dropped.
"""
import re
import sys


def parse_aff(path):
    rules = {}  # flag -> (kind, cross, [(strip, add, cond_re)])
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    i = 0
    while i < len(lines):
        parts = lines[i].split()
        if len(parts) >= 4 and parts[0] in ("PFX", "SFX") and parts[2] in ("Y", "N"):
            kind, flag, cross, n = parts[0], parts[1], parts[2] == "Y", int(parts[3])
            entries = []
            for j in range(1, n + 1):
                p = lines[i + j].split()
                strip = "" if p[2] == "0" else p[2]
                add = p[3].split("/")[0]
                add = "" if add == "0" else add
                cond = p[4] if len(p) > 4 else "."
                cond_re = re.compile(("^" + cond) if kind == "PFX" else (cond + "$"))
                entries.append((strip, add, cond_re))
            rules[flag] = (kind, cross, entries)
            i += n + 1
        else:
            i += 1
    return rules


def expand(word, flags, rules):
    out = {word}
    sfx_forms, pfx = [], []
    for fl in flags:
        r = rules.get(fl)
        if not r:
            continue
        kind, cross, entries = r
        for strip, add, cond in entries:
            if kind == "SFX":
                if cond.search(word) and word.endswith(strip):
                    form = word[: len(word) - len(strip)] + add
                    out.add(form)
                    sfx_forms.append((form, cross))
            else:
                if cond.search(word) and word.startswith(strip):
                    out.add(add + word[len(strip):])
                    pfx.append((strip, add, cond, cross))
    for strip, add, cond, pcross in pfx:
        if not pcross:
            continue
        for form, scross in sfx_forms:
            if scross and cond.search(form) and form.startswith(strip):
                out.add(add + form[len(strip):])
    return out


def main(dic, aff, dest):
    rules = parse_aff(aff)
    words = set()
    with open(dic, encoding="utf-8-sig") as f:
        next(f)  # entry count
        for line in f:
            line = line.strip()
            if not line:
                continue
            word, _, flags = line.partition("/")
            flags = flags.split()[0] if flags else ""
            if not word[:1].islower():  # skip proper nouns and acronyms
                continue
            for form in expand(word, flags, rules):
                if 3 <= len(form) <= 6 and re.fullmatch(r"[a-z]+", form):
                    words.add(form)
    by_len = {n: sorted(w for w in words if len(w) == n) for n in range(3, 7)}
    with open(dest, "w", encoding="utf-8") as f:
        for n, ws in by_len.items():
            f.write(f"{n}:{' '.join(ws)}\n")
    print({n: len(ws) for n, ws in by_len.items()}, "total", sum(map(len, by_len.values())))


if __name__ == "__main__":
    main(*sys.argv[1:4])
