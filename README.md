# <picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/icon-dark.svg"><img src=".github/assets/icon-light.svg" width="36" height="36" alt=""></picture> trujaman

[![PyPI](https://img.shields.io/pypi/v/trujaman)](https://pypi.org/project/trujaman/)
[![Python](https://img.shields.io/pypi/pyversions/trujaman)](https://pypi.org/project/trujaman/)
[![license](https://img.shields.io/github/license/GHEgar/trujaman)](LICENSE)

Select text anywhere on GNOME and get an offline translation and Spanish spell check.

Highlight a word or a sentence in any app and a small window shows its translation next to the
cursor. English becomes Spanish and Spanish becomes English, detected for you. Spanish selections
also get spelling corrections, and the menu has a big area to proofread a whole paragraph. Everything runs on your machine: the models are downloaded once and
no text ever leaves it. A top-bar icon keeps the last query, a quick-settings menu and a small
translator with its own text area.

The window has an action bar: **Copiar** copies the selection, **Cortar** and **Borrar** remove it
from the app (only when the focus is in an editable field), and **Más** unfolds the dictionary
senses. You can drag the window by any area that is not a button, and it stays while the pointer is
over it.

## Install

```bash
pipx install trujaman
trujaman install
```

`trujaman install` copies the GNOME Shell extension, installs the fonts and downloads the two
translation models (about 400 MB). Then log out and back in, because GNOME on Wayland only scans
extensions at startup.

| You need | Why |
|---|---|
| GNOME Shell 50 (Ubuntu 26.04) | Shell extensions are version-bound; only 50 is tested |
| Python 3.12 or newer | The translation daemon |
| `glib-compile-schemas` (`libglib2.0-bin`) | Compiles the extension settings |

## Quick start

```bash
trujaman doctor      # checks Python, GNOME, the extension and the models
```

Select any text with the mouse. After half a second the translation appears. Click the top-bar
icon for the last query, the switches, the **Traducir texto** box and the **Corregir ortografía**
area (`Ctrl+Enter` runs either), plus **Guía rápida de inglés**, a cheat sheet for English word order
(OSASCOMP for adjectives, S V O M P T for sentences).

Single words and short phrases you translate are counted as **Palabras difíciles**: the window tells
you when you have looked one up before, and the menu lists the ones you look up most.

With `trujaman install --dictionary` (about 125 MB, Open English WordNet), single words also get
their senses: part of speech, definition, an example and the words in the other language.

With `trujaman install --syntax`, English text gets a **Sintaxis** button that colors the sentence by
role (subject, verb, object, manner, place, time) and names the tense.

## How it works

```
select text → extension reads the PRIMARY selection → `python -m trujaman daemon`
            ← JSON lines ← CTranslate2 + Argos models, Hunspell for spelling
```

| Piece | What it does |
|---|---|
| Extension | Watches the selection, draws the window and the top-bar menu |
| Daemon | One long-lived process: detects the language, translates, checks spelling |
| Models | [Argos Translate](https://github.com/argosopentech/argos-translate) models, run with CTranslate2. No PyTorch |
| Spelling | Hunspell Spanish dictionary, with suggestions ranked by word frequency |

## Settings

Open them from the menu (**Ajustes…**) or with `gnome-extensions prefs trujaman@egar`.

| Setting | Default | What it does |
|---|---|---|
| Source language | auto | `auto` detects, or force `es` or `en` |
| Delay | 500 ms | Wait after selecting before translating |
| Max characters | 600 | Longer selections are ignored |
| Auto-close | 8000 ms | `0` keeps the window until you close it |
| Close button | on | The × in the window |
| Font and size | Rotulo Sans, 12 pt | Any installed family |

## Commands

| Command | What it does |
|---|---|
| `trujaman install [--skip-models] [--syntax] [--dictionary]` | Installs the extension, fonts and models; `--syntax` adds spaCy and the English parser, `--dictionary` the WordNet dictionary |
| `trujaman uninstall` | Removes the extension and fonts; models stay |
| `trujaman models [--install]` | Lists or downloads the en/es models |
| `trujaman doctor` | Checks the installation |
| `trujaman daemon` | The daemon the extension starts; not for direct use |

## Known limitations

- Only English and Spanish, and GNOME Shell 50.
- Spanish text is translated after the best spelling suggestion is applied, which can pick the wrong
  word; the corrections show above the translation so you can see what changed. Turn off the
  spelling switch to translate exactly what you typed.
- Language detection is a heuristic. Force the language in settings when it guesses wrong.
- Quality is that of the small Argos models: good for words and short sentences, weaker on long text.
- The proofreading area takes up to 5000 characters and spends at most 10 seconds on them; longer
  texts are checked only in part, and the result says so.
- Some apps do not update the PRIMARY selection when you select text.

## Development

```bash
python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'
.venv/bin/trujaman models --install
.venv/bin/pytest
.venv/bin/ruff check . && .venv/bin/ruff format --check . && .venv/bin/mypy
```

The extension lives in `src/trujaman/data/extension/`; run `trujaman install` after editing it.

## Contributing

Issues are welcome; please open one before a pull request.

## License

AGPL-3.0-only © GHEgar. The bundled Spanish dictionary keeps its own licenses
(`src/trujaman/data/dict/LICENSE-es.txt`) and the bundled Rotulo fonts are OFL-1.1. The optional
dictionary is downloaded, not bundled: Open English WordNet is CC BY 4.0 and the OMW Spanish wordnet
CC BY 3.0.
