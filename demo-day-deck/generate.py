#!/usr/bin/env python3
"""Demo Day deck generator: content.yaml -> 11-page 16:9 PDF + speaker notes PDF + PNG previews.

    python generate.py [--content content.yaml] [--out out/deck.pdf] [--theme dark|light]
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape
from pypdf import PdfReader

from deck.build import build_slides
from deck.content import ContentError, Resolver, load
from deck.spec import HEADER, NOTES, PAGES, THEMES, TOTAL_PAGES, page_tag

ROOT = Path(__file__).resolve().parent
FONTS = ROOT / "fonts"
TEMPLATES = ROOT / "templates"

FONT_FACES = [
    ("DD Inter", "Inter-Regular.woff2", 400), ("DD Inter", "Inter-Medium.woff2", 500),
    ("DD Inter", "Inter-SemiBold.woff2", 600), ("DD Inter", "Inter-Bold.woff2", 700),
    ("DD Grotesk", "SpaceGrotesk-500.woff2", 500), ("DD Grotesk", "SpaceGrotesk-600.woff2", 600),
    ("DD Grotesk", "SpaceGrotesk-700.woff2", 700),
    ("DD Serif", "CormorantGaramond-600.woff2", 600), ("DD Serif", "CormorantGaramond-700.woff2", 700),
]

# Shrinks every [data-fit] box's font until its content fits; reports boxes that still overflow at the minimum.
FIT_JS = r"""
() => {
  const out = [];
  // tolerance: tall display glyphs poke a little past their line box without being clipped text
  const over = (el) => {
    const tol = Math.max(3, 0.14 * parseFloat(getComputedStyle(el).fontSize));
    return el.scrollHeight > el.clientHeight + tol || el.scrollWidth > el.clientWidth + 3;
  };
  for (const el of document.querySelectorAll('[data-fit]')) {
    const min = parseFloat(el.dataset.min || '14');
    let size = parseFloat(getComputedStyle(el).fontSize);
    const start = size;
    while (over(el) && size > min) { size = Math.max(min, size - 1); el.style.fontSize = size + 'px'; }
    if (over(el)) out.push({label: el.dataset.label, size, start, overflow: true});
    else if (size < start) out.push({label: el.dataset.label, size, start, overflow: false});
  }
  return out;
}
"""


class BuildError(Exception):
    pass


def fonts_css() -> str:
    missing = [f for _, f, _ in FONT_FACES if not (FONTS / f).is_file()]
    if missing:
        raise BuildError(f"Missing bundled font files in fonts/: {', '.join(missing)}")
    return "\n".join(
        f'@font-face{{font-family:"{fam}";src:url("{(FONTS / f).as_uri()}") format("woff2");font-weight:{w};font-style:normal;font-display:block}}'
        for fam, f, w in FONT_FACES)


# Inter draws ’ (U+2019) with the same glyph as U+02BC, so Chromium's text layer may report either one.
GLYPH_TWINS = str.maketrans({"\u02bc": "\u2019", "\u00a0": " "})


def norm(t: str) -> str:
    return re.sub(r"\s+", " ", t.translate(GLYPH_TWINS)).strip()


def contains(hay: str, want: str) -> bool:
    """Whitespace-insensitive containment (letter-spaced labels and line wraps add or move spaces)."""
    return norm(want) in hay or re.sub(r"\s+", "", norm(want)) in re.sub(r"\s+", "", hay)


def verify_text(pdf: Path, expect: dict[int, list[str]], forbid: list[str]) -> list[str]:
    """Every expected string must appear on its page (whitespace-insensitive); forbidden strings nowhere."""
    problems = []
    for i, page in enumerate(PdfReader(str(pdf)).pages, 1):
        text = norm(page.extract_text() or "")
        for want in expect.get(i, []):
            if not contains(text, want):
                problems.append(f"page {i}: missing locked/placeholder text: {want!r}")
        for bad in forbid:
            if bad in text:
                problems.append(f"page {i}: must not contain {bad!r}")
    return problems


def launch(pw):
    exe = os.environ.get("CHROMIUM_EXECUTABLE")
    return pw.chromium.launch(executable_path=exe) if exe else pw.chromium.launch()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Generate the 11-page Demo Day deck PDF from content.yaml")
    ap.add_argument("--content", default="content.yaml", help="content file (default: content.yaml)")
    ap.add_argument("--out", default="out/deck.pdf", help="output PDF (default: out/deck.pdf)")
    ap.add_argument("--theme", help=f"visual theme: {', '.join(THEMES)} (default: meta.theme or 'dark')")
    ap.add_argument("--no-preview", action="store_true", help="skip PNG previews")
    a = ap.parse_args(argv)

    content_path = Path(a.content).resolve()
    out_pdf = Path(a.out).resolve()
    out_dir = out_pdf.parent
    try:
        data = load(content_path)
    except ContentError as e:
        print(f"✗ {e}", file=sys.stderr)
        return 2
    theme = a.theme or data["meta"]["theme"] or "dark"
    if theme not in THEMES:
        print(f"✗ Unknown theme '{theme}'. Available: " + "; ".join(f"{k} ({v})" for k, v in THEMES.items()), file=sys.stderr)
        return 2

    r = Resolver(data, content_path.parent, ROOT)
    slides, expect = build_slides(r)
    env = Environment(loader=FileSystemLoader(TEMPLATES), autoescape=select_autoescape(["html"]), undefined=StrictUndefined,
                      trim_blocks=True, lstrip_blocks=True)
    deck_name = data["slides"]["start"]["product_name"] or "[Product name]"
    css = fonts_css()

    build_dir = out_dir / "build"
    build_dir.mkdir(parents=True, exist_ok=True)
    deck_html = build_dir / "deck.html"
    deck_html.write_text(env.get_template("base.html").render(
        slides=slides, header=HEADER, total=TOTAL_PAGES, theme=theme, fonts_css=css,
        css_href=(TEMPLATES / "styles.css").as_uri(), deck_title=f"{deck_name} — Demo Day"), encoding="utf-8")

    notes = []
    for n, (key, _sec, title, _tone) in enumerate(PAGES, 1):
        default, guidance = NOTES[key]
        custom = data["slides"][key]["notes"]
        notes.append({"tag": page_tag(n), "title": title, "script": custom or default, "custom": bool(custom), "guidance": guidance})
    notes_html = build_dir / "speaker_notes.html"
    notes_html.write_text(env.get_template("notes.html").render(notes=notes, header=HEADER, deck_name=deck_name, fonts_css=css), encoding="utf-8")

    from playwright.sync_api import sync_playwright

    notes_pdf = out_dir / "speaker_notes.pdf"
    with sync_playwright() as pw:
        browser = launch(pw)
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        page.goto(deck_html.as_uri(), wait_until="load")
        page.evaluate("document.fonts.ready")
        page.wait_for_function("document.fonts.status === 'loaded'")
        bad_fonts = page.evaluate("[...document.fonts].filter(f => f.status !== 'loaded' && f.status !== 'unloaded').map(f => f.family)")
        fit = page.evaluate(FIT_JS)
        progress = page.evaluate("[...document.querySelectorAll('section.slide')].map(s => [s.querySelectorAll('.seg').length, s.querySelectorAll('.seg.on').length])")
        page.emulate_media(media="print")
        out_pdf.parent.mkdir(parents=True, exist_ok=True)
        page.pdf(path=str(out_pdf), width="1280px", height="720px", print_background=True, prefer_css_page_size=True)
        page.emulate_media(media="screen")
        if not a.no_preview:
            prev = out_dir / "preview"
            prev.mkdir(exist_ok=True)
            for old in prev.glob("slide_*.png"):
                old.unlink()
            for i, el in enumerate(page.query_selector_all("section.slide"), 1):
                el.screenshot(path=str(prev / f"slide_{i:02d}.png"))
        npage = browser.new_page()
        npage.goto(notes_html.as_uri(), wait_until="load")
        npage.evaluate("document.fonts.ready")
        npage.pdf(path=str(notes_pdf), format="A4", print_background=True, prefer_css_page_size=True)
        browser.close()

    # ---- checks
    failures = []
    pages = len(PdfReader(str(out_pdf)).pages)
    if pages != TOTAL_PAGES:
        failures.append(f"the deck has {pages} pages; it must have exactly {TOTAL_PAGES}")
    else:
        failures += verify_text(out_pdf, expect, forbid=["SAY IT LIKE THIS", "Template instructions"])
    notes_text = norm(" ".join(p.extract_text() or "" for p in PdfReader(str(notes_pdf)).pages))
    for n in notes:
        for want in (n["title"], n["script"], n["guidance"]):
            if not contains(notes_text, want):
                failures.append(f"speaker notes: missing text for {n['tag']}: {want[:60]!r}…")
    for i, (segs, lit) in enumerate(progress, 1):
        if segs != TOTAL_PAGES or lit != i:
            failures.append(f"page {i}: progress bar shows {lit} of {segs} segments; expected {i} of {TOTAL_PAGES}")
    if bad_fonts:
        failures.append(f"fonts failed to load: {bad_fonts}")

    for w in r.warnings:
        print(f"! {w}")
    overflow = [f for f in fit if f["overflow"]]
    for f in overflow:
        print(f"! overflow: {f['label']} — text does not fit even at {f['size']:.0f}px; shorten it")
    shrunk = [f for f in fit if not f["overflow"]]
    if shrunk:
        print(f"· auto-shrunk {len(shrunk)} text box(es) to fit (all still ≥ their minimum size)")
    if failures:
        print("✗ Build failed:\n  - " + "\n  - ".join(failures), file=sys.stderr)
        return 1
    print(f"✓ {out_pdf}  ({pages} pages, theme '{theme}')")
    print(f"✓ {notes_pdf}")
    if not a.no_preview:
        print(f"✓ {out_dir / 'preview'}/slide_01.png … slide_{TOTAL_PAGES:02d}.png")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BuildError as e:
        print(f"✗ {e}", file=sys.stderr)
        sys.exit(1)
