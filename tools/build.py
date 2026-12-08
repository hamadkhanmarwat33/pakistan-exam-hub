#!/usr/bin/env python3
"""Pakistan Exam Hub static site generator. Data in ../data, output = site root.
Usage: python3 tools/build.py   (from site/)"""
import json, pathlib, html, re, datetime
ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
BASE = "https://hamadkhanmarwat33.github.io/pakistan-exam-hub/"  # live canonical base (GitHub Pages); switch to pakistanexamhub.pages.dev if Cloudflare Pages is connected (see README)
SITE = "Pakistan Exam Hub"
TAGLINE = "Competitive Exam Preparation"
EMAIL = "hamadkhanmarwat33@gmail.com"

def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))
def load_parts(pattern):
    out = []
    for f in sorted((DATA / "parts").glob(pattern)):
        out += json.loads(f.read_text(encoding="utf-8"))
    return out

subjects = load("subjects.json"); exams = load("examinations.json")
topics = load_parts("topics-*.json"); questions = load_parts("questions-*.json")
notes = load_parts("notes-*.json")
past = load("past-papers.json")["items"]; affairs = load("current-affairs.json")["items"]
notifications = load("notifications.json")["items"]
SUB = {s["slug"]: s for s in subjects}; EXAM = {e["slug"]: e for e in exams}
TOPIC = {t["slug"]: t for t in topics}
q_by_subject = {}; q_by_topic = {}
for q in questions:
    q_by_subject.setdefault(q["subject_slug"], []).append(q)
    q_by_topic.setdefault(q["topic_slug"], []).append(q)
topics_by_subject = {}
for t in topics: topics_by_subject.setdefault(t["subject_slug"], []).append(t)
notes_by_subject = {}
for n in notes: notes_by_subject.setdefault(n["subject_slug"], []).append(n)

def esc(x): return html.escape(str(x), quote=True)
PAGES = []  # (path, title, indexable)

LOGO = ('<svg width="40" height="40" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="12" fill="#ffffff"/>'
 '<path d="M32 18c-5-4-12-5-18-4v30c6-1 13 0 18 4 5-4 12-5 18-4V14c-6-1-13 0-18 4z" fill="#0b2a5b"/>'
 '<path d="M32 18v30" stroke="#ffffff" stroke-width="2.5"/>'
 '<path d="M24 34l5 5 11-12" fill="none" stroke="#2fbf71" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>')

def header(p):
    exam_links = "".join(f'<a href="{p}exams/{s}.html">{esc(EXAM[s]["short_name"])} preparation</a>'
                         for s in ["fpsc","css","pms","ppsc","kppsc","spsc","bpsc"])
    subj_links = "".join(f'<a href="{p}subjects/{s}.html">{esc(SUB[s]["name"])}</a>'
                         for s in ["english-grammar","pakistan-affairs","general-knowledge","islamic-studies","everyday-science","computer-science","mathematics","current-affairs"])
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="site"><div class="wrap header-in">
<a class="logo" href="{p}index.html">{LOGO}<span>Pakistan Exam Hub<small>{TAGLINE}</small></span></a>
<button class="burger" aria-label="Open navigation menu" aria-expanded="false">☰</button>
<nav class="main" aria-label="Main navigation"><ul>
<li><a href="{p}index.html">Home</a></li>
<li class="has-drop"><button aria-haspopup="true" aria-expanded="false">Exams ▾</button><div class="drop">
{exam_links}<a href="{p}exams/index.html"><strong>All examinations →</strong></a></div></li>
<li class="has-drop"><button aria-haspopup="true" aria-expanded="false">Subjects ▾</button><div class="drop">
{subj_links}<a href="{p}subjects/index.html"><strong>All subjects →</strong></a></div></li>
<li class="has-drop"><button aria-haspopup="true" aria-expanded="false">Practice ▾</button><div class="drop">
<a href="{p}mcqs/index.html">MCQ Bank</a><a href="{p}practice-tests/index.html">Mock Tests</a>
<a href="{p}practice-tests/index.html?mode=smart">Smart Practice</a>
<a href="{p}daily-challenge/index.html">Daily Challenge</a>
<a href="{p}dashboard/index.html">My Dashboard</a></div></li>
<li><a href="{p}past-papers/index.html">Past Papers</a></li>
<li><a href="{p}current-affairs/index.html">Current Affairs</a></li>
<li><a href="{p}study-notes/index.html">Study Notes</a></li>
</ul></nav>
<form class="header-search" action="{p}search/index.html" method="get" role="search">
<label class="skip" for="hs">Search</label><input id="hs" name="q" type="search" placeholder="Search exams, MCQs…">
<button class="btn small" type="submit">Search</button></form>
</div></header>'''

def footer(p):
    exam_links = "".join(f'<a href="{p}exams/{e["slug"]}.html">{esc(e["short_name"])}</a>' for e in exams[:10])
    subj_links = "".join(f'<a href="{p}subjects/{s["slug"]}.html">{esc(s["name"])}</a>' for s in subjects[:10])
    return f'''<footer class="site"><div class="wrap"><div class="footer-grid">
<div><h3>Pakistan Exam Hub</h3><p>{TAGLINE}. Free preparation for FPSC, PPSC, KPPSC, SPSC, BPSC, CSS, PMS, testing services, police, banking, teaching and other government job tests in Pakistan.</p>
<p>Practice questions are original and labelled. Always confirm official advertisements, syllabus and dates on the official commission website.</p></div>
<div><h3>Examinations</h3>{exam_links}<a href="{p}exams/index.html">All examinations</a></div>
<div><h3>Subjects</h3>{subj_links}<a href="{p}subjects/index.html">All subjects</a></div>
<div><h3>Practice &amp; Study</h3>
<a href="{p}mcqs/index.html">MCQ Bank</a><a href="{p}practice-tests/index.html">Online Mock Tests</a>
<a href="{p}daily-challenge/index.html">Daily Challenge</a><a href="{p}dashboard/index.html">Student Dashboard</a>
<a href="{p}past-papers/index.html">Past Papers</a><a href="{p}study-notes/index.html">Study Notes</a>
<a href="{p}current-affairs/index.html">Current Affairs</a><a href="{p}search/index.html">Search</a></div>
<div><h3>About &amp; Trust</h3>
<a href="{p}about.html">About Us</a><a href="{p}contact.html">Contact Us</a>
<a href="{p}privacy-policy.html">Privacy Policy</a><a href="{p}terms.html">Terms and Conditions</a>
<a href="{p}disclaimer.html">Disclaimer</a><a href="{p}leaderboard/index.html">Leaderboard</a></div>
</div><div class="footer-bottom">© {datetime.date.today().year} Pakistan Exam Hub. Educational practice material only — not affiliated with FPSC, PPSC, KPPSC, SPSC, BPSC, NTS or any government body.</div>
</div></footer>'''

def ad_slot():
    return ('<div class="ad-slot" aria-hidden="true" style="min-height:90px">Advertisement space — reserved for future ads. '
            'No advertisement is shown here yet.</div>')

def page(path, title, desc, body, indexable=True, extra_scripts=(), jsonld=None, breadcrumbs=None):
    depth = path.count("/")
    p = "../" * depth
    crumbs = ""
    if breadcrumbs:
        items = " › ".join(f'<a href="{p}{u}">{esc(t)}</a>' if u else esc(t) for t, u in breadcrumbs)
        crumbs = f'<nav class="breadcrumbs wrap" aria-label="Breadcrumb">{items}</nav>'
    ld = ""
    if jsonld:
        ld = '<script type="application/ld+json">' + json.dumps(jsonld) + "</script>"
    if breadcrumbs and len(breadcrumbs) > 1:
        bl = {"@context": "https://schema.org", "@type": "BreadcrumbList",
              "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": t,
                                   "item": BASE + (u or path)} for i, (t, u) in enumerate(breadcrumbs)]}
        ld += '<script type="application/ld+json">' + json.dumps(bl) + "</script>"
    scripts = "".join(f'<script src="{p}assets/{s}" defer></script>' for s in extra_scripts)
    doc = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{BASE}{path}">
{'<meta name="robots" content="noindex, follow">' if not indexable else ''}
<meta property="og:type" content="website"><meta property="og:site_name" content="{SITE}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{BASE}{path}">
<link rel="icon" href="{p}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{p}assets/style.css">{ld}</head>
<body>{header(p)}{crumbs}<main id="main">{body}</main>{footer(p)}
<script src="{p}assets/app.js" defer></script>{scripts}</body></html>'''
    out = ROOT / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")
    PAGES.append((path, title, indexable))

def head_block(h1, lead):
    return f'<div class="page-head"><div class="wrap"><h1>{esc(h1)}</h1><p class="lead">{lead}</p></div></div>'

def exam_card(p, e):
    n = sum(1 for q in questions if e["slug"] in q.get("exam_categories", []))
    return (f'<a class="card" href="{p}exams/{e["slug"]}.html"><h3>{esc(e["name"])}</h3>'
            f'<p>{esc(e["description"][:150])}…</p><span class="meta">{n} related practice MCQs · syllabus outline · mock test</span></a>')

def subject_card(p, s):
    return (f'<a class="card" href="{p}subjects/{s["slug"]}.html"><h3>{esc(s["name"])}</h3><p>{esc(s["description"])}</p>'
            f'<span class="meta">{len(topics_by_subject.get(s["slug"], []))} topic modules · {len(q_by_subject.get(s["slug"], []))} practice MCQs</span></a>')

# ---------------- HOME ----------------
def build_home():
    p = ""
    popular = ["fpsc", "css", "ppsc", "kppsc", "spsc", "bpsc", "nts", "police"]
    body = f'''<div class="hero"><div class="wrap">
<h1>Prepare for Pakistan's competitive exams — free, in one place</h1>
<p>FPSC, PPSC, KPPSC, SPSC, BPSC, CSS, PMS, NTS, OTS, PTS, police, banking, teaching and other government job tests. Study topic modules, practise {len(questions)} original MCQs with explanations, and take timed online mock tests.</p>
<form class="hero-search" action="search/index.html" method="get" role="search">
<label class="skip" for="hq">Search examinations, subjects and MCQs</label>
<input id="hq" name="q" type="search" placeholder="Search exams, subjects, topics, MCQs…">
<button class="btn" type="submit">Search</button></form>
<div class="hero-stats">
<div><b>{len(exams)}</b>examination categories</div>
<div><b>{len(subjects)}</b>subjects</div>
<div><b>{len(topics)}</b>topic modules</div>
<div><b>{len(questions)}</b>practice MCQs</div>
<div><b>{len(notes)}</b>study notes</div></div></div></div>

<section class="block"><div class="wrap"><h2>Popular examinations</h2>
<p class="lead">Start with your commission or test type. Each page gives an indicative preparation outline, linked subjects, practice MCQs and a mock test. Official syllabus and eligibility are always confirmed on the official website.</p>
<div class="grid">{''.join(exam_card(p, EXAM[s]) for s in popular)}</div>
<p style="margin-top:16px"><a class="btn secondary" href="exams/index.html">Browse all examinations</a></p></div></section>

<section class="block alt"><div class="wrap"><h2>Provincial public service commissions</h2>
<p class="lead">PPSC (Punjab), KPPSC (Khyber Pakhtunkhwa), SPSC (Sindh) and BPSC (Balochistan) recruit for provincial government posts.</p>
<div class="grid">{''.join(exam_card(p, EXAM[s]) for s in ["ppsc","kppsc","spsc","bpsc"])}</div></div></section>

<div class="wrap">{ad_slot()}</div>

<section class="block"><div class="wrap"><h2>Latest examination notifications</h2>
<div class="empty"><h3>No verified notifications published yet</h3>
<p>We only publish notifications we can verify against an official source — we never invent announcements or dates. Until verified notifications are added, check the official commission websites directly:</p>
<p>{' · '.join(f'<a href="{e["official_url"]}" target="_blank" rel="noopener">{e["short_name"]}</a>' for e in exams if e["official_url"])}</p></div>
</div></section>

<section class="block alt"><div class="wrap"><h2>Study by subject</h2>
<p class="lead">Topic-wise modules with explanations, key points, examples and common mistakes — each linked to practice MCQs.</p>
<div class="grid">{''.join(subject_card(p, s) for s in subjects[:8])}</div>
<p style="margin-top:16px"><a class="btn secondary" href="subjects/index.html">All {len(subjects)} subjects</a></p></div></section>

<section class="block"><div class="wrap"><h2>Popular MCQ categories</h2>
<p class="lead">Every question is an original practice or editorially prepared question with an explanation — clearly labelled, never presented as an official past-paper question.</p>
<div class="chip-row">{''.join(f'<a class="chip" href="mcqs/index.html?subject={s["slug"]}">{esc(s["name"])} MCQs ({len(q_by_subject.get(s["slug"],[]))})</a>' for s in subjects if q_by_subject.get(s["slug"]))}</div>
<p><a class="btn" href="mcqs/index.html">Open the MCQ Bank</a></p></div></section>

<section class="block alt"><div class="wrap"><div class="two-col"><div>
<h2>Online mock tests &amp; smart practice</h2>
<p class="lead">Timed mock tests with a question navigator, mark-for-review, configurable negative marking, instant results and topic-wise analysis. Smart practice gives immediate feedback after every question. Your history is stored only in your browser.</p>
<p><a class="btn" href="practice-tests/index.html">Start a mock test</a>
<a class="btn secondary" href="practice-tests/index.html?mode=smart">Smart practice</a>
<a class="btn ghost" href="daily-challenge/index.html">Daily challenge</a></p></div>
<div class="card"><h3>How to prepare (first time here?)</h3><ol>
<li>Find your examination and read its preparation outline.</li>
<li>Study the linked subject modules topic by topic.</li>
<li>Practise MCQs and read every explanation.</li>
<li>Take a timed mock test and check your weak areas on the dashboard.</li>
<li>Confirm the official advertisement, syllabus and dates on the commission website.</li></ol></div>
</div></div></section>

<section class="block"><div class="wrap"><h2>Recently added study material</h2>
<div class="grid">{''.join(f'<a class="card" href="study-notes/{n["slug"]}.html"><span class="badge">{esc(n["type"])}</span><h3>{esc(n["title"])}</h3><p>{esc(n["summary"])}</p><span class="meta">{esc(SUB[n["subject_slug"]]["name"])}</span></a>' for n in notes[:6])}</div>
<p style="margin-top:16px"><a class="btn secondary" href="study-notes/index.html">Study notes library</a></p></div></section>

<section class="block alt"><div class="wrap"><div class="grid wide">
<div class="card"><h3>Current affairs</h3><p>Dated, sourced current-affairs entries organised by category. We do not publish unverified news — the section is being built with a strict source policy.</p><p><a class="btn small secondary" href="current-affairs/index.html">Current affairs section</a></p></div>
<div class="card"><h3>Past papers</h3><p>Our past-paper library structure is ready with commission, post, year and subject filters. No verified original papers are uploaded yet — we will never present an unofficial document as an authentic paper.</p><p><a class="btn small secondary" href="past-papers/index.html">Past papers library</a></p></div>
<div class="card"><h3>Student resources</h3><p>Revision notes, formulas, timelines, important facts and a preparation guide — plus your browser-local dashboard with weak-area tracking.</p><p><a class="btn small secondary" href="dashboard/index.html">My dashboard</a> <a class="btn small ghost" href="study-notes/index.html">Resources</a></p></div>
</div></div></section>'''
    ld = [{"@context": "https://schema.org", "@type": "Organization", "name": SITE, "url": BASE,
           "description": TAGLINE + " — free competitive exam preparation for Pakistan."},
          {"@context": "https://schema.org", "@type": "WebSite", "name": SITE, "url": BASE,
           "potentialAction": {"@type": "SearchAction",
                               "target": BASE + "search/index.html?q={search_term_string}",
                               "query-input": "required name=search_term_string"}}]
    page("index.html", "Pakistan Exam Hub — FPSC, PPSC, CSS & Government Job Test Preparation",
         "Free preparation for FPSC, PPSC, KPPSC, SPSC, BPSC, CSS, PMS, NTS and other Pakistan government job tests: topic modules, practice MCQs with explanations, online mock tests and study notes.",
         body, jsonld=ld)

# ---------------- EXAMS ----------------
def build_exams():
    p = "../"
    groups = [("Public service commissions", ["fpsc", "ppsc", "kppsc", "spsc", "bpsc"]),
              ("CSS & PMS", ["css", "pms"]),
              ("Testing services", ["nts", "ots", "pts", "sts"]),
              ("Agencies & forces", ["police", "fia", "asf", "anf", "armed-forces"]),
              ("Other recruitment", ["federal-government", "banking", "teaching", "other-public-sector"])]
    body = head_block("All Examinations — Pakistan Competitive Exam Directory",
        "Every major competitive examination and recruitment test category in Pakistan. Open a category for its preparation outline, linked subjects, practice MCQs and mock test.")
    body += '<section class="block"><div class="wrap">'
    for gname, slugs in groups:
        body += f'<h2 style="margin-top:26px">{esc(gname)}</h2><div class="grid">' + \
                "".join(exam_card(p, EXAM[s]) for s in slugs) + "</div>"
    body += f'''<div class="notice info"><h3>Testing services hub</h3><p>NTS, OTS, PTS and STS conduct tests on behalf of government departments. See the <a href="testing-services.html">testing services hub</a> to compare them.</p></div>
    {ad_slot()}</div></section>'''
    page("exams/index.html", "All Examinations in Pakistan — FPSC, PPSC, KPPSC, SPSC, BPSC, CSS, PMS, NTS | Pakistan Exam Hub",
         "Directory of Pakistan competitive examinations: FPSC, PPSC, KPPSC, SPSC, BPSC, CSS, PMS, NTS, OTS, PTS, STS, police, FIA, ASF, ANF, banking and teaching recruitment tests.",
         body, breadcrumbs=[("Home", "index.html"), ("Examinations", None)])
    # testing services hub
    body = head_block("Testing Services in Pakistan — NTS, OTS, PTS, STS",
        "Testing services conduct recruitment and admission tests for government departments and organisations. The test pattern depends on the client organisation and the official advertisement.")
    body += '<section class="block"><div class="wrap"><div class="grid">' + \
            "".join(exam_card(p, EXAM[s]) for s in ["nts", "ots", "pts", "sts"]) + "</div>" + ad_slot() + "</div></section>"
    page("exams/testing-services.html", "Testing Services Pakistan — NTS, OTS, PTS, STS Test Preparation | Pakistan Exam Hub",
         "Prepare for NTS, OTS, PTS and STS recruitment tests in Pakistan with subject modules, practice MCQs and online mock tests.",
         body, breadcrumbs=[("Home", "index.html"), ("Examinations", "exams/index.html"), ("Testing Services", None)])
    # detail pages
    for e in exams:
        subs = [SUB[s] for s in e["typical_preparation_subjects"] if s in SUB]
        n_q = sum(1 for q in questions if e["slug"] in q.get("exam_categories", []))
        official = (f'<a href="{e["official_url"]}" target="_blank" rel="noopener">{esc(e["official_url"])}</a>'
                    if e["official_url"] else "Official website link to be verified — search for the official advertisement and confirm the source before applying.")
        syllabus_rows = "".join(
            f'<tr><td><a href="{p}subjects/{s["slug"]}.html">{esc(s["name"])}</a></td>'
            f'<td>{len(topics_by_subject.get(s["slug"], []))} modules</td>'
            f'<td><a href="{p}mcqs/index.html?subject={s["slug"]}">{len(q_by_subject.get(s["slug"], []))} MCQs</a></td>'
            f'<td><a href="{p}practice-tests/index.html?mode=smart&subject={s["slug"]}">Practise</a></td></tr>' for s in subs)
        body = head_block(f'{e["name"]} ({e["short_name"]}) — Test Preparation',
                          esc(e["description"]))
        body += f'''<section class="block"><div class="wrap"><div class="two-col"><div>
<h2>Syllabus &amp; preparation outline</h2>
<div class="notice"><strong>{esc(e["syllabus_note"])}</strong> The subject areas below are typical preparation areas for this category, linked to our study modules and practice questions. They are not a substitute for the official syllabus.</div>
<div class="table-scroll"><table><thead><tr><th>Preparation area</th><th>Modules</th><th>Practice MCQs</th><th>Smart practice</th></tr></thead>
<tbody>{syllabus_rows}</tbody></table></div>
<h2>Eligibility, marks &amp; duration</h2>
<div class="table-scroll"><table><tbody>
<tr><th>Conducting authority</th><td>{esc(e["conducting_authority"])}</td></tr>
<tr><th>Eligibility</th><td>{esc(e["eligibility"])} — qualification, age and domicile requirements are announced per post. We do not guess them here.</td></tr>
<tr><th>Total marks / pattern</th><td>{esc(e["marks"])}</td></tr>
<tr><th>Duration</th><td>{esc(e["duration"])}</td></tr>
<tr><th>Official source</th><td>{official}</td></tr>
</tbody></table></div>
<h2>Practice for {esc(e["short_name"])}</h2>
<p>{n_q} of our practice MCQs are tagged relevant to this category. Mock tests below are <strong>illustrative practice simulations</strong> with configurable questions, duration and marking — not the official pattern.</p>
<p><a class="btn" href="{p}practice-tests/index.html?category={e["slug"]}&title={esc(e["short_name"])}+Practice+Mock">Start {esc(e["short_name"])} mock test</a>
<a class="btn secondary" href="{p}mcqs/index.html?category={e["slug"]}">Browse related MCQs</a>
<a class="btn ghost" href="{p}past-papers/index.html">Past papers</a></p>
{ad_slot()}
</div><aside>
<div class="card"><h3>Related subjects</h3><ul class="tight">
{''.join(f'<li><a href="{p}subjects/{s["slug"]}.html">{esc(s["name"])}</a></li>' for s in subs)}</ul></div>
<div class="card" style="margin-top:16px"><h3>Notifications</h3>
<p>No verified {esc(e["short_name"])} notifications are published here yet. Always confirm announcements and last dates on the official source above.</p></div>
<div class="card" style="margin-top:16px"><h3>Other examinations</h3><ul class="tight">
{''.join(f'<li><a href="{x["slug"]}.html">{esc(x["short_name"])}</a></li>' for x in exams if x["slug"] != e["slug"])}</ul></div>
</aside></div></div></section>'''
        page(f'exams/{e["slug"]}.html',
             f'{e["short_name"]} Test Preparation — Syllabus Outline, MCQs & Mock Tests | Pakistan Exam Hub',
             f'Prepare for {e["name"]} ({e["short_name"]}) tests: indicative syllabus outline, subject modules, {n_q} related practice MCQs with explanations and online mock tests. Confirm official details on the official website.',
             body, breadcrumbs=[("Home", "index.html"), ("Examinations", "exams/index.html"), (e["short_name"], None)])

# ---------------- SUBJECTS & TOPICS ----------------
def build_subjects():
    p = "../"
    groups = {}
    for s in subjects: groups.setdefault(s["group"], []).append(s)
    body = head_block("All Subjects — Subject-wise Exam Preparation",
        f"{len(subjects)} subjects covering English, Pakistan Affairs, General Knowledge, Islamic Studies, science, computer, mathematics and reasoning — with topic modules and practice MCQs.")
    body += '<section class="block"><div class="wrap">'
    for g, items in groups.items():
        body += f'<h2 style="margin-top:26px">{esc(g)}</h2><div class="grid">' + \
                "".join(subject_card(p, s) for s in items) + "</div>"
    body += ad_slot() + "</div></section>"
    page("subjects/index.html", "All Subjects for Competitive Exam Preparation in Pakistan | Pakistan Exam Hub",
         "Subject-wise preparation for Pakistan competitive exams: English, Pakistan Affairs, GK, Islamic Studies, Everyday Science, Computer, Maths and reasoning modules with MCQs.",
         body, breadcrumbs=[("Home", "index.html"), ("Subjects", None)])
    for s in subjects:
        ts = topics_by_subject.get(s["slug"], [])
        ns = notes_by_subject.get(s["slug"], [])
        topic_cards = "".join(
            f'<a class="card" href="{p}topics/{t["slug"]}.html"><h3>{esc(t["title"])}</h3><p>{esc(t["summary"])}</p>'
            f'<span class="meta">{len(q_by_topic.get(t["slug"], []))} practice MCQs</span></a>' for t in ts) or \
            '<div class="empty"><h3>Topic modules coming soon</h3><p>Use the practice MCQs and study notes below meanwhile.</p></div>'
        body = head_block(f'{s["name"]} — Preparation, Topics & MCQs', esc(s["description"]))
        body += f'''<section class="block"><div class="wrap">
<p><a class="btn" href="{p}mcqs/index.html?subject={s["slug"]}">{len(q_by_subject.get(s["slug"], []))} {esc(s["name"])} MCQs</a>
<a class="btn secondary" href="{p}practice-tests/index.html?mode=smart&subject={s["slug"]}">Smart practice</a>
<a class="btn ghost" href="{p}practice-tests/index.html?subject={s["slug"]}&title={esc(s["name"].replace(" ", "+"))}+Mock">Mock test</a></p>
<h2>Topic modules</h2><div class="grid">{topic_cards}</div>
<h2 style="margin-top:30px">Revision guidance</h2><p>{esc(s["revision_guidance"])}</p>
{('<h2>Study notes</h2><div class="grid">' + ''.join(f'<a class="card" href="{p}study-notes/{n["slug"]}.html"><span class="badge">{esc(n["type"])}</span><h3>{esc(n["title"])}</h3><p>{esc(n["summary"])}</p></a>' for n in ns) + '</div>') if ns else ''}
<h2 style="margin-top:30px">Relevant examinations</h2>
<div class="chip-row">{''.join(f'<a class="chip" href="{p}exams/{x}.html">{esc(EXAM[x]["short_name"])}</a>' for x in s["related_exams"] if x in EXAM)}</div>
{ad_slot()}</div></section>'''
        page(f'subjects/{s["slug"]}.html',
             f'{s["name"]} MCQs, Topics & Preparation for Pakistan Exams | Pakistan Exam Hub',
             f'{s["description"]} {len(ts)} topic modules and {len(q_by_subject.get(s["slug"], []))} practice MCQs with explanations.',
             body, breadcrumbs=[("Home", "index.html"), ("Subjects", "subjects/index.html"), (s["name"], None)])
    # topic pages
    for t in topics:
        s = SUB[t["subject_slug"]]
        qs = q_by_topic.get(t["slug"], [])
        sample = qs[:5]
        letters = "ABCD"
        sample_html = ""
        for q in sample:
            opts = "".join(f'<li>{"✓ " if i == q["answer_index"] else ""}<strong>{letters[i]}.</strong> {esc(o)}</li>'
                           for i, o in enumerate(q["options"]))
            sample_html += (f'<div class="mcq"><p><span class="badge amber">{esc(q["label"])} question</span> '
                            f'<span class="badge grey">{esc(q["difficulty"])}</span></p><p class="q">{esc(q["question"])}</p>'
                            f'<ul class="tight" style="list-style:none;padding-left:4px">{opts}</ul>'
                            f'<div class="explain show"><strong>Explanation:</strong> {esc(q["explanation"])}</div></div>')
        siblings = [x for x in topics_by_subject[t["subject_slug"]] if x["slug"] != t["slug"]]
        body = head_block(f'{t["title"]} — {s["name"]}', esc(t["summary"]))
        body += f'''<section class="block"><div class="wrap"><div class="two-col"><article>
<h2>Explanation</h2>{''.join(f'<p>{esc(x)}</p>' for x in t["explanation"])}
<h2>Key points to remember</h2><ul class="tight">{''.join(f'<li>{esc(x)}</li>' for x in t["key_points"])}</ul>
<h2>Examples</h2>{''.join(f'<div class="card" style="margin-bottom:12px"><h3>{esc(e["title"])}</h3><p>{esc(e["body"])}</p></div>' for e in t["examples"])}
<h2>Common mistakes</h2><ul class="tight">{''.join(f'<li>{esc(x)}</li>' for x in t["common_mistakes"])}</ul>
{ad_slot()}
<h2>Practice questions on this topic ({len(qs)})</h2>
{sample_html if sample_html else '<div class="empty"><h3>No practice questions for this topic yet</h3></div>'}
<p><a class="btn" href="{p}mcqs/index.html?subject={s["slug"]}&topic={t["slug"]}">All {esc(t["title"])} MCQs</a>
<a class="btn secondary" href="{p}practice-tests/index.html?mode=smart&subject={s["slug"]}&topic={t["slug"]}">Smart practice: this topic</a></p>
</article><aside>
<div class="card"><h3>{esc(s["name"])} topics</h3><ul class="tight">
<li><a href="{p}subjects/{s["slug"]}.html"><strong>← {esc(s["name"])} overview</strong></a></li>
{''.join(f'<li><a href="{x["slug"]}.html">{esc(x["title"])}</a></li>' for x in siblings)}</ul></div>
</aside></div></div></section>'''
        ld = {"@context": "https://schema.org", "@type": "LearningResource", "name": t["title"],
              "description": t["summary"], "educationalLevel": "Competitive examination preparation",
              "inLanguage": "en", "isAccessibleForFree": True}
        page(f'topics/{t["slug"]}.html',
             f'{t["title"]} — {s["name"]} Notes & MCQs | Pakistan Exam Hub',
             f'{t["summary"]} Key points, examples, common mistakes and {len(qs)} practice MCQs with explanations.',
             body, jsonld=ld,
             breadcrumbs=[("Home", "index.html"), ("Subjects", "subjects/index.html"),
                          (s["name"], f'subjects/{s["slug"]}.html'), (t["title"], None)])

# ---------------- NOTES ----------------
def build_notes():
    p = "../"
    body = head_block("Study Notes Library — Revision Notes, Formulas & Timelines",
        "Short, original revision notes tied to our subject modules: important facts, formulas, timelines, definitions and preparation guides.")
    body += '<section class="block"><div class="wrap"><div class="grid wide">'
    for n in notes:
        body += (f'<a class="card" href="{n["slug"]}.html"><span class="badge">{esc(n["type"])}</span>'
                 f'<span class="badge grey">{esc(SUB[n["subject_slug"]]["name"])}</span><h3>{esc(n["title"])}</h3>'
                 f'<p>{esc(n["summary"])}</p></a>')
    body += "</div>" + ad_slot() + "</div></section>"
    page("study-notes/index.html", "Study Notes for Pakistan Competitive Exams — Revision Notes & Formulas | Pakistan Exam Hub",
         "Free study notes for FPSC, PPSC, CSS and government job tests: revision notes, maths formulas, Pakistan timeline, important facts and preparation guides.",
         body, breadcrumbs=[("Home", "index.html"), ("Study Notes", None)])
    for n in notes:
        s = SUB[n["subject_slug"]]
        body = head_block(n["title"], esc(n["summary"]))
        body += f'''<section class="block"><div class="wrap"><article>
<p><span class="badge">{esc(n["type"])}</span> <a class="badge grey" href="{p}subjects/{s["slug"]}.html">{esc(s["name"])}</a></p>
{''.join(f'<p>{esc(x)}</p>' for x in n["body"])}
<h2>Key points</h2><ul class="tight">{''.join(f'<li>{esc(x)}</li>' for x in n["items"])}</ul>
<div class="notice info">{esc(n["source_note"])}</div>
<p><a class="btn" href="{p}mcqs/index.html?subject={s["slug"]}">{esc(s["name"])} MCQs</a>
<a class="btn secondary" href="{p}practice-tests/index.html?mode=smart&subject={s["slug"]}">Smart practice</a></p>
{ad_slot()}</article></div></section>
<script>document.addEventListener("DOMContentLoaded",function(){{if(window.ETStore)ETStore.addRecentNote({json.dumps(n["slug"])},{json.dumps(n["title"])});}});</script>'''
        ld = {"@context": "https://schema.org", "@type": "Article", "headline": n["title"],
              "description": n["summary"], "inLanguage": "en", "isAccessibleForFree": True}
        page(f'study-notes/{n["slug"]}.html', f'{n["title"]} | Pakistan Exam Hub',
             n["summary"], body, jsonld=ld,
             breadcrumbs=[("Home", "index.html"), ("Study Notes", "study-notes/index.html"), (n["title"], None)])

# ---------------- MCQ BANK / PAST PAPERS / CURRENT AFFAIRS ----------------
def build_mcqs():
    p = "../"
    subj_opts = "".join(f'<option value="{s["slug"]}">{esc(s["name"])}</option>' for s in subjects)
    cat_opts = "".join(f'<option value="{e["slug"]}">{esc(e["short_name"])}</option>' for e in exams)
    body = head_block("MCQ Bank — Practice Questions with Explanations",
        f"{len(questions)} original practice and editorially prepared MCQs across {len(subjects)} subjects. Every question is labelled and explained. None of these is presented as an official past-paper question.")
    body += f'''<section class="block"><div class="wrap">
<div class="notice info"><strong>Question labels:</strong> <span class="badge amber">Practice</span> and <span class="badge amber">Editorially Prepared</span> questions are written by us for practice. We do not label anything “Verified Past Paper” or “Officially Sourced” unless it genuinely is — currently no questions carry those labels.</div>
<form class="filters" onsubmit="return false">
<label>Subject <select id="f-subject"><option value="">All subjects</option>{subj_opts}</select></label>
<label>Topic <select id="f-topic"><option value="">All topics</option></select></label>
<label>Difficulty <select id="f-difficulty"><option value="">All difficulties</option><option>Easy</option><option>Moderate</option><option>Difficult</option><option>Advanced</option></select></label>
<label>Exam category <select id="f-category"><option value="">All categories</option>{cat_opts}</select></label>
<label>Search text <input id="f-q" type="search" placeholder="Keyword…"></label>
</form>
<p id="mcq-count" aria-live="polite"></p>
<div id="mcq-list"></div>
<p style="text-align:center"><button class="btn secondary" id="mcq-more" type="button">Load more questions</button></p>
<p><a class="btn" href="{p}practice-tests/index.html">Take a timed mock test</a>
<a class="btn ghost" href="{p}practice-tests/index.html?mode=smart">Smart practice mode</a></p>
</div></section>'''
    page("mcqs/index.html", f"MCQ Bank — {len(questions)} Practice MCQs with Answers & Explanations | Pakistan Exam Hub",
         "Free MCQ bank for FPSC, PPSC, CSS, NTS and government job tests in Pakistan: English, Pakistan Affairs, GK, Islamic Studies, science, computer and maths MCQs with explanations.",
         body, extra_scripts=("data-questions.js", "mcq.js"),
         breadcrumbs=[("Home", "index.html"), ("MCQ Bank", None)])

def build_past():
    p = "../"
    body = head_block("Past Papers Library",
        "A verified past-paper library organised by commission, examination, post, subject and year — built on an honesty-first policy.")
    body += f'''<section class="block"><div class="wrap">
<div class="notice"><h3>Authenticity policy</h3>
<p>We never fabricate past papers and never present an unofficial or recreated document as an authentic original paper. A paper is only listed here when we have a verifiable source for it, with its source and verification status shown. Answer keys are labelled verified or unverified.</p></div>
<form class="filters" onsubmit="return false">
<label>Commission / organisation <select id="pp-commission"><option value="">All</option>{''.join(f'<option>{esc(e["short_name"])}</option>' for e in exams)}</select></label>
<label>Examination <select id="pp-exam"><option value="">All</option>{''.join(f'<option value="{e["slug"]}">{esc(e["short_name"])}</option>' for e in exams)}</select></label>
<label>Post <input id="pp-post" type="text" placeholder="e.g. Assistant"></label>
<label>Subject <select id="pp-subject"><option value="">All</option>{''.join(f'<option value="{s["slug"]}">{esc(s["name"])}</option>' for s in subjects)}</select></label>
<label>Year <input id="pp-year" type="number" placeholder="e.g. 2024"></label>
<label>Topic <input id="pp-topic" type="text" placeholder="Topic"></label>
</form>
<div class="empty"><h3>No verified past papers available yet (0 papers)</h3>
<p>The library structure, filters and record system are ready. Verified papers will appear here with PDF availability, online-practice option, answer-key status and source attribution as soon as they can be properly sourced.</p>
<p>Meanwhile, practise with clearly labelled practice material:</p>
<p><a class="btn" href="{p}practice-tests/index.html?title=Practice+Paper&count=50&duration=60">Generate a practice paper (50 MCQs)</a></p>
<p class="meta">A practice paper is generated from our original MCQ bank. It is <strong>not</strong> an official past paper and is never labelled as one.</p></div>
{ad_slot()}</div></section>'''
    page("past-papers/index.html", "Past Papers — FPSC, PPSC, CSS Verified Past Paper Library | Pakistan Exam Hub",
         "Past papers library for Pakistan competitive exams with commission, post, subject and year filters. Only verified papers with sources are listed; practice papers are clearly labelled.",
         body, breadcrumbs=[("Home", "index.html"), ("Past Papers", None)])

CA_CATS = [("pakistan-current-affairs", "Pakistan Current Affairs", "National politics, government, economy and important national developments."),
 ("international-current-affairs", "International Current Affairs", "Global developments affecting Pakistan and the region."),
 ("world-politics", "World Politics", "Elections, conflicts, diplomacy and power politics."),
 ("international-organizations", "International Organizations", "UN, OIC, SAARC, SCO, IMF, World Bank and other bodies."),
 ("economy", "Economy", "Pakistan economy, budgets, trade, energy and finance."),
 ("science-and-technology", "Science and Technology", "Discoveries, space, IT and innovation."),
 ("environment", "Environment", "Climate change, natural disasters and conservation."),
 ("important-national-events", "Important National Events", "Significant dated events inside Pakistan."),
 ("important-international-events", "Important International Events", "Significant dated events worldwide.")]
def build_affairs():
    p = "../"
    body = head_block("Current Affairs for Competitive Exams",
        "Current affairs organised by category. Every entry must carry a date and a reliable source link — we do not publish invented or undated news.")
    body += f'''<section class="block"><div class="wrap">
<div class="notice"><h3>No verified current-affairs entries published yet</h3>
<p>The category system below is ready. Entries will be added with headline, explanation, event and publication dates, key facts, exam relevance and source links. Until then, prepare the stable concepts behind the news in our <a href="{p}topics/current-affairs-concepts.html">Current Affairs Concepts module</a> and follow official sources.</p></div>
<div class="grid">{''.join(f'<a class="card" href="{slug}.html"><h3>{esc(name)}</h3><p>{esc(desc)}</p><span class="meta">0 verified entries yet</span></a>' for slug, name, desc in CA_CATS)}</div>
{ad_slot()}</div></section>'''
    page("current-affairs/index.html", "Current Affairs Pakistan — Dated, Sourced Entries for CSS, PMS & FPSC | Pakistan Exam Hub",
         "Current affairs for Pakistan competitive exams by category: Pakistan, international, world politics, organisations, economy, science, environment and important events — dated and sourced only.",
         body, breadcrumbs=[("Home", "index.html"), ("Current Affairs", None)])
    for slug, name, desc in CA_CATS:
        body = head_block(name, esc(desc))
        body += f'''<section class="block"><div class="wrap">
<div class="empty"><h3>No verified entries in {esc(name)} yet</h3>
<p>Entries will appear here with dates, key facts, exam relevance and source links once verified. We would rather show an honest empty section than invented news.</p>
<p><a class="btn secondary" href="index.html">All current-affairs categories</a>
<a class="btn ghost" href="{p}topics/current-affairs-concepts.html">Current affairs concepts module</a></p></div>
</div></section>'''
        page(f"current-affairs/{slug}.html", f"{name} — Current Affairs for Pakistan Exams | Pakistan Exam Hub",
             f"{desc} Dated, sourced current-affairs entries for CSS, PMS, FPSC and other Pakistan competitive exams.",
             body, breadcrumbs=[("Home", "index.html"), ("Current Affairs", "current-affairs/index.html"), (name, None)])

# ---------------- PRACTICE / DASHBOARD / DAILY / LEADERBOARD / SEARCH ----------------
TEMPLATES = [
 ("FPSC-style practice simulation", "category=fpsc&count=50&duration=60&title=FPSC-style+Practice+Simulation"),
 ("PPSC-style practice simulation", "category=ppsc&count=50&duration=60&title=PPSC-style+Practice+Simulation"),
 ("NTS-style practice simulation", "category=nts&count=50&duration=60&title=NTS-style+Practice+Simulation"),
 ("Police recruitment practice", "category=police&count=40&duration=45&title=Police+Recruitment+Practice"),
 ("General recruitment practice", "count=50&duration=60&title=General+Recruitment+Practice"),
 ("CSS subject practice (Pakistan Affairs)", "mode=smart&subject=pakistan-affairs&title=CSS+Pakistan+Affairs+Practice"),
 ("Banking aptitude practice", "category=banking&count=40&duration=45&title=Banking+Aptitude+Practice"),
 ("Teaching recruitment practice", "category=teaching&count=40&duration=45&title=Teaching+Recruitment+Practice"),
]
def build_practice():
    p = "../"
    subj_opts = "".join(f'<option value="{s["slug"]}">{esc(s["name"])} ({len(q_by_subject.get(s["slug"], []))})</option>' for s in subjects)
    cat_opts = "".join(f'<option value="{e["slug"]}">{esc(e["short_name"])}</option>' for e in exams)
    topic_opts = "".join(f'<option value="{t["slug"]}">{esc(t["title"])}</option>' for t in topics)
    body = head_block("Online Mock Tests & Smart Practice",
        "Build a timed mock test or smart-practice session from our original MCQ bank. Questions and options are randomised; marking is configurable; results include topic-wise analysis and explanations.")
    body += f'''<section class="block"><div class="wrap">
<div id="setup-wrap">
<div class="notice info"><strong>Honest labelling:</strong> templates below are <strong>illustrative practice simulations</strong>. They do not claim to reproduce any commission's official pattern, marks or negative-marking policy. You configure the count, duration and marking for every test.</div>
<h2>Simulation templates</h2>
<div class="chip-row">{''.join(f'<a class="chip" href="index.html?{q}">{esc(name)}</a>' for name, q in TEMPLATES)}</div>
<h2 style="margin-top:26px">Create your test</h2>
<form id="test-setup">
<fieldset><legend>Test configuration</legend>
<div class="filters" style="border:0;background:none;padding:0;margin:0">
<label>Mode <select name="mode"><option value="mock">Timed mock test</option><option value="smart">Smart practice (instant feedback)</option><option value="daily">Daily challenge</option><option value="incorrect">Retry incorrect questions</option><option value="bookmarks">Bookmarked questions</option></select></label>
<label>Test title <input name="title" type="text" placeholder="e.g. My PPSC Mock 1"></label>
<label>Exam category <select name="category"><option value="">All categories</option>{cat_opts}</select></label>
<label>Subject <select name="subject"><option value="">Mixed subjects</option>{subj_opts}</select></label>
<label>Topic <select name="topic"><option value="">All topics</option>{topic_opts}</select></label>
<label>Difficulty <select name="difficulty"><option>Mixed</option><option>Easy</option><option>Moderate</option><option>Difficult</option><option>Advanced</option></select></label>
<label>Questions <input name="count" type="number" value="20" min="1" max="200"></label>
<label>Duration (minutes, 0 = untimed) <input name="duration" type="number" value="25" min="0" max="600"></label>
<label>Marks per correct answer <input name="marksCorrect" type="number" value="1" step="0.25" min="0.25"></label>
<label>Negative mark per wrong answer <input name="marksNegative" type="number" value="0.25" step="0.05" min="0"></label>
<label style="flex-direction:row;align-items:center;gap:8px"><input name="negative" type="checkbox" style="width:22px;height:22px"> Enable negative marking</label>
</div></fieldset>
<div class="notice info"><h3>Instructions</h3><ul class="tight">
<li>One question at a time; use Next/Previous or the question navigator. Answers are never lost when you move between questions.</li>
<li>Mark difficult questions for review and return to them before submitting.</li>
<li>The timer auto-submits when time expires. Manual submission asks for confirmation and shows your unanswered count.</li>
<li>Keyboard: ←/→ to move, 1–4 to choose an option.</li>
<li>Results, history and bookmarks are stored only in this browser — no account, no upload.</li></ul></div>
<p><button class="btn" type="submit">Start test</button></p>
</form></div>
<div id="exam-app" aria-live="polite"></div>
</div></section>'''
    page("practice-tests/index.html", "Online Mock Tests for FPSC, PPSC, NTS & Government Job Tests | Pakistan Exam Hub",
         "Free online mock tests and smart practice for Pakistan competitive exams: timed tests, negative marking option, instant results, topic-wise analysis and explanations.",
         body, extra_scripts=("logic.js", "data-questions.js", "exam.js"),
         breadcrumbs=[("Home", "index.html"), ("Mock Tests", None)])

def build_dashboard():
    body = head_block("Student Dashboard",
        "Your attempts, accuracy, subject-wise performance and weak areas — computed only from tests you have taken in this browser.")
    body += '''<section class="block"><div class="wrap">
<p><a class="btn" href="../practice-tests/index.html">New mock test</a>
<a class="btn secondary" href="../practice-tests/index.html?mode=smart">Smart practice</a>
<a class="btn ghost" href="../daily-challenge/index.html">Daily challenge</a></p>
<div id="dashboard-app"></div></div></section>'''
    page("dashboard/index.html", "Student Dashboard | Pakistan Exam Hub",
         "Guest student dashboard: attempts, accuracy, weak and strong subjects from browser-local test history.",
         body, indexable=False, extra_scripts=("logic.js", "data-questions.js", "dashboard.js"),
         breadcrumbs=[("Home", "index.html"), ("Dashboard", None)])

def build_daily():
    sets = [("daily", "Daily MCQ Challenge", "10 mixed questions, same set for everyone today."),
            ("gk", "Daily General Knowledge", "10 GK questions from the bank."),
            ("english", "Daily English", "10 English grammar questions."),
            ("pakistan", "Daily Pakistan Affairs", "10 Pakistan Affairs questions."),
            ("science", "Daily Science", "10 everyday-science questions."),
            ("current", "Daily Current Affairs Concepts", "General-knowledge-style concept questions from the bank — not today's news. We label this honestly because we do not publish unverified dated current affairs.")]
    body = head_block("Daily Challenge",
        "A fresh deterministic set every day, drawn from our real MCQ bank. The same date always produces the same set; completion and score are stored in your browser.")
    body += '<section class="block"><div class="wrap"><p><strong>Today:</strong> <span id="today"></span></p><div class="grid">'
    for key, name, desc in sets:
        body += (f'<div class="card"><h3>{esc(name)}</h3><p>{esc(desc)}</p>'
                 f'<p class="meta" id="daily-status-{key}"></p>'
                 f'<p><a class="btn small" href="../practice-tests/index.html?mode=daily&daily={key}&title={esc(name.replace(" ", "+"))}">Start today\'s set</a></p></div>')
    body += '''</div><div class="notice info"><p>No rankings or participation numbers are shown — there is no shared database, so any leaderboard would be fabricated. Your daily results appear on your <a href="../dashboard/index.html">dashboard</a>.</p></div>
</div></section>
<script>document.addEventListener("DOMContentLoaded",function(){
var today=new Date().toISOString().slice(0,10);
document.getElementById("today").textContent=new Date().toDateString();
var d=(window.ETStore?ETStore.daily():{});
["daily","gk","english","pakistan","science","current"].forEach(function(k){
var r=d[today+"|"+k];var el=document.getElementById("daily-status-"+k);
if(el)el.textContent=r?("✓ Completed today: "+r.correct+"/"+r.total+" ("+r.percentage+"%)"):"Not attempted today yet.";});
});</script>'''
    page("daily-challenge/index.html", "Daily MCQ Challenge for Pakistan Exam Preparation | Pakistan Exam Hub",
         "Daily MCQ, GK, English, Pakistan Affairs and science challenge sets for competitive exam preparation in Pakistan.",
         body, breadcrumbs=[("Home", "index.html"), ("Daily Challenge", None)])

def build_leaderboard():
    body = head_block("Leaderboard", "Why there is no leaderboard yet — and what it would take to add one honestly.")
    body += '''<section class="block"><div class="wrap">
<div class="empty"><h3>Leaderboard is disabled</h3>
<p>Pakistan Exam Hub is a free static website with no shared database and no user accounts. A leaderboard needs a server to store and compare scores fairly. Rather than showing fabricated names, scores or rankings, we have disabled this feature until a real, privacy-respecting backend exists.</p>
<p>Your own progress, best score and improvement trend are available on your dashboard.</p>
<p><a class="btn" href="../dashboard/index.html">View my dashboard</a>
<a class="btn secondary" href="../practice-tests/index.html">Take a mock test</a></p></div>
</div></section>'''
    page("leaderboard/index.html", "Leaderboard | Pakistan Exam Hub",
         "Leaderboard status: disabled because there is no shared database; no fabricated rankings.",
         body, indexable=False, breadcrumbs=[("Home", "index.html"), ("Leaderboard", None)])

def build_search():
    body = head_block("Search Pakistan Exam Hub", "Search examinations, subjects, topic modules, study notes and MCQs.")
    body += '''<section class="block"><div class="wrap">
<form class="filters" onsubmit="return false" role="search">
<label style="flex:1;min-width:220px">Search <input id="search-input" type="search" placeholder="e.g. FPSC, percentages, Lahore Resolution…"></label>
<label>Category <select id="search-filter"><option value="">All categories</option>
<option value="exam">Examinations</option><option value="subject">Subjects</option>
<option value="topic">Topic modules</option><option value="note">Study notes</option>
<option value="mcq">MCQs</option><option value="page">Pages</option></select></label>
</form><div id="search-results" aria-live="polite"></div></div></section>'''
    page("search/index.html", "Search | Pakistan Exam Hub",
         "Search examinations, subjects, topics, notes and MCQs on Pakistan Exam Hub.",
         body, indexable=False, extra_scripts=("search-index.js", "search.js"),
         breadcrumbs=[("Home", "index.html"), ("Search", None)])

# ---------------- TRUST PAGES ----------------
def trust_page(path, title, desc, h1, lead, sections):
    body = head_block(h1, lead)
    body += '<section class="block"><div class="wrap"><article>'
    for h, paras in sections:
        body += f"<h2>{esc(h)}</h2>" + "".join(f"<p>{x}</p>" for x in paras)
    body += "</article></div></section>"
    page(path, title, desc, body, breadcrumbs=[("Home", "index.html"), (h1, None)])

def build_trust():
    trust_page("about.html", "About Pakistan Exam Hub — Competitive Exam Preparation",
        "About Pakistan Exam Hub: free competitive exam preparation with original practice MCQs, topic modules and mock tests, built on honesty-first content rules.",
        "About Us", "Pakistan Exam Hub — Competitive Exam Preparation — is a free educational platform for students preparing for competitive examinations and government job tests in Pakistan.",
        [("What we offer", [f"Examination guides for FPSC, PPSC, KPPSC, SPSC, BPSC, CSS, PMS, testing services, police, FIA, ASF, ANF, banking, teaching and other public-sector recruitment; {len(subjects)} subjects with {len(topics)} topic modules; {len(questions)} original practice MCQs with explanations; timed online mock tests; study notes; and a browser-local student dashboard."]),
         ("Our content rules", ["We never invent official announcements, examination dates, eligibility rules, marks, past papers, statistics or testimonials. Practice questions are original and labelled as Practice or Editorially Prepared. Syllabus pages show indicative preparation outlines unless an official syllabus is verified. Current-affairs and notification entries are only published with dates and sources. Past papers are only listed when verifiably sourced."]),
         ("Who we are not", ["Pakistan Exam Hub is an independent educational website. It is not affiliated with, endorsed by, or connected to FPSC, PPSC, KPPSC, SPSC, BPSC, NTS, OTS, PTS, STS or any government department. Always confirm advertisements, eligibility, syllabus and dates on the official commission or department website."]),
         ("Cost", ["The platform is free for students and is built and hosted with free tools. If advertising is introduced in future, it will be clearly labelled and will never be disguised as navigation or buttons."])])
    body = head_block("Contact Us", "Questions, corrections or content suggestions — email us. We especially welcome corrections to any question or note, with a source if possible.")
    body += f'''<section class="block"><div class="wrap"><article>
<p>Email: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
<form id="contact-form">
<label>Your name<br><input name="name" type="text" required style="width:100%;max-width:480px"></label><br><br>
<label>Subject<br><input name="subject" type="text" required style="width:100%;max-width:480px"></label><br><br>
<label>Message<br><textarea name="message" rows="6" required style="width:100%;max-width:640px"></textarea></label><br><br>
<button class="btn" type="submit">Compose email</button>
<p class="meta" style="color:var(--muted)">This form does not send anything by itself and stores nothing. It opens your own email app with the message addressed to us, so you can review and send it yourself.</p>
</form></article></div></section>
<script>document.getElementById("contact-form").addEventListener("submit",function(e){{e.preventDefault();
var f=e.target.elements;
location.href="mailto:{EMAIL}?subject="+encodeURIComponent(f.subject.value)+"&body="+encodeURIComponent(f.message.value+"\\n\\n— "+f.name.value);}});</script>'''
    page("contact.html", "Contact Pakistan Exam Hub", "Contact Pakistan Exam Hub by email for questions and content corrections.",
         body, breadcrumbs=[("Home", "index.html"), ("Contact Us", None)])
    trust_page("privacy-policy.html", "Privacy Policy | Pakistan Exam Hub",
        "Privacy policy: no accounts, no personal data collection, browser-local storage for test history, and future advertising/cookies disclosure.",
        "Privacy Policy", "This policy explains what data Pakistan Exam Hub does and does not collect.",
        [("No accounts, no personal data collection", ["You can use every feature without creating an account. We do not ask for your name, CNIC, phone number or any personal information, and this static website has no server database collecting your data."]),
         ("Browser-local storage (localStorage)", ["Mock-test attempts, scores, bookmarks, incorrect-question collections, recently viewed notes and daily-challenge completion are stored only in your own browser using localStorage, so your dashboard can show your progress. This data never leaves your device, is not sent to us, and does not sync between devices. You can delete it at any time from the dashboard (“Delete all my local data”) or by clearing your browser data."]),
         ("Cookies and advertising", ["The site currently sets no advertising cookies and shows no advertisements; clearly labelled empty advertisement spaces are reserved in the layout. If Google AdSense or similar advertising is added in future, third-party vendors including Google may use cookies to serve ads based on prior visits, and this policy will be updated before ads go live. You will be able to opt out of personalised advertising through Google Ads Settings."]),
         ("External links", ["Links to official commission websites and other external sites are provided for verification. We are not responsible for the privacy practices of external websites."]),
         ("Contact", [f'Privacy questions: <a href="mailto:{EMAIL}">{EMAIL}</a>.'])])
    trust_page("terms.html", "Terms and Conditions | Pakistan Exam Hub",
        "Terms of use for Pakistan Exam Hub educational practice material.",
        "Terms and Conditions", "By using Pakistan Exam Hub you agree to these terms.",
        [("Educational use", ["All material is provided free for personal study and examination preparation. You may not republish our question bank, notes or modules as your own commercial product."]),
         ("No guarantee", ["Practice material is prepared carefully but may contain errors. Using this website does not guarantee selection, marks or success in any examination. Official advertisements, syllabus and rules of the relevant commission or department always prevail over anything on this site."]),
         ("Acceptable use", ["Do not attempt to disrupt the website, misrepresent our practice material as official papers, or use the site for unlawful purposes."]),
         ("Changes", ["Content and these terms may be updated as the platform grows. Continued use means acceptance of the updated terms."])])
    trust_page("disclaimer.html", "Disclaimer | Pakistan Exam Hub",
        "Disclaimer: independent educational site, practice questions labelled, always verify official information.",
        "Disclaimer", "Please read this before relying on any information here for an application or examination.",
        [("Independent website", ["Pakistan Exam Hub is not affiliated with FPSC, PPSC, KPPSC, SPSC, BPSC, NTS, OTS, PTS, STS, any police or armed-forces organisation, or any government body. Names of commissions and examinations are used only to describe what students are preparing for."]),
         ("Verify official information", ["Eligibility, syllabus, marks, pattern, dates and fees change by advertisement. Our examination pages show indicative preparation outlines and mark unverified fields as “See official advertisement”. Always confirm on the official website before applying."]),
         ("Practice material", ["MCQs labelled Practice or Editorially Prepared are original questions written for practice; they are not official past-paper questions. Mock-test templates are illustrative simulations with configurable marking, not official patterns. Past papers are only listed when verifiably sourced, with verification status shown."]),
         ("Errors and corrections", [f'If you find an error, please email <a href="mailto:{EMAIL}">{EMAIL}</a> with the page and, if possible, a reliable source. Corrections are reviewed and applied through our content workflow.'])])

def build_404_admin():
    body = head_block("Page Not Found (404)", "The page you are looking for does not exist or may have moved.")
    body += '''<section class="block"><div class="wrap">
<p><a class="btn" href="index.html">Go to homepage</a> <a class="btn secondary" href="search/index.html">Search the site</a>
<a class="btn ghost" href="exams/index.html">Browse examinations</a></p></div></section>'''
    page("404.html", "Page Not Found | Pakistan Exam Hub", "Page not found on Pakistan Exam Hub.",
         body, indexable=False)
    # local-only admin helper (not linked publicly, noindex, robots-disallowed)
    body = head_block("Local Content Helper (not a public admin panel)",
        "This page only generates JSON snippets in your browser for you to paste into the data files. It has no login, no server and no power to change the live site. Content changes happen by editing JSON, running the validator, and rebuilding — see README.")
    body += '''<section class="block"><div class="wrap">
<fieldset><legend>New MCQ snippet</legend>
<div class="filters" style="border:0;background:none;padding:0">
<label>Question <input id="a-q" type="text" style="min-width:280px"></label>
<label>Option A <input id="a-0" type="text"></label><label>Option B <input id="a-1" type="text"></label>
<label>Option C <input id="a-2" type="text"></label><label>Option D <input id="a-3" type="text"></label>
<label>Correct (0-3) <input id="a-ans" type="number" min="0" max="3" value="0"></label>
<label>Explanation <input id="a-ex" type="text" style="min-width:280px"></label>
<label>Subject slug <input id="a-sub" type="text" placeholder="general-knowledge"></label>
<label>Topic slug <input id="a-top" type="text"></label>
</div><p><button class="btn" type="button" id="a-gen">Generate JSON</button></p>
<textarea id="a-out" rows="12" style="width:100%" readonly aria-label="Generated JSON"></textarea></fieldset>
<script>document.getElementById("a-gen").addEventListener("click",function(){
var v=function(id){return document.getElementById(id).value.trim();};
var obj={id:"new-001",subject_slug:v("a-sub"),topic_slug:v("a-top"),topic:v("a-top"),
question:v("a-q"),options:[v("a-0"),v("a-1"),v("a-2"),v("a-3")],
answer_index:parseInt(v("a-ans"),10)||0,explanation:v("a-ex"),difficulty:"Moderate",
label:"Practice",exam_categories:["ppsc"],source_note:"Original practice question — verify against standard textbooks"};
document.getElementById("a-out").value=JSON.stringify(obj,null,1);});</script>
</div></section>'''
    page("admin-local/index.html", "Local Content Helper | Pakistan Exam Hub",
         "Local-only JSON snippet helper. Not a public admin panel.", body, indexable=False)

# ---------------- DATA JS / SITEMAP / MAIN ----------------
def build_data_js():
    q = [{k: x[k] for k in ("id","subject_slug","topic_slug","topic","question","options",
                             "answer_index","explanation","difficulty","label","exam_categories","source_note")}
         for x in questions]
    (ROOT / "assets" / "data-questions.js").write_text(
        "window.ET_QUESTIONS=" + json.dumps(q, ensure_ascii=False, separators=(",", ":")) + ";\n" +
        "window.ET_SUBJECTS=" + json.dumps({s["slug"]: s["name"] for s in subjects}) + ";\n", encoding="utf-8")
    idx = []
    for e in exams:
        idx.append({"type": "exam", "title": f'{e["name"]} ({e["short_name"]})',
                    "text": e["description"], "url": f'../exams/{e["slug"]}.html'})
    for s in subjects:
        idx.append({"type": "subject", "title": s["name"], "text": s["description"],
                    "url": f'../subjects/{s["slug"]}.html'})
    for t in topics:
        idx.append({"type": "topic", "title": t["title"],
                    "text": t["summary"] + " " + SUB[t["subject_slug"]]["name"],
                    "url": f'../topics/{t["slug"]}.html'})
    for n in notes:
        idx.append({"type": "note", "title": n["title"], "text": n["summary"],
                    "url": f'../study-notes/{n["slug"]}.html'})
    for x in questions:
        idx.append({"type": "mcq", "title": x["question"],
                    "text": SUB[x["subject_slug"]]["name"] + " " + (x["topic"] or ""),
                    "url": f'../mcqs/index.html?subject={x["subject_slug"]}&topic={x["topic_slug"]}'})
    for title, url, text in [("Past Papers Library", "../past-papers/index.html", "verified past papers filters"),
                             ("Current Affairs", "../current-affairs/index.html", "current affairs categories"),
                             ("Online Mock Tests", "../practice-tests/index.html", "mock test smart practice"),
                             ("Daily Challenge", "../daily-challenge/index.html", "daily mcq challenge"),
                             ("Student Dashboard", "../dashboard/index.html", "dashboard progress weak areas")]:
        idx.append({"type": "page", "title": title, "text": text, "url": url})
    (ROOT / "assets" / "search-index.js").write_text(
        "window.ET_SEARCH_INDEX=" + json.dumps(idx, ensure_ascii=False, separators=(",", ":")) + ";\n",
        encoding="utf-8")
    return len(idx)

def build_seo_files():
    urls = [p for p, t, i in PAGES if i]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sm.append(f"<url><loc>{BASE}{u}</loc></url>")
    sm.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(sm), encoding="utf-8")
    (ROOT / "robots.txt").write_text(
        "User-agent: *\nAllow: /\nDisallow: /admin-local/\nDisallow: /search/\n"
        "Disallow: /dashboard/\nDisallow: /leaderboard/\n"
        f"Sitemap: {BASE}sitemap.xml\n", encoding="utf-8")
    (ROOT / "_headers").write_text(
        "/*\n"
        "  X-Content-Type-Options: nosniff\n"
        "  Referrer-Policy: strict-origin-when-cross-origin\n"
        "  X-Frame-Options: SAMEORIGIN\n"
        "  Permissions-Policy: camera=(), microphone=(), geolocation=()\n"
        "  Content-Security-Policy: default-src 'self'; script-src 'self' 'unsafe-inline'; "
        "style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; "
        "connect-src 'self'; frame-ancestors 'self'; base-uri 'self'; form-action 'self' mailto:\n",
        encoding="utf-8")
    return len(urls)

def main():
    build_home(); build_exams(); build_subjects(); build_notes(); build_mcqs()
    build_past(); build_affairs(); build_practice(); build_dashboard(); build_daily()
    build_leaderboard(); build_search(); build_trust(); build_404_admin()
    n_idx = build_data_js(); n_sm = build_seo_files()
    print(f"pages={len(PAGES)} indexable={n_sm} subjects={len(subjects)} exams={len(exams)} "
          f"topics={len(topics)} questions={len(questions)} notes={len(notes)} search_index={n_idx}")

if __name__ == "__main__":
    main()
