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
