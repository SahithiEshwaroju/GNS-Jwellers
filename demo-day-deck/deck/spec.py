"""The fixed Demo Day template: page order, locked wording, placeholders and speaker-note text.

Everything in this file is copied verbatim from the template. Do not "improve" the wording:
generate.py checks the exported PDF against these strings and fails on any mismatch.
"""

HEADER = "BUILD THEORY / GRADUATION DAY"
TOTAL_PAGES = 11

# (content key, section tag, locked title, tone in the default theme)
PAGES = [
    ("start", "START", "We built something.", "dark"),
    ("product", "PRODUCT", "Meet our product.", "light"),
    ("problem", "DISCOVER", "This problem is real.", "light"),
    ("audience", "DISCOVER", "Who is this actually for?", "light"),
    ("decide", "DECIDE", "Why did we pick this idea?", "light"),
    ("scope", "SCOPE", "Small first. Useful first.", "light"),
    ("design", "DESIGN", "Three steps. One happy user.", "light"),
    ("build", "BUILD", "Built it. Broke it. Fixed it.", "light"),
    ("demo", "DEMO", "Enough talking. Watch this.", "dark"),
    ("reflect", "REFLECT", "What building taught us.", "light"),
    ("next", "NEXT", "This is just the beginning.", "dark"),
]


def page_tag(n: int) -> str:
    return f"{n:02d} / {TOTAL_PAGES} • {PAGES[n - 1][1]}"


# Locked text that must appear on each page (besides header, page tag and title, which are added automatically).
LOCKED = {
    "start": ["OUR JOURNEY", "IDEA", "↓", "LIVE PRODUCT"],
    "product": ["THE ONE-LINER", "DROP IN A REAL SCREENSHOT", "The big win:"],
    "problem": ["01 WHO?", "02 WHAT HURTS?", "03 PROOF", "What surprised us:"],
    "audience": ["THE USER", "THE DECISION-MAKER", "THE MOMENT", "Our first audience:", "• Not yet:"],
    "decide": ["OPTION A", "OPTION B", "OUR PICK ✓", "The trade-off:", "• Evidence:"],
    "scope": ["→", "Not in version 1:"],
    "design": ["01 START", "02 DO", "03 DONE"],
    "build": ["BUILD", "TEST", "FIX", "Release status:"],
    "demo": ["LIVE DEMO / BACKUP VIDEO", "2 MINUTES", "1. Meet the user", "2. Do the task", "3. Show the win", "Demo goal:"],
    "reflect": ["WE CHANGED OUR MIND", "WE LEVELLED UP", "WE BUILT AS A TEAM", "If we started again:"],
    "next": ["01 VALIDATE", "02 IMPROVE", "03 GROW", "Questions? Feedback? /"],
}

# Speaker notes: the template's default script and its guidance, verbatim.
NOTES = {
    "start": (
        "SAY IT LIKE THIS: Hi, we are [names]. We built [product] to help [user] do [task].",
        "Template instructions: Replace all bracketed placeholders with your own content. Remove guidance or any empty "
        "placeholders before presenting. Use real evidence, actual screenshots and honest outcomes. Each team has a "
        "10-minute slot; aim for 6 minutes of presentation, 2 minutes of live demo and 2 minutes for panel questions "
        "and feedback. Keep slides concise. Every team member should be able to explain product decisions.",
    ),
    "product": (
        "SAY IT LIKE THIS: Our product helps ... The best part is ...",
        "Explain what the product does in plain language. Do not list every feature.",
    ),
    "problem": (
        "SAY IT LIKE THIS: We noticed ... We spoke to / observed ... That changed our understanding because ...",
        "Use real conversations, observations or credible research. Mention counts only if documented. If you did not "
        "validate a claim, label it as an assumption.",
    ),
    "audience": (
        "SAY IT LIKE THIS: We are starting with ... They need this when ... The person who decides is ...",
        "A user and paying customer can differ. For an internal or non-commercial tool, identify the decision-maker or "
        "adopter instead.",
    ),
    "decide": (
        "SAY IT LIKE THIS: We could have done ... Instead we chose ... because ...",
        "If you did not consider two alternatives, adapt the slide honestly. Alternatives include existing tools and "
        "manual workflows.",
    ),
    "scope": (
        "SAY IT LIKE THIS: Our first version only needs ... We left out ... because ...",
        "Show the smallest useful product, not a wishlist. Add or remove rows as needed. Explain prioritization based "
        "on evidence, impact and feasibility.",
    ),
    "design": (
        "SAY IT LIKE THIS: First the user ... Then ... Finally ... We changed ... after feedback.",
        "Use real wireframes or screenshots. Show one end-to-end flow. If you iterated, show before/after as relevant.",
    ),
    "build": (
        "SAY IT LIKE THIS: We built using ... The hardest part was ... We tested ... and fixed ...",
        "Explain meaningful development decisions, team ownership, and the testing process. Share real bugs, feedback, "
        "fixes and retest outcomes. Mention current deployment status briefly; if not live, explain the blocker "
        "honestly. Do not expose secrets or private user data.",
    ),
    "demo": (
        "SAY IT LIKE THIS: Imagine you are ... Here is how you ... And now you can ...",
        "Aim for 2 minutes. Prepare sample data and a backup recording or screenshots in case connectivity fails. Use "
        "a demo account, not private user data.",
    ),
    "reflect": (
        "SAY IT LIKE THIS: At first we thought ... Now we know ... Each of us contributed ...",
        "Be specific. Discuss how your thinking or execution changed, not just generic lessons.",
    ),
    "next": (
        "SAY IT LIKE THIS: Next we want to test ... improve ... and reach ... Thank you!",
        "End with a clear next step. If the product is intended as a business, mention one adoption or revenue "
        "hypothesis to test; a full financial forecast or fundraising ask is not required. Invite feedback.",
    ),
}

# Placeholder shown for every field that is left empty (path in content.yaml -> bracketed template text).
PLACEHOLDERS = {
    "start.product_name": "[Product name]",
    "start.tagline": "[What it helps people do]",
    "start.fellow_names": "[Fellow names]",
    "start.team_name": "[Team name]",
    "product.user": "[user]",
    "product.task": "[task]",
    "product.product": "[product]",
    "product.screenshot": "[Product screenshot]",
    "product.big_win": "[What gets easier?]",
    "problem.who": "[Who struggles?]",
    "problem.what_hurts": "[What happens today? Why is it hard?]",
    "problem.proof": "[Real quote / research / observation]",
    "problem.surprise": "[What we learned about the root cause]",
    "audience.user.who": "[Who uses it?]",
    "audience.user.need": "[What do they need?]",
    "audience.decision_maker.who": "[Who pays or approves?]",
    "audience.decision_maker.why": "[Why?]",
    "audience.moment.when": "[When do they need it?]",
    "audience.moment.success": "[What is success?]",
    "audience.first_audience": "[Specific group]",
    "audience.not_yet": "[Other group]",
    "decide.option_a.idea": "[Idea]",
    "decide.option_a.why_not": "[Why not?]",
    "decide.option_b.idea": "[Idea]",
    "decide.option_b.why_not": "[Why not?]",
    "decide.pick.idea": "[Chosen idea]",
    "decide.pick.why_wins": "[Why it wins]",
    "decide.trade_off": "[What we gave up]",
    "decide.evidence": "[Why we decided]",
    # scope rows are numbered: see scope_placeholder()
    "scope.not_in_v1": "[What can wait, and why]",
    "design.start.caption": "[Entry screen]",
    "design.do.caption": "[Main action]",
    "design.done.caption": "[Result screen]",
    "design.design_detail": "[design detail]",
    "design.feedback": "[feedback]",
    "build.build.tools": "[Tools + why]",
    "build.build.who": "[Who built what]",
    "build.test.who_what": "[Who tested / what]",
    "build.test.bug": "[Bug or feedback]",
    "build.fix.changed": "[What changed]",
    "build.fix.retest": "[Retest result]",
    "build.release_status": "[Live link / hosting / blocker]",
    "demo.image": "[Insert product screen or demo link]",
    "demo.goal": "[What the user achieves]",
    "reflect.changed_mind": "[Assumption + user insight]",
    "reflect.levelled_up": "[Skill + mistake]",
    "reflect.team": "[Each person’s contribution]",
    "reflect.start_again": "[One thing we would do differently]",
    "next.validate": "[Next user / pilot]",
    "next.improve": "[Next fix + why]",
    "next.grow": "[How we reach users]",
    "next.contact": "[Product link or contact]",
}


def scope_placeholder(field: str, n: int) -> str:
    return {"need": f"[User need {n}]", "feature": f"[Feature {n}]", "why": "[Why it matters]"}[field]


THEMES = {
    "dark": "Neon Grid — remix of the original: ink and paper pages, lime / lavender / peach cards, bold outlines.",
    "light": "Paper Studio — airy off-white pages, cobalt ink, coral and mint accents, soft shadows.",
    "royal": "Royal — deep wine and ivory pages, antique-gold accents, serif headlines (made for jewellery brands).",
}
