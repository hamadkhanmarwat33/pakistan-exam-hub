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

## Current affairs entry (add to items[] in data/current-affairs.json — dated + sourced only)
```json
{"id":"ca-001","headline":"...","explanation":"...","category":"pakistan-current-affairs","subcategory":"","event_date":"2026-01-01","publication_date":"2026-01-02","key_facts":["Fact"],"exam_relevance":"Why it matters for CSS/PMS.","source_links":[{"title":"Official source","url":"https://example.gov.pk"}],"verification_status":"verified"}
```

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
Templates above; entries render automatically on category + detail pages (current affairs)
and homepage + exam page (notifications). Current affairs REQUIRE event_date + source_links.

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
