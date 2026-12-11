#!/usr/bin/env python3
"""Merge split current-affairs files into the build input.

Split source of truth: data/current-affairs/<year>/<YYYY-MM>-<type>.json
  types: one-liners | mcqs | articles | collection
  envelope: {"schema_version": 1, "record_type": ..., "year": ..., "month": ..., "items": [...]}

Outputs (written by this script, never edited by hand):
  data/current-affairs.json       — publishable ARTICLES (L1_OFFICIAL /
                                    L2_MULTI_SOURCE, plus L3_NEEDS_REVIEW
                                    under the light path: published ONLY
                                    with a "Needs Review" label rendered by
                                    build.py, never as an established fact;
                                    legacy "verified" is normalised to
                                    L2_MULTI_SOURCE). This is the file
                                    build.py renders, so listing pages never
                                    load the whole CA database: one-liner
                                    and MCQ files are never read by the build.
  data/current-affairs-index.json — light index of EVERY record (id, type,
                                    year, month, category, headline/question,
                                    verification_status, source file) for
                                    validation / dedup / search without
                                    loading full record bodies.

Publish gate (light path, Hamad's decision): L3_NEEDS_REVIEW articles
(and legacy "to-verify") ARE published, flagged verification_status
L3_NEEDS_REVIEW, and build.py must render them with a prominent
"Needs Review — verify from official source" label plus a detail-page
notice — never as verified/established fact. L3 one-liners/MCQs are NOT
merged (the merged file holds articles only) and stay in their split
file. Articles with an unknown/missing verification_status are held
back and reported, never published.

If no split files exist, the merged file is left untouched (source of truth
has not moved yet). Run after editing split files, before validate + build:
  python3 tools/merge_ca.py && python3 tools/validate.py && python3 tools/build.py
Usage: python3 tools/merge_ca.py [--check]   (from site/)
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CA_DIR = DATA / "current-affairs"
MERGED = DATA / "current-affairs.json"
INDEX = DATA / "current-affairs-index.json"

LEGACY_STATUS = {"verified": "L2_MULTI_SOURCE", "to-verify": "L3_NEEDS_REVIEW"}
# Light path (Hamad's decision): L3 is publishable WITH a Needs Review label.
PUBLISHABLE = {"L1_OFFICIAL", "L2_MULTI_SOURCE", "L3_NEEDS_REVIEW"}
FILENAME_RE = re.compile(r"^(\d{4})-(\d{2})-(one-liners|mcqs|articles|collection)\.json$")
TYPE_OF_FILE = {"one-liners": "one-liner", "mcqs": "mcq", "articles": "article",
                "collection": "collection"}

MERGED_SCHEMA_DOC = {
    "id": "string",
    "headline": "string",
    "summary": "string",
    "explanation": "string",
    "sections": [{"heading": "string", "body": "string"}],
    "category": "string",
    "subcategory": "string",
    "topic": "string",
    "personalities": ["string"],
    "event_date": "YYYY-MM-DD",
    "publication_date": "YYYY-MM-DD",
    "updated_date": "YYYY-MM-DD|null",
    "review_date": "YYYY-MM-DD|null",
    "month": "int 1-12",
    "year": "int 2024-2026",
    "key_facts": ["string"],
    "exam_relevance": "string",
    "source_links": [{"title": "string", "url": "string"}],
    "verification_status": "L1_OFFICIAL|L2_MULTI_SOURCE|L3_NEEDS_REVIEW",
    "original_or_authorized": "original|authorized",
    "authorization_note": "string|null",
    "source_url": "string",
    "source_note": "string",
    "related_one_liner_ids": ["string"],
    "related_mcq_ids": ["string"],
    "subject_slug": "string|null",
    "topic_slug": "string|null",
    "record_type": "article",
}


def split_files():
    """Split CA files only: <year>/<YYYY-MM>-<type>.json (registry/docs at the
    CA_DIR root, e.g. categories.json, are NOT record files)."""
    if not CA_DIR.is_dir():
        return []
    out = []
    for f in sorted(CA_DIR.glob("[0-9][0-9][0-9][0-9]/*.json")):
        if FILENAME_RE.match(f.name):
            out.append(f)
    return out


def collect_split_records():
    """[(record, source_path)] from every split file, in file order.
    Envelope year/month are checked against the filename; mismatches raise."""
    records = []
    for f in split_files():
        m = FILENAME_RE.match(f.name)
        year, month, ftype = int(m.group(1)), int(m.group(2)), m.group(3)
        try:
            doc = json.loads(f.read_text(encoding="utf-8"))
        except Exception as exc:
            raise ValueError(f"{f.relative_to(ROOT)}: invalid JSON: {exc}")
        items = doc.get("items") if isinstance(doc, dict) else None
        if items is None:
            raise ValueError(f"{f.relative_to(ROOT)}: expected an object with an 'items' list")
        if doc.get("year") not in (None, year) or doc.get("month") not in (None, month):
            raise ValueError(f"{f.relative_to(ROOT)}: envelope year/month do not match filename")
        if doc.get("record_type") not in (None, TYPE_OF_FILE[ftype]):
            raise ValueError(f"{f.relative_to(ROOT)}: envelope record_type does not match filename")
        for it in items:
            if not isinstance(it, dict):
                raise ValueError(f"{f.relative_to(ROOT)}: record is not an object: {it!r}")
            rec = dict(it)
            rec.setdefault("record_type", TYPE_OF_FILE[ftype])
            rec.setdefault("year", year)
            rec.setdefault("month", month)
            records.append((rec, f))
    return records


def normalise_status(rec):
    """Return the canonical verification status, mapping legacy values."""
    vs = rec.get("verification_status")
    return LEGACY_STATUS.get(vs, vs)


def is_publishable_article(rec):
    return rec.get("record_type", "article") == "article" and \
        normalise_status(rec) in PUBLISHABLE


def normalise_article(rec):
    """Build-compatible article dict for the merged file (keeps every field
    build.py reads, fills source_url from source_links[0] when missing)."""
    out = dict(rec)
    out["record_type"] = "article"
    out["verification_status"] = normalise_status(rec)
    links = out.get("source_links") or []
    if not out.get("source_url") and links and links[0].get("url"):
        out["source_url"] = links[0]["url"]
    return out


def display_text(rec):
    return rec.get("headline") or rec.get("question") or rec.get("title") or ""


def merge(check=False):
    files = split_files()
    if not files:
        print("merge_ca: no split files under data/current-affairs/<year>/ — "
              "merged file left untouched.")
        return {"files": 0, "records": 0, "articles": 0, "l1": 0, "l2": 0, "l3": 0,
                "held": 0, "written": False}
    records = collect_split_records()
    articles, held, index = [], [], []
    counts = {"L1_OFFICIAL": 0, "L2_MULTI_SOURCE": 0, "L3_NEEDS_REVIEW": 0}
    for rec, src in records:
        rtype = rec.get("record_type")
        vs = normalise_status(rec)
        rel = str(src.relative_to(ROOT))
        index.append({"id": rec.get("id"), "record_type": rtype,
                      "year": rec.get("year"), "month": rec.get("month"),
                      "category": rec.get("category"),
                      "headline": display_text(rec),
                      "verification_status": vs,
                      "source_file": rel})
        if rtype == "article":
            if vs in PUBLISHABLE:
                articles.append(normalise_article(rec))
                counts[vs] += 1
            else:
                held.append(rec.get("id"))
        elif vs == "L3_NEEDS_REVIEW":
            # Merged file holds articles only; L3 one-liners/MCQs stay
            # in their split file (not published by the build).
            held.append(rec.get("id"))
    articles.sort(key=lambda a: (a.get("publication_date") or "",
                                 a.get("id") or ""), reverse=True)
    stats = {"files": len(files), "records": len(records),
             "articles": len(articles),
             "l1": counts["L1_OFFICIAL"], "l2": counts["L2_MULTI_SOURCE"],
             "l3": counts["L3_NEEDS_REVIEW"],
             "counts": counts, "held": len(held),
             "held_ids": held, "written": False}
    print(f"merge_ca: {len(files)} split file(s), {len(records)} record(s), "
          f"{len(articles)} publishable article(s) "
          f"(L1={counts['L1_OFFICIAL']}, L2={counts['L2_MULTI_SOURCE']}, "
          f"L3={counts['L3_NEEDS_REVIEW']} published with Needs Review label), "
          f"{len(held)} held (unknown status, or non-article L3).")
    for hid in held:
        print(f"  HELD (not published): {hid}")
    if check:
        return stats
    MERGED.write_text(json.dumps({"schema": MERGED_SCHEMA_DOC, "items": articles},
                                 ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    INDEX.write_text(json.dumps({"note": "Light index of every CA record (split files are the source of truth). Articles in data/current-affairs.json are the publishable subset: L1/L2 verified, L3 published only with a Needs Review label (never as established fact).",
                                 "records": index}, ensure_ascii=False, indent=1) + "\n",
                     encoding="utf-8")
    stats["written"] = True
    print(f"merge_ca: wrote {MERGED.relative_to(ROOT)} ({len(articles)} articles) "
          f"and {INDEX.relative_to(ROOT)} ({len(index)} records).")
    return stats


if __name__ == "__main__":
    merge(check="--check" in sys.argv)
