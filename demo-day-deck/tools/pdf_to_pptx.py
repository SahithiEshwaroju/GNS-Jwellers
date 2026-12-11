#!/usr/bin/env python3
"""Wrap a finished deck PDF into a 16:9 PowerPoint file: one full-bleed slide image per page, with speaker notes.

    python tools/pdf_to_pptx.py [--pdf out/deck.pdf] [--content content.yaml] [--out out/deck.pptx] [--dpi 200]

The slides are pictures of the PDF pages (they look identical everywhere but the text is not editable in PowerPoint).
Needs: pip install python-pptx, and Poppler's `pdftoppm` on PATH.
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pptx import Presentation  # noqa: E402
from pptx.util import Emu  # noqa: E402

from deck.content import load  # noqa: E402
from deck.spec import NOTES, PAGES, TOTAL_PAGES, page_tag  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", default="out/deck.pdf")
    ap.add_argument("--content", default="content.yaml")
    ap.add_argument("--out", default="out/deck.pptx")
    ap.add_argument("--dpi", type=int, default=200)
    a = ap.parse_args()

    data = load(Path(a.content))
    prs = Presentation()
    prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)  # 13.333 × 7.5 in
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["pdftoppm", "-png", "-r", str(a.dpi), a.pdf, f"{tmp}/p"], check=True)
        pages = sorted(Path(tmp).glob("p-*.png"))
        if len(pages) != TOTAL_PAGES:
            sys.exit(f"✗ {a.pdf} has {len(pages)} pages; expected {TOTAL_PAGES}")
        for n, (img, (key, _sec, title, _tone)) in enumerate(zip(pages, PAGES), 1):
            slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
            slide.shapes.add_picture(str(img), 0, 0, prs.slide_width, prs.slide_height)
            default, guidance = NOTES[key]
            script = data["slides"][key]["notes"] or default
            slide.notes_slide.notes_text_frame.text = f"{page_tag(n)} — {title}\n\nSAY IT LIKE THIS: {script}\n\nGuidance: {guidance}"
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        prs.save(a.out)
    print(f"✓ {a.out} ({TOTAL_PAGES} slides, images at {a.dpi} dpi, speaker notes included)")


if __name__ == "__main__":
    main()
