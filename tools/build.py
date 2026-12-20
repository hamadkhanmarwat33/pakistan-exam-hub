#!/usr/bin/env python3
"""Pakistan Exam Hub static site generator. Data in ../data, output = site root.
Usage: python3 tools/build.py   (from site/)"""
import json, pathlib, html, re, datetime, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
BASE = "https://hamadkhanmarwat33.github.io/pakistan-exam-hub/"  # live canonical base (GitHub Pages); switch to pakistanexamhub.pages.dev if Cloudflare Pages is connected (see README)
ANALYTICS_ID = "G-FMQC89J73N"  # GA4 Measurement ID; empty = no tracking
SITE = "Pakistan Exam Hub"
TAGLINE = "Competitive Exam Preparation"
EMAIL = "hamadkhanmarwat33@gmail.com"
# Honest seed date: the whole seed library was first published 8 Dec 2026 (git history).
# Resources without their own dates show this, labelled as the seed-library date.
SEED_DATE = "2026-12-08"
# Pagination thresholds (readability only, never pageview farming):
MCQ_PER_PAGE = 15        # MCQ-reading / solved-paper questions per reader page
LINES_PER_PAGE = 25      # one-liners / fact entries per reader page
READER_WORD_LIMIT = 250  # topic/note pages longer than this split by section (~300 words/page)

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
past = load("past-papers.json")["items"]
def load_affairs():
    """Current-affairs articles for the build. Normal path: the merged file
    data/current-affairs.json (written by tools/merge_ca.py from the split
    files in data/current-affairs/<year>/ — publishable L1/L2 articles plus
    L3 articles under the light path, published ONLY with a prominent
    "Needs Review" label, so listing pages never load the whole CA database).
    Fallback: if the merged file is missing/unreadable, merge the split files
    in memory."""
    try:
        return load("current-affairs.json")["items"]
    except Exception:
        pass
    try:
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
        import merge_ca
        return [merge_ca.normalise_article(rec) for rec, _ in merge_ca.collect_split_records()
                if merge_ca.is_publishable_article(rec)]
    except Exception:
        return []
affairs = load_affairs()

# ---------------- CURRENT-AFFAIRS MONTHLY ARCHIVE (one-liners + MCQs) ----------------
# Split files are the source of truth (tools/merge_ca.py merges ARTICLES only
# into data/current-affairs.json; one-liners/MCQs live ONLY in the split files
# and were never rendered by the build). This loader reads them via
# merge_ca.collect_split_records (validates envelope year/month) and groups
# them by month. Static HTML pages only — no record bodies go into page JS.
MONTH_NAMES = ["", "January", "February", "March", "April", "May", "June",
               "July", "August", "September", "October", "November", "December"]
def month_label(year, month):
    return f"{MONTH_NAMES[month]} {year}"
def load_ca_monthly():
    """{ 'YYYY-MM': {'year','month','one-liners':[...],'mcqs':[...]} } — every
    month present in the split files, sorted by event/publication date."""
    months = {}
    try:
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
        import merge_ca
        records = merge_ca.collect_split_records()
    except Exception:
        return months
    for rec, _src in records:
        rtype = rec.get("record_type")
        if rtype not in ("one-liner", "mcq"):
            continue
        rec = dict(rec)
        rec["verification_status"] = merge_ca.normalise_status(rec)
        key = f'{rec.get("year"):04d}-{rec.get("month"):02d}'
        months.setdefault(key, {"year": rec.get("year"), "month": rec.get("month"),
                                "one-liners": [], "mcqs": []})
        months[key]["one-liners" if rtype == "one-liner" else "mcqs"].append(rec)
    for m in months.values():
        for k in ("one-liners", "mcqs"):
            m[k].sort(key=lambda r: (r.get("event_date") or r.get("publication_date") or "",
                                     r.get("id") or ""))
    return dict(sorted(months.items()))
CA_MONTHS = load_ca_monthly()
CA_MONTH_ARTICLES = {}
for _a in affairs:
    _k = f'{_a.get("year"):04d}-{_a.get("month"):02d}'
    if _k in CA_MONTHS:
        CA_MONTH_ARTICLES.setdefault(_k, []).append(_a)
for _k in CA_MONTH_ARTICLES:
    CA_MONTH_ARTICLES[_k].sort(key=lambda a: (a.get("event_date") or "", a.get("id") or ""))
notifications = load("notifications.json")["items"]
authored_oneliners = load("one-liners.json")["items"] if (DATA/"one-liners.json").exists() else []
authored_facts = load("facts.json")["items"] if (DATA/"facts.json").exists() else []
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
    cat_links = "".join(f'<a href="{p}categories/{c[0]}.html">{esc(c[1])}</a>' for c in CATEGORIES)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="site"><div class="wrap header-in">
<a class="logo" href="{p}index.html">{LOGO}<span>Pakistan Exam Hub<small>{TAGLINE}</small></span></a>
<button class="burger" aria-label="Open navigation menu" aria-expanded="false">☰</button>
<nav class="main" aria-label="Main navigation"><ul>
<li><a href="{p}index.html">Home</a></li>
<li class="has-drop"><button aria-haspopup="true" aria-expanded="false">Competitive Exams ▾</button><div class="drop">
{exam_links}<a href="{p}exams/index.html"><strong>All competitive exams →</strong></a></div></li>
<li class="has-drop"><button aria-haspopup="true" aria-expanded="false">Subjects ▾</button><div class="drop">
{cat_links}<a href="{p}subjects/index.html"><strong>All subjects →</strong></a></div></li>
<li><a href="{p}study-notes/index.html">Study Notes</a></li>
<li><a href="{p}one-liners/index.html">One-Liners</a></li>
<li><a href="{p}mcqs/index.html">MCQs &amp; Explanations</a></li>
<li><a href="{p}past-papers/index.html">Past Papers</a></li>
<li><a href="{p}current-affairs/index.html">Current Affairs</a></li>
<li><a href="{p}search/index.html">Search</a></li>
</ul></nav>
</div></header>'''

def footer(p):
    exam_links = "".join(f'<a href="{p}exams/{e["slug"]}.html">{esc(e["short_name"])}</a>' for e in exams[:10])
    subj_links = "".join(f'<a href="{p}subjects/{s["slug"]}.html">{esc(s["name"])}</a>' for s in subjects[:10])
    return f'''<footer class="site"><div class="wrap"><div class="footer-grid">
<div><h3>Pakistan Exam Hub</h3><p>{TAGLINE}. A notes-first study library for FPSC, PPSC, KPPSC, SPSC, BPSC, CSS, PMS, testing services, police, banking, teaching and other government job tests in Pakistan.</p>
<p>Practice questions are original and labelled. Always confirm official advertisements, syllabus and dates on the official commission website.</p></div>
<div><h3>Examinations</h3>{exam_links}<a href="{p}exams/index.html">All examinations</a></div>
<div><h3>Subjects</h3>{subj_links}<a href="{p}subjects/index.html">All subjects</a></div>
<div><h3>Study Library</h3>
<a href="{p}study-notes/index.html">Study Notes</a><a href="{p}one-liners/index.html">One-Liner Q&amp;A</a>
<a href="{p}facts/index.html">Facts &amp; Figures</a><a href="{p}mcqs/index.html">MCQs with Answers</a>
<a href="{p}past-papers/index.html">Solved Past Papers</a><a href="{p}current-affairs/index.html">Current Affairs Notes</a>
<a href="{p}search/index.html">Search</a></div>
<div><h3>Optional Practice</h3>
<a href="{p}practice-tests/index.html">Mock Tests &amp; Smart Practice</a>
<a href="{p}daily-challenge/index.html">Daily Challenge</a><a href="{p}dashboard/index.html">My Progress (browser-local)</a></div>
<div><h3>About &amp; Trust</h3>
<a href="{p}about.html">About Us</a><a href="{p}contact.html">Contact Us</a>
<a href="{p}privacy-policy.html">Privacy Policy</a><a href="{p}terms.html">Terms and Conditions</a>
<a href="{p}disclaimer.html">Disclaimer</a></div>
</div><div class="footer-bottom">© {datetime.date.today().year} Pakistan Exam Hub. Educational practice material only — not affiliated with FPSC, PPSC, KPPSC, SPSC, BPSC, NTS or any government body.</div>
</div></footer>'''

def ad_slot():
    return ('<div class="ad-slot" aria-hidden="true" style="min-height:90px">Advertisement space — reserved for future ads. '
            'No advertisement is shown here yet.</div>')

def page(path, title, desc, body, indexable=True, extra_scripts=(), jsonld=None, breadcrumbs=None,
         rel_prev=None, rel_next=None):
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
    ga = ""
    if ANALYTICS_ID:
        ga = ('<script async src="https://www.googletagmanager.com/gtag/js?id=' + ANALYTICS_ID + '"></script>'
              '<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}'
              "gtag('js',new Date());gtag('config','" + ANALYTICS_ID + "',{anonymize_ip:true});</script>")
    scripts = "".join(f'<script src="{p}assets/{s}" defer></script>' for s in extra_scripts)
    doc = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{BASE}{path}">
{f'<link rel="prev" href="{BASE}{rel_prev}">' if rel_prev else ''}{f'<link rel="next" href="{BASE}{rel_next}">' if rel_next else ''}
{'<meta name="robots" content="noindex, follow">' if not indexable else ''}
<meta property="og:type" content="website"><meta property="og:site_name" content="{SITE}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{BASE}{path}">
<link rel="icon" href="{p}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{p}assets/style.css">{ld}{ga}</head>
<body>{header(p)}{crumbs}<main id="main">{body}</main>{footer(p)}
<script src="{p}assets/app.js" defer></script><script src="{p}assets/reader.js" defer></script><script src="{p}assets/listing.js" defer></script>{scripts}</body></html>'''
    out = ROOT / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")
    PAGES.append((path, title, indexable))

def head_block(h1, lead):
    return f'<div class="page-head"><div class="wrap"><h1>{esc(h1)}</h1><p class="lead">{lead}</p></div></div>'

def exam_card(p, e):
    n = sum(1 for q in questions if e["slug"] in q.get("exam_categories", []))
    return (f'<a class="card" href="{p}exams/{e["slug"]}.html"><h3>{esc(e["name"])}</h3>'
            f'<p>{esc(e["description"][:150])}…</p><span class="meta">{n} related MCQs with answers · syllabus outline · study subjects</span></a>')

def subject_card(p, s):
    return (f'<a class="card" href="{p}subjects/{s["slug"]}.html"><h3>{esc(s["name"])}</h3><p>{esc(s["description"])}</p>'
            f'<span class="meta">{len(topics_by_subject.get(s["slug"], []))} topic notes · {len(q_by_subject.get(s["slug"], []))} MCQs with answers · one-liners</span></a>')


# Main study categories mapped from the real 24 subjects (no invented categories).
CATEGORIES = [
 ("english", "English", "Grammar, vocabulary and composition — the highest-weight subject in most tests.",
  ["english-grammar", "english-vocabulary", "precis-and-composition"], "book"),
 ("pakistan", "Pakistan Affairs & Studies", "Pakistan movement, constitution, geography and governance.",
  ["pakistan-affairs", "pakistan-studies", "constitution-and-governance"], "flag"),
 ("general-knowledge", "General Knowledge & World", "World GK, geography, history, organisations, economics and law basics.",
  ["general-knowledge", "geography", "world-history", "international-relations", "economics", "political-science", "basic-law"], "globe"),
 ("islamic-studies", "Islamic Studies", "Quran, Seerah, pillars, Islamic history and ethics.",
  ["islamic-studies"], "moon"),
 ("science", "Everyday & General Science", "Human body, physics, chemistry, biology, earth and space basics.",
  ["everyday-science", "general-science"], "flask"),
 ("computer", "Computer & IT", "Computer fundamentals, MS Office, internet, security and abbreviations.",
  ["computer-science", "information-technology"], "monitor"),
 ("maths-reasoning", "Mathematics & Reasoning", "Arithmetic, quantitative aptitude, analytical and logical reasoning.",
  ["mathematics", "quantitative-aptitude", "analytical-reasoning", "logical-reasoning", "general-intelligence"], "sigma"),
 ("current-affairs", "Current Affairs", "Concepts behind the news plus dated, sourced current-affairs notes.",
  ["current-affairs"], "news"),
]
CAT_OF = {slug: (cslug, cname) for cslug, cname, _, slugs, _ in CATEGORIES for slug in slugs}
ICONS = {
 "book": '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 19a2 2 0 0 1 2-2h13"/>',
 "flag": '<path d="M5 21V4"/><path d="M5 4h13l-2.5 4L18 12H5"/>',
 "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.7 3.8 9S14.5 18.4 12 21c-2.5-2.6-3.8-5.7-3.8-9S9.5 5.6 12 3z"/>',
 "moon": '<path d="M20 13.5A8.5 8.5 0 1 1 10.5 4a7 7 0 0 0 9.5 9.5z"/>',
 "flask": '<path d="M10 3h4M10 3v6l-5.5 9A2 2 0 0 0 6.2 21h11.6a2 2 0 0 0 1.7-3L14 9V3"/><path d="M8 15h8"/>',
 "monitor": '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M9 20h6M12 16v4"/>',
 "sigma": '<path d="M17 5H8l6 7-6 7h9"/>',
 "news": '<path d="M4 5h13v14H6a2 2 0 0 1-2-2z"/><path d="M17 9h3v8a2 2 0 0 1-2 2"/><path d="M7 9h7M7 13h7M7 17h4"/>',
 "note": '<path d="M6 3h9l4 4v14H6z"/><path d="M15 3v4h4M9 12h6M9 16h6"/>',
 "bolt": '<path d="M13 2 4 14h6l-1 8 9-12h-6z"/>',
 "check": '<circle cx="12" cy="12" r="9"/><path d="m8.5 12.5 2.5 2.5 4.5-5.5"/>',
 "archive": '<rect x="3" y="4" width="18" height="5" rx="1"/><path d="M5 9v10h14V9M10 13h4"/>',
 "landmark": '<path d="M3 21h18M5 21v-9M9.5 21v-9M14.5 21v-9M19 21v-9M2.5 12 12 4l9.5 8z"/>',
}
def icon(name):
    return (f'<span class="cat-icon" aria-hidden="true"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg></span>')
def cat_counts(slugs):
    t = sum(len(topics_by_subject.get(x, [])) for x in slugs)
    q = sum(len(q_by_subject.get(x, [])) for x in slugs)
    n = sum(len(notes_by_subject.get(x, [])) for x in slugs)
    return t, q, n
def category_card(p, c):
    cslug, cname, desc, slugs, ic = c
    t, q, n = cat_counts(slugs)
    return (f'<div class="card cat-card">{icon(ic)}<h3>{esc(cname)}</h3><p>{esc(desc)}</p>'
            f'<span class="meta">{len(slugs)} subjects · {t} topic notes · {q} MCQs with answers · {q} one-liners'
            + (f' · {n} study notes' if n else '') + '</span>'
            f'<p style="margin-top:12px"><a class="btn small" href="{p}categories/{cslug}.html">Explore {esc(cname)}</a></p></div>')

# ---------------- READER / PAGINATION / LATEST ----------------
def fmt_date(iso):
    try:
        return datetime.date.fromisoformat(str(iso)).strftime("%d %b %Y")
    except Exception:
        return str(iso or "")

def res_dates(item):
    """(published, updated, is_seed) — real record dates only; seed fallback labelled."""
    pub = item.get("published_date") or item.get("publication_date")
    upd = item.get("updated_date") or item.get("review_date") or pub
    if not pub:
        return SEED_DATE, SEED_DATE, True
    return pub, upd or pub, False

def date_line(item):
    pub, upd, seed = res_dates(item)
    if seed:
        return f'Published {fmt_date(pub)} (seed library) · Last updated {fmt_date(upd)}'
    s = f'Published {fmt_date(pub)}'
    if upd != pub:
        s += f' · Last updated {fmt_date(upd)}'
    return s

def chunks(items, per):
    return [items[i:i + per] for i in range(0, len(items), per)] or [[]]

def page_path(base, n):
    """base = 'one-liners/english-grammar' -> page 1 .html, page n -page-n.html"""
    return f"{base}.html" if n == 1 else f"{base}-page-{n}.html"

def pagination_nav(p, base, current, total, contents_url, contents_label="Contents"):
    if total <= 1:
        return (f'<nav class="pagination" aria-label="Reader pages">'
                f'<a href="{p}{contents_url}">← Back to {esc(contents_label)}</a></nav>')
    nums = ""
    for n in range(1, total + 1):
        if n == current:
            nums += f'<span class="pg current" aria-current="page">{n}</span>'
        else:
            nums += f'<a class="pg" href="{p}{page_path(base, n)}">{n}</a>'
    prev = (f'<a class="pg wide" href="{p}{page_path(base, current - 1)}" rel="prev">← Previous</a>'
            if current > 1 else '<span class="pg wide disabled">← Previous</span>')
    nxt = (f'<a class="pg wide" href="{p}{page_path(base, current + 1)}" rel="next">Next →</a>'
           if current < total else '<span class="pg wide disabled">Next →</span>')
    return (f'<nav class="pagination" aria-label="Reader pages">{prev}'
            f'<span class="pg-nums">{nums}</span>'
            f'<span class="pg-of">Page {current} of {total}</span>{nxt}'
            f'<a class="pg wide" href="{p}{contents_url}">Back to {esc(contents_label)}</a></nav>')

def reader_toolbar(resource_id=None, title=None, page=1, total=1):
    rid = esc(resource_id) if resource_id else ""
    rtitle = esc(title) if title else ""
    bm = (f'<button type="button" data-reader="bookmark" aria-pressed="false" aria-label="Bookmark this resource">☆ Bookmark</button>'
          if resource_id else "")
    return f'''<div class="reader-progress" aria-hidden="true"><div id="reader-progress-bar"></div></div>
<div class="reader-toolbar" role="toolbar" aria-label="Reading tools" data-resource-id="{rid}" data-resource-title="{rtitle}" data-page="{page}" data-total="{total}">
<span class="rt-label">Reading tools</span>
<button type="button" data-reader="font-dec" aria-label="Decrease font size">A−</button>
<button type="button" data-reader="font-inc" aria-label="Increase font size">A+</button>
<button type="button" data-reader="font-reset" aria-label="Reset font size to default">Reset</button>
<button type="button" data-reader="theme" aria-label="Cycle reading theme: light, comfort, dark">Theme: Light theme</button>
{bm}
<span class="rt-search"><label class="skip" for="reader-q">Search within this resource</label>
<input id="reader-q" type="search" placeholder="Search in this resource…">
<button type="button" data-reader="search">Find</button>
<button type="button" data-reader="search-next" aria-label="Next match">↓</button>
<span id="reader-q-count" aria-live="polite"></span></span>
<span class="reader-progress-text" id="reader-progress-text" aria-live="polite">0% read</span></div>'''

def reader_shell(p, *, meta_html, toc, content_html, source_html="",
                 prev_res=None, next_res=None, pagination_html="",
                 resource_id=None, resource_title=None, page_no=1, total_pages=1):
    """prev_res/next_res: (url_path, label) or None.
    toc: [(href, label)] — hrefs are complete relative links from this page
    (may point at another page of the same resource, e.g. a section on page 2)."""
    toc_html = ""
    if len(toc) > 1:
        toc_html = ('<details class="reader-toc-wrap" open><summary>Contents</summary>'
                    '<nav class="reader-toc" aria-label="Table of contents"><ol>'
                    + "".join(f'<li><a href="{esc(h)}">{esc(t)}</a></li>' for h, t in toc)
                    + "</ol></nav></details>")
    pn = ""
    if prev_res or next_res:
        pn = '<nav class="reader-prevnext" aria-label="Previous and next resource">'
        pn += (f'<a href="{p}{prev_res[0]}">← Previous resource<br><strong>{esc(prev_res[1])}</strong></a>'
               if prev_res else "<span></span>")
        pn += (f'<a class="next" href="{p}{next_res[0]}">Next resource →<br><strong>{esc(next_res[1])}</strong></a>'
               if next_res else "<span></span>")
        pn += "</nav>"
    return f'''<section class="block"><div class="wrap">
{reader_toolbar(resource_id, resource_title, page_no, total_pages)}
<p class="reader-meta">{meta_html}</p>
{toc_html}
<article class="reader-body" id="reader-body">
{content_html}
</article>
{source_html}
{pagination_html}
{pn}
{ad_slot()}
</div></section>'''

def source_block(item, default_note="", verification_label=None):
    bits = []
    note = item.get("source_note") or default_note
    if note:
        bits.append(esc(note))
    if item.get("source_url"):
        bits.append(f'Source: <a href="{esc(item["source_url"])}" target="_blank" rel="noopener">{esc(item["source_url"])}</a>')
    if verification_label is not None:
        # Caller-supplied human label (CA detail pages pass
        # verification_badge(it)) — readers see "Verified …" /
        # "Needs Review …", never a raw status code.
        bits.append(verification_label)
    elif item.get("verification_status"):
        bits.append(f'Verification status: {esc(item["verification_status"])}')
    bits.append(date_line(item))
    return ('<aside class="reader-source"><h2>Source &amp; verification</h2><p>'
            + " · ".join(bits) + "</p></aside>")

def sort_control(target_id):
    return (f'<p class="sort-row"><label>Sort by <select data-sort-for="{target_id}">'
            '<option value="latest" selected>Latest first</option>'
            '<option value="oldest">Oldest first</option>'
            '<option value="az">A–Z</option></select></label></p>')

def card_attrs(title, item):
    pub, upd, _ = res_dates(item)
    return f'data-title="{esc(title.lower())}" data-published="{pub}" data-updated="{upd}"'

def verification_badge(it):
    """Human-readable verification label for a current-affairs article.
    L1/L2 render as "Verified"; L3 renders ONLY as the prominent amber
    "Needs Review — verify from official source" label (light path) and is
    never presented as verified/established fact. Uses the existing
    .badge.green / .badge.amber styles (assets/style.css); no new CSS."""
    vs = it.get("verification_status") or ""
    if vs == "L1_OFFICIAL":
        return '<span class="badge green">Verified — Official Source</span>'
    if vs == "L2_MULTI_SOURCE":
        return '<span class="badge green">Verified — Multiple Sources</span>'
    if vs == "L3_NEEDS_REVIEW":
        return '<span class="badge amber">Needs Review — verify from official source</span>'
    return f'<span class="badge grey">{esc(vs)}</span>' if vs else ""

L3_NOTICE = ('<div class="notice"><strong>Needs Review — verify from official source.</strong> '
             'This fact is not yet fully verified. Please check it against the official source '
             'linked in Sources below before relying on it for your exam.</div>')

# Resource registry for Recently Updated / latest-first listings.
# Each: id, type, title, category, subject_slug, url, published, updated, seed
def build_resources():
    out = []
    def add(rid, rtype, title, subject_slug, url, item):
        pub, upd, seed = res_dates(item)
        cat = CAT_OF.get(subject_slug, ("", ""))[1] if subject_slug else ""
        out.append({"id": rid, "type": rtype, "title": title, "category": cat,
                    "subject_slug": subject_slug, "url": url,
                    "published": pub, "updated": upd, "seed": seed,
                    # CA items only: carried so latest-cards can show the
                    # same Verified / Needs Review label as affairs cards.
                    "verification_status": item.get("verification_status") if rtype == "Current affairs" else None})
    for t in topics:
        add("topic-" + t["slug"], "Topic notes", t["title"], t["subject_slug"],
            f'topics/{t["slug"]}.html', t)
    for n in notes:
        add("note-" + n["slug"], "Study note", n["title"], n["subject_slug"],
            f'study-notes/{n["slug"]}.html', n)
    for s_ in subjects:
        if q_by_subject.get(s_["slug"]):
            add("mcqs-" + s_["slug"], "MCQs with answers", s_["name"] + " MCQs with answers",
                s_["slug"], f'mcqs/{s_["slug"]}.html', {})
            add("oneliners-" + s_["slug"], "One-liner Q&A", s_["name"] + " one-liner Q&A",
                s_["slug"], f'one-liners/{s_["slug"]}.html', {})
    for it in past:
        add("past-" + str(it["id"]), "Solved past paper", it.get("title") or str(it["id"]),
            it.get("subject_slug"), f'past-papers/{it["id"]}.html', it)
    for it in affairs:
        add("ca-" + str(it["id"]), "Current affairs", it["headline"],
            "current-affairs", f'current-affairs/{it["id"]}.html', it)
    # Latest first; seed items share one honest date, so keep stable type/title order within it.
    out.sort(key=lambda r: (r["updated"], r["published"]), reverse=True)
    return out

RESOURCES = build_resources()

def emit_reader_pages(p, base, title, desc, h1, lead, meta_html, sections, item,
                      prev_res, next_res, contents_url, contents_label,
                      breadcrumbs, jsonld=None, default_source_note="",
                      source_html=None):
    """sections: [(anchor, label, html, word_count)]. Splits by whole sections only
    when total words exceed READER_WORD_LIMIT; short resources stay one page.
    source_html: optional pre-built "Source & verification" aside; when None
    (all existing callers) the default source_block(item) is used."""
    total_words = sum(w for _, _, _, w in sections)
    groups = [sections]
    if total_words > READER_WORD_LIMIT:
        groups, cur, cur_w = [], [], 0
        for sec in sections:
            if cur and cur_w + sec[3] > 300:
                groups.append(cur); cur, cur_w = [], 0
            cur.append(sec); cur_w += sec[3]
        if cur:
            groups.append(cur)
    total = len(groups)
    # Full table of contents: every section, linked to the exact page that holds it.
    toc_all = []
    for gi, group in enumerate(groups, 1):
        for a, label, _, _ in group:
            toc_all.append((f"{p}{page_path(base, gi)}#{a}", label))
    for i, group in enumerate(groups, 1):
        content = "".join(f'<h2 id="{esc(a)}">{esc(label)}</h2>{html_}'
                          for a, label, html_, _ in group)
        body = head_block(h1 + (f" — Page {i} of {total}" if total > 1 else ""), lead)
        body += reader_shell(
            p, meta_html=meta_html + (f' · Page {i} of {total}' if total > 1 else ""),
            toc=toc_all,
            content_html=content,
            source_html=(source_html if source_html is not None
                         else source_block(item, default_source_note)),
            prev_res=prev_res, next_res=next_res,
            pagination_html=pagination_nav(p, base, i, total, contents_url, contents_label),
            resource_id=base, resource_title=h1, page_no=i, total_pages=total)
        page(page_path(base, i),
             title + (f" — Page {i} of {total}" if total > 1 else ""),
             desc + (f" Page {i} of {total}." if total > 1 else ""),
             body, jsonld=jsonld if i == 1 else None, breadcrumbs=breadcrumbs,
             rel_prev=page_path(base, i - 1) if i > 1 else None,
             rel_next=page_path(base, i + 1) if i < total else None)
    return total

def latest_cards(p, n=8, subject_slugs=None):
    items = [r for r in RESOURCES
             if subject_slugs is None or r["subject_slug"] in subject_slugs][:n]
    cards = ""
    for r in items:
        cards += (f'<a class="card" href="{p}{r["url"]}" data-title="{esc(r["title"].lower())}" '
                  f'data-published="{r["published"]}" data-updated="{r["updated"]}">'
                  f'<span class="badge">{esc(r["type"])}</span>'
                  + (f'<span class="badge grey">{esc(r["category"])}</span>' if r["category"] else "")
                  + (verification_badge(r) if r["type"] == "Current affairs" and r.get("verification_status") else "")
                  + f'<h3>{esc(r["title"])}</h3>'
                  f'<span class="meta">{"Seed library · " if r["seed"] else ""}'
                  f'Published {fmt_date(r["published"])} · Updated {fmt_date(r["updated"])}</span></a>')
    return cards

# ---------------- HOME ----------------
def build_home():
    p = ""
    ca_oneliners = sum(len(m["one-liners"]) for m in CA_MONTHS.values())
    ca_mcqs = sum(len(m["mcqs"]) for m in CA_MONTHS.values())
    total_oneliners = len(questions) + ca_oneliners
    total_mcqs = len(questions) + ca_mcqs
    lib = [
      ("note", "Study Notes", f"{len(notes)} revision notes plus {len(topics)} topic-wise explanations with key points, examples and common mistakes.", "study-notes/index.html", "Read study notes"),
      ("bolt", "One-Liner Q&A", f"{total_oneliners:,} short question → answer lines — {len(questions)} grouped by subject plus {ca_oneliners:,} dated current-affairs one-liners — for memorisation and last-day revision.", "one-liners/index.html", "Read one-liners"),
      ("check", "MCQs & Explanations", f"{total_mcqs:,} important MCQs shown with options, correct answers and explanations — {len(questions)} by subject plus {ca_mcqs:,} current-affairs MCQs — readable, no test session needed.", "mcqs/index.html", "Read MCQs with answers"),
      ("archive", "Solved Past Papers", "Only verifiably sourced papers, with source and verification status shown. Nothing fabricated.", "past-papers/index.html", "Past papers library"),
      ("news", "Current Affairs", f"{len(affairs)} dated, sourced current-affairs articles, plus {ca_oneliners:,} one-liners and {ca_mcqs:,} MCQs by month.", "current-affairs/index.html", "Current affairs notes"),
      ("landmark", "Competitive Exams", f"{len(exams)} examination categories — FPSC, PPSC, KPPSC, SPSC, BPSC, CSS, PMS, testing services and more — with syllabus outlines.", "exams/index.html", "Explore exams"),
    ]
    lib_cards = "".join(
        f'<div class="card cat-card">{icon(ic)}<h3>{esc(t)}</h3><p>{esc(d)}</p>'
        f'<p style="margin-top:12px"><a class="btn small" href="{u}">{esc(b)}</a></p></div>'
        for ic, t, d, u, b in lib)
    if notifications:
        notif = '<section class="block"><div class="wrap"><h2>Latest verified notifications</h2><div class="grid">' + "".join(
            f'<div class="card"><span class="badge">{esc(n.get("organization",""))}</span><h3>{esc(n["title"])}</h3>'
            f'<p class="meta">Announced {esc(n.get("announcement_date",""))}'
            + (f' · Last date {esc(n["last_date"])}' if n.get("last_date") else "")
            + f' · {esc(n.get("verification_status",""))}</p>'
            + (f'<p><a href="{esc(n["official_url"])}" target="_blank" rel="noopener">Official source</a></p>' if n.get("official_url") else "")
            + "</div>" for n in notifications[:6]) + "</div></div></section>"
    else:
        notif = ""
    body = f'''<div class="hero"><div class="wrap">
<h1>Pakistan's competitive exam study library</h1>
<p>Notes, one-liners, important facts and MCQs with answers and explanations for FPSC, PPSC, KPPSC, SPSC, BPSC, CSS, PMS, NTS and other government job tests. Prepare by reading — no timed test session needed to learn.</p>
<form class="hero-search" action="search/index.html" method="get" role="search">
<label class="skip" for="hq">Search subjects, topics, notes and MCQs</label>
<input id="hq" name="q" type="search" placeholder="Search subjects, topics, notes, MCQs…">
<button class="btn" type="submit">Search</button></form>
<div class="hero-stats">
<div><b>{len(subjects)}</b>subjects</div>
<div><b>{len(topics)}</b>topic notes</div>
<div><b>{total_mcqs:,}</b>MCQs with answers</div>
<div><b>{total_oneliners:,}</b>one-liner Q&amp;A</div>
<div><b>{len(notes)}</b>study notes</div></div></div></div>

<section class="block"><div class="wrap">
<h2>Browse by category</h2>
<p class="lead">Start with a main category, then move to its subjects, topic notes, one-liners and MCQs.</p>
<div class="grid wide">{''.join(category_card(p, c) for c in CATEGORIES)}</div>
</div></section>

<section class="block alt"><div class="wrap">
<h2>Recently updated</h2>
<p class="lead">Latest study material first. New notes, one-liners, MCQs and solved papers appear here as soon as they are published — with their real publication and update dates. Seed-library material was first published {fmt_date(SEED_DATE)}.</p>
<div class="grid wide">{latest_cards(p, 8)}</div>
</div></section>

<section class="block"><div class="wrap">
<h2>The study library</h2>
<div class="grid wide">{lib_cards}</div>
</div></section>
{notif}
<div class="wrap">{ad_slot()}</div>

<section class="block"><div class="wrap"><div class="two-col"><div>
<h2>How to prepare with this library</h2><ol>
<li>Choose your category and subjects above.</li>
<li>Read the topic notes — explanation, key points, examples, common mistakes.</li>
<li>Memorise one-liners and important facts for each subject.</li>
<li>Read MCQs with answers and explanations until concepts stick.</li>
<li>Check your exam page for the syllabus outline, then confirm official details on the commission website.</li></ol></div>
<div class="card"><h3>Honesty-first content</h3>
<p>Practice MCQs are original and labelled. Syllabus pages are indicative outlines unless verified. Past papers, notifications and current affairs are only published with sources — empty sections stay honestly empty rather than filled with invented material.</p>
<p class="meta">Optional self-check practice (mock tests) is available in the footer — reading always comes first here.</p></div>
</div></div></section>'''
    ld = [{"@context": "https://schema.org", "@type": "Organization", "name": SITE, "url": BASE,
           "description": TAGLINE + " — a notes-first study library for Pakistan competitive exams."},
          {"@context": "https://schema.org", "@type": "WebSite", "name": SITE, "url": BASE,
           "potentialAction": {"@type": "SearchAction",
                               "target": BASE + "search/index.html?q={search_term_string}",
                               "query-input": "required name=search_term_string"}}]
    page("index.html", "Pakistan Exam Hub — Notes, One-Liners & MCQs with Answers for FPSC, PPSC, CSS",
         "Notes-first study library for Pakistan competitive exams: subject notes, topic explanations, one-liner Q&A, important facts and MCQs with answers and explanations for FPSC, PPSC, KPPSC, SPSC, BPSC, CSS, PMS and NTS.",
         body, jsonld=ld)

def build_categories():
    p = "../"
    for cslug, cname, desc, slugs, ic in CATEGORIES:
        t, q, n = cat_counts(slugs)
        sub_cards = ""
        for slug in slugs:
            s_ = SUB[slug]
            sub_cards += (f'<div class="card"><h3>{esc(s_["name"])}</h3><p>{esc(s_["description"])}</p>'
                          f'<span class="meta">{len(topics_by_subject.get(slug, []))} topic notes · '
                          f'{len(q_by_subject.get(slug, []))} MCQs with answers · {len(q_by_subject.get(slug, []))} one-liners'
                          + (f' · {len(notes_by_subject.get(slug, []))} study notes' if notes_by_subject.get(slug) else '') + '</span>'
                          f'<p style="margin-top:12px"><a class="btn small" href="{p}subjects/{slug}.html">Explore {esc(s_["name"])}</a> '
                          f'<a class="btn small ghost" href="{p}one-liners/{slug}.html">One-liners</a> '
                          f'<a class="btn small ghost" href="{p}mcqs/{slug}.html">MCQs</a></p></div>')
        topic_links = ""
        for slug in slugs:
            ts = topics_by_subject.get(slug, [])
            if ts:
                topic_links += f'<h3 style="margin-top:20px">{esc(SUB[slug]["name"])} topics</h3><div class="chip-row">' + \
                    "".join(f'<a class="chip" href="{p}topics/{x["slug"]}.html">{esc(x["title"])}</a>' for x in ts) + "</div>"
        body = head_block(f"{cname} — Notes, One-Liners & MCQs",
                          f"{desc} {len(slugs)} subjects, {t} topic notes, {q} MCQs with answers and {q} one-liner Q&A.")
        body += f'''<section class="block"><div class="wrap">
<h2>Recently updated in {esc(cname)}</h2>
<div class="grid wide">{latest_cards(p, 6, set(slugs))}</div>
<h2 style="margin-top:28px">Subjects in {esc(cname)}</h2><div class="grid wide">{sub_cards}</div>
{topic_links}
{ad_slot()}</div></section>'''
        page(f"categories/{cslug}.html",
             f"{cname} Category — Subjects, Notes, One-Liners & MCQs | Pakistan Exam Hub",
             f"{desc} {t} topic notes, {q} MCQs with answers and explanations, and one-liner revision for Pakistan competitive exams.",
             body, breadcrumbs=[("Home", "index.html"), ("Subjects", "subjects/index.html"), (cname, None)])


# ---------------- EXAMS ----------------
def build_exams():
    p = "../"
    groups = [("Public service commissions", ["fpsc", "ppsc", "kppsc", "spsc", "bpsc"]),
              ("CSS & PMS", ["css", "pms"]),
              ("Testing services", ["nts", "ots", "pts", "sts"]),
              ("Agencies & forces", ["police", "fia", "asf", "anf", "armed-forces"]),
              ("Other recruitment", ["federal-government", "banking", "teaching", "other-public-sector"])]
    body = head_block("All Examinations — Pakistan Competitive Exam Directory",
        "Every major competitive examination and recruitment test category in Pakistan. Open a category for its preparation outline, subjects to study, notes, one-liners and MCQs with answers.")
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
         "Prepare for NTS, OTS, PTS and STS recruitment tests in Pakistan with subject notes, one-liners and MCQs with answers and explanations.",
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
            f'<td><a href="{p}mcqs/{s["slug"]}.html">{len(q_by_subject.get(s["slug"], []))} MCQs with answers</a></td>'
            f'<td><a href="{p}one-liners/{s["slug"]}.html">One-liners</a></td></tr>' for s in subs)
        body = head_block(f'{e["name"]} ({e["short_name"]}) — Test Preparation',
                          esc(e["description"]))
        body += f'''<section class="block"><div class="wrap"><div class="two-col"><div>
<h2>Syllabus &amp; preparation outline</h2>
<div class="notice"><strong>{esc(e["syllabus_note"])}</strong> The subject areas below are typical preparation areas for this category, linked to our study modules and practice questions. They are not a substitute for the official syllabus.</div>
<div class="table-scroll"><table><thead><tr><th>Preparation area</th><th>Modules</th><th>MCQs with answers</th><th>One-liners</th></tr></thead>
<tbody>{syllabus_rows}</tbody></table></div>
<h2>Eligibility, marks &amp; duration</h2>
<div class="table-scroll"><table><tbody>
<tr><th>Conducting authority</th><td>{esc(e["conducting_authority"])}</td></tr>
<tr><th>Eligibility</th><td>{esc(e["eligibility"])} — qualification, age and domicile requirements are announced per post. We do not guess them here.</td></tr>
<tr><th>Total marks / pattern</th><td>{esc(e["marks"])}</td></tr>
<tr><th>Duration</th><td>{esc(e["duration"])}</td></tr>
<tr><th>Official source</th><td>{official}</td></tr>
</tbody></table></div>
<h2>Study material for {esc(e["short_name"])}</h2>
<p>{n_q} of our MCQs are tagged relevant to this category. Read them with answers and explanations, study the subject notes above, and revise the one-liners — no timed session needed.</p>
<p><a class="btn" href="{p}mcqs/index.html?category={e["slug"]}">Read related MCQs with answers</a>
<a class="btn secondary" href="{p}one-liners/index.html">One-liner revision</a>
<a class="btn ghost" href="{p}past-papers/index.html">Solved past papers</a></p>
<p class="meta">Optional self-check: <a href="{p}practice-tests/index.html?category={e["slug"]}&title={esc(e["short_name"])}+Practice+Mock">illustrative mock test</a> (configurable; not the official pattern).</p>
{ad_slot()}
</div><aside>
<div class="card"><h3>Related subjects</h3><ul class="tight">
{''.join(f'<li><a href="{p}subjects/{s["slug"]}.html">{esc(s["name"])}</a></li>' for s in subs)}</ul></div>
<div class="card" style="margin-top:16px"><h3>Notifications</h3>
{''.join(f'<p><strong>{esc(n["title"])}</strong><br><span class="meta">Announced {esc(n.get("announcement_date",""))}' + (f' · Last date {esc(n["last_date"])}' if n.get("last_date") else "") + f' · {esc(n.get("verification_status",""))}</span>' + (f'<br><a href="{esc(n["official_url"])}" target="_blank" rel="noopener">Official source</a>' if n.get("official_url") else "") + '</p>' for n in notifications if n.get("exam_slug")==e["slug"]) or f'<p>No verified {esc(e["short_name"])} notifications are published here yet. Always confirm announcements and last dates on the official source above.</p>'}</div>
<div class="card" style="margin-top:16px"><h3>Other examinations</h3><ul class="tight">
{''.join(f'<li><a href="{x["slug"]}.html">{esc(x["short_name"])}</a></li>' for x in exams if x["slug"] != e["slug"])}</ul></div>
</aside></div></div></section>'''
        page(f'exams/{e["slug"]}.html',
             f'{e["short_name"]} Preparation — Syllabus Outline, Notes, One-Liners & MCQs with Answers | Pakistan Exam Hub',
             f'Prepare for {e["name"]} ({e["short_name"]}) by reading: indicative syllabus outline, subject notes, one-liners and {n_q} related MCQs with answers and explanations. Confirm official details on the official website.',
             body, breadcrumbs=[("Home", "index.html"), ("Examinations", "exams/index.html"), (e["short_name"], None)])

# ---------------- SUBJECTS & TOPICS ----------------
def build_subjects():
    p = "../"
    groups = {}
    for s in subjects: groups.setdefault(s["group"], []).append(s)
    body = head_block("All Subjects — Subject-wise Exam Preparation",
        f"{len(subjects)} subjects covering English, Pakistan Affairs, General Knowledge, Islamic Studies, science, computer, mathematics and reasoning — with topic modules and practice MCQs.")
    body += '<section class="block"><div class="wrap"><h2>Browse by category</h2><div class="grid wide">' + \
            "".join(category_card(p, c) for c in CATEGORIES) + "</div>"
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
            f'<a class="card" href="{p}topics/{t["slug"]}.html" {card_attrs(t["title"], t)}><h3>{esc(t["title"])}</h3><p>{esc(t["summary"])}</p>'
            f'<span class="meta">{len(q_by_topic.get(t["slug"], []))} practice MCQs · {date_line(t)}</span></a>' for t in ts) or \
            '<div class="empty"><h3>Topic modules coming soon</h3><p>Use the practice MCQs and study notes below meanwhile.</p></div>'
        body = head_block(f'{s["name"]} — Preparation, Topics & MCQs', esc(s["description"]))
        body += f'''<section class="block"><div class="wrap">
<p><a class="btn" href="{p}mcqs/{s["slug"]}.html">Read {len(q_by_subject.get(s["slug"], []))} {esc(s["name"])} MCQs with answers</a>
<a class="btn secondary" href="{p}one-liners/{s["slug"]}.html">{esc(s["name"])} one-liners</a>
<a class="btn ghost" href="{p}study-notes/index.html">Study notes</a></p>
<h2>Topic notes</h2>{sort_control("topic-grid")}<div class="grid" id="topic-grid" data-sortable>{topic_cards}</div>
<h2 style="margin-top:30px">Recently updated in {esc(s["name"])}</h2>
<div class="grid wide">{latest_cards(p, 6, {s["slug"]})}</div>
<h2 style="margin-top:30px">Revision guidance</h2><p>{esc(s["revision_guidance"])}</p>
{('<h2>Study notes</h2><div class="grid">' + ''.join(f'<a class="card" href="{p}study-notes/{n["slug"]}.html"><span class="badge">{esc(n["type"])}</span><h3>{esc(n["title"])}</h3><p>{esc(n["summary"])}</p></a>' for n in ns) + '</div>') if ns else ''}
<h2 style="margin-top:30px">Relevant examinations</h2>
<div class="chip-row">{''.join(f'<a class="chip" href="{p}exams/{x}.html">{esc(EXAM[x]["short_name"])}</a>' for x in s["related_exams"] if x in EXAM)}</div>
{ad_slot()}</div></section>'''
        page(f'subjects/{s["slug"]}.html',
             f'{s["name"]} Notes, One-Liners & MCQs with Answers | Pakistan Exam Hub',
             f'{s["description"]} {len(ts)} topic notes, one-liner Q&A and {len(q_by_subject.get(s["slug"], []))} MCQs with answers and explanations to read and revise.',
             body, breadcrumbs=[("Home", "index.html"), ("Subjects", "subjects/index.html"),
                                (CAT_OF[s["slug"]][1], f'categories/{CAT_OF[s["slug"]][0]}.html'), (s["name"], None)])
    # topic pages — dedicated reader pages, section-paginated when long
    for idx, t in enumerate(topics):
        s = SUB[t["subject_slug"]]
        qs = q_by_topic.get(t["slug"], [])
        sample_html = "".join(mcq_reading_html(q, p, i + 1) for i, q in enumerate(qs[:5]))
        sibs = topics_by_subject[t["subject_slug"]]
        pos = sibs.index(t)
        prev_res = (f'topics/{sibs[pos-1]["slug"]}.html', sibs[pos-1]["title"]) if pos > 0 else None
        next_res = (f'topics/{sibs[pos+1]["slug"]}.html', sibs[pos+1]["title"]) if pos < len(sibs) - 1 else None
        def wc(*parts): return len(" ".join(parts).split())
        sections = [
            ("explanation", "Explanation",
             "".join(f"<p>{esc(x)}</p>" for x in t["explanation"]), wc(*t["explanation"])),
            ("key-points", "Key points to remember",
             '<ul class="tight key-facts">' + "".join(f"<li>{esc(x)}</li>" for x in t["key_points"]) + "</ul>",
             wc(*t["key_points"])),
            ("examples", "Examples",
             "".join(f'<div class="card" style="margin-bottom:12px"><h3>{esc(e["title"])}</h3><p>{esc(e["body"])}</p></div>' for e in t["examples"]),
             wc(*[e["body"] for e in t["examples"]])),
            ("common-mistakes", "Common mistakes",
             '<ul class="tight">' + "".join(f"<li>{esc(x)}</li>" for x in t["common_mistakes"]) + "</ul>",
             wc(*t["common_mistakes"])),
            ("mcqs", f'Important MCQs on this topic — with answers ({len(qs)})',
             (sample_html or '<div class="empty"><h3>No practice questions for this topic yet</h3></div>')
             + f'<p><a class="btn" href="{p}mcqs/{s["slug"]}.html">All {esc(s["name"])} MCQs with answers</a> '
               f'<a class="btn secondary" href="{p}one-liners/{s["slug"]}.html">{esc(s["name"])} one-liners</a></p>',
             0),  # 0 split-weight: the MCQ list rides on the last prose page, never forces a page of its own
        ]
        ld = {"@context": "https://schema.org", "@type": "LearningResource", "name": t["title"],
              "description": t["summary"], "educationalLevel": "Competitive examination preparation",
              "inLanguage": "en", "isAccessibleForFree": True}
        emit_reader_pages(
            p, f'topics/{t["slug"]}',
            f'{t["title"]} — {s["name"]} Notes & MCQs | Pakistan Exam Hub',
            f'{t["summary"]} Key points, examples, common mistakes and {len(qs)} practice MCQs with explanations.',
            f'{t["title"]} — {s["name"]}', esc(t["summary"]),
            f'<span class="badge">{esc(CAT_OF[s["slug"]][1])}</span> '
            f'<a class="badge grey" href="{p}subjects/{s["slug"]}.html">{esc(s["name"])}</a> '
            f'<span class="badge grey">Topic notes</span> {date_line(t)}',
            sections, t, prev_res, next_res,
            f'subjects/{s["slug"]}.html', s["name"] + " contents",
            [("Home", "index.html"), ("Subjects", "subjects/index.html"),
             (CAT_OF[s["slug"]][1], f'categories/{CAT_OF[s["slug"]][0]}.html'),
             (s["name"], f'subjects/{s["slug"]}.html'), (t["title"], None)],
            jsonld=ld,
            default_source_note="Original topic notes written for Pakistan Exam Hub — verify against standard textbooks.")

# ---------------- NOTES ----------------
def build_notes():
    p = "../"
    ordered = sorted(notes, key=lambda n: res_dates(n)[1], reverse=True)
    body = head_block("Study Notes Library — Revision Notes, Formulas & Timelines",
        "Short, original revision notes tied to our subject modules: important facts, formulas, timelines, definitions and preparation guides. Latest first; open any note in the study reader.")
    body += '<section class="block"><div class="wrap">' + sort_control("notes-grid") + '<div class="grid wide" id="notes-grid" data-sortable>'
    for n in ordered:
        body += (f'<a class="card" href="{n["slug"]}.html" {card_attrs(n["title"], n)}><span class="badge">{esc(n["type"])}</span>'
                 f'<span class="badge grey">{esc(SUB[n["subject_slug"]]["name"])}</span><h3>{esc(n["title"])}</h3>'
                 f'<p>{esc(n["summary"])}</p><span class="meta">{date_line(n)}</span></a>')
    body += "</div>" + ad_slot() + "</div></section>"
    page("study-notes/index.html", "Study Notes for Pakistan Competitive Exams — Revision Notes & Formulas | Pakistan Exam Hub",
         "Free study notes for FPSC, PPSC, CSS and government job tests: revision notes, maths formulas, Pakistan timeline, important facts and preparation guides.",
         body, breadcrumbs=[("Home", "index.html"), ("Study Notes", None)])
    for pos, n in enumerate(ordered):
        s = SUB[n["subject_slug"]]
        prev_res = (f'study-notes/{ordered[pos-1]["slug"]}.html', ordered[pos-1]["title"]) if pos > 0 else None
        next_res = (f'study-notes/{ordered[pos+1]["slug"]}.html', ordered[pos+1]["title"]) if pos < len(ordered) - 1 else None
        def wc(*parts): return len(" ".join(parts).split())
        sections = [
            ("note", n["title"],
             "".join(f"<p>{esc(x)}</p>" for x in n["body"]), wc(*n["body"])),
            ("key-points", "Key points",
             '<ul class="tight key-facts">' + "".join(f"<li>{esc(x)}</li>" for x in n["items"]) + "</ul>"
             + f'<p><a class="btn" href="{p}mcqs/{s["slug"]}.html">{esc(s["name"])} MCQs with answers</a> '
               f'<a class="btn secondary" href="{p}one-liners/{s["slug"]}.html">{esc(s["name"])} one-liners</a></p>',
             wc(*n["items"])),
        ]
        ld = {"@context": "https://schema.org", "@type": "Article", "headline": n["title"],
              "description": n["summary"], "inLanguage": "en", "isAccessibleForFree": True,
              "datePublished": res_dates(n)[0], "dateModified": res_dates(n)[1]}
        emit_reader_pages(
            p, f'study-notes/{n["slug"]}',
            f'{n["title"]} | Pakistan Exam Hub', n["summary"],
            n["title"], esc(n["summary"]),
            f'<span class="badge">{esc(n["type"])}</span> '
            f'<a class="badge grey" href="{p}subjects/{s["slug"]}.html">{esc(s["name"])}</a> {date_line(n)}',
            sections, n, prev_res, next_res,
            "study-notes/index.html", "Study Notes",
            [("Home", "index.html"), ("Study Notes", "study-notes/index.html"), (n["title"], None)],
            jsonld=ld)
        # keep browser-local recent-notes behaviour
        path = ROOT / f'study-notes/{n["slug"]}.html'
        html_ = path.read_text(encoding="utf-8")
        script = ('<script>document.addEventListener("DOMContentLoaded",function(){if(window.ETStore)'
                  f'ETStore.addRecentNote({json.dumps(n["slug"])},{json.dumps(n["title"])});}});</script>')
        path.write_text(html_.replace("</body>", script + "</body>"), encoding="utf-8")

# ---------------- MCQ READING / ONE-LINERS / FACTS ----------------
def mcq_reading_html(q, p, num=None):
    letters = "ABCD"
    opts = "".join(
        f'<li class="{"correct" if i == q["answer_index"] else ""}"><span class="opt-letter">{letters[i]}</span> {esc(o)}'
        + (' <strong class="correct-tag">✓ Correct</strong>' if i == q["answer_index"] else '') + "</li>"
        for i, o in enumerate(q["options"]))
    return (f'<article class="qa-card mcq-card">' + (f'<span class="qa-num" aria-hidden="true">{num}</span>' if num else '')
            + f'<div class="qa-main"><p><span class="badge amber">{esc(q["label"])} question</span> '
            f'<span class="badge grey">{esc(q.get("topic") or "")}</span> '
            f'<span class="badge grey">{esc(q["difficulty"])}</span></p>'
            f'<p class="qa-q">{esc(q["question"])}</p>'
            f'<ul class="options-read">{opts}</ul>'
            f'<div class="explain show"><strong>Explanation:</strong> {esc(q["explanation"])}'
            f'<br><small>{esc(q.get("source_note") or "")}'
            + (f' · Source: <a href="{esc(q["source_url"])}" target="_blank" rel="noopener">{esc(q["source_url"])}</a>' if q.get("source_url") else '')
            + (f' · Verification: {esc(q["verification_status"])}' if q.get("verification_status") else '')
            + f' · <a href="{p}topics/{esc(q["topic_slug"])}.html">Revise this topic</a></small></div></div></article>')

def build_mcqs():
    p = "../"
    subj_opts = "".join(f'<option value="{s["slug"]}">{esc(s["name"])}</option>' for s in subjects)
    cat_opts = "".join(f'<option value="{e["slug"]}">{esc(e["short_name"])}</option>' for e in exams)
    cards = "".join(
        f'<div class="card" {card_attrs(s_["name"] + " MCQs", {})}><h3>{esc(s_["name"])} MCQs</h3><p>{esc(s_["description"])}</p>'
        f'<span class="meta">{len(q_by_subject.get(s_["slug"], []))} questions with answers &amp; explanations</span>'
        f'<p style="margin-top:12px"><a class="btn small" href="{s_["slug"]}.html">Read {esc(s_["name"])} MCQs</a></p></div>'
        for s_ in subjects if q_by_subject.get(s_["slug"]))
    body = head_block("MCQs & Explanations — Read Questions with Answers",
        f"{len(questions)} important MCQs across {len(subjects)} subjects, shown with options, correct answers and explanations. Read and revise them like notes — no timed test session needed.")
    body += f'''<section class="block"><div class="wrap">
<div class="notice info"><strong>Question labels:</strong> <span class="badge amber">Practice</span> and <span class="badge amber">Editorially Prepared</span> questions are original questions written by us. Nothing is labelled “Verified Past Paper” or “Officially Sourced” unless it genuinely is — currently no questions carry those labels.</div>
<h2>Read MCQs by subject</h2>{sort_control("mcq-subject-grid")}<div class="grid wide" id="mcq-subject-grid" data-sortable>{cards}</div>
<h2 style="margin-top:32px">Search &amp; filter all MCQs</h2>
<p class="lead">Answers and explanations are visible by default. Use filters to build a revision list by subject, topic, difficulty or exam category.</p>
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
<p class="meta">Prefer short revision lines? See <a href="{p}one-liners/index.html">one-liner Q&amp;A by subject</a>. Optional self-check: <a href="{p}practice-tests/index.html">practice area</a>.</p>
</div></section>'''
    page("mcqs/index.html", f"MCQs with Answers & Explanations — {len(questions)} Questions | Pakistan Exam Hub",
         "Read MCQs with correct answers and explanations for FPSC, PPSC, CSS, NTS and government job tests: English, Pakistan Affairs, GK, Islamic Studies, science, computer and maths.",
         body, extra_scripts=("data-questions.js", "mcq.js"),
         breadcrumbs=[("Home", "index.html"), ("MCQs & Explanations", None)])
    # per-subject reader pages, paginated 15 questions/page (never split a question)
    subj_with_q = [s_ for s_ in subjects if q_by_subject.get(s_["slug"])]
    for pos, s_ in enumerate(subj_with_q):
        qs = q_by_subject[s_["slug"]]
        cslug, cname = CAT_OF[s_["slug"]]
        seq, num = [], 0  # (topic_title, question, number) in reading order
        for t in topics_by_subject.get(s_["slug"], []):
            for q in [x for x in qs if x["topic_slug"] == t["slug"]]:
                num += 1; seq.append((t["title"], q, num))
        for q in [x for x in qs if x["topic_slug"] not in {t["slug"] for t in topics_by_subject.get(s_["slug"], [])}]:
            num += 1; seq.append(("More questions", q, num))
        pages_ = chunks(seq, MCQ_PER_PAGE)
        total = len(pages_)
        prev_res = (f'mcqs/{subj_with_q[pos-1]["slug"]}.html', subj_with_q[pos-1]["name"] + " MCQs") if pos > 0 else None
        next_res = (f'mcqs/{subj_with_q[pos+1]["slug"]}.html', subj_with_q[pos+1]["name"] + " MCQs") if pos < len(subj_with_q) - 1 else None
        # Pre-render every page's content + per-page TOC, then build one full
        # cross-page TOC (every topic links to the page that holds it).
        rendered = []
        for i, chunk in enumerate(pages_, 1):
            content, toc, last_topic = "", [], None
            for topic_title, q, n in chunk:
                if topic_title != last_topic:
                    anchor = "t-" + re.sub(r"[^a-z0-9]+", "-", topic_title.lower()).strip("-")
                    label = topic_title + (" (continued)" if i > 1 and chunk[0][0] == topic_title and pages_[i-2][-1][0] == topic_title else "")
                    content += f'<h2 class="topic-head" id="{anchor}"><span class="topic-bar" aria-hidden="true"></span>{esc(label)}</h2>'
                    toc.append((anchor, label)); last_topic = topic_title
                content += mcq_reading_html(q, p, n)
            rendered.append((content, toc))
        toc_all = []
        mcq_base = f'mcqs/{s_["slug"]}'
        for i, (_, toc) in enumerate(rendered, 1):
            for anchor, label in toc:
                suffix = f" — Page {i}" if total > 1 else ""
                toc_all.append((f"{p}{page_path(mcq_base, i)}#{anchor}", label + suffix))
        for i, chunk in enumerate(pages_, 1):
            content, _toc = rendered[i - 1]
            body = head_block(f'{s_["name"]} MCQs with Answers & Explanations' + (f' — Page {i} of {total}' if total > 1 else ''),
                f'{len(qs)} {esc(s_["name"])} MCQs to read and revise — every question with its options, correct answer and explanation, {MCQ_PER_PAGE} questions per reader page.')
            body += reader_shell(
                p, meta_html=(f'<span class="badge">{esc(cname)}</span> '
                              f'<a class="badge grey" href="{p}subjects/{s_["slug"]}.html">{esc(s_["name"])}</a> '
                              f'<span class="badge grey">MCQs with answers</span> {date_line({})} · Questions {chunk[0][2]}–{chunk[-1][2]} of {len(qs)}'),
                toc=toc_all, content_html=content,
                source_html=source_block({}, "Original Practice / Editorially Prepared questions written for Pakistan Exam Hub — not official past-paper questions. Verify against standard textbooks."),
                prev_res=prev_res, next_res=next_res,
                pagination_html=pagination_nav(p, f'mcqs/{s_["slug"]}', i, total, "mcqs/index.html", "MCQ contents"),
                resource_id=f'mcqs/{s_["slug"]}', resource_title=f'{s_["name"]} MCQs with Answers',
                page_no=i, total_pages=total)
            page(page_path(f'mcqs/{s_["slug"]}', i),
                 f'{s_["name"]} MCQs with Answers & Explanations ({len(qs)} Questions)' + (f' — Page {i} of {total}' if total > 1 else '') + ' | Pakistan Exam Hub',
                 f'Read {len(qs)} {s_["name"]} MCQs with correct answers and explanations for Pakistan competitive exams.' + (f' Page {i} of {total}, questions {chunk[0][2]}–{chunk[-1][2]}.' if total > 1 else ''),
                 body, breadcrumbs=[("Home", "index.html"), ("Subjects", "subjects/index.html"),
                                    (cname, f"categories/{cslug}.html"), (s_["name"], f'subjects/{s_["slug"]}.html'),
                                    ("MCQs with Answers", None)],
                 rel_prev=page_path(f'mcqs/{s_["slug"]}', i - 1) if i > 1 else None,
                 rel_next=page_path(f'mcqs/{s_["slug"]}', i + 1) if i < total else None)

def build_oneliners():
    p = "../"
    authored_by_subject = {}
    for a in authored_oneliners:
        authored_by_subject.setdefault(a.get("subject_slug", ""), []).append(a)
    total = len(questions) + len(authored_oneliners)
    cards = "".join(
        f'<div class="card" {card_attrs(s_["name"] + " one-liners", {})}><h3>{esc(s_["name"])} one-liners</h3>'
        f'<span class="meta">{len(q_by_subject.get(s_["slug"], [])) + len(authored_by_subject.get(s_["slug"], []))} one-liner Q&amp;A</span>'
        f'<p style="margin-top:12px"><a class="btn small" href="{s_["slug"]}.html">Read one-liners</a></p></div>'
        for s_ in subjects if q_by_subject.get(s_["slug"]) or authored_by_subject.get(s_["slug"]))
    body = head_block("One-Liner Questions & Answers — Fast Revision",
        f"{total} one-liner Q&A grouped by subject. Each line is a question with its correct answer, derived from our labelled practice/editorial MCQ bank"
        + (f" plus {len(authored_oneliners)} authored one-liners with sources" if authored_oneliners else "")
        + " — no invented facts.")
    body += f'''<section class="block"><div class="wrap">
<div class="notice info">One-liners below are derived from our original <strong>Practice</strong> / <strong>Editorially Prepared</strong> MCQs (question → correct answer). For the full options and explanation, open the subject MCQ reading page. Authored one-liners, when added, carry their own source and verification status.</div>
{sort_control("ol-subject-grid")}<div class="grid wide" id="ol-subject-grid" data-sortable>{cards}</div>
{ad_slot()}</div></section>'''
    page("one-liners/index.html", f"One-Liner Q&A for Pakistan Competitive Exams ({total}) | Pakistan Exam Hub",
         "One-liner questions and answers by subject for FPSC, PPSC, CSS and government job test revision: English, Pakistan Affairs, GK, Islamic Studies, science, computer and maths.",
         body, breadcrumbs=[("Home", "index.html"), ("One-Liners", None)])
    subj_with = [s_ for s_ in subjects if q_by_subject.get(s_["slug"]) or authored_by_subject.get(s_["slug"])]
    for pos, s_ in enumerate(subj_with):
        qs = q_by_subject.get(s_["slug"], [])
        auth = sorted(authored_by_subject.get(s_["slug"], []),
                      key=lambda a: res_dates(a)[1], reverse=True)
        cslug, cname = CAT_OF[s_["slug"]]
        lis = []
        for a in auth:
            lis.append(('auth', a))
        for q in qs:
            lis.append(('mcq', q))
        pages_ = chunks(lis, LINES_PER_PAGE); total_p = len(pages_)
        ol_base = f'one-liners/{s_["slug"]}'
        toc_all = []
        for j in range(1, total_p + 1):
            a = (j - 1) * LINES_PER_PAGE + 1
            b = min(j * LINES_PER_PAGE, len(lis))
            toc_all.append((f"{p}{page_path(ol_base, j)}#one-liners", f"One-liners {a}–{b}"))
        prev_res = (f'one-liners/{subj_with[pos-1]["slug"]}.html', subj_with[pos-1]["name"] + " one-liners") if pos > 0 else None
        next_res = (f'one-liners/{subj_with[pos+1]["slug"]}.html', subj_with[pos+1]["name"] + " one-liners") if pos < len(subj_with) - 1 else None
        for i, chunk in enumerate(pages_, 1):
            start_n = (i - 1) * LINES_PER_PAGE + 1
            cards = ""
            for j, (kind, it) in enumerate(chunk):
                n = start_n + j
                if kind == "auth":
                    meta = ('Authored one-liner · ' + date_line(it)
                            + (f' · <a href="{esc(it["source_url"])}" target="_blank" rel="noopener">source</a>' if it.get("source_url") else '')
                            + (f' · {esc(it["verification_status"])}' if it.get("verification_status") else ''))
                    cards += (f'<article class="qa-card"><span class="qa-num" aria-hidden="true">{n}</span>'
                              f'<div class="qa-main"><p class="qa-q">{esc(it["question"])}</p>'
                              f'<p class="qa-answer"><span class="qa-answer-label">Answer</span> <strong>{esc(it["answer"])}</strong></p>'
                              f'<p class="qa-meta">{meta}</p></div></article>')
                else:
                    cards += (f'<article class="qa-card"><span class="qa-num" aria-hidden="true">{n}</span>'
                              f'<div class="qa-main"><p class="qa-q">{esc(it["question"])}</p>'
                              f'<p class="qa-answer"><span class="qa-answer-label">Answer</span> <strong>{esc(it["options"][it["answer_index"]])}</strong></p>'
                              f'<p class="qa-meta"><span class="badge amber">{esc(it["label"])}</span> '
                              f'<span class="badge grey">{esc(it.get("topic") or "")}</span></p></div></article>')
            content = (f'<h2 class="topic-head" id="one-liners"><span class="topic-bar" aria-hidden="true"></span>{esc(s_["name"])} one-liners {start_n}–{start_n + len(chunk) - 1}</h2>'
                       + cards
                       + f'<p><a class="btn secondary" href="{p}mcqs/{s_["slug"]}.html">{esc(s_["name"])} MCQs with explanations</a> '
                       f'<a class="btn ghost" href="{p}subjects/{s_["slug"]}.html">{esc(s_["name"])} notes</a></p>')
            body = head_block(f'{s_["name"]} One-Liner Questions & Answers' + (f' — Page {i} of {total_p}' if total_p > 1 else ''),
                f'{len(lis)} {esc(s_["name"])} one-liners for memorisation and last-day revision, {LINES_PER_PAGE} per reader page. Derived from our labelled MCQ bank; full explanations are on the MCQ reading page.')
            body += reader_shell(
                p, meta_html=(f'<span class="badge">{esc(cname)}</span> '
                              f'<a class="badge grey" href="{p}subjects/{s_["slug"]}.html">{esc(s_["name"])}</a> '
                              f'<span class="badge grey">One-liner Q&amp;A</span> {date_line({})}'),
                toc=toc_all,
                content_html=content,
                source_html=source_block({}, "Derived from original Practice / Editorially Prepared MCQs (question → correct answer). Authored one-liners carry their own source and verification status."),
                prev_res=prev_res, next_res=next_res,
                pagination_html=pagination_nav(p, f'one-liners/{s_["slug"]}', i, total_p, "one-liners/index.html", "One-liner contents"),
                resource_id=ol_base, resource_title=f'{s_["name"]} One-Liner Q&A',
                page_no=i, total_pages=total_p)
            page(page_path(f'one-liners/{s_["slug"]}', i),
                 f'{s_["name"]} One-Liner Q&A ({len(lis)}) — Revision' + (f' — Page {i} of {total_p}' if total_p > 1 else '') + ' | Pakistan Exam Hub',
                 f'{len(lis)} {s_["name"]} one-liner questions and answers for Pakistan competitive exam revision.' + (f' Page {i} of {total_p}.' if total_p > 1 else ''),
                 body, breadcrumbs=[("Home", "index.html"), ("Subjects", "subjects/index.html"),
                                    (cname, f"categories/{cslug}.html"), (s_["name"], f'subjects/{s_["slug"]}.html'),
                                    ("One-Liners", None)],
                 rel_prev=page_path(f'one-liners/{s_["slug"]}', i - 1) if i > 1 else None,
                 rel_next=page_path(f'one-liners/{s_["slug"]}', i + 1) if i < total_p else None)

FACT_CATS = [
 ("important-dates", "Important Dates", "Key dates and timelines from our study notes.", ["Timeline"]),
 ("personalities", "Important Personalities", "Personalities students must know — added only with sources.", []),
 ("definitions", "Important Definitions", "Definitions and abbreviations from our study notes.", ["Definitions"]),
 ("facts-and-figures", "Facts & Figures", "Important facts collected from our study notes.", ["Important Facts", "Formulas"]),
]
def build_facts():
    p = "../"
    authored_by_cat = {}
    for a in authored_facts:
        authored_by_cat.setdefault(a.get("category", ""), []).append(a)
    def entries_for(cat_slug, note_types):
        out = []
        for a in authored_by_cat.get(cat_slug, []):
            out.append((a["fact"], a.get("source_note") or "Authored fact", a.get("source_url"), a.get("verification_status")))
        for n in notes:
            if n["type"] in note_types:
                for it in n["items"]:
                    out.append((it, f'From study note: {n["title"]}', f'{p}study-notes/{n["slug"]}.html', None))
        return out
    cards = ""
    for slug, name, desc, types in FACT_CATS:
        n = len(entries_for(slug, types))
        cards += (f'<div class="card" {card_attrs(name, {})}><h3>{esc(name)}</h3><p>{esc(desc)}</p>'
                  f'<span class="meta">{n} entries' + ("" if n else " yet — honest empty section") + '</span>'
                  f'<p style="margin-top:12px"><a class="btn small" href="{slug}.html">Explore {esc(name)}</a></p></div>')
    body = head_block("Important Facts & Figures",
        "Dates, personalities, definitions and facts for competitive-exam revision — seeded only from our existing study notes, with the source note shown for every entry. Nothing is invented to fill a section.")
    body += f'<section class="block"><div class="wrap">{sort_control("facts-grid")}<div class="grid wide" id="facts-grid" data-sortable>{cards}</div>{ad_slot()}</div></section>'
    page("facts/index.html", "Important Facts & Figures for Pakistan Competitive Exams | Pakistan Exam Hub",
         "Important dates, personalities, definitions and facts for FPSC, PPSC and CSS revision, sourced from study notes with verification status.",
         body, breadcrumbs=[("Home", "index.html"), ("Facts & Figures", None)])
    for pos, (slug, name, desc, types) in enumerate(FACT_CATS):
        entries = entries_for(slug, types)
        prev_res = (f'facts/{FACT_CATS[pos-1][0]}.html', FACT_CATS[pos-1][1]) if pos > 0 else None
        next_res = (f'facts/{FACT_CATS[pos+1][0]}.html', FACT_CATS[pos+1][1]) if pos < len(FACT_CATS) - 1 else None
        if not entries:
            content = (f'<div class="empty"><h3>No verified {esc(name.lower())} entries yet</h3>'
                       '<p>This section is ready in our content system (with source URL, dates and verification-status fields) and will be filled only from reliable sources — we do not invent facts to fill pages.</p>'
                       f'<p><a class="btn secondary" href="{p}one-liners/index.html">Revise one-liners meanwhile</a> '
                       f'<a class="btn ghost" href="{p}study-notes/index.html">Study notes</a></p></div>')
            body = head_block(name, f"{desc} 0 entries yet — honest empty section.")
            body += reader_shell(p, meta_html=f'<span class="badge">Facts &amp; Figures</span> {date_line({})}',
                                 toc=[], content_html=content,
                                 source_html=source_block({}, "No entries yet; nothing is invented to fill this section."),
                                 prev_res=prev_res, next_res=next_res,
                                 pagination_html=pagination_nav(p, f"facts/{slug}", 1, 1, "facts/index.html", "Facts contents"),
                                 resource_id=f"facts/{slug}", resource_title=name, page_no=1, total_pages=1)
            page(f"facts/{slug}.html", f"{name} for Pakistan Competitive Exams | Pakistan Exam Hub",
                 f"{desc} Sourced entries for competitive-exam revision in Pakistan.",
                 body, breadcrumbs=[("Home", "index.html"), ("Facts & Figures", "facts/index.html"), (name, None)])
            continue
        lis = [f'<li>{esc(fact)} <span class="meta">— {esc(src)}'
               + (f' · <a href="{esc(url)}" target="_blank" rel="noopener">source</a>' if url and url.startswith("http") else (f' · <a href="{esc(url)}">read note</a>' if url else ''))
               + (f' · {esc(vs)}' if vs else '') + '</span></li>'
               for fact, src, url, vs in entries]
        pages_ = chunks(lis, LINES_PER_PAGE); total_p = len(pages_)
        fact_base = f"facts/{slug}"
        toc_all = []
        for j in range(1, total_p + 1):
            a = (j - 1) * LINES_PER_PAGE + 1
            b = min(j * LINES_PER_PAGE, len(entries))
            toc_all.append((f"{p}{page_path(fact_base, j)}#entries", f"Entries {a}–{b}"))
        for i, chunk in enumerate(pages_, 1):
            start_n = (i - 1) * LINES_PER_PAGE + 1
            content = (f'<h2 id="entries">{esc(name)} {start_n}–{start_n + len(chunk) - 1}</h2>'
                       f'<ol class="one-liners" start="{start_n}">' + "".join(chunk) + "</ol>")
            body = head_block(name + (f' — Page {i} of {total_p}' if total_p > 1 else ''),
                              f"{desc} {len(entries)} entries, each with its source shown, {LINES_PER_PAGE} per reader page.")
            body += reader_shell(p, meta_html=f'<span class="badge">Facts &amp; Figures</span> {date_line({})}',
                                 toc=toc_all,
                                 content_html=content,
                                 source_html=source_block({}, "Seeded only from existing study notes / authored facts; every entry shows its source."),
                                 prev_res=prev_res, next_res=next_res,
                                 pagination_html=pagination_nav(p, f"facts/{slug}", i, total_p, "facts/index.html", "Facts contents"),
                                 resource_id=fact_base, resource_title=name,
                                 page_no=i, total_pages=total_p)
            page(page_path(f"facts/{slug}", i),
                 f"{name} for Pakistan Competitive Exams" + (f' — Page {i} of {total_p}' if total_p > 1 else '') + " | Pakistan Exam Hub",
                 f"{desc} {len(entries)} sourced entries for competitive-exam revision in Pakistan." + (f' Page {i} of {total_p}.' if total_p > 1 else ''),
                 body, breadcrumbs=[("Home", "index.html"), ("Facts & Figures", "facts/index.html"), (name, None)],
                 rel_prev=page_path(f"facts/{slug}", i - 1) if i > 1 else None,
                 rel_next=page_path(f"facts/{slug}", i + 1) if i < total_p else None)

# ---------------- PAST PAPERS / CURRENT AFFAIRS ----------------

def build_past():
    p = "../"
    ordered = sorted(past, key=lambda it: res_dates(it)[1], reverse=True)
    cards = ""
    for it in ordered:
        cards += (f'<div class="card past-item" {card_attrs(it.get("title") or str(it["id"]), it)} data-commission="{esc(it.get("commission",""))}" '
                  f'data-exam="{esc(it.get("exam_slug",""))}" data-post="{esc((it.get("post") or "").lower())}" '
                  f'data-subject="{esc(it.get("subject_slug",""))}" data-year="{esc(it.get("year") or "")}" '
                  f'data-topic="{esc((it.get("topic") or "").lower())}">'
                  f'<span class="badge">{esc(it.get("commission") or it.get("organization") or "")}</span>'
                  f'<span class="badge grey">{esc(it.get("verification_status") or "")}</span>'
                  f'<span class="badge amber">Answer key: {esc(it.get("answer_key_status") or "none")}</span>'
                  f'<h3>{esc(it.get("title") or it["id"])}</h3>'
                  f'<p class="meta">{esc(it.get("post") or "")}'
                  + (f' · {esc(it["year"])}' if it.get("year") else '')
                  + (f' · {esc(SUB[it["subject_slug"]]["name"])}' if it.get("subject_slug") in SUB else '')
                  + (f' · {len(it["questions"])} solved questions' if it.get("questions") else '')
                  + f'<br>{date_line(it)}</p>'
                  f'<p><a class="btn small" href="{esc(it["id"])}.html">Read solved paper online</a></p></div>')
    if past:
        listing = (f'<p id="pp-count" aria-live="polite">{len(past)} verified past paper(s), latest first</p>'
                   + sort_control("pp-list") + f'<div class="grid wide" id="pp-list" data-sortable>{cards}</div>')
    else:
        listing = f'''<div class="empty"><h3>No verified past papers available yet (0 papers)</h3>
<p>The library, filters and record system are ready and render records automatically once verifiably sourced papers are added with source and verification status. Meanwhile, read clearly labelled practice material:</p>
<p><a class="btn" href="{p}mcqs/index.html">Read MCQs with answers</a>
<a class="btn secondary" href="{p}one-liners/index.html">One-liner revision</a></p>
<p class="meta">Our practice MCQs are original questions. They are <strong>not</strong> official past papers and are never labelled as such.</p></div>'''
    body = head_block("Solved Past Papers Library",
        "Verified past papers organised by commission, examination, post, subject and year — read solved questions with answers and explanations, built on an honesty-first policy.")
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
{listing}
{ad_slot()}</div></section>
<script>(function(){{var items=[].slice.call(document.querySelectorAll(".past-item"));if(!items.length)return;
function v(id){{return document.getElementById(id).value.trim().toLowerCase();}}
function apply(){{var n=0;items.forEach(function(el){{var ok=
(!v("pp-commission")||el.dataset.commission.toLowerCase()===v("pp-commission"))&&
(!v("pp-exam")||el.dataset.exam===v("pp-exam"))&&
(!v("pp-post")||el.dataset.post.indexOf(v("pp-post"))>-1)&&
(!v("pp-subject")||el.dataset.subject===v("pp-subject"))&&
(!v("pp-year")||el.dataset.year===v("pp-year"))&&
(!v("pp-topic")||el.dataset.topic.indexOf(v("pp-topic"))>-1);
el.style.display=ok?"":"none";if(ok)n++;}});
var c=document.getElementById("pp-count");if(c)c.textContent=n+" past paper(s) match";}}
["pp-commission","pp-exam","pp-post","pp-subject","pp-year","pp-topic"].forEach(function(id){{
var el=document.getElementById(id);el.addEventListener("input",apply);el.addEventListener("change",apply);}});}})();</script>'''
    page("past-papers/index.html", "Solved Past Papers — FPSC, PPSC, CSS Verified Past Paper Library | Pakistan Exam Hub",
         "Solved past papers library for Pakistan competitive exams with commission, post, subject and year filters. Only verified papers with sources are listed; practice MCQs are clearly labelled.",
         body, breadcrumbs=[("Home", "index.html"), ("Past Papers", None)])
    # detail reader pages: solved questions paginated, online reading only (no PDF)
    for pos, it in enumerate(ordered):
        q_htmls = []
        for i, q in enumerate(it.get("questions") or [], 1):
            letters = "ABCD"
            opts = "".join(f'<li class="{"correct" if j == q["answer_index"] else ""}"><span class="opt-letter">{letters[j]}.</span> {esc(o)}'
                           + (' <strong>✓ Correct answer</strong>' if j == q["answer_index"] else '') + "</li>"
                           for j, o in enumerate(q["options"]))
            q_htmls.append(f'<article class="mcq"><p class="q">{i}. {esc(q["question"])}</p><ul class="options-read">{opts}</ul>'
                           + (f'<div class="explain show"><strong>Explanation:</strong> {esc(q["explanation"])}</div>' if q.get("explanation") else '')
                           + "</article>")
        prev_res = (f'past-papers/{ordered[pos-1]["id"]}.html', ordered[pos-1].get("title") or str(ordered[pos-1]["id"])) if pos > 0 else None
        next_res = (f'past-papers/{ordered[pos+1]["id"]}.html', ordered[pos+1].get("title") or str(ordered[pos+1]["id"])) if pos < len(ordered) - 1 else None
        pages_ = chunks(q_htmls, MCQ_PER_PAGE) if q_htmls else [[]]
        total_p = len(pages_)
        pp_base = f'past-papers/{it["id"]}'
        toc_all = []
        for j in range(1, total_p + 1):
            toc_all.append((f"{p}{page_path(pp_base, j)}#solved",
                            f"Solved questions — Page {j} of {total_p}" if total_p > 1 else "Solved questions"))
        for i, chunk in enumerate(pages_, 1):
            intro = ""
            if i == 1:
                intro = (f'<p><span class="badge">{esc(it.get("verification_status") or "")}</span> '
                         f'<span class="badge amber">Answer key: {esc(it.get("answer_key_status") or "none")}</span></p>'
                         + (f'<p>{esc(it["authenticity_note"])}</p>' if it.get("authenticity_note") else ''))
            content = intro + f'<h2 id="solved">Solved questions' + (f' — page {i} of {total_p}' if total_p > 1 else '') + '</h2>' + (
                "".join(chunk) if chunk else
                '<div class="empty"><h3>Solved questions not added for this paper yet</h3><p>The paper record and source are listed above; solved questions will appear here once transcribed and verified.</p></div>')
            body = head_block((it.get("title") or str(it["id"])) + (f' — Page {i} of {total_p}' if total_p > 1 else ''),
                f'{esc(it.get("organization") or it.get("commission") or "")}'
                + (f' · {esc(it["post"])}' if it.get("post") else '')
                + (f' · {esc(it["year"])}' if it.get("year") else '')
                + ' · Read online in the study reader — no download needed.')
            body += reader_shell(
                p, meta_html=(f'<span class="badge">Solved past paper</span> {date_line(it)}'),
                toc=toc_all, content_html=content,
                source_html=source_block(it, it.get("authenticity_note") or ""),
                prev_res=prev_res, next_res=next_res,
                pagination_html=pagination_nav(p, f'past-papers/{it["id"]}', i, total_p,
                                               "past-papers/index.html", "Past papers contents"),
                resource_id=pp_base, resource_title=it.get("title") or str(it["id"]),
                page_no=i, total_pages=total_p)
            page(page_path(f'past-papers/{it["id"]}', i),
                 f'{it.get("title") or it["id"]} — Solved Past Paper' + (f' — Page {i} of {total_p}' if total_p > 1 else '') + ' | Pakistan Exam Hub',
                 f'Solved past paper read online: {it.get("title") or it["id"]}. Verification status {it.get("verification_status") or "shown on page"}, answer key {it.get("answer_key_status") or "none"}.',
                 body, breadcrumbs=[("Home", "index.html"), ("Past Papers", "past-papers/index.html"),
                                    (it.get("title") or str(it["id"]), None)],
                 rel_prev=page_path(f'past-papers/{it["id"]}', i - 1) if i > 1 else None,
                 rel_next=page_path(f'past-papers/{it["id"]}', i + 1) if i < total_p else None)

CA_CATS = [("pakistan-current-affairs", "Pakistan Current Affairs", "National politics, government, economy and important national developments."),
 ("international-current-affairs", "International Current Affairs", "Global developments affecting Pakistan and the region."),
 ("international-relations", "International Relations", "Relations between states, alliances, diplomacy and Pakistan's place in the world."),
 ("pakistan-economy", "Pakistan Economy", "Pakistan's budget, trade, energy, banking, agriculture and industry."),
 ("international-economy", "International Economy", "Global trade, international financial institutions, markets and development economics."),
 ("foreign-policy", "Foreign Policy", "Pakistan's foreign policy, regional policy and relations with major powers."),
 ("international-organizations", "International Organizations", "UN, OIC, SAARC, SCO, IMF, World Bank and other bodies."),
 ("important-appointments", "Important Appointments", "Key appointments in Pakistan and internationally — heads of state, judges, chiefs, governors and institutional leaders."),
 ("awards-and-honours", "Awards and Honours", "Nobel Prizes, national awards, international honours and major prizes."),
 ("summits-and-conferences", "Summits and Conferences", "International and regional summits, conferences and Pakistan-hosted events."),
 ("science-and-technology", "Science and Technology", "Discoveries, space, IT and innovation."),
 ("sports-current-affairs", "Sports CA", "Major sporting events, results and appointments in Pakistan and the world."),
 ("climate-and-environment", "Climate and Environment", "Climate change, natural disasters, conservation, water and pollution."),
 ("important-events", "Important Events", "Significant dated events in Pakistan and worldwide, anniversaries and historic firsts."),
 ("agreements-and-treaties", "Important Agreements and Treaties", "Bilateral and multilateral agreements, treaties and trade deals."),
 # Kept legacy slugs (first 15 above are the Phase-10 set): already-published
 # category URLs keep working; new records must use a Phase-10 category.
 ("world-politics", "World Politics", "Elections, conflicts, diplomacy and power politics."),
 ("economy", "Economy", "Pakistan economy, budgets, trade, energy and finance."),
 ("environment", "Environment", "Climate change, natural disasters and conservation."),
 ("important-national-events", "Important National Events", "Significant dated events inside Pakistan."),
 ("important-international-events", "Important International Events", "Significant dated events worldwide.")]
# Single source of truth for slugs/names: data/current-affairs/categories.json
# (tools/validate_ca.py cross-checks this list against that registry).
def affairs_card(it):
    return (f'<div class="card" {card_attrs(it["headline"], it)}><span class="badge">{esc(it.get("event_date") or it.get("publication_date") or "")}</span>'
            f'{verification_badge(it)}'
            f'<h3>{esc(it["headline"])}</h3><p>{esc((it.get("explanation") or "")[:180])}</p>'
            f'<p class="meta">{date_line(it)}</p>'
            f'<p><a class="btn small" href="{esc(it["id"])}.html">Read notes</a></p></div>')
def build_affairs():
    p = "../"
    ordered = sorted(affairs, key=lambda it: res_dates(it)[1], reverse=True)
    by_cat = {}
    for it in ordered: by_cat.setdefault(it.get("category", ""), []).append(it)
    latest = ""
    if affairs:
        latest = ('<h2>Recently updated — latest entries</h2>' + sort_control("ca-latest")
                  + '<div class="grid wide" id="ca-latest" data-sortable>'
                  + "".join(affairs_card(it) for it in ordered[:9]) + "</div>")
    else:
        latest = f'''<div class="notice"><h3>No current-affairs entries published yet</h3>
<p>The category system below is ready and renders entries automatically once dated, sourced records are added. Until then, prepare the stable concepts behind the news in our <a href="{p}topics/current-affairs-concepts.html">Current Affairs Concepts module</a> and follow official sources.</p></div>'''
    body = head_block("Current Affairs Notes for Competitive Exams",
        "Current affairs organised by category. Every entry carries a date and a reliable source link — we do not publish invented or undated news. Entries labelled “Needs Review” are not yet fully verified: check them against the official source linked on the page.")
    body += f'''<section class="block"><div class="wrap">
{latest}
<h2 style="margin-top:28px" id="monthly-archive">Monthly archive — one-liners &amp; MCQs by month</h2>
<p class="lead">Every month from January 2024 to December 2026 as a reading page: the month's event articles, one-liner Q&amp;A grouped by topic, and MCQs with answers and explanations — each record with its source link and verification badge.</p>
{ca_archive_grid_html(p)}
<h2 style="margin-top:28px">Categories</h2>
<div class="grid">{''.join(f'<a class="card" href="{slug}.html"><h3>{esc(name)}</h3><p>{esc(desc)}</p><span class="meta">{len(by_cat.get(slug, []))} entries</span></a>' for slug, name, desc in CA_CATS)}</div>
{ad_slot()}</div></section>'''
    page("current-affairs/index.html", "Current Affairs Pakistan — Dated, Sourced Notes for CSS, PMS & FPSC | Pakistan Exam Hub",
         "Current affairs notes for Pakistan competitive exams by category — dated and sourced only.",
         body, breadcrumbs=[("Home", "index.html"), ("Current Affairs", None)])
    for slug, name, desc in CA_CATS:
        entries = by_cat.get(slug, [])
        if entries:
            listing = (sort_control("ca-cat-list") + '<div class="grid wide" id="ca-cat-list" data-sortable>'
                       + "".join(affairs_card(it) for it in entries) + "</div>")
        else:
            listing = f'''<div class="empty"><h3>No entries in {esc(name)} yet</h3>
<p>Entries will appear here with dates, key facts, exam relevance and source links once published. We would rather show an honest empty section than invented news.</p>
<p><a class="btn secondary" href="index.html">All current-affairs categories</a>
<a class="btn ghost" href="{p}topics/current-affairs-concepts.html">Current affairs concepts module</a></p></div>'''
        body = head_block(name, f"{desc} {len(entries)} entries.")
        body += (f'<section class="block"><div class="wrap">{listing}'
                 f'<p class="meta">Browse the same material month by month — one-liners and MCQs with answers — in the '
                 f'<a href="index.html#monthly-archive">monthly current-affairs archive</a>.</p>'
                 f'{ad_slot()}</div></section>')
        page(f"current-affairs/{slug}.html", f"{name} — Current Affairs Notes for Pakistan Exams | Pakistan Exam Hub",
             f"{desc} Dated, sourced current-affairs notes for CSS, PMS, FPSC and other Pakistan competitive exams.",
             body, breadcrumbs=[("Home", "index.html"), ("Current Affairs", "current-affairs/index.html"), (name, None)])
    # entry reader pages
    cat_name = {slug: name for slug, name, _ in CA_CATS}
    for pos, it in enumerate(ordered):
        facts = "".join(f"<li>{esc(x)}</li>" for x in it.get("key_facts") or [])
        sources = "".join(f'<li><a href="{esc(x["url"])}" target="_blank" rel="noopener">{esc(x.get("title") or x["url"])}</a></li>'
                          for x in it.get("source_links") or [])
        def wc(*parts): return len(" ".join(parts).split())
        if it.get("sections"):
            sections = []
            for sec in it["sections"]:
                anchor = re.sub(r"[^a-z0-9]+", "-", sec["heading"].lower()).strip("-")
                paras = "".join(f"<p>{esc(par)}</p>" for par in sec["body"].split("\n\n") if par.strip())
                sections.append((anchor, sec["heading"], paras, wc(sec["body"])))
        else:
            sections = [("notes", "Notes", f'<p>{esc(it.get("explanation") or "")}</p>',
                         wc(it.get("explanation") or ""))]
        if it.get("verification_status") == "L3_NEEDS_REVIEW":
            # Light path: the notice is the FIRST reader section (top of the
            # page body and first TOC entry) — prominent, never buried — and
            # the page carries the SAME full content as L1/L2 (notes, key
            # facts, exam relevance, sources below). No thin L3 pages.
            sections.insert(0, ("verification-notice", "Needs Review", L3_NOTICE, 20))
        if facts:
            sections.append(("key-facts", "Key facts",
                             f'<ul class="tight key-facts">{facts}</ul>', wc(*(it.get("key_facts") or []))))
        if it.get("exam_relevance"):
            sections.append(("exam-relevance", "Exam relevance",
                             f'<p>{esc(it["exam_relevance"])}</p>', wc(it["exam_relevance"])))
        if sources:
            sections.append(("sources", "Sources", f'<ul class="tight">{sources}</ul>', 20))
        prev_res = (f'current-affairs/{ordered[pos-1]["id"]}.html', ordered[pos-1]["headline"]) if pos > 0 else None
        next_res = (f'current-affairs/{ordered[pos+1]["id"]}.html', ordered[pos+1]["headline"]) if pos < len(ordered) - 1 else None
        emit_reader_pages(
            p, f'current-affairs/{it["id"]}',
            f'{it["headline"]} — Current Affairs Notes | Pakistan Exam Hub',
            (it.get("explanation") or it["headline"])[:155],
            it["headline"], esc(it.get("exam_relevance") or ""),
            (f'<span class="badge">{esc(cat_name.get(it.get("category"), it.get("category") or ""))}</span> '
             f'<span class="badge grey">Event: {esc(it.get("event_date") or "—")}</span> '
             f'{verification_badge(it)} {date_line(it)}'),
            sections, it, prev_res, next_res,
            "current-affairs/index.html", "Current affairs contents",
            [("Home", "index.html"), ("Current Affairs", "current-affairs/index.html"),
             (cat_name.get(it.get("category"), "Entry"), f'current-affairs/{it.get("category")}.html'),
             (it["headline"][:60], None)],
            source_html=source_block(it, verification_label=verification_badge(it)))

def ca_source_link(it):
    """Short 'Source' link for a CA one-liner/MCQ (full URL in href)."""
    url = it.get("source_url") or ""
    if not url:
        return ""
    host = re.sub(r"^www\.", "", url.split("/")[2]) if "://" in url else url
    return (f'<a href="{esc(url)}" target="_blank" rel="noopener" '
            f'title="{esc(url)}">Source: {esc(host)}</a>')

def ca_archive_grid_html(p):
    """Year → month grid with counts, used on current-affairs/index.html."""
    out = ""
    years = sorted({m["year"] for m in CA_MONTHS.values()}, reverse=True)
    for y in years:
        cells = ""
        for key, m in sorted(CA_MONTHS.items()):
            if m["year"] != y:
                continue
            n_art = len(CA_MONTH_ARTICLES.get(key, []))
            cells += (f'<a class="card" href="{p}current-affairs/{key}.html">'
                      f'<h3>{MONTH_NAMES[m["month"]]} {y}</h3>'
                      f'<span class="meta">{len(m["one-liners"])} one-liners · '
                      f'{len(m["mcqs"])} MCQs · {n_art} event articles</span></a>')
        out += (f'<h3 style="margin-top:20px"><a href="{p}current-affairs/{y}.html">'
                f'Current affairs {y}</a></h3><div class="grid">{cells}</div>')
    return out

def ca_oneliner_html(it, p, num):
    expl = (f'<p class="qa-expl">{esc(it["explanation"])}</p>'
            if it.get("explanation") else "")
    return (f'<article class="qa-card"><span class="qa-num" aria-hidden="true">{num}</span>'
            f'<div class="qa-main"><p class="qa-q">{esc(it["question"])}</p>'
            f'<p class="qa-answer"><span class="qa-answer-label">Answer</span> '
            f'<strong>{esc(it["answer"])}</strong></p>'
            f'{expl}<p class="qa-meta">{verification_badge(it)} '
            f'<span class="badge grey">{esc(it.get("category") or "")}</span> '
            f'<span class="qa-date">{esc(it.get("event_date") or it.get("publication_date") or "")}</span> · '
            f'{ca_source_link(it)}</p></div></article>')

def ca_mcq_html(it, p, num):
    letters = "ABCD"
    opts = "".join(
        f'<li class="{"correct" if i == it["answer_index"] else ""}"><span class="opt-letter">{letters[i]}</span> {esc(o)}'
        + (' <strong class="correct-tag">✓ Correct</strong>' if i == it["answer_index"] else '') + "</li>"
        for i, o in enumerate(it["options"]))
    return (f'<article class="qa-card mcq-card"><span class="qa-num" aria-hidden="true">{num}</span>'
            f'<div class="qa-main"><p class="qa-q">{esc(it["question"])}</p>'
            f'<ul class="options-read">{opts}</ul>'
            f'<div class="explain show"><strong>Explanation:</strong> {esc(it["explanation"])}</div>'
            f'<p class="qa-meta">{verification_badge(it)} '
            f'<span class="badge grey">{esc(it.get("category") or "")}</span> '
            f'<span class="badge grey">{esc(it.get("topic") or "")}</span> '
            f'<span class="qa-date">{esc(it.get("event_date") or it.get("publication_date") or "")}</span> · '
            f'{ca_source_link(it)}</p></div></article>')

def ca_month_page_url(key, n):
    """Page 1 of a month's one-liners IS the month hub (current-affairs/YYYY-MM.html);
    continuation pages are current-affairs/YYYY-MM-one-liners-page-N.html."""
    return f"current-affairs/{key}.html" if n == 1 else f"current-affairs/{key}-one-liners-page-{n}.html"

def ca_month_pagination(p, key, current, total):
    if total <= 1:
        return (f'<nav class="pagination" aria-label="Reader pages">'
                f'<a href="{p}current-affairs/index.html#monthly-archive">← Back to monthly archive</a></nav>')
    nums = ""
    for n in range(1, total + 1):
        if n == current:
            nums += f'<span class="pg current" aria-current="page">{n}</span>'
        else:
            nums += f'<a class="pg" href="{p}{ca_month_page_url(key, n)}">{n}</a>'
    prev = (f'<a class="pg wide" href="{p}{ca_month_page_url(key, current - 1)}" rel="prev">← Previous</a>'
            if current > 1 else '<span class="pg wide disabled">← Previous</span>')
    nxt = (f'<a class="pg wide" href="{p}{ca_month_page_url(key, current + 1)}" rel="next">Next →</a>'
           if current < total else '<span class="pg wide disabled">Next →</span>')
    return (f'<nav class="pagination" aria-label="Reader pages">{prev}'
            f'<span class="pg-nums">{nums}</span>'
            f'<span class="pg-of">Page {current} of {total}</span>{nxt}'
            f'<a class="pg wide" href="{p}current-affairs/index.html#monthly-archive">Back to monthly archive</a></nav>')

def _ca_ol_page_content(chunk, start_n, page_no):
    """One-liners chunk rendered grouped by topic (heading repeats with
    '(continued)' when a topic spans pages). Returns (html, toc)."""
    content, toc, last_topic = "", [], None
    for i, it in enumerate(chunk):
        topic = it.get("topic") or it.get("category") or "One-liners"
        if topic != last_topic:
            anchor = "t-" + re.sub(r"[^a-z0-9]+", "-", topic.lower()).strip("-")
            label = topic + (" (continued)" if page_no > 1 and i == 0 else "")
            content += f'<h2 class="topic-head" id="{anchor}"><span class="topic-bar" aria-hidden="true"></span>{esc(label)}</h2>'
            toc.append((anchor, label)); last_topic = topic
        content += ca_oneliner_html(it, "../", start_n + i)
    return content, toc

def build_ca_monthly():
    """Year pages + 36 month hubs (+ one-liner continuation pages where a
    month has >25 one-liners). Month hub = page 1: event articles, one-liners
    1–25 grouped by topic, all MCQs (max 11/month, always a single page)."""
    p = "../"
    keys = sorted(CA_MONTHS)
    # ---- year pages ----
    for y in sorted({CA_MONTHS[k]["year"] for k in keys}):
        year_months = [(k, CA_MONTHS[k]) for k in keys if CA_MONTHS[k]["year"] == y]
        tot_ol = sum(len(m["one-liners"]) for _, m in year_months)
        tot_mcq = sum(len(m["mcqs"]) for _, m in year_months)
        tot_art = sum(len(CA_MONTH_ARTICLES.get(k, [])) for k, _ in year_months)
        cards = "".join(
            f'<a class="card" href="{k}.html">'
            f'<h3>{MONTH_NAMES[m["month"]]} {y}</h3>'
            f'<span class="meta">{len(m["one-liners"])} one-liners · {len(m["mcqs"])} MCQs · '
            f'{len(CA_MONTH_ARTICLES.get(k, []))} event articles</span></a>'
            for k, m in year_months)
        body = head_block(f"Current Affairs {y} — Monthly Archive",
                          f"Month-by-month current affairs for {y}: {tot_ol} one-liners, {tot_mcq} MCQs with answers and explanations, and {tot_art} event articles — each record with its source link and verification badge.")
        body += (f'<section class="block"><div class="wrap"><div class="grid wide">{cards}</div>'
                 f'<p style="margin-top:20px"><a class="btn secondary" href="index.html#monthly-archive">All years — monthly archive</a></p>'
                 f'{ad_slot()}</div></section>')
        page(f"current-affairs/{y}.html",
             f"Current Affairs {y} — Monthly Archive, One-Liners & MCQs | Pakistan Exam Hub",
             f"Current affairs {y} by month for Pakistan competitive exams: {tot_ol} one-liners and {tot_mcq} MCQs with answers, each sourced and verification-labelled.",
             body, breadcrumbs=[("Home", "index.html"), ("Current Affairs", "current-affairs/index.html"), (str(y), None)])
    # ---- month hubs (+ continuation pages) ----
    for pos, key in enumerate(keys):
        m = CA_MONTHS[key]
        year, month = m["year"], m["month"]
        label = month_label(year, month)
        ols, mcqs = m["one-liners"], m["mcqs"]
        arts = CA_MONTH_ARTICLES.get(key, [])
        ol_pages = chunks(ols, LINES_PER_PAGE)
        total_ol_pages = len(ol_pages)
        n_l3 = sum(1 for r in ols + mcqs if r.get("verification_status") == "L3_NEEDS_REVIEW")
        prev_res = (f"current-affairs/{keys[pos-1]}.html", month_label(CA_MONTHS[keys[pos-1]]["year"], CA_MONTHS[keys[pos-1]]["month"]) + " Current Affairs") if pos > 0 else None
        next_res = (f"current-affairs/{keys[pos+1]}.html", month_label(CA_MONTHS[keys[pos+1]]["year"], CA_MONTHS[keys[pos+1]]["month"]) + " Current Affairs") if pos < len(keys) - 1 else None
        crumbs = [("Home", "index.html"), ("Current Affairs", "current-affairs/index.html"),
                  (str(year), f"current-affairs/{year}.html"), (label, None)]
        source_note = ("Each one-liner and MCQ below shows its own source link and verification badge. "
                       "Records marked Needs Review are not yet fully verified — check them against the official source linked on the record before relying on them.")
        # Hub (page 1): articles + one-liners 1–25 + all MCQs.
        hub_ol, hub_toc = _ca_ol_page_content(ol_pages[0], 1, 1)
        art_html = ""
        if arts:
            art_html = ('<h2 class="topic-head" id="event-articles"><span class="topic-bar" aria-hidden="true"></span>Event articles '
                        f'<span class="topic-count">{len(arts)}</span></h2>'
                        '<div class="grid wide">' + "".join(affairs_card(a) for a in arts) + '</div>')
        mcq_html = ""
        if mcqs:
            mcq_html = ('<h2 class="topic-head" id="mcqs"><span class="topic-bar" aria-hidden="true"></span>MCQs with answers &amp; explanations '
                        f'<span class="topic-count">{len(mcqs)}</span></h2>'
                        '<p class="meta">Reading format — answers and explanations are visible, no timed test.</p>'
                        + "".join(ca_mcq_html(q, p, i + 1) for i, q in enumerate(mcqs)))
        l3_html = ""
        if n_l3:
            l3_html = (f'<div class="notice"><strong>Needs Review — verify from official source.</strong> '
                       f'This month includes {n_l3} record(s) marked Needs Review. They are shown with that label '
                       f'and are not presented as verified fact — check each against its linked source.</div>')
        toc = [("#event-articles", "Event articles")] if arts else []
        toc += [(f"#{a}", t) for a, t in hub_toc]
        if mcqs:
            toc.append(("#mcqs", f"MCQs with answers ({len(mcqs)})"))
        stats_html = (f'<div class="month-stats" role="list" aria-label="Month contents">'
                      f'<span role="listitem"><b>{len(ols)}</b> one-liners</span>'
                      f'<span role="listitem"><b>{len(mcqs)}</b> MCQs</span>'
                      f'<span role="listitem"><b>{len(arts)}</b> event articles</span>'
                      f'<span role="listitem"><b>{total_ol_pages}</b> reader page{"s" if total_ol_pages != 1 else ""}</span></div>')
        content = (stats_html + l3_html + art_html
                   + f'<h2 class="topic-head" id="one-liners"><span class="topic-bar" aria-hidden="true"></span>One-liners — questions &amp; answers <span class="topic-count">{len(ols)}</span></h2>'
                   f'<p class="meta">{len(ols)} one-liners for {label}, grouped by topic, '
                   f'{LINES_PER_PAGE} per reader page.</p>' + hub_ol + mcq_html)
        page_suffix = f" — Page 1 of {total_ol_pages}" if total_ol_pages > 1 else ""
        body = head_block(f"{label} Current Affairs" + page_suffix,
                          f"{label} current affairs for Pakistan competitive exams: {len(ols)} one-liners, "
                          f"{len(mcqs)} MCQs with answers and explanations, and {len(arts)} event articles — every record sourced and verification-labelled.")
        body += reader_shell(
            p, meta_html=(f'<span class="badge">Current Affairs</span> '
                          f'<a class="badge grey" href="{p}current-affairs/{year}.html">{year}</a> '
                          f'<span class="badge grey">{len(ols)} one-liners · {len(mcqs)} MCQs · {len(arts)} articles</span>'),
            toc=toc, content_html=content,
            source_html=('<aside class="reader-source"><h2>Source &amp; verification</h2><p>'
                         + esc(source_note) + "</p></aside>"),
            prev_res=prev_res, next_res=next_res,
            pagination_html=ca_month_pagination(p, key, 1, total_ol_pages),
            resource_id=f"current-affairs/{key}", resource_title=f"{label} Current Affairs",
            page_no=1, total_pages=total_ol_pages)
        page(f"current-affairs/{key}.html",
             f"{label} Current Affairs — One-Liners, MCQs & Event Notes{page_suffix} | Pakistan Exam Hub",
             f"{label} current affairs for Pakistan competitive exams: {len(ols)} one-liners and {len(mcqs)} MCQs with answers and explanations, each with source link and verification badge." + (f" Page 1 of {total_ol_pages}." if total_ol_pages > 1 else ""),
             body, breadcrumbs=crumbs,
             jsonld={"@context": "https://schema.org", "@type": "CollectionPage",
                     "name": f"{label} Current Affairs",
                     "description": f"One-liners, MCQs and event articles for {label}."},
             rel_next=ca_month_page_url(key, 2) if total_ol_pages > 1 else None)
        # Continuation pages (one-liners only; MCQs never exceed 15/month).
        for i in range(2, total_ol_pages + 1):
            chunk = ol_pages[i - 1]
            start_n = (i - 1) * LINES_PER_PAGE + 1
            content_i, toc_i = _ca_ol_page_content(chunk, start_n, i)
            content_i = (f'<h2 class="topic-head" id="one-liners"><span class="topic-bar" aria-hidden="true"></span>One-liners {start_n}–{start_n + len(chunk) - 1}</h2>' + content_i)
            toc_i = [("#one-liners", f"One-liners {start_n}–{start_n + len(chunk) - 1}")] + [(f"#{a}", t) for a, t in toc_i]
            body_i = head_block(f"{label} Current Affairs — One-Liners, Page {i} of {total_ol_pages}",
                                f"One-liners {start_n}–{start_n + len(chunk) - 1} of {len(ols)} for {label}, grouped by topic.")
            body_i += reader_shell(
                p, meta_html=(f'<span class="badge">Current Affairs</span> '
                              f'<a class="badge grey" href="{p}current-affairs/{year}.html">{year}</a> '
                              f'<span class="badge grey">One-liners {start_n}–{start_n + len(chunk) - 1} of {len(ols)}</span>'),
                toc=toc_i, content_html=content_i,
                source_html=('<aside class="reader-source"><h2>Source &amp; verification</h2><p>'
                             + esc(source_note) + "</p></aside>"),
                prev_res=(f"current-affairs/{key}.html", f"{label} Current Affairs"),
                next_res=next_res,
                pagination_html=ca_month_pagination(p, key, i, total_ol_pages),
                resource_id=f"current-affairs/{key}-one-liners-page-{i}",
                resource_title=f"{label} Current Affairs One-Liners",
                page_no=i, total_pages=total_ol_pages)
            page(ca_month_page_url(key, i),
                 f"{label} Current Affairs One-Liners — Page {i} of {total_ol_pages} | Pakistan Exam Hub",
                 f"{label} current affairs one-liners {start_n}–{start_n + len(chunk) - 1} of {len(ols)}, each with answer, source link and verification badge.",
                 body_i,
                 breadcrumbs=[("Home", "index.html"), ("Current Affairs", "current-affairs/index.html"),
                              (str(year), f"current-affairs/{year}.html"),
                              (label, f"current-affairs/{key}.html"),
                              (f"One-Liners — Page {i} of {total_ol_pages}", None)],
                 rel_prev=ca_month_page_url(key, i - 1),
                 rel_next=ca_month_page_url(key, i + 1) if i < total_ol_pages else None)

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
    body = head_block("Optional Practice — Mock Tests & Smart Practice",
        "Pakistan Exam Hub is a notes-first study library; this optional area lets you self-check after reading. Build a timed mock test or smart-practice session from our MCQ bank — or simply read MCQs with answers in the library.")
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
    page("practice-tests/index.html", "Optional Practice — Mock Tests & Smart Practice | Pakistan Exam Hub",
         "Optional self-check practice for Pakistan competitive exams after studying the notes: mock tests, smart practice, instant results and explanations.",
         body, extra_scripts=("logic.js", "data-questions.js", "exam.js"),
         breadcrumbs=[("Home", "index.html"), ("Optional Practice", None)])

def build_dashboard():
    body = head_block("Student Dashboard",
        "Your attempts, accuracy, subject-wise performance and weak areas — computed only from tests you have taken in this browser.")
    body += '''<section class="block"><div class="wrap">
<p><a class="btn" href="../study-notes/index.html">Continue studying notes</a>
<a class="btn secondary" href="../one-liners/index.html">Revise one-liners</a>
<a class="btn ghost" href="../practice-tests/index.html">Optional practice</a></p>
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
        [("What we offer", [f"A notes-first study library: examination guides for FPSC, PPSC, KPPSC, SPSC, BPSC, CSS, PMS, testing services, police, FIA, ASF, ANF, banking, teaching and other public-sector recruitment; {len(subjects)} subjects with {len(topics)} topic notes; one-liner Q&A; important facts; {len(questions)} MCQs readable with answers and explanations; solved past papers and current-affairs notes as verified material is added; and an optional practice area for self-checking after study."]),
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
        "Privacy policy: no accounts, browser-local storage for test history, Google Analytics visit counting, and future advertising/cookies disclosure.",
        "Privacy Policy", "This policy explains what data Pakistan Exam Hub does and does not collect.",
        [("No accounts, no personal data collection", ["You can use every feature without creating an account. We do not ask for your name, CNIC, phone number or any personal information, and this static website has no server database collecting your data."]),
         ("Browser-local storage (localStorage)", ["Mock-test attempts, scores, bookmarks, incorrect-question collections, recently viewed notes and daily-challenge completion are stored only in your own browser using localStorage, so your dashboard can show your progress. This data never leaves your device, is not sent to us, and does not sync between devices. You can delete it at any time from the dashboard (“Delete all my local data”) or by clearing your browser data."]),
         ("Cookies and advertising", ["The site currently sets no advertising cookies and shows no advertisements; clearly labelled empty advertisement spaces are reserved in the layout. If Google AdSense or similar advertising is added in future, third-party vendors including Google may use cookies to serve ads based on prior visits, and this policy will be updated before ads go live. You will be able to opt out of personalised advertising through Google Ads Settings."]),
         ("Analytics", ["We use Google Analytics 4 (free) to count visits and see which pages are read, so we can improve the site. It uses cookies and collects usage data such as pages viewed, approximate location and device type, with IP anonymisation enabled. We do not use it to identify you personally, and the site still has no accounts and no server database of your data. You can block analytics cookies in your browser settings."]),
         ("External links", ["Links to official commission websites and other external sites are provided for verification. We are not responsible for the privacy practices of external websites."]),
         ("Contact", [f'Privacy questions: <a href="mailto:{EMAIL}">{EMAIL}</a>.'])])
    trust_page("terms.html", "Terms and Conditions | Pakistan Exam Hub",
        "Terms of use for Pakistan Exam Hub educational practice material.",
        "Terms and Conditions", "By using Pakistan Exam Hub you agree to these terms.",
        [("Educational use", ["All material is provided free for personal study and examination preparation. You may not republish our question bank, notes or modules as your own commercial product."]),
         ("No guarantee", ["Study material is prepared carefully but may contain errors. Using this website does not guarantee selection, marks or success in any examination. Official advertisements, syllabus and rules of the relevant commission or department always prevail over anything on this site."]),
         ("Acceptable use", ["Do not attempt to disrupt the website, misrepresent our practice material as official papers, or use the site for unlawful purposes."]),
         ("Changes", ["Content and these terms may be updated as the platform grows. Continued use means acceptance of the updated terms."])])
    trust_page("disclaimer.html", "Disclaimer | Pakistan Exam Hub",
        "Disclaimer: independent educational site, practice questions labelled, always verify official information.",
        "Disclaimer", "Please read this before relying on any information here for an application or examination.",
        [("Independent website", ["Pakistan Exam Hub is not affiliated with FPSC, PPSC, KPPSC, SPSC, BPSC, NTS, OTS, PTS, STS, any police or armed-forces organisation, or any government body. Names of commissions and examinations are used only to describe what students are preparing for."]),
         ("Verify official information", ["Eligibility, syllabus, marks, pattern, dates and fees change by advertisement. Our examination pages show indicative preparation outlines and mark unverified fields as “See official advertisement”. Always confirm on the official website before applying."]),
         ("Practice material", ["MCQs labelled Practice or Editorially Prepared are original questions written for study; they are not official past-paper questions, and one-liners derived from them carry the same labels. Optional mock-test templates are illustrative simulations with configurable marking, not official patterns. Past papers are only listed when verifiably sourced, with verification status shown."]),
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
                    "url": f'../mcqs/{x["subject_slug"]}.html'})
    for cslug, cname, desc, slugs, ic in CATEGORIES:
        idx.append({"type": "subject", "title": cname + " category", "text": desc,
                    "url": f"../categories/{cslug}.html"})
    for s_ in subjects:
        if q_by_subject.get(s_["slug"]):
            idx.append({"type": "page", "title": s_["name"] + " one-liner Q&A",
                        "text": "one liners revision " + s_["name"], "url": f'../one-liners/{s_["slug"]}.html'})
            idx.append({"type": "page", "title": s_["name"] + " MCQs with answers",
                        "text": "mcqs explanations " + s_["name"], "url": f'../mcqs/{s_["slug"]}.html'})
    for it in past:
        idx.append({"type": "page", "title": it.get("title") or it["id"],
                    "text": "solved past paper " + (it.get("post") or ""), "url": f'../past-papers/{it["id"]}.html'})
    for it in affairs:
        idx.append({"type": "page", "title": it["headline"],
                    "text": "current affairs " + (it.get("category") or ""), "url": f'../current-affairs/{it["id"]}.html'})
    # Monthly CA archive: one entry per month hub / year page / continuation
    # page (month-level only — record bodies stay out of page JS).
    for key, m in CA_MONTHS.items():
        label = month_label(m["year"], m["month"])
        idx.append({"type": "page", "title": f"{label} Current Affairs — One-Liners & MCQs",
                    "text": f"current affairs {label} one-liners mcqs",
                    "url": f"../current-affairs/{key}.html"})
        if len(chunks(m["one-liners"], LINES_PER_PAGE)) > 1:
            for i in range(2, len(chunks(m["one-liners"], LINES_PER_PAGE)) + 1):
                idx.append({"type": "page", "title": f"{label} Current Affairs One-Liners — Page {i}",
                            "text": f"current affairs {label} one-liners",
                            "url": f"../current-affairs/{ca_month_page_url(key, i)}"})
    for y in sorted({m["year"] for m in CA_MONTHS.values()}):
        idx.append({"type": "page", "title": f"Current Affairs {y} — Monthly Archive",
                    "text": f"current affairs {y} monthly archive one-liners mcqs",
                    "url": f"../current-affairs/{y}.html"})
    for title, url, text in [("One-Liner Q&A", "../one-liners/index.html", "one liners revision"),
                             ("Important Facts & Figures", "../facts/index.html", "important dates definitions facts"),
                             ("Past Papers Library", "../past-papers/index.html", "verified past papers filters"),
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
    build_home(); build_categories(); build_exams(); build_subjects(); build_notes(); build_mcqs()
    build_oneliners(); build_facts()
    build_past(); build_affairs(); build_ca_monthly(); build_practice(); build_dashboard(); build_daily()
    build_leaderboard(); build_search(); build_trust(); build_404_admin()
    n_idx = build_data_js(); n_sm = build_seo_files()
    print(f"pages={len(PAGES)} indexable={n_sm} subjects={len(subjects)} exams={len(exams)} "
          f"topics={len(topics)} questions={len(questions)} notes={len(notes)} search_index={n_idx}")

if __name__ == "__main__":
    main()
