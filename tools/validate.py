#!/usr/bin/env python3
"""Validate data integrity + generated HTML (links, titles, meta, h1). Exit 1 on errors."""
import json, pathlib, re, sys, collections
ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
errors, warnings = [], []

def load(name): return json.loads((DATA / name).read_text(encoding="utf-8"))
def parts(pattern):
    out = []
    for f in sorted((DATA / "parts").glob(pattern)):
        out += json.loads(f.read_text(encoding="utf-8"))
    return out

subjects = load("subjects.json"); exams = load("examinations.json")
topics = parts("topics-*.json"); questions = parts("questions-*.json"); notes = parts("notes-*.json")
SUB = {s["slug"] for s in subjects}; EXAM = {e["slug"] for e in exams}
TOPIC = {t["slug"]: t for t in topics}

for name, items in [("subjects", subjects), ("exams", exams), ("topics", topics), ("notes", notes)]:
    slugs = [x["slug"] for x in items]
    dup = [s for s, c in collections.Counter(slugs).items() if c > 1]
    if dup: errors.append(f"duplicate {name} slugs: {dup}")
ids = [q["id"] for q in questions]
dup = [s for s, c in collections.Counter(ids).items() if c > 1]
if dup: errors.append(f"duplicate question ids: {dup[:10]}")
norm = [re.sub(r"[^a-z0-9 ]", "", q["question"].lower()).strip() for q in questions]
dup = [s for s, c in collections.Counter(norm).items() if c > 1]
if dup: errors.append(f"duplicate question texts: {dup[:5]}")

LABELS = {"Verified Past Paper", "Officially Sourced", "Practice", "Editorially Prepared"}
DIFF = {"Easy", "Moderate", "Difficult", "Advanced"}
for q in questions:
    if len(q.get("options", [])) != 4: errors.append(f'{q["id"]}: not 4 options')
    if len(set(q.get("options", []))) != 4: errors.append(f'{q["id"]}: duplicate options')
    if q.get("answer_index") not in (0, 1, 2, 3): errors.append(f'{q["id"]}: bad answer_index')
    if not q.get("explanation"): errors.append(f'{q["id"]}: missing explanation')
    if q.get("label") not in LABELS: errors.append(f'{q["id"]}: bad label {q.get("label")}')
    if q.get("difficulty") not in DIFF: errors.append(f'{q["id"]}: bad difficulty')
    if q.get("subject_slug") not in SUB: errors.append(f'{q["id"]}: unknown subject')
    t = TOPIC.get(q.get("topic_slug"))
    if not t: errors.append(f'{q["id"]}: unknown topic {q.get("topic_slug")}')
    elif t["subject_slug"] != q["subject_slug"]:
        errors.append(f'{q["id"]}: topic/subject mismatch')
    for c in q.get("exam_categories", []):
        if c not in EXAM: errors.append(f'{q["id"]}: unknown exam category {c}')
for t in topics:
    if t["subject_slug"] not in SUB: errors.append(f'topic {t["slug"]}: unknown subject')
    for f in ("summary", "explanation", "key_points", "examples", "common_mistakes"):
        if not t.get(f): errors.append(f'topic {t["slug"]}: missing {f}')
    if not t.get("id"): errors.append(f'topic {t["slug"]}: missing id')
    if t.get("verification_status") not in ("original", "verified", "to-verify", "unverified"):
        errors.append(f'topic {t["slug"]}: bad/missing verification_status')
    if not t.get("source_note"): errors.append(f'topic {t["slug"]}: missing source_note')
if len({t.get("id") for t in topics}) != len(topics):
    errors.append("topics: duplicate ids")
for n in notes:
    if n["subject_slug"] not in SUB: errors.append(f'note {n["slug"]}: unknown subject')
    if not n.get("id"): errors.append(f'note {n["slug"]}: missing id')
    if n.get("verification_status") not in ("original", "verified", "to-verify", "unverified"):
        errors.append(f'note {n["slug"]}: bad/missing verification_status')
    if not n.get("source_note"): errors.append(f'note {n["slug"]}: missing source_note')
if len({n.get("id") for n in notes}) != len(notes):
    errors.append("notes: duplicate ids")
for e in exams:
    for s in e["typical_preparation_subjects"]:
        if s not in SUB: errors.append(f'exam {e["slug"]}: unknown subject {s}')


# --- content-system records: past papers / current affairs / notifications / one-liners / facts ---
import datetime as _dt
def _check_meta(kind, it):
    # L3_NEEDS_REVIEW is publishable WITH a label (light path, Hamad's
    # decision) — accepted here like L1/L2; it is never silently treated as
    # verified. source_url (checked below) is still required on every record.
    vs = it.get("verification_status")
    if vs is not None and vs not in ("verified", "to-verify", "unverified", "original",
                                     "L1_OFFICIAL", "L2_MULTI_SOURCE", "L3_NEEDS_REVIEW"):
        errors.append(f'{kind} {it.get("id")}: bad verification_status {vs}')
    for f in ("published_date", "publication_date", "updated_date", "review_date", "event_date", "announcement_date", "last_date"):
        v = it.get(f)
        if v:
            try: _dt.date.fromisoformat(str(v))
            except ValueError: errors.append(f'{kind} {it.get("id")}: bad {f} {v}')
    if it.get("pdf_url"):
        errors.append(f'{kind} {it.get("id")}: pdf_url not allowed — online reading only, no PDF download/viewer')
    pub = it.get("published_date") or it.get("publication_date")
    upd = it.get("updated_date")
    if pub and upd and str(upd) < str(pub):
        errors.append(f'{kind} {it.get("id")}: updated_date before published_date (never rewrite publication date)')
    for f in ("source_url", "official_url"):
        v = it.get(f)
        if v and not str(v).startswith(("http://", "https://")):
            errors.append(f'{kind} {it.get("id")}: {f} not a URL')
for name in ("past-papers", "current-affairs", "notifications", "one-liners", "facts"):
    try: items = load(name + ".json")["items"]
    except FileNotFoundError: items = []
    ids = [x.get("id") for x in items]
    dup = [i for i, c in collections.Counter(ids).items() if c > 1]
    if dup: errors.append(f"duplicate {name} ids: {dup}")
    for it in items:
        _check_meta(name, it)
        if it.get("exam_slug") and it["exam_slug"] not in EXAM:
            errors.append(f'{name} {it.get("id")}: unknown exam_slug')
        if it.get("subject_slug") and it["subject_slug"] not in SUB:
            errors.append(f'{name} {it.get("id")}: unknown subject_slug')
        if name == "current-affairs" and not (it.get("event_date") and it.get("source_links")):
            errors.append(f'current-affairs {it.get("id")}: needs event_date + source_links')
        if name == "past-papers":
            if it.get("answer_key_status") not in ("verified", "unverified", "none", None):
                errors.append(f'past-papers {it.get("id")}: bad answer_key_status')
            for q in it.get("questions") or []:
                if len(q.get("options", [])) != 4 or q.get("answer_index") not in (0, 1, 2, 3):
                    errors.append(f'past-papers {it.get("id")}: solved question malformed')
        if name == "one-liners" and not (it.get("question") and it.get("answer")):
            errors.append(f'one-liners {it.get("id")}: needs question + answer')
        if name == "facts" and it.get("category") not in ("important-dates", "personalities", "definitions", "facts-and-figures"):
            errors.append(f'facts {it.get("id")}: bad category')
for q in questions:
    _check_meta("question", q)
for t in topics:
    _check_meta("topic", t)
for n in notes:
    _check_meta("note", n)

# --- current-affairs schema / dedup / category validation (tools/validate_ca.py) ---
try:
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import validate_ca
    _ca_errors, _ca_warnings, _ca_stats = validate_ca.run_ca_validation()
    errors += _ca_errors
    warnings += _ca_warnings
    print(f"ca: split_records={_ca_stats['split_records']} merged_articles={_ca_stats['merged_articles']} categories={_ca_stats['categories']}")
except Exception as exc:
    errors.append(f"validate_ca failed to run: {exc}")

# HTML checks (skip the Google Search Console verification file — not a page)
html_files = [p for p in ROOT.rglob("*.html") if "tools" not in p.parts and not p.name.startswith("google")]
titles = {}
broken = []
for f in html_files:
    text = f.read_text(encoding="utf-8")
    rel = str(f.relative_to(ROOT))
    m = re.search(r"<title>(.*?)</title>", text, re.S)
    if not m or not m.group(1).strip(): errors.append(f"{rel}: missing title")
    elif m.group(1) in titles: errors.append(f"{rel}: duplicate title with {titles[m.group(1)]}")
    else: titles[m.group(1)] = rel
    if 'name="description"' not in text: errors.append(f"{rel}: missing meta description")
    pdf_hrefs = re.findall(r'href="([^"]+\.pdf)"', text, re.I)
    # Site-hosted PDFs only: an external http(s) link ending in .pdf is an
    # official-source citation (e.g. an SBP / Finance Division / Nobel Prize
    # PDF that a current-affairs record cites as its source), not a
    # PDF download/viewer offered by this site. The ban stays for any
    # relative / same-site .pdf href, for "PDF" viewer wording and for
    # download attributes (checked below).
    site_pdf = [h for h in pdf_hrefs if not h.startswith(("http://", "https://"))]
    if site_pdf or ">PDF<" in text or "Original PDF" in text:
        errors.append(f"{rel}: PDF download/viewer link present — online reading only")
    if ' download=' in text or ' download"' in text:
        errors.append(f"{rel}: download attribute present — online reading only, no forced download")
    # Reader pages (identified by the reader-body article) must carry the full
    # toolbar: font controls incl. reset, theme, bookmark, search, progress.
    if 'id="reader-body"' in text:
        if 'class="reader-toolbar"' not in text:
            errors.append(f"{rel}: reader page missing reader toolbar")
        if 'data-resource-id=""' in text:
            errors.append(f"{rel}: reader page missing resource id (bookmark/resume need it)")
        if 'data-reader="font-reset"' not in text or 'data-reader="bookmark"' not in text:
            errors.append(f"{rel}: reader toolbar missing font-reset or bookmark button")
        if 'id="reader-progress-bar"' not in text:
            errors.append(f"{rel}: reader page missing reading-progress bar")
    # Paginated pages must show different-page navigation, not a bare number
    if re.search(r"— Page \d+ of \d+", text):
        if 'class="pagination"' not in text:
            errors.append(f"{rel}: paginated page missing pagination nav")
    h1 = len(re.findall(r"<h1[ >]", text))
    if h1 != 1: errors.append(f"{rel}: h1 count {h1}")
    for href in re.findall(r'(?:href|src)="([^"]+)"', text):
        if href.startswith(("http://", "https://", "mailto:", "#", "data:")): continue
        target = href.split("?")[0].split("#")[0]
        if not target: continue
        resolved = (f.parent / target).resolve()
        if target.endswith("/"): resolved = resolved / "index.html"
        if not resolved.exists(): broken.append(f"{rel} -> {href}")
if broken: errors.append(f"broken internal links ({len(broken)}): " + "; ".join(broken[:20]))

print(f"subjects={len(subjects)} exams={len(exams)} topics={len(topics)} questions={len(questions)} notes={len(notes)}")
print("labels:", dict(collections.Counter(q["label"] for q in questions)))
print("difficulty:", dict(collections.Counter(q["difficulty"] for q in questions)))
print("answer_index:", dict(sorted(collections.Counter(q["answer_index"] for q in questions).items())))
print("questions per subject:", dict(sorted(collections.Counter(q["subject_slug"] for q in questions).items())))
print(f"html_pages={len(html_files)} broken_links={len(broken)}")
for w in warnings: print("WARN:", w)
if errors:
    print(f"\n{len(errors)} ERROR(S):")
    for e in errors[:60]: print(" -", e)
    sys.exit(1)
print("VALIDATION PASSED")
