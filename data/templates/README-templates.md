# Content templates — copy, fill, paste into the right data file, then validate + rebuild

## MCQ (add to a data/parts/questions-*.json array, or use CSV import)
```json
{"id":"new-001","subject_slug":"general-knowledge","topic_slug":"capitals-currencies","topic":"Capitals & Currencies","question":"...?","options":["A","B","C","D"],"answer_index":0,"explanation":"Why the correct answer is correct.","difficulty":"Easy","label":"Practice","exam_categories":["ppsc","fpsc"],"source_note":"Original practice question — verify against standard textbooks"}
```
Labels allowed: Practice, Editorially Prepared. (Verified Past Paper / Officially Sourced only when genuinely verified.)
Difficulty: Easy | Moderate | Difficult | Advanced. answer_index: 0=A,1=B,2=C,3=D.

## Topic lesson (add to a data/parts/topics-*.json array)
```json
{"slug":"my-topic","subject_slug":"english-grammar","title":"My Topic","summary":"One or two sentences.","explanation":["Paragraph 1","Paragraph 2"],"key_points":["Rule 1","Rule 2"],"examples":[{"title":"Example","body":"..."}],"common_mistakes":["Mistake 1"]}
```

## Study note (add to data/parts/notes-seed.json or a new notes-*.json)
```json
{"slug":"my-note","subject_slug":"mathematics","title":"My Note","type":"Revision Note","summary":"...","body":["Paragraph"],"items":["Fact 1","Fact 2"],"source_note":"Original study note — verify against standard textbooks"}
```
Type: Revision Note | Important Facts | Formulas | Timeline | Definitions | Preparation Guide

## Past paper record (add to items[] in data/past-papers.json — ONLY if verifiably sourced)
```json
{"id":"pp-001","commission":"PPSC","organization":"Punjab Public Service Commission","exam_slug":"ppsc","post":"Assistant","subject_slug":"general-knowledge","year":2024,"title":"...","pdf_url":null,"online_practice":false,"answer_key_status":"unverified","source_url":"https://official-source.example","verification_status":"unverified","authenticity_note":"How authenticity was checked."}
```

## Current affairs entry (add to a SPLIT file — never to data/current-affairs.json by hand)
Split source of truth: `data/current-affairs/<year>/<YYYY-MM>-<type>.json`
(`-one-liners`, `-mcqs`, `-articles`, `-collection`). Full JSON Schemas with
placeholder examples: `ca-one-liner.json`, `ca-mcq.json`, `ca-article.json`,
`ca-monthly-collection.json` in this folder. Article example:
```json
{"id":"ca-2026-12-001","record_type":"article","headline":"...","summary":"One or two sentences.","explanation":"...","sections":[{"heading":"What happened","body":"..."}],"category":"pakistan-current-affairs","subcategory":"","topic":"...","event_date":"2026-12-01","publication_date":"2026-12-02","month":12,"year":2026,"key_facts":["Fact"],"exam_relevance":"Why it matters for CSS/PMS.","source_links":[{"title":"Official source","url":"https://example.gov.pk"}],"source_url":"https://example.gov.pk","verification_status":"L1_OFFICIAL","original_or_authorized":"original"}
```
IDs: one-liner `ca-ol-YYYY-MM-NNN`, MCQ `ca-mcq-YYYY-MM-NNN`, article
`ca-YYYY-MM-NNN`, collection `ca-collection-YYYY-MM`. Verification:
`L1_OFFICIAL` (official source) | `L2_MULTI_SOURCE` (2+ independent reliable
sources) | `L3_NEEDS_REVIEW` (held back, never published until re-verified).
`original_or_authorized`: `original` (own words) or `authorized` (+
`authorization_note`). Workflow after editing split files (from `site/`):
`python3 tools/dedup_ca.py && python3 tools/merge_ca.py && python3 tools/validate.py && python3 tools/build.py`.
`merge_ca.py` writes the publishable-articles-only `data/current-affairs.json`
that `build.py` renders (L3 held back) plus the light
`data/current-affairs-index.json`. Rules: `data/current-affairs/PROVENANCE.md`.

## Notification (add to items[] in data/notifications.json — official source only)
```json
{"id":"n-001","title":"...","organization":"FPSC","exam_slug":"fpsc","announcement_date":"2026-01-01","last_date":"2026-01-31","official_url":"https://www.fpsc.gov.pk","verification_status":"verified"}
```

## Exam category (add to data/examinations.json, or edit tools/make_core_data.py and re-run it)
Copy an existing exam object; keep eligibility/marks/duration as "See official advertisement" unless verified from the official source, and syllabus_status "indicative-outline" unless the official syllabus is verified.

## Content metadata (ALL content types)
Every record may/should carry: `"source_url"`, `"published_date"` (YYYY-MM-DD),
`"review_date"` (YYYY-MM-DD), `"verification_status"` (`verified` | `to-verify` | `unverified`),
`"source_note"`. Workflow: research multiple reliable sources → verify → write an ORIGINAL
explanation in your own words. Never copy copyrighted books/coaching material verbatim.
The validator checks these fields when present.

## One-liner (authored; add to items[] in data/one-liners.json)
Derived one-liners are generated automatically from the MCQ bank. Authored one-liners:
```json
{"id":"ol-001","subject_slug":"pakistan-affairs","topic_slug":null,"question":"...?","answer":"...","explanation":"Optional short note.","source_url":"https://reliable-source.example","published_date":"2026-01-01","review_date":"2026-07-01","verification_status":"verified","source_note":"How it was verified."}
```

## Fact / date / personality / definition (add to items[] in data/facts.json)
```json
{"id":"fact-001","category":"important-dates","subject_slug":"pakistan-affairs","fact":"...","source_url":"https://reliable-source.example","published_date":"2026-01-01","review_date":"2026-07-01","verification_status":"verified","source_note":"..."}
```
Category: important-dates | personalities | definitions | facts-and-figures

## Article / study note with metadata
Study-note template above, plus optional `source_url`, `published_date`, `review_date`,
`verification_status` fields.

## Solved past paper (questions render in reading mode on the detail page)
Past-paper template above, plus optional:
`"questions":[{"question":"...?","options":["A","B","C","D"],"answer_index":0,"explanation":"..."}]`,
`"topic"`, `"published_date"`, `"review_date"`. Listing + detail pages render automatically.

## Current affairs / notification
Articles render automatically on category + detail pages (current affairs)
and homepage + exam page (notifications). Current affairs REQUIRE event_date + source_links.
One-liners and MCQs live in the split files and are indexed in
`data/current-affairs-index.json`; only articles are merged into
`data/current-affairs.json` for the build, so listing pages never load the
whole CA database. Categories: the 15 Phase-10 categories in
`data/current-affairs/categories.json` (kept legacy slugs exist for old URLs;
new records use a Phase-10 category); empty categories show an honest empty
state, never invented entries.

## Official syllabus information
Only mark an exam `syllabus_status` as official when verified from the commission's own
published syllabus; record `source_url` + `review_date` in the exam record and keep
eligibility/marks/duration as "See official advertisement" until verified per advertisement.

## Resource schema (reader system — ALL study resources)
Every resource that opens in the study reader supports:
```json
{"id":"unique-id","title":"...","category":"main category","subcategory":"...",
 "subject_slug":"english-grammar","topic_slug":"prepositions",
 "published_date":"2026-01-01","updated_date":"2026-01-01",
 "content":"structured fields per type (explanation/body/items/questions/...)",
 "source_url":"https://reliable-source.example","verification_status":"verified|to-verify|unverified",
 "source_note":"How it was verified."}
```
Rules:
- `published_date` is set ONCE when first published and is NEVER changed on later
  updates — bump `updated_date` instead (validator rejects updated < published).
- New/updated resources automatically appear in their category, subject page and the
  homepage "Recently updated" section (latest first) after validate + rebuild.
- Long resources paginate automatically in the reader: MCQ/solved-paper pages 15
  questions/page, one-liner/fact pages 25 lines/page, topic/note pages split by whole
  section only above ~700 words. Short resources stay on one page. Never split a
  paragraph, table or explanation to force pagination.
- NO PDF: never add `pdf_url`, download buttons or external PDF viewers. All material
  is structured HTML read online inside Pakistan Exam Hub (validator enforces this).
- Seed-library material without its own dates shows the honest seed date
  (8 Dec 2026, labelled "seed library") — do not invent per-resource dates.
