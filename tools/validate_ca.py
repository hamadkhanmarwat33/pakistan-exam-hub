#!/usr/bin/env python3
"""Current-affairs validation (stdlib only; mirrors data/templates/ca-*.json).

Checks, for every CA record in the split files (and the merged compat file):
  required fields per record_type; valid ISO dates; event_date <=
  publication_date; updated_date >= publication_date; month/year consistent
  with the split file and with event_date; source_url present and an http(s)
  URL; source_links present for articles; verification_status in
  L1_OFFICIAL / L2_MULTI_SOURCE / L3_NEEDS_REVIEW (legacy verified/to-verify
  accepted with a warning); L3 is PUBLISHABLE WITH A LABEL under the light
  path (Hamad's decision): an L3 record ships only with build.py's prominent
  "Needs Review — verify from official source" label + detail-page notice,
  never as established fact. source_url is still required on EVERY record
  (L1/L2/L3 alike) — an L3 record without a source link fails validation;
  original_or_authorized in original/authorized
  (authorization_note required when authorized); unique IDs; no duplicate
  questions (via tools/dedup_ca.py); category slug + subcategory in
  data/current-affairs/categories.json; MCQ shape (4 distinct options,
  answer_index 0-3, explanation present); article sections non-empty;
  collection + related IDs resolve to real records; NO pdf/download fields
  anywhere (online reading only, same rule as the rest of the site).

Wired into tools/validate.py; also runnable standalone:
  python3 tools/validate_ca.py   (from site/)
Exit code 0 when clean, 1 on any error.
"""
import datetime as _dt
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CA_DIR = DATA / "current-affairs"

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import merge_ca  # noqa: E402
import dedup_ca  # noqa: E402

NEW_STATUS = {"L1_OFFICIAL", "L2_MULTI_SOURCE", "L3_NEEDS_REVIEW"}
LEGACY_STATUS = {"verified", "to-verify", "unverified", "original"}
ID_PATTERNS = {
    "one-liner": re.compile(r"^ca-ol-\d{4}-\d{2}-\d{3,4}$"),
    "mcq": re.compile(r"^ca-mcq-\d{4}-\d{2}-\d{3,4}$"),
    "article": re.compile(r"^ca-\d{4}-\d{2}-\d{3,4}$"),
    "collection": re.compile(r"^ca-collection-\d{4}-\d{2}$"),
}
LEGACY_ARTICLE_ID = re.compile(r"^ca-\d+$")
COMMON_REQUIRED = ["id", "record_type", "category", "topic", "event_date",
                   "publication_date", "month", "year", "source_url",
                   "verification_status", "original_or_authorized"]
BY_TYPE_REQUIRED = {
    "one-liner": ["question", "answer"],
    "mcq": ["question", "options", "answer_index", "explanation"],
    "article": ["headline", "summary", "explanation", "sections", "source_links"],
    "collection": ["revision_summary"],
}
DATE_FIELDS = ("event_date", "publication_date", "updated_date",
               "review_date")
FORBIDDEN_FIELDS = ("pdf_url", "download_url", "file_url", "pdf",
                    "download_link", "attachment_url")


def load_categories():
    try:
        doc = json.loads((CA_DIR / "categories.json").read_text(encoding="utf-8"))
    except Exception as exc:
        return {}, {}, [f"categories.json unreadable: {exc}"]
    cats = {c["slug"]: c for c in doc.get("categories", [])}
    return cats, doc, []


def check_date(errors, kind, rid, field, value):
    if value in (None, ""):
        return
    try:
        _dt.date.fromisoformat(str(value))
    except ValueError:
        errors.append(f"{kind} {rid}: bad {field} {value}")
    if value and not re.match(r"^\d{4}-\d{2}-\d{2}$", str(value)):
        errors.append(f"{kind} {rid}: {field} not YYYY-MM-DD: {value}")


def validate_record(rec, src, cats, errors, warnings):
    kind = f"ca/{rec.get('record_type', '?')}"
    rid = rec.get("id") or "?"
    for f in FORBIDDEN_FIELDS:
        if rec.get(f):
            errors.append(f"{kind} {rid}: {f} not allowed — online reading only, no PDF/download")
    for f in COMMON_REQUIRED:
        if rec.get("record_type") == "collection" and f in ("category", "topic", "event_date", "source_url"):
            continue  # collections aggregate; these are optional for them
        if rec.get(f) in (None, ""):
            errors.append(f"{kind} {rid}: missing required field {f}")
    for f in BY_TYPE_REQUIRED.get(rec.get("record_type"), []):
        if rec.get(f) in (None, "", []):
            errors.append(f"{kind} {rid}: missing required field {f}")
    pat = ID_PATTERNS.get(rec.get("record_type"))
    if pat and rec.get("id") and not pat.match(str(rec["id"])):
        if not (rec.get("record_type") == "article" and LEGACY_ARTICLE_ID.match(str(rec["id"]))):
            errors.append(f"{kind} {rid}: id does not match pattern {pat.pattern}")
    vs = rec.get("verification_status")
    if vs and vs not in NEW_STATUS:
        if vs in LEGACY_STATUS:
            warnings.append(f"{kind} {rid}: legacy verification_status {vs} — use L1_OFFICIAL/L2_MULTI_SOURCE/L3_NEEDS_REVIEW")
        else:
            errors.append(f"{kind} {rid}: bad verification_status {vs}")
    oa = rec.get("original_or_authorized")
    if oa and oa not in ("original", "authorized"):
        errors.append(f"{kind} {rid}: bad original_or_authorized {oa}")
    if oa == "authorized" and not rec.get("authorization_note"):
        errors.append(f"{kind} {rid}: authorized content needs authorization_note")
    for f in DATE_FIELDS:
        check_date(errors, kind, rid, f, rec.get(f))
    ev, pub, upd = rec.get("event_date"), rec.get("publication_date"), rec.get("updated_date")
    if ev and pub and str(ev) > str(pub):
        errors.append(f"{kind} {rid}: event_date after publication_date")
    if pub and upd and str(upd) < str(pub):
        errors.append(f"{kind} {rid}: updated_date before publication_date (never rewrite publication date)")
    for f in ("source_url",):
        v = rec.get(f)
        if v and not str(v).startswith(("http://", "https://")):
            errors.append(f"{kind} {rid}: {f} not a URL")
    for link in rec.get("source_links") or []:
        if not isinstance(link, dict) or not str(link.get("url", "")).startswith(("http://", "https://")):
            errors.append(f"{kind} {rid}: bad source_links entry {link!r}")
    cat = rec.get("category")
    if cat and cat not in cats:
        errors.append(f"{kind} {rid}: unknown category slug {cat}")
    elif cat and rec.get("subcategory"):
        if rec["subcategory"] not in cats[cat].get("subcategories", []):
            errors.append(f"{kind} {rid}: subcategory {rec['subcategory']!r} not listed under {cat}")
    if rec.get("record_type") in ("one-liner", "mcq", "article"):
        try:
            evd = _dt.date.fromisoformat(str(ev)) if ev else None
        except ValueError:
            evd = None
        if evd:
            if rec.get("month") not in (None, evd.month):
                errors.append(f"{kind} {rid}: month {rec.get('month')} != event month {evd.month}")
            if rec.get("year") not in (None, evd.year):
                errors.append(f"{kind} {rid}: year {rec.get('year')} != event year {evd.year}")
        if rec.get("year") not in (None, 2024, 2025, 2026):
            errors.append(f"{kind} {rid}: year {rec.get('year')} outside DB scope Jan 2024 – Dec 2026")
        if isinstance(rec.get("month"), int) and not 1 <= rec["month"] <= 12:
            errors.append(f"{kind} {rid}: month out of range")
    m = merge_ca.FILENAME_RE.match(pathlib.Path(src).name) if src else None
    if m and rec.get("record_type") in ("one-liner", "mcq", "article", "collection"):
        if rec.get("year") not in (None, int(m.group(1))):
            errors.append(f"{kind} {rid}: year does not match split file {pathlib.Path(src).name}")
        if rec.get("month") not in (None, int(m.group(2))):
            errors.append(f"{kind} {rid}: month does not match split file {pathlib.Path(src).name}")
    if rec.get("record_type") == "mcq":
        opts = rec.get("options") or []
        if len(opts) != 4:
            errors.append(f"{kind} {rid}: not 4 options")
        elif len(set(opts)) != 4:
            errors.append(f"{kind} {rid}: duplicate options")
        if rec.get("answer_index") not in (0, 1, 2, 3):
            errors.append(f"{kind} {rid}: bad answer_index")
    if rec.get("record_type") == "article":
        secs = rec.get("sections") or []
        if not isinstance(secs, list) or not secs:
            errors.append(f"{kind} {rid}: sections must be a non-empty list")
        else:
            for s in secs:
                if not isinstance(s, dict) or not s.get("heading") or not s.get("body"):
                    errors.append(f"{kind} {rid}: article section needs heading + body")
        if not rec.get("source_links"):
            errors.append(f"{kind} {rid}: needs source_links (at least one)")
        if not rec.get("event_date"):
            errors.append(f"{kind} {rid}: needs event_date")


def run_ca_validation():
    """Returns (errors, warnings, stats)."""
    errors, warnings = [], []
    cats, cat_doc, cat_errors = load_categories()
    errors += cat_errors
    records = merge_ca.collect_split_records() if merge_ca.split_files() else []
    merged_items = []
    try:
        merged_items = json.loads((DATA / "current-affairs.json").read_text(encoding="utf-8"))["items"]
    except Exception:
        merged_items = []
    seen_ids = {}
    for rec, src in records:
        rid = rec.get("id")
        if rid:
            if rid in seen_ids:
                errors.append(f"ca {rid}: duplicate id (also in {seen_ids[rid]})")
            seen_ids[rid] = str(src.relative_to(ROOT)) if isinstance(src, pathlib.Path) else str(src)
        validate_record(rec, src, cats, errors, warnings)
    for it in merged_items:
        rec = dict(it, record_type=it.get("record_type", "article"))
        validate_record(rec, DATA / "current-affairs.json", cats, errors, warnings)
    all_ids = set(seen_ids) | {it.get("id") for it in merged_items}
    # Cross-record references must resolve.
    for rec, _src in records:
        rid = rec.get("id") or "?"
        for field in ("related_one_liner_ids", "related_mcq_ids",
                      "article_ids", "one_liner_ids", "mcq_ids"):
            for ref in rec.get(field) or []:
                if ref not in all_ids:
                    errors.append(f"ca {rid}: {field} references unknown id {ref}")
        if rec.get("record_type") == "collection":
            if not (rec.get("article_ids") or rec.get("one_liner_ids") or rec.get("mcq_ids")):
                errors.append(f"ca {rid}: collection references no records")
    # Dedup: no duplicate questions / headlines across the whole CA database.
    if records:
        groups = dedup_ca.find_duplicate_groups(records)
        for g in groups:
            ids = sorted(r.get("id") for r in g["records"])
            errors.append(f"ca dedup: duplicate group {ids} ({g['reasons']})")
    # Registry vs build.py CA_CATS must agree (slugs + names).
    try:
        import ast
        tree = ast.parse((ROOT / "tools" / "build.py").read_text(encoding="utf-8"))
        build_cats = None
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "CA_CATS":
                build_cats = ast.literal_eval(node.value)
        if build_cats is None:
            errors.append("ca categories: CA_CATS not found in tools/build.py")
        else:
            reg = [(c["slug"], c["name"]) for c in cat_doc.get("categories", [])]
            got = [(s, n) for s, n, _ in build_cats]
            if reg != got:
                errors.append("ca categories: categories.json != build.py CA_CATS "
                              f"(registry {len(reg)}, build {len(got)})")
            p10 = [c["slug"] for c in cat_doc.get("categories", []) if c.get("phase10")]
            if len(p10) != 15:
                errors.append(f"ca categories: expected 15 Phase-10 categories, found {len(p10)}")
            if set(p10) != set(cat_doc.get("phase10_categories", [])):
                errors.append("ca categories: phase10_categories list != phase10-flagged entries")
    except Exception as exc:  # keep validator usable even if build.py unparsable
        warnings.append(f"ca categories: could not cross-check build.py CA_CATS ({exc})")
    stats = {"split_records": len(records), "merged_articles": len(merged_items),
             "categories": len(cats)}
    return errors, warnings, stats


def main():
    errors, warnings, stats = run_ca_validation()
    print(f"ca validation: split_records={stats['split_records']} "
          f"merged_articles={stats['merged_articles']} categories={stats['categories']}")
    for w in warnings:
        print("CA WARN:", w)
    if errors:
        print(f"\n{len(errors)} CA ERROR(S):")
        for e in errors[:60]:
            print(" -", e)
        return 1
    print("CA VALIDATION PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
