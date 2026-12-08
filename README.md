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
  `search.js`, `dashboard.js`), generated data JS, SVG favicon/logo. No images required.
- `admin-local/` — local-only JSON snippet helper. **Not** a public admin panel: no login, no
  server, cannot change the live site. It is noindex + robots-disallowed and not linked
  anywhere public. Delete it before deploying if you prefer.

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
- Canonical base is the placeholder `https://pakistanexamhub.pages.dev/` (in `tools/build.py`).
  **Change `BASE` there and rebuild if the real domain differs.**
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
