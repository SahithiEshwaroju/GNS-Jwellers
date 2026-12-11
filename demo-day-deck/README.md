# Demo Day Deck generator

Fill in one YAML file, run one command, and get the 11-page **Build Theory / Graduation Day** pitch deck as a
16:9 PDF, plus separate speaker notes and PNG previews.

![Example deck, dark theme](docs/example-dark.png)

<sub>The example above is a **fictional** team ("Byte Club") and product ("Queueless"), from `content.example.yaml`.
The same deck in the light theme is in `docs/example-light.png`; the untouched template (empty `content.yaml`) is in
`docs/template-empty.png`.</sub>

## Setup

Requires Python 3.11+.

```bash
pip install -r requirements.txt
```

```bash
playwright install chromium
```

After that everything works offline: the fonts (Space Grotesk and Inter, both SIL Open Font License) are bundled
in `fonts/`, and QR codes are made locally.

## Make your deck

1. Open `content.yaml` and fill in the text between the quotes. Every field is commented with the slide it belongs to.
   Leave a field `""` and the slide shows the template's `[bracketed placeholder]` in a muted, dashed "fill me" style.
2. Put your screenshots in `assets/` and reference them, for example `screenshot: "assets/home.png"`.
   Paths are relative to `content.yaml` (or to `assets/`). A missing file shows the placeholder frame and a warning.
3. Run:

```bash
python generate.py
```

You get:

| File | What it is |
|---|---|
| `out/deck.pdf` | the 11-page deck, 1280 × 720 px (13.333 × 7.5 in) |
| `out/speaker_notes.pdf` | A4 notes: each slide's "Say it like this" script and the template guidance, verbatim |
| `out/preview/slide_01.png … slide_11.png` | quick-look thumbnails |

### Options

```bash
python generate.py --content content.example.yaml --out out/example/deck.pdf
```

```bash
python generate.py --theme light
```

| Flag | Default | |
|---|---|---|
| `--content` | `content.yaml` | the content file |
| `--out` | `out/deck.pdf` | the deck; notes and previews go next to it |
| `--theme` | `meta.theme`, else `dark` | `dark` (Neon Grid), `light` (Paper Studio) or `royal` |
| `--no-preview` | off | skip the PNG thumbnails |

If Chromium lives somewhere unusual, point to it with `CHROMIUM_EXECUTABLE=/path/to/chrome python generate.py`.

## PowerPoint version

```bash
pip install python-pptx
```

```bash
python tools/pdf_to_pptx.py
```

This writes `out/deck.pptx`: one 16:9 slide per PDF page, shown as a full-bleed image, with the speaker notes
attached. It looks identical everywhere, but the slide text can't be edited in PowerPoint. Edit `content.yaml`
and regenerate instead. Needs Poppler's `pdftoppm`.

## Speaker notes

Each slide takes an optional `notes:` field. If set, it replaces the template's default "SAY IT LIKE THIS" script in
`speaker_notes.pdf`. Notes never appear on the slides.

## Themes

Themes are CSS variables in `templates/styles.css` (`[data-theme="dark"]`, `[data-theme="light"]`), each with a
"dark" and a "light" page tone. To add one, copy a theme block, rename it, and add its name and description to
`THEMES` in `deck/spec.py`.

- **dark (Neon Grid):** a remix of the original, with ink and paper pages, lime, lavender and peach cards, bold
  outlines and offset shadows.
- **light (Paper Studio):** off-white pages, deep navy and cobalt ink, coral and mint accents, soft shadows.
- **royal:** deep wine and ivory pages, antique-gold accents and Cormorant Garamond serif headlines.

## What the generator guarantees

Every build checks these and exits with an error if any fails:

- **Page count:** exactly 11 pages.
- **Locked text and placeholders:** every locked string (header, page tag, title, card headings, footer labels,
  `✓ → ↓ •`) and every placeholder of an empty field is found on the right page of the PDF. The page text is read
  back with `pypdf`.
- **Progress bar:** page N lights N of the 11 segments.
- **Speaker notes:** they are not in the deck, and `speaker_notes.pdf` contains all 11 titles, scripts and guidance
  texts.
- **Fonts:** every bundled font loaded.
- **Content file:** a bad `content.yaml` (unknown key, wrong type, more than 5 scope rows) stops with a clear message,
  such as `slides.problem.whoo: unknown key (did you mean 'who'?)`.

Text that is too long auto-shrinks, down to 14 px for body text. If it still doesn't fit, the build prints
`! overflow: 03 DISCOVER · WHO? — text does not fit even at 14px; shorten it` instead of silently clipping.

Two details of the text check:

- It ignores whitespace, because letter-spaced labels and line wraps change spacing in the PDF's text layer.
- It treats `’` and `ʼ` as the same character: Inter draws both with one glyph, and Chromium may report either one.

## Project layout

```
content.yaml           ← the only file you edit (currently filled for GNS Jewellers)
content.template.yaml  ← the blank template (copy it over content.yaml to start fresh)
content.example.yaml   ← a filled, fictional example
generate.py            ← CLI: validate → render → PDF → checks → notes → previews
deck/spec.py           ← the locked template: page order, wording, placeholders, notes
deck/content.py        ← YAML schema + validation
deck/build.py          ← per-slide data for the templates
templates/             ← base.html, one slide_NN_*.html per slide, notes.html, styles.css
fonts/                 ← bundled web fonts + licences
assets/example/        ← mock screenshots for the example (tools/make_example_assets.py)
```
