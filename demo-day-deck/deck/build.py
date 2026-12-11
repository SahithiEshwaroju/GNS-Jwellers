"""Turn validated content into per-slide template data (+ the text each page must contain)."""
from __future__ import annotations

from types import SimpleNamespace as NS
from urllib.parse import urlparse

import segno

from .content import Field, Resolver
from .spec import HEADER, LOCKED, PAGES, page_tag

COLORS = ["c1", "c2", "c3"]


def _ns(**kw):
    return NS(**kw)


def build_slides(r: Resolver) -> tuple[list, dict[int, list[str]]]:
    slides = []
    expect: dict[int, list[str]] = {}

    for n, (key, section, title, tone) in enumerate(PAGES, 1):
        label = f"{n:02d} {section}"
        s = _ns(num=n, key=key, tone=tone, title=title, tag=page_tag(n), label=label,
                template=f"slide_{n:02d}_{key}.html", f=_ns(), img=_ns(), cards=[])
        exp = [HEADER, page_tag(n), title, *LOCKED[key]]

        if key == "start":
            s.f = _ns(product_name=r.f("start.product_name"), tagline=r.f("start.tagline"),
                      fellow_names=r.f("start.fellow_names"), team_name=r.f("start.team_name"))
        elif key == "product":
            name = r.get("start.product_name")
            s.f = _ns(user=r.f("product.user"), task=r.f("product.task"),
                      product=r.f("product.product", default=name), screenshot=Field("", "[Product screenshot]"),
                      big_win=r.f("product.big_win"))
            s.img.screenshot = r.image("product.screenshot", label)
            if not s.img.screenshot:
                r.expected_placeholders.setdefault("product", []).append("[Product screenshot]")
            # sentence frame: the locked words and every slot must all be present
            exp += ["We help", "do", "with", s.f.user.text, s.f.task.text, s.f.product.text]
        elif key == "problem":
            s.f = _ns(surprise=r.f("problem.surprise"))
            s.cards = [
                _ns(label="WHO?", num="01", lines=[r.f("problem.who")], color="c2"),
                _ns(label="WHAT HURTS?", num="02", lines=[r.f("problem.what_hurts")], color="c3"),
                _ns(label="PROOF", num="03", lines=[r.f("problem.proof")], color="c1"),
            ]
        elif key == "audience":
            s.f = _ns(first_audience=r.f("audience.first_audience"), not_yet=r.f("audience.not_yet"))
            s.cards = [
                _ns(label="THE USER", lines=[r.f("audience.user.who"), r.f("audience.user.need")], color="c1"),
                _ns(label="THE DECISION-MAKER", lines=[r.f("audience.decision_maker.who"), r.f("audience.decision_maker.why")], color="c2"),
                _ns(label="THE MOMENT", lines=[r.f("audience.moment.when"), r.f("audience.moment.success")], color="c3"),
            ]
        elif key == "decide":
            s.f = _ns(trade_off=r.f("decide.trade_off"), evidence=r.f("decide.evidence"))
            s.cards = [
                _ns(label="OPTION A", lines=[r.f("decide.option_a.idea"), r.f("decide.option_a.why_not")], color="neutral", cls="option"),
                _ns(label="OPTION B", lines=[r.f("decide.option_b.idea"), r.f("decide.option_b.why_not")], color="neutral", cls="option"),
                _ns(label="OUR PICK ✓", lines=[r.f("decide.pick.idea"), r.f("decide.pick.why_wins")], color="c1", cls="winner"),
            ]
        elif key == "scope":
            s.f = _ns(not_in_v1=r.f("scope.not_in_v1"))
            s.rows = [_ns(need=r.row(i, "need"), feature=r.row(i, "feature"), why=r.row(i, "why"), color=COLORS[i % 3])
                      for i in range(len(r.d["scope"]["rows"]))]
        elif key == "design":
            s.f = _ns(design_detail=r.f("design.design_detail"), feedback=r.f("design.feedback"))
            s.steps = []
            for i, (k, lbl) in enumerate((("start", "START"), ("do", "DO"), ("done", "DONE"))):
                uri = r.image(f"design.{k}.image", label)
                s.steps.append(_ns(num=f"{i + 1:02d}", label=lbl, uri=uri, caption=r.f(f"design.{k}.caption"),
                                   color=COLORS[i]))
            exp += ["We changed", "after", s.f.design_detail.text, s.f.feedback.text]
        elif key == "build":
            s.f = _ns(release_status=r.f("build.release_status"))
            s.cards = [
                _ns(label="BUILD", lines=[r.f("build.build.tools"), r.f("build.build.who")], color="c2"),
                _ns(label="TEST", lines=[r.f("build.test.who_what"), r.f("build.test.bug")], color="c3"),
                _ns(label="FIX", lines=[r.f("build.fix.changed"), r.f("build.fix.retest")], color="c1"),
            ]
        elif key == "demo":
            s.f = _ns(goal=r.f("demo.goal"), image=Field("", "[Insert product screen or demo link]"))
            s.img.demo = r.image("demo.image", label)
            link = r.get("demo.link")
            s.link = link or None
            if link:
                u = urlparse(link)
                if u.scheme not in ("http", "https") or not u.netloc:
                    r.warnings.append(f"{label}: demo.link '{link}' does not look like a web address (http/https)")
                s.link_label = (u.netloc + u.path.rstrip("/")) if u.netloc else link
                s.qr = segno.make(link, error="m").svg_inline(scale=6, border=1, dark="#15161D", light="#FFFFFF")
                exp.append(s.link_label)
            if not s.img.demo and not link:
                r.expected_placeholders.setdefault("demo", []).append("[Insert product screen or demo link]")
        elif key == "reflect":
            s.f = _ns(start_again=r.f("reflect.start_again"))
            s.cards = [
                _ns(label="WE CHANGED OUR MIND", lines=[r.f("reflect.changed_mind")], color="c2"),
                _ns(label="WE LEVELLED UP", lines=[r.f("reflect.levelled_up")], color="c1"),
                _ns(label="WE BUILT AS A TEAM", lines=[r.f("reflect.team")], color="c3"),
            ]
        elif key == "next":
            s.f = _ns(contact=r.f("next.contact"))
            s.cards = [
                _ns(label="VALIDATE", num="01", lines=[r.f("next.validate")], color="c1"),
                _ns(label="IMPROVE", num="02", lines=[r.f("next.improve")], color="c2"),
                _ns(label="GROW", num="03", lines=[r.f("next.grow")], color="c3"),
            ]

        for c in s.cards:
            c.fitlabel = f"{label} · {c.label}"
            c.cls = getattr(c, "cls", "")
            c.num = getattr(c, "num", None)
        slides.append(s)
        expect[n] = exp

    # placeholders for empty fields must show up verbatim on their page
    key_to_page = {k: i for i, (k, *_r) in enumerate(PAGES, 1)}
    for key, phs in r.expected_placeholders.items():
        expect[key_to_page[key]].extend(phs)
    return slides, expect
