# Pakistan Exam Hub — Competitive Exam Preparation

Free, fully static, **notes-first study library** for Pakistan competitive exams (FPSC, PPSC,
KPPSC, SPSC, BPSC, CSS, PMS, NTS/OTS/PTS/STS, police, FIA, ASF, ANF, banking, teaching,
other public-sector recruitment). Students prepare by reading subject notes, topic
explanations, one-liner Q&A, important facts and MCQs with answers/explanations; solved
past papers and current-affairs notes are added only when verifiably sourced. Mock tests are
an optional, secondary self-check area — not the core experience. Zero budget: no backend,
no accounts, no external fonts/CDNs/APIs. Student history is browser-local (localStorage).

> **Content status:** education material is at quality seed level and will be added later in
> bulk. The system (structure, search, MCQ bank, mock tests, dashboard, analytics) is complete
> and tested end-to-end. Past papers, notifications and dated current affairs are honestly
> empty until verifiably sourced material is added — never fabricate them.

## Preview locally
```bash
cd site
python3 -m http.server 8000
# open http://localhost:8000
```
(Opening `index.html` from `file://` also works; relative links are used throughout.)

## Architecture
- `data/*.json` — core data: `subjects.json` (24), `examinations.json` (20 categories),
  `past-papers.json`, `current-affairs.json`, `notifications.json` (schema + empty `items`),
  `sources.json`.
- `data/parts/*.json` — content parts merged at build: `topics-*.json` (topic modules),
  `questions-*.json` (MCQ bank), `notes-*.json` (study notes).
- `data/templates/` — copy-paste templates + example MCQ CSV.
- `tools/build.py` — static generator (Python 3 stdlib only). Renders all HTML pages,
  `assets/data-questions.js`, `assets/search-index.js`, `sitemap.xml`, `robots.txt`, `_headers`.
- `tools/validate.py` — data integrity (schemas, duplicate slugs/questions, MCQ integrity,
  label/difficulty values, topic↔subject match) + generated-HTML checks (broken internal
  links, duplicate titles, missing meta description, exactly one H1).
- `tools/test_logic.js` — Node tests for scoring/negative marking/shuffle/daily/history logic.
- `tools/import_mcqs_csv.py` — bulk MCQ import from CSV (see below).
- `tools/make_core_data.py` — regenerates subjects/examinations/empty schemas (edit lists there).
- `assets/` — one CSS file, small vanilla JS (`app.js`, `logic.js`, `exam.js`, `mcq.js`,
  `search.js`, `dashboard.js`, `reader.js`, `listing.js`), generated data JS, SVG favicon/logo. No images required.
- `admin-local/` — local-only JSON snippet helper. **Not** a public admin panel: no login, no
  server, cannot change the live site. It is noindex + robots-disallowed and not linked
  anywhere public. Delete it before deploying if you prefer.

## Study reader & pagination (how it works)

Every resource (topic, note, MCQ collection, one-liner collection, fact collection,
solved past paper, current-affairs entry) opens in its own reader page (`reader.js` +
`reader_shell()` in `tools/build.py`):

- **Toolbar (every reader page):** font A− / A+ / Reset (15–24 px, default 18),
  reading theme cycle Light → Comfort → Dark, ☆ Bookmark (saved to the dashboard's
  "Saved reading" list), in-resource search with highlight + jump, reading-progress
  bar + "% read". Preferences and progress are browser-local (localStorage) with
  graceful defaults when localStorage is unavailable.
- **Resume last page:** the last page read of each multi-page resource is remembered;
  opening another page of the same resource shows a "Resume Page N" banner.
- **Table of contents:** every section of a resource, linked to the exact page that
  holds it (`<details>` — collapsible, collapsed by default on ≤640 px screens).
- **Pagination (static files, direct URLs, works without JS):** MCQ/solved-paper
  questions 15/page, one-liners/facts 25/page, topics/notes split by whole section
  only when longer than 250 words (~300 words/page). Short resources stay single
  page — pagination is never artificial. Page 1 is `<slug>.html`, later pages
  `<slug>-page-2.html`, with `rel="prev/next"`, unique titles/meta/H1, Previous
  disabled on page 1, Next disabled on the last page. Refresh/back/forward work
  because each page is a real URL.
- **Latest first:** listings are generated latest-first from record dates
  (`build_resources()` + `latest_cards()`); homepage, category and subject pages
  show "Recently updated"; listings offer Latest / Oldest / A–Z sorting
  (`listing.js`, `data-sortable` grids with `data-published`/`data-updated`).
  A new resource appears automatically in its category, subcategory, latest
  section and search index on rebuild — no manual page edits. **Updating a
  resource never changes its `published_date`** (validator errors if
  `updated_date < published_date`); resources without their own date show the
  honest seed-library date (08 Dec 2026, labelled).
- **Content-addition checklist (Part 11):** 1) copy the matching JSON template from
  `data/templates/`; 2) fill required fields incl. `id`, `source_url`,
  `published_date`, `verification_status`; 3) `python3 tools/validate.py`
  (checks fields, dates, duplicates, PDF/download bans, reader-toolbar presence);
  4) `python3 tools/build.py` (generates reader page + pagination + listings +
  latest + search index + sitemap); 5) spot-check the new page, its page 2 and
  its category/latest placement; 6) commit + push. Unverified material is never
  published as verified — `verification_status` must be `to-verify`/`unverified`
  until genuinely checked.
- **No PDF:** no download buttons, no `download=` attributes, no `.pdf` links,
  no external viewer — online HTML reading only (validator enforces this).

## How to add education material later
1. **MCQs (bulk, easiest):** prepare a CSV with columns
   `question,option_a,option_b,option_c,option_d,correct,explanation,subject,topic,difficulty`
   (optional: `topic_label,label,exam_categories,source_note`; `correct` = A–D or 0–3;
   `subject`/`topic` are slugs — see `data/subjects.json` and topic page URLs).
   Then:
   ```bash
   python3 tools/import_mcqs_csv.py path/to/questions.csv --dry-run   # check first
   python3 tools/import_mcqs_csv.py path/to/questions.csv             # writes data/parts/questions-imported.json
   ```
   Duplicates (by question text) are skipped automatically; errors are reported per line and
   nothing is written until the CSV is clean.
2. **MCQs / topic lessons / study notes (by hand):** copy a template from
   `data/templates/README-templates.md` into the matching `data/parts/*.json` array
   (or use the `admin-local/` helper form to generate the JSON snippet).
3. **Past papers / current affairs / notifications / authored one-liners / facts:** add
   records to `items[]` in `data/past-papers.json`, `data/current-affairs.json`,
   `data/notifications.json`, `data/one-liners.json`, `data/facts.json` using the templates
   in `data/templates/README-templates.md`. Listing, category, detail and homepage/exam
   rendering is automatic (filters wired); empty sections show honest empty states.
   Every record should carry `source_url`, `published_date`, `review_date` and
   `verification_status`. Research multiple reliable sources, verify, then write original
   explanations — never copy copyrighted material verbatim.
4. **Validate + rebuild + test:**
   ```bash
   python3 tools/build.py && python3 tools/validate.py && node tools/test_logic.js
   ```
5. **Deploy** the `site/` folder to any free static host (e.g. Cloudflare Pages / GitHub
   Pages). No build step is needed on the host; upload the generated files as-is.
   `tools/` and `data/` may be excluded from the deploy if desired (the site does not fetch
   them at runtime), but keeping them in the repo is the content source of truth.

## Content honesty rules (do not break)
- Never invent announcements, dates, eligibility, marks/patterns, past papers, statistics,
  testimonials, rankings or search volumes.
- MCQ labels: `Practice` / `Editorially Prepared` for our questions. `Verified Past Paper` /
  `Officially Sourced` only when genuinely verified.
- Exam syllabus sections are indicative preparation outlines unless verified from the official
  source; eligibility/marks/duration stay "See official advertisement" until verified.
- Mock-test templates are illustrative practice simulations with user-configurable marking.
- Current affairs/notifications: dated + sourced only. Leaderboard stays disabled until a
  real shared backend exists (no fabricated rankings).
- Review workflow for outdated material: when a commission changes syllabus/rules, update
  `data/examinations.json` (via `tools/make_core_data.py`), re-check affected topic modules
  and MCQs, then validate + rebuild. Dated current-affairs entries should be reviewed for
  staleness before each exam season.

## SEO / AdSense notes
- Canonical base is `https://hamadkhanmarwat33.github.io/pakistan-exam-hub/` (in `tools/build.py`).
  **Change `BASE` there and rebuild if the real domain differs** (e.g. `pakistanexamhub.pages.dev` if Cloudflare Pages is connected).
- Unique title/meta per page, breadcrumbs + BreadcrumbList JSON-LD, Organization/WebSite
  (+ working SearchAction) on home, LearningResource/Article where apt. No fake reviews/ratings.
- `sitemap.xml` lists indexable pages only; search/dashboard/leaderboard/admin/404 are noindex.
- `_headers` (Cloudflare Pages) sets security headers incl. a CSP that allows the site's own
  inline scripts/styles (`'unsafe-inline'` for script/style — needed by small inline helpers;
  tighten later by moving them to files if desired). On hosts that ignore `_headers`, set the
  same headers in host settings.
- Ad slots are reserved, labelled, empty placeholders (`.ad-slot`, min-height to avoid layout
  shift), never inside exam controls. To hide them until ads exist, add `.ad-slot{display:none}`
  to `assets/style.css`. No AdSense code is included; approval is not guaranteed and content
  volume is seed-level until more material is added.

## Study reader & pagination
Every study resource (topic notes, study notes, one-liner collections, MCQ explanation
pages, facts, solved past papers, current-affairs entries) opens in a dedicated online
reader page: title, category/subject, real published/updated dates, table of contents,
highlighted key facts, source & verification block, Previous/Next resource, Back to
Contents, adjustable font size + comfort theme + search-within-resource (persisted in
localStorage), and reading-position restore. Pagination is static generated pages
(page 1 keeps the original URL; `-page-2.html`, `-page-3.html`, …) so links work
without JavaScript and are indexable with rel=prev/next: 15 questions/page for
MCQ/solved-paper reading, 25 lines/page for one-liners/facts, section-based splitting
for topic/note pages above ~700 words. Short resources are never artificially split.
Homepage/category/subject pages show "Recently updated" (latest first) and listings
offer Latest / Oldest / A–Z sorting. There are no PDF downloads or external viewers —
online HTML reading only.
