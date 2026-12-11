#!/usr/bin/env python3
"""Renders the mock screenshots used by content.example.yaml (a fictional product, "Queueless").

Only needed if you want to regenerate assets/example/*.png:  python tools/make_example_assets.py
"""
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "example"
FONTS = ROOT / "fonts"

CSS = f"""
@font-face{{font-family:I;src:url('{(FONTS / "Inter-Regular.woff2").as_uri()}');font-weight:400}}
@font-face{{font-family:I;src:url('{(FONTS / "Inter-SemiBold.woff2").as_uri()}');font-weight:600}}
@font-face{{font-family:I;src:url('{(FONTS / "Inter-Bold.woff2").as_uri()}');font-weight:700}}
*{{box-sizing:border-box;margin:0;padding:0;font-feature-settings:"calt" 0}}
body{{width:1280px;height:800px;font-family:I;background:#F5F4F0;color:#16181F;display:flex}}
nav{{width:230px;background:#16181F;color:#fff;padding:28px 22px;display:flex;flex-direction:column;gap:6px}}
nav h1{{font-size:24px;margin-bottom:26px;letter-spacing:-.02em}} nav h1 b{{color:#9BE15D}}
nav a{{padding:11px 12px;border-radius:10px;color:#C9CBD6;font-size:16px}} nav a.on{{background:#262935;color:#fff}}
main{{flex:1;padding:30px 36px;display:flex;flex-direction:column;gap:20px}}
.top{{display:flex;justify-content:space-between;align-items:center}} .top h2{{font-size:30px;letter-spacing:-.02em}}
.pill{{background:#9BE15D;color:#16181F;font-weight:700;padding:9px 16px;border-radius:99px;font-size:15px}}
.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}}
.card{{background:#fff;border-radius:16px;padding:16px;box-shadow:0 10px 24px -16px rgba(0,0,0,.35)}}
.pic{{height:120px;border-radius:12px;margin-bottom:12px}}
.card h3{{font-size:18px}} .card p{{color:#686B79;font-size:14px;margin-top:4px}}
.row{{display:flex;justify-content:space-between;align-items:center;margin-top:12px}} .price{{font-weight:700;font-size:18px}}
.btn{{background:#16181F;color:#fff;border-radius:10px;padding:9px 14px;font-weight:600;font-size:14px}}
.chips{{display:flex;gap:10px}} .chip{{background:#fff;border:1px solid #DCDAD3;padding:8px 14px;border-radius:99px;font-size:14px}} .chip.on{{background:#16181F;color:#fff}}
"""
PICS = ["linear-gradient(135deg,#FFB98A,#FF7A59)", "linear-gradient(135deg,#C8B8FF,#8F78F5)", "linear-gradient(135deg,#B8F07A,#58C26B)",
        "linear-gradient(135deg,#FFE27A,#F5B83D)", "linear-gradient(135deg,#9EDCFF,#4B9BE8)", "linear-gradient(135deg,#FFC2D8,#EE6C9A)"]
NAV = "<nav><h1>queue<b>less</b></h1><a class='on'>Menu</a><a>My orders</a><a>Wallet</a><a>Help</a></nav>"
ITEMS = [("Masala dosa", "Ready in ~6 min", "₹60"), ("Veg thali", "Ready in ~9 min", "₹90"), ("Paneer wrap", "Ready in ~5 min", "₹75"),
         ("Cold coffee", "Ready in ~3 min", "₹45"), ("Idli plate", "Ready in ~4 min", "₹40"), ("Fruit bowl", "Ready in ~2 min", "₹50")]


def menu():
    cards = "".join(f"<div class='card'><div class='pic' style='background:{PICS[i]}'></div><h3>{n}</h3><p>{t}</p>"
                    f"<div class='row'><span class='price'>{p}</span><span class='btn'>Add</span></div></div>" for i, (n, t, p) in enumerate(ITEMS))
    return (f"{NAV}<main><div class='top'><h2>Good afternoon — what's for lunch?</h2><span class='pill'>Main canteen · open</span></div>"
            "<div class='chips'><span class='chip on'>All</span><span class='chip'>Meals</span><span class='chip'>Snacks</span><span class='chip'>Drinks</span></div>"
            f"<div class='grid'>{cards}</div></main>")


def checkout():
    return (f"{NAV}<main><div class='top'><h2>Your order</h2><span class='pill'>Pick-up slot: 1:10 pm</span></div>"
            "<div style='display:grid;grid-template-columns:1.4fr 1fr;gap:22px'>"
            "<div class='card' style='padding:22px'>"
            + "".join(f"<div class='row' style='padding:12px 0;border-bottom:1px solid #EEE'><span style='font-size:18px'>{n} × 1</span><span class='price'>{p}</span></div>"
                      for n, _t, p in ITEMS[:3])
            + "<div class='row' style='margin-top:18px'><span style='font-size:20px;font-weight:700'>Total</span><span class='price' style='font-size:24px'>₹225</span></div></div>"
            "<div class='card' style='padding:22px;display:flex;flex-direction:column;gap:14px'><h3>Choose a pick-up slot</h3>"
            + "".join(f"<span class='chip{' on' if s == '1:10 pm' else ''}' style='font-size:16px;padding:12px 16px'>{s}</span>" for s in ("1:00 pm", "1:10 pm", "1:20 pm", "1:30 pm"))
            + "<span class='btn' style='text-align:center;padding:16px;font-size:18px;background:#9BE15D;color:#16181F'>Pay with UPI · ₹225</span></div></div></main>")


def ready():
    return (f"{NAV}<main style='align-items:center;justify-content:center;text-align:center'>"
            "<div style='width:130px;height:130px;border-radius:50%;background:#9BE15D;display:grid;place-items:center;font-size:66px;font-weight:700'>✓</div>"
            "<h2 style='font-size:44px;letter-spacing:-.03em;margin-top:10px'>Order #A-214 is ready</h2>"
            "<p style='font-size:20px;color:#686B79'>Show this code at counter 2 · skip the queue</p>"
            "<div style='font-size:64px;font-weight:700;letter-spacing:.2em;background:#fff;border-radius:18px;padding:18px 40px;box-shadow:0 10px 24px -16px rgba(0,0,0,.35)'>4 7 1 9</div></main>")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    exe = os.environ.get("CHROMIUM_EXECUTABLE")
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=exe) if exe else pw.chromium.launch()
        p = b.new_page(viewport={"width": 1280, "height": 800})
        for name, body in (("menu", menu()), ("checkout", checkout()), ("ready", ready())):
            tmp = OUT / f".{name}.html"  # a file page (not set_content) so the bundled local fonts load
            tmp.write_text(f"<!doctype html><meta charset=utf-8><style>{CSS}</style><body>{body}</body>", encoding="utf-8")
            p.goto(tmp.as_uri())
            p.evaluate("document.fonts.ready")
            tmp.unlink()
            p.screenshot(path=str(OUT / f"{name}.png"))
        b.close()
    print("wrote", ", ".join(str(x.relative_to(ROOT)) for x in sorted(OUT.glob("*.png"))))


if __name__ == "__main__":
    main()
