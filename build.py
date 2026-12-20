#!/usr/bin/env python3
"""Build Money Compass (static site for GitHub Pages).
Run from the repo root:  python3 build.py
Reads site.json and lessons.json and writes every .html page, sitemap.xml, robots.txt and feed.xml (RSS).
To add a lesson: add an entry to lessons.json (newest date wins on the homepage) and run again.
"""
import json, os, html, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
site = json.load(open("site.json", encoding="utf-8"))
lessons = json.load(open("lessons.json", encoding="utf-8"))
SITE = site["url"].rstrip("/")
NAME = site["name"]
e = lambda s: html.escape(str(s or ""), quote=True)

LEVELS = [
    (1, "Money basics", "budgeting, needs vs. wants, inflation", "lv1"),
    (2, "Saving & emergency funds", "goals, habits, compound interest", "lv2"),
    (3, "Credit, loans & debt", "interest, credit scores", "lv3"),
    (4, "Investing for beginners", "stocks, funds, risk", "lv4"),
]
CAL_ICON = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#17302C" stroke-width="2" stroke-linecap="round" aria-hidden="true"><rect x="5" y="3" width="14" height="18" rx="2"/><line x1="8" y1="7" x2="16" y2="7"/><line x1="8" y1="12" x2="9" y2="12"/><line x1="12" y1="12" x2="13" y2="12"/><line x1="15.5" y1="12" x2="16" y2="12"/><line x1="8" y1="16" x2="9" y2="16"/><line x1="12" y1="16" x2="13" y2="16"/><line x1="15.5" y1="16" x2="16" y2="16"/></svg>'
MARK = '<span class="mark"><svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="#FFC845" stroke-width="2"/><path d="M12 5 L15 12 L12 19 L9 12 Z" fill="#FFFFFF"/></svg></span>'
_S = 'width="54" height="54" viewBox="0 0 24 24" fill="none" stroke="#0E4D45" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"'
ICONS = {
    "Money basics": f'<svg {_S}><path d="M21 12a9 9 0 1 1-9-9v9z"/><path d="M13.5 2.6A9 9 0 0 1 21.4 10.5H13.5z"/></svg>',
    "The economy": f'<svg {_S}><path d="M3 6h2l2.2 10.2a1 1 0 0 0 1 .8h8.9a1 1 0 0 0 1-.8L20 9H6.2"/><circle cx="9" cy="20" r="1.2"/><circle cx="17" cy="20" r="1.2"/></svg>',
    "Saving": f'<svg {_S}><ellipse cx="12" cy="6" rx="7" ry="3"/><path d="M5 6v6c0 1.7 3.1 3 7 3s7-1.3 7-3V6"/><path d="M5 12v6c0 1.7 3.1 3 7 3s7-1.3 7-3v-6"/></svg>',
    "Investing": f'<svg {_S}><polyline points="3 17 9 11 13 15 21 7"/><polyline points="15 7 21 7 21 13"/></svg>',
    "Credit & debt": f'<svg {_S}><rect x="2.5" y="5" width="19" height="14" rx="2.5"/><line x1="2.5" y1="10" x2="21.5" y2="10"/><line x1="6" y1="15" x2="10" y2="15"/></svg>',
}
TOOLS = [
    ("budget", "Budget planner", "Split your take-home pay with the 50/30/20 rule."),
    ("emergency", "Emergency fund", "Find your target and how long it will take."),
    ("goal", "Savings goal", "How much to save each month to reach a goal."),
    ("loan", "Loan & interest", "Monthly payment and the real cost of a loan."),
    ("growth", "Compound growth", "Watch regular savings grow over the years."),
]


def lesson_sort_key(l):
    return (l["level"], l["order"])


path_order = sorted(lessons, key=lesson_sort_key)
newest = sorted(lessons, key=lambda l: (l["date"], -l["level"], -l["order"]), reverse=True)


def page(title, desc, body, *, depth=0, cur="", canonical="", jsonld=None, ogtype="website", image=""):
    R = "../" * depth
    nav = [("index.html", "Home"), ("lessons.html", "Lessons"), ("calculators.html", "Calculators"), ("about.html", "About")]
    navh = "".join(f'<a href="{R}{h}"{" class=\"on\" aria-current=\"page\"" if h == cur else ""}>{t}</a>' for h, t in nav)
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    full_title = title if title.startswith(NAME) else f"{title} · {NAME}"
    adsense = site.get("adsense_client", "")
    ads = f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={e(adsense)}" crossorigin="anonymous"></script>' if adsense else ""
    og_img = (f'<meta property="og:image" content="{SITE}/{e(image)}">\n<meta name="twitter:card" content="summary_large_image">') if image else '<meta name="twitter:card" content="summary">'
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}/{canonical}">
<meta property="og:type" content="{ogtype}">
<meta property="og:site_name" content="{e(NAME)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}/{canonical}">
{og_img}
<meta name="theme-color" content="#0E4D45">
<link rel="icon" href="{R}favicon.svg" type="image/svg+xml">
<link rel="alternate" type="application/rss+xml" title="{e(NAME)}" href="{SITE}/feed.xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{R}assets/style.css">
{ld}{ads}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="wrap">
<header class="top">
<a class="brand" href="{R}index.html">{MARK}<span>{e(NAME)}</span></a>
<nav class="nav" aria-label="Main">{navh}</nav>
<a class="btn btn-sun btn-sm" href="{R}lessons.html">Start learning free</a>
</header>
</div>
<main id="main">
{body}
</main>
<footer class="foot">
<div class="wrap">
<p>{e(NAME)} is for education only and is not financial, investment, tax or legal advice. Check with a qualified professional before making important money decisions.</p>
<nav aria-label="Footer"><a href="{R}about.html">About</a><a href="{R}contact.html">Contact</a><a href="{R}privacy.html">Privacy</a><a href="{R}terms.html">Terms &amp; disclaimer</a></nav>
</div>
</footer>
<script src="{R}assets/app.js" defer></script>
</body>
</html>
"""


def quiz_html(q, light=False, label="Quick check"):
    opts = "".join(f'<button type="button" data-opt="{i}">{e(o)}</button>' for i, o in enumerate(q["options"]))
    return f'''<div class="quiz{" light" if light else ""}" data-quiz data-answer="{q["answer"]}">
<p class="k">{e(label)}</p><h3>{e(q["q"])}</h3>
<div class="opts">{opts}</div>
<p class="why" hidden><b>Answer:</b> {e(q["options"][q["answer"]])}. {e(q["why"])}</p>
</div>'''


def lcard(l, R=""):
    return f'''<a class="lcard" href="{R}lessons/{l["slug"]}.html">
<div class="art" style="background:{e(l["tint"])}"><span>Level {l["level"]}</span>{ICONS.get(l["category"], "")}</div>
<div class="tx"><small>{e(l["type"])} · {l["read"]} min</small><h3>{e(l["title"])}</h3></div>
</a>'''


def path_html(R=""):
    out = []
    for n, title, meta, cls in LEVELS:
        items = [l for l in path_order if l["level"] == n]
        count = f"{len(items)} lesson{'s' if len(items) != 1 else ''}" if items else "coming soon"
        href = f'{R}lessons.html#level-{n}'
        out.append(f'<a class="step {cls}" href="{href}"><span class="n">{n}</span><span><b>{e(title)}</b><small>{count} · {e(meta)}</small></span></a>')
    return '<div class="path">' + "".join(out) + "</div>"


def tools_html(R=""):
    return '<div class="grid tools">' + "".join(
        f'<a class="tool" href="{R}calculators.html#{k}"><span class="ico">{CAL_ICON}</span><h3>{e(t)}</h3><p>{e(d)}</p></a>' for k, t, d in TOOLS) + "</div>"


def write(path, text):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def signup_html(where=""):
    """Newsletter box: the form posts to the Make webhook in site.json; Make stores the email and sends the daily lessons email."""
    hook = site.get("newsletter_webhook", "")
    if not hook:
        return ""
    return f'''<section class="signup" aria-label="Free daily money lessons by email">
<div><h2>Get each day's new lessons by email</h2><p>One short email every evening with the day's new Money Compass lessons. Free, no spam, unsubscribe in one click.</p></div>
<form data-signup data-hook="{e(hook)}" data-where="{e(where)}">
<input type="email" name="email" required placeholder="Your email address" aria-label="Your email address" autocomplete="email">
<input type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true" class="hp">
<button class="btn btn-sun" type="submit">Subscribe free</button>
<label class="ok-note"><input type="checkbox" required> I agree to receive Money Compass emails. See our <a href="/privacy.html">privacy policy</a>.</label>
<p class="ok" role="status" hidden>Thanks! Check your inbox for a welcome email. 🎉</p>
</form>
</section>'''


# ---------- homepage ----------
def build_home():
    week_quiz = {"q": "If prices rise 5% and your savings earn 2%, is your money growing or shrinking?",
                 "options": ["Growing", "Shrinking", "Staying the same"], "answer": 1,
                 "why": "Your savings grow 2%, but prices grow 5%, so you can buy roughly 3% less than before."}
    body = f'''<div class="wrap">
<section class="hero">
<div>
<span class="pill">Finance class for real life</span>
<h1>Learn money skills, one small lesson at a time.</h1>
<p class="lead">Short lessons, quick quizzes and free calculators that take you from budgeting basics to understanding interest, credit and the economy.</p>
<div class="row"><a class="btn btn-teal" href="lessons/{path_order[0]["slug"]}.html">Take lesson 1</a><a class="btn btn-ghost" href="lessons.html">See the learning path</a></div>
</div>
<div class="card"><p style="margin:0 0 16px;font-size:14px;font-weight:700;color:#0A7A6A">Your learning path</p>{path_html()}</div>
</section>
</div>
<section class="band"><div class="wrap">
<h2>Free money calculators</h2>
<p class="sub">Try the numbers yourself. No sign-up needed.</p>
{tools_html()}
</div></section>
<div class="wrap">
<div class="ad-slot" data-slot="home-top"></div>
<section class="sec split">
<div class="main">
<h2 style="margin-bottom:20px">New lessons</h2>
<div class="grid">{"".join(lcard(l) for l in newest[:6])}</div>
</div>
<aside>
{quiz_html(week_quiz, label="Quiz of the week")}
<div class="ad-slot" data-slot="home-side"></div>
</aside>
</section>
{signup_html("home")}
</div>'''
    ld = {"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": SITE + "/", "description": site["description"]}
    write("index.html", page(f"{NAME}: free money lessons and calculators", site["description"], body, cur="index.html", canonical="", jsonld=ld))


# ---------- lessons index ----------
def build_lessons_index():
    blocks = []
    for n, title, meta, cls in LEVELS:
        items = [l for l in path_order if l["level"] == n]
        inner = '<div class="grid">' + "".join(lcard(l) for l in items) + "</div>" if items else '<p class="sub">New lessons for this level are on the way.</p>'
        blocks.append(f'<section id="level-{n}" style="margin:34px 0;scroll-margin-top:20px"><h2 style="font-size:26px">Level {n}: {e(title)}</h2><p class="sub">{e(meta.capitalize())}</p>{inner}</section>')
    body = f'''<div class="wrap" style="padding-bottom:40px">
<section style="padding:20px 0 0"><span class="pill">The learning path</span>
<h1 style="font-size:clamp(32px,4vw,46px);font-weight:800;margin:14px 0 8px">All lessons</h1>
<p class="lead" style="margin-bottom:0">Start at Level 1 and work your way up, or jump to the topic you need today.</p></section>
{"".join(blocks)}
</div>'''
    write("lessons.html", page("All lessons", "Every Money Compass lesson, from budgeting basics to credit and investing, in a step-by-step learning path.", body, cur="lessons.html", canonical="lessons.html"))


# ---------- lesson pages ----------
def block_html(b):
    if "p" in b: return f'<p>{b["p"]}</p>'
    if "h" in b: return f'<h2>{e(b["h"])}</h2>'
    if "ul" in b: return "<ul>" + "".join(f"<li>{x}</li>" for x in b["ul"]) + "</ul>"
    if "ol" in b: return "<ol>" + "".join(f"<li>{x}</li>" for x in b["ol"]) + "</ol>"
    if "tip" in b: return f'<div class="tip">{b["tip"]}</div>'
    if "ex" in b:
        rows = "".join(f"<tr><td>{e(a)}</td><td>{e(c)}</td></tr>" for a, c in b["ex"]["rows"])
        return f'<div class="ex"><p style="margin:0 0 8px;font-weight:700;color:#0E4D45">{e(b["ex"]["title"])}</p><table><tbody>{rows}</tbody></table></div>'
    return ""


def build_lesson_pages():
    for i, l in enumerate(path_order):
        prev_l = path_order[i - 1] if i > 0 else None
        next_l = path_order[i + 1] if i + 1 < len(path_order) else None
        keys = "".join(f"<li>{e(k)}</li>" for k in l["keys"])
        body_html = "".join(block_html(b) for b in l["body"])
        # put one ad slot roughly in the middle of the article
        mid = len(l["body"]) // 2
        body_html = "".join(block_html(b) for b in l["body"][:mid]) + '<div class="ad-slot" data-slot="in-article"></div>' + "".join(block_html(b) for b in l["body"][mid:])
        srcs = "".join(f'<li><a href="{e(u)}" rel="noopener" target="_blank">{e(t)}</a></li>' for t, u in l["sources"])
        nav = '<div class="next">'
        nav += f'<a class="btn btn-ghost" href="{prev_l["slug"]}.html">← {e(prev_l["title"][:48])}{"…" if len(prev_l["title"]) > 48 else ""}</a>' if prev_l else "<span></span>"
        nav += f'<a class="btn btn-teal" href="{next_l["slug"]}.html">Next lesson →</a>' if next_l else '<a class="btn btn-teal" href="../lessons.html">All lessons</a>'
        nav += "</div>"
        level_name = next(t for n, t, m, c in LEVELS if n == l["level"])
        siblings = "".join(f'<a href="{s["slug"]}.html"{" class=\"on\"" if s is l else ""}>{e(s["title"])}</a>' for s in path_order if s["level"] == l["level"])
        date_txt = datetime.date.fromisoformat(l["date"]).strftime("%B %-d, %Y")
        body = f'''<div class="wrap">
<p class="crumbs"><a href="../index.html">Home</a> › <a href="../lessons.html#level-{l["level"]}">Level {l["level"]}: {e(level_name)}</a></p>
<section class="split" style="padding:14px 0 48px">
<article class="main article">
<span class="pill">{e(l["category"])}</span>
<h1>{e(l["title"])}</h1>
<div class="meta"><span>{e(l["type"])} · {l["read"]} min read</span><span>Updated {date_txt}</span><span>By the {e(NAME)} team</span></div>
<div class="keys"><b>Key takeaways</b><ul>{keys}</ul></div>
{body_html}
{quiz_html(l["quiz"], light=True)}
<p style="margin-top:22px"><a class="btn btn-sun" href="../{l["tool"]["href"]}">{e(l["tool"]["label"])}</a></p>
<div class="sources"><b>Sources</b><ul>{srcs}</ul>
<p>This lesson is general education, not personal financial advice. Rules, products and figures differ by country.</p></div>
{signup_html("lesson:" + l["slug"])}
{nav}
</article>
<aside>
<div class="side"><h3>Level {l["level"]}: {e(level_name)}</h3>{siblings}</div>
<div class="ad-slot" data-slot="lesson-side"></div>
</aside>
</section>
</div>'''
        ld = {"@context": "https://schema.org", "@type": "Article", "headline": l["title"], "description": l["description"],
              "datePublished": l["date"], "dateModified": l["date"],
              "author": {"@type": "Organization", "name": NAME}, "publisher": {"@type": "Organization", "name": NAME},
              "mainEntityOfPage": f"{SITE}/lessons/{l['slug']}.html"}
        if l.get("pin"): ld["image"] = f"{SITE}/{l['pin']}"
        write(f"lessons/{l['slug']}.html", page(l["title"], l["description"], body, depth=1, cur="lessons.html",
                                                canonical=f"lessons/{l['slug']}.html", jsonld=ld, ogtype="article", image=l.get("pin", "")))


# ---------- calculators ----------
def field(id_, label, value, step="any", suffix=""):
    return f'<label for="{id_}">{e(label)}{(" " + e(suffix)) if suffix else ""}<input id="{id_}" type="number" inputmode="decimal" min="0" step="{step}" value="{value}"></label>'


def outbox(id_, label):
    return f'<div><small>{e(label)}</small><b id="{id_}" aria-live="polite">—</b></div>'


def build_calculators():
    cur = '<label class="cur">Currency <select data-currency aria-label="Currency"><option value="$">$</option><option value="€">€</option><option value="£">£</option><option value="MAD">MAD</option></select></label>'
    calcs = [
        ("budget", "Budget planner (50/30/20)", "Type your monthly take-home pay to see your three targets.",
         field("b-income", "Monthly take-home pay", 2000),
         outbox("b-needs", "Needs · 50%") + outbox("b-wants", "Wants · 30%") + outbox("b-save", "Savings & debt · 20%"),
         'Learn more: <a href="lessons/50-30-20-budget-rule-explained.html">the 50/30/20 budget, explained</a>.'),
        ("emergency", "Emergency fund planner", "Find your target and how long it will take to get there.",
         field("e-monthly", "Essential costs per month", 1200) + field("e-months", "Months to cover", 3, "1") + field("e-have", "Saved so far", 0) + field("e-per", "You can save per month", 150),
         outbox("e-target", "Your target") + outbox("e-gap", "Still to save") + outbox("e-time", "Time to reach it"),
         'Learn more: <a href="lessons/how-big-should-your-emergency-fund-be.html">how big should your emergency fund be?</a>'),
        ("goal", "Savings goal", "How much to put aside each month to reach a goal by a date.",
         field("g-goal", "Goal amount", 5000) + field("g-have", "Saved so far", 500) + field("g-months", "Months until you need it", 24, "1") + field("g-rate", "Yearly interest rate", 2, "any", "(%)"),
         outbox("g-pay", "Save each month") + outbox("g-total", "You will put in"),
         "Assumes interest is added monthly and deposits are made at the end of each month."),
        ("loan", "Loan & interest", "See your monthly payment and the total cost of borrowing.",
         field("l-amount", "Loan amount", 10000) + field("l-rate", "Yearly interest rate", 9, "any", "(%)") + field("l-years", "Length of the loan", 4, "any", "(years)"),
         outbox("l-pay", "Monthly payment") + outbox("l-total", "Total you pay") + outbox("l-int", "Total interest"),
         "For a standard loan with fixed monthly payments and a fixed rate. Real offers may add fees; always compare the total cost."),
        ("growth", "Compound growth", "See how a starting amount and regular savings can grow.",
         field("c-start", "Starting amount", 1000) + field("c-monthly", "Added each month", 100) + field("c-rate", "Yearly return", 5, "any", "(%)") + field("c-years", "Years", 10, "1"),
         outbox("c-end", "Final balance") + outbox("c-paid", "You put in") + outbox("c-int", "Growth from interest") +
         '<div style="grid-column:1/-1;background:none;padding:0"><div class="bar" id="c-bar" aria-hidden="true"><span style="background:#0E4D45;width:50%"></span><span style="background:#FFC845;width:50%"></span></div><p class="note" style="margin-top:8px">Dark: money you put in · Yellow: growth from interest</p></div>',
         'A constant return is a simplification: real investment returns go up and down and are never guaranteed. Learn more: <a href="lessons/how-compound-interest-works.html">how compound interest works</a>.'),
    ]
    secs = []
    for k, title, sub, fields, outs, note in calcs:
        letter = {"budget": "b", "emergency": "e", "goal": "g", "loan": "l", "growth": "c"}[k]
        secs.append(f'''<section class="calc" id="{k}">
<h2>{e(title)}</h2><p class="sub" style="margin-bottom:0">{e(sub)}</p>
<form id="{letter}-form" novalidate><div class="fields">{fields}</div></form>
<div class="out">{outs}</div>
<p class="note">{note}</p>
</section>''')
    body = f'''<div class="wrap" style="padding-bottom:48px">
<section style="padding:20px 0 24px;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-end;gap:16px">
<div><span class="pill">Free tools</span><h1 style="font-size:clamp(32px,4vw,46px);font-weight:800;margin:14px 0 8px">Money calculators</h1>
<p class="lead" style="margin:0">Change any number and the results update instantly. Nothing you type leaves your device.</p></div>
{cur}
</section>
<div style="display:flex;flex-direction:column;gap:22px">{secs[0]}{secs[1]}<div class="ad-slot" data-slot="calc-mid"></div>{secs[2]}{secs[3]}{secs[4]}</div>
<p class="note" style="margin-top:22px">Results are estimates for learning purposes, rounded to whole numbers. They are not financial advice.</p>
</div>'''
    write("calculators.html", page("Free money calculators", "Free budget, emergency fund, savings goal, loan and compound interest calculators. Simple, private and instant.",
                                   body, cur="calculators.html", canonical="calculators.html"))


# ---------- simple pages ----------
def simple(slug, title, desc, inner, cur=""):
    body = f'<div class="wrap"><article class="page"><h1>{e(title)}</h1>{inner}</article></div>'
    write(f"{slug}.html", page(title, desc, body, cur=cur, canonical=f"{slug}.html"))


def build_pages():
    contact = site.get("contact_email", "")
    mail = f'<a href="mailto:{e(contact)}">{e(contact)}</a>' if contact else "<i>our contact email will be published here shortly</i>"
    today = site.get("policy_date", "December 10, 2026")
    simple("about", "About Money Compass", f"{NAME} teaches everyday money skills with short lessons, quizzes and free calculators.", f'''
<p>{NAME} is a free place to learn money skills for real life. We explain budgeting, saving, interest, credit and the economy in plain language, one small lesson at a time, so that anyone can understand them, whatever their background.</p>
<h2>How we write our lessons</h2>
<ul><li>Every lesson is written for beginners and avoids jargon, or explains it when it is needed.</li>
<li>We base our explanations on trusted public sources, such as government consumer agencies and international organisations, and we list those sources at the end of each lesson.</li>
<li>We update lessons when rules or facts change, and show the date of the last update.</li>
<li>Our calculators run entirely in your browser and show simple, transparent formulas.</li></ul>
<h2>What we are not</h2>
<p>{NAME} is an educational website. We do not sell financial products, we do not know your personal situation, and nothing on this site is personal financial, investment, tax or legal advice. For decisions about your own money, speak to a qualified professional.</p>
<h2>Contact</h2><p>Questions, corrections or ideas for a lesson? Write to us: {mail}.</p>''', cur="about.html")
    simple("contact", "Contact us", f"How to contact {NAME}.", f'''
<p>We read every message. Write to us if you spot a mistake, have a question about a lesson, or want to suggest a topic.</p>
<p><b>Email:</b> {mail}</p>
<p>We cannot give personal financial advice by email, but we are happy to point you to the right lesson or public resource.</p>''')
    simple("privacy", "Privacy policy", f"How {NAME} handles your information.", f'''
<p><i>Last updated: {today}</i></p>
<p>This policy explains what information is collected when you visit {NAME} ({SITE}).</p>
<h2>Information we collect</h2>
<p>We do not ask you to create an account. We collect your email address only if you email us or subscribe to our lessons email. Numbers you type into our calculators stay in your browser and are never sent to us. Your currency choice may be saved in your browser's local storage so the calculators remember it.</p>
<h2>Lessons email</h2>
<p>If you subscribe, we store your email address, the date you subscribed and the page you subscribed from in a private Google Sheet. The signup is processed by Make (make.com), and the emails are sent through Google's Gmail service. We use your address only to send you our lessons email and a welcome message; we never sell or share it. Every email has a one-click unsubscribe link, and you can also ask us at any time to delete your address.</p>
<h2>Hosting</h2>
<p>This website is hosted on GitHub Pages. GitHub may collect technical information such as your IP address for security and to keep the service running. See the GitHub Privacy Statement for details.</p>
<h2>Fonts</h2>
<p>We load fonts from Google Fonts, which means your browser connects to Google's servers. See Google's Privacy Policy for details.</p>
<h2>Advertising and cookies</h2>
<p>We may show ads served by Google AdSense to keep this site free. Third-party vendors, including Google, use cookies to serve ads based on a user's prior visits to this website or other websites. Google's use of advertising cookies enables it and its partners to serve ads to users based on their visit to this site and/or other sites on the Internet. You may opt out of personalised advertising by visiting Google's Ads Settings (adssettings.google.com). Where required by law, for example in the European Economic Area and the UK, we will ask for your consent before personalised ads or non-essential cookies are used.</p>
<h2>Children</h2>
<p>This site is intended for a general adult audience and is not directed at children under 13.</p>
<h2>Changes and contact</h2>
<p>We may update this policy and will change the date above when we do. Questions: {mail}.</p>''')
    simple("terms", "Terms of use and disclaimer", f"Terms of use and financial disclaimer for {NAME}.", f'''
<p><i>Last updated: {today}</i></p>
<h2>Educational content only</h2>
<p>All content on {NAME}, including lessons, quizzes and calculators, is provided for general educational purposes only. It is not financial, investment, tax, legal or other professional advice, and it does not take into account your personal situation. Before making financial decisions, consider speaking with a qualified, licensed professional in your country.</p>
<h2>No guarantees</h2>
<p>We work to keep our content accurate and up to date, but we make no guarantee that it is complete, current or free of errors. Rules, products, interest rates and figures differ between countries and change over time. Calculator results are estimates based on the numbers you enter and simplified assumptions.</p>
<h2>Investing involves risk</h2>
<p>The value of investments can go down as well as up, and you may get back less than you put in. Past performance does not guarantee future results.</p>
<h2>Links to other websites</h2>
<p>We link to outside sources so you can check our information. We are not responsible for the content of those websites.</p>
<h2>Use of this site</h2>
<p>You may read and share links to our pages for personal, non-commercial use. Please do not copy our content in full without permission.</p>
<h2>Contact</h2><p>{mail}</p>''')
    write("404.html", abs_links(page("Page not found", "This page could not be found.", '''<div class="wrap"><article class="page" style="text-align:center"><h1>We could not find that page</h1>
<p>It may have moved. Try the learning path or the calculators instead.</p>
<div class="row" style="justify-content:center"><a class="btn btn-teal" href="/lessons.html">All lessons</a><a class="btn btn-ghost" href="/calculators.html">Calculators</a></div></article></div>''', canonical="404.html")))


def abs_links(t):
    import re
    return re.sub(r'(href|src)="(?!https?:|/|#|mailto)', r'\1="/', t)


def build_sitemap():
    urls = ["", "lessons.html", "calculators.html", "about.html", "contact.html", "privacy.html", "terms.html"] + [f"lessons/{l['slug']}.html" for l in path_order]
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{SITE}/{u}</loc></url>\n" for u in urls) + "</urlset>\n"
    write("sitemap.xml", xml)
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")


def published_at(l, i=0):
    """When a lesson went live: its "published" ISO time if set, else its date (plus i minutes to keep times distinct)."""
    if l.get("published"):
        t = datetime.datetime.fromisoformat(str(l["published"]).replace("Z", "+00:00"))
        return t if t.tzinfo else t.replace(tzinfo=datetime.timezone.utc)
    return datetime.datetime.fromisoformat(l["date"]).replace(tzinfo=datetime.timezone.utc) + datetime.timedelta(minutes=i)


def build_feed():
    """RSS 2.0 feed of the newest lessons (feed.xml) with each lesson's pin image; Make watches it to post to Pinterest."""
    from email.utils import format_datetime
    x = lambda v: html.escape(str(v or ""), quote=False)
    dated = sorted(((published_at(l, i), l) for i, l in enumerate(lessons)), key=lambda t: t[0], reverse=True)[:30]
    items = []
    for when, l in dated:
        url = f"{SITE}/lessons/{l['slug']}.html"
        img = ""
        if l.get("pin"):
            iu = f"{SITE}/{l['pin']}"
            img = f'<enclosure url="{x(iu)}" length="0" type="image/jpeg"/><media:content url="{x(iu)}" medium="image"/>'
        items.append(f"<item><title>{x(l['title'])}</title><link>{url}</link><guid isPermaLink=\"true\">{url}</guid>"
                     f"<pubDate>{format_datetime(when)}</pubDate><category>{x(l.get('category'))}</category>"
                     f"<description>{x(l.get('description'))}</description>{img}</item>")
    now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/" xmlns:atom="http://www.w3.org/2005/Atom"><channel>'
           f"<title>{x(NAME)}</title><link>{SITE}/</link>"
           f'<atom:link href="{SITE}/feed.xml" rel="self" type="application/rss+xml"/>'
           f"<description>{x(site['description'])}</description><language>en</language>"
           f"<lastBuildDate>{format_datetime(now)}</lastBuildDate>\n" + "\n".join(items) + "\n</channel></rss>\n")
    write("feed.xml", xml)


if __name__ == "__main__":
    build_home(); build_lessons_index(); build_lesson_pages(); build_calculators(); build_pages(); build_sitemap(); build_feed()
    print(f"Built {NAME}: {len(lessons)} lessons, calculators, pages, sitemap for {SITE}")
