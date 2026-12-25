# Guess Lah!

A word-guessing game for Singapore primary school pupils (P1–P6), with difficulty you can adjust.
Guess the hidden English word. After each guess, a purple square means the letter is in the right box, an orange circle means it is in the word but in another box, and grey means it is not in the word.

**Play:** https://hzhan7.github.io/guess-lah/

给新加坡小学生（P1–P6）玩的英文猜词游戏，难度可调。

## Levels

| Level | Word list | Letters | Tries | Meaning hint | Reveal a letter | Real words only |
|---|---|---|---|---|---|---|
| P1 | Lower primary | 3 | 6 | shown from the start | yes | no |
| P2 | Lower primary | 4 | 6 | tap to see anytime | yes | no |
| P3 | Middle primary | 4 | 6 | after 1 guess | yes | yes |
| P4 | Middle primary | 5 | 7 | after 2 guesses | yes | yes |
| P5 | Upper primary | 5 | 7 | after 3 guesses | no | yes |
| P6 | Upper primary | 6 | 6 | after 3 guesses | no | yes |
| Mix | any | 3–6 | 4–8 | your choice | your choice | your choice |

Changing any level setting in **Settings** switches to **Mix**, your own custom level. Mix also has **Challenge mode**: letters you have found must be used in every later guess.

## Features

- **Daily word** (the same word for everyone at a level, changing at midnight Singapore time) and unlimited **Practice** words.
- 552 hand-picked target words in three word lists (lower, middle, upper primary) and four lengths. Each word has a kid-friendly meaning, an example sentence (many set in Singapore), and an emoji for younger levels.
- British spelling throughout (colour, grey, lorry, honour), and guesses are checked against a British English word list.
- Read-aloud button for the meaning and the answer (uses the device's built-in voice).
- Progress per level: games played, win %, win streak, tries needed.
- Interface in English or 中文, upper- or lower-case letters, colour-blind colours, sound effects on/off, light and dark mode.
- Works on phones, tablets and computers, with the on-screen or physical keyboard. Progress is saved in the browser only; nothing is sent anywhere.

## Editing the words

Target words live in `data/tier_L.json`, `data/tier_M.json` and `data/tier_U.json`:

```json
{"3": [{"w": "cat", "c": "A small furry pet that says meow.", "e": "Our cat likes to sleep on the sofa.", "i": "🐱"}]}
```

`w` is the word, `c` the meaning hint (it must not contain the word), `e` an example sentence that uses the word, `i` an optional emoji. After editing, rebuild the page:

```bash
python3 tools/build.py
```

The build checks every entry and writes `index.html`. A word that appears in two lists is kept in the lower one.

`data/allowed.txt` is the list of accepted guesses. It is generated from the British English Hunspell dictionary by `tools/build_dict.py`.

## Project layout

```
index.html            the game (generated; this is what GitHub Pages serves)
src/template.html     page, styles and game code
data/tier_*.json      target words with meanings and example sentences
data/allowed.txt      accepted guesses, 3–6 letters (LGPL)
tools/build.py        merges the data into index.html
tools/build_dict.py   rebuilds allowed.txt from en_GB.dic / en_GB.aff
```

## Credits and licences

- `data/allowed.txt` (also embedded in `index.html`) is derived from the en_GB Hunspell dictionary by Kevin Atkinson, David Bartlett, Brian Kelk, Andrew Brown, Marco A.G. Pinto and others, as distributed with LibreOffice. Changes made here (15 November 2026): affixes expanded, only 3–6 letter words kept, proper nouns removed; `tools/build_dict.py` does this. That list stays under the GNU LGPL: see [licenses/LGPL-2.1.txt](licenses/LGPL-2.1.txt) and the original notice in [licenses/README_en_GB.txt](licenses/README_en_GB.txt).
- Fonts: Fredoka and Atkinson Hyperlegible, SIL Open Font License 1.1, loaded from Google Fonts.
- The target words, meanings, example sentences, page design and code were made for this project.
- Independent project, not affiliated with or endorsed by any other word game or its publisher.
