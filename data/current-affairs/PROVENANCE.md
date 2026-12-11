# Current Affairs — provenance rules

Every current-affairs record in this database must follow these rules.
They are enforced by `tools/validate_ca.py` (wired into `tools/validate.py`)
and by the merge gate in `tools/merge_ca.py`; the rules below are the
human-readable version of those checks.

## 1. No verbatim copying

- Never copy text from a news article, book, coaching note, past paper or
  any other source word-for-word. Headlines, questions, explanations,
  summaries and article sections must be written in your own words.
- Short factual phrases (a person's name, an official title, a figure)
  are facts, not copying; whole sentences and paragraphs are not.
- If a record reproduces text with permission, set
  `"original_or_authorized": "authorized"` and explain who authorised it
  in `"authorization_note"`. Anything else must be `"original"`.

## 2. Facts are independently researched

- Research each event from its sources before writing — do not write from
  memory and do not invent dates, figures, names or outcomes.
- Verification levels (`verification_status`):
  - `L1_OFFICIAL` — confirmed by an official source (government,
    commission, international body, or the institution itself).
  - `L2_MULTI_SOURCE` — confirmed by two or more independent reliable
    sources (no official source available).
  - `L3_NEEDS_REVIEW` — a single or unconfirmed source. Light path
    (Hamad's decision): the record IS published, but ONLY with the
    prominent "Needs Review — verify from official source" label on
    every card/detail page plus a detail-page notice — never as an
    established fact, and never without its source link. Re-verify and
    promote to L1/L2 as soon as possible.
- Every record carries its sources: `source_url` (primary source, always
  required — L1/L2/L3 alike, no exceptions) and, for articles,
  `source_links` (at least one link).
  Record the source you actually checked in `source_note`.

## 3. Dates are real

- `event_date` is the date the event happened; `publication_date` is the
  date the record was first published. `publication_date` is set once and
  never rewritten — later edits bump `updated_date`.
- Never invent a date to fill a gap. If the exact date is unknown, use the
  earliest confirmed date and say so in `source_note` — or leave the
  record as `L3_NEEDS_REVIEW` until the date is confirmed.

## 4. Duplicates are not published twice

- Each fact is recorded once. `tools/dedup_ca.py` flags exact copies,
  similarly worded questions, the same event + answer, and the same
  date + personality. Run it before merging; its report names the kept
  canonical record and the dropped duplicates (with reasons) and
  preserves the dropped records' source URLs on the kept record.

## 5. No downloads, no PDFs

- Current-affairs material is read online as structured HTML only.
  Never add `pdf_url`, `download_url` or any download field to a record
  (the validator rejects it, same as the rest of the site).

## 6. Scope

- Database scope is January 2024 – December 2026 (36 months), split by
  year/month under `data/current-affairs/<year>/`. Categories are the
  15 Phase-10 categories in `categories.json` (plus kept legacy slugs
  for already-published URLs; new records use a Phase-10 category).
- Categories with no entries yet show an honest empty state on
  the site — never publish invented entries to fill a category.
