#!/usr/bin/env python3
"""AdSense safety QA gate for a Pakistan Exam Hub current-affairs batch.

Stdlib only. Read-only: never edits the batch file or any site content.
It only reports; nothing is auto-deleted or auto-fixed.

Usage (from site/):
  python3 tools/qa_ca.py data/ca-batches/2025-h2.json [--json PATH]
  python3 tools/qa_ca.py data/ca-batches/2025-h2.json --threshold 0.75
Exit code: 0 = PASS, 1 = FAIL, 2 = usage/load error.

Batch format: a JSON object with any of the keys "articles",
"one_liners", "mcqs", "items" or "records", or a top-level JSON list.
Each record is expected to carry id, record_type, question/headline,
answer/correct_answer, explanation, key_facts (articles), source_url,
source_links (articles), verification_status and event_date.

Checks
------
1. Duplicates / near-duplicates (blocking when same record_type):
   - identical normalised question/headline text;
   - word-3-shingle Jaccard >= --threshold (default 0.80) on the
     normalised question/headline;
   - same event_date + same normalised answer, same record_type, where
     the answer is NOT a bare date (date-only answers collide across
     unrelated events on the same day, e.g. two different 31 Jul 2025
     stories both answered "31 July 2025" -- those are reported as
     weak/false-positive signals, not duplicates).
   One-liner <-> MCQ pairs on the same fact are the database's designed
   companion pattern (a fact plus a test question on it), so cross-type
   pairs are reported separately as "companion pairs to review", never
   as blocking duplicates. Same-type pairs are blocking.
2. Thin records (blocking):
   - explanation empty, or shorter than the per-type floor:
     article 50 words, one-liner 10 words, mcq 10 words;
   - article with fewer than 3 key_facts, or any key_fact under 5 words;
   - article with no sections.
   Explanations of 10-14 words (one-liner/mcq) or 50-69 words (article)
   are reported as borderline warnings, not failures.
3. Sources (missing/invalid = blocking):
   - source_url missing, empty, or not an http(s) URL with a host;
   - article with no source_links, or a source_links entry without a
     valid http(s) URL.
   A source_url that points at a generic landing / bulletin / database /
   date-archive page instead of the specific story (e.g. a CrisisWatch
   database URL or a monthly-bulletin URL reused across many records) is
   a "generic source" warning, not a failure -- but a high share of them
   weakens the batch's verifiability, so the count is in the verdict.
4. Verification status (non-standard = blocking for this gate):
   - must be exactly L1_OFFICIAL, L2_MULTI_SOURCE or L3_NEEDS_REVIEW
     (the site standard in tools/validate_ca.py). Legacy values such as
     "verified" are accepted by that validator with a warning only, but
     this AdSense gate is stricter: a batch whose per-record verification
     level cannot be audited must not publish. L3_NEEDS_REVIEW records
     are also blocking -- they need review first, by definition.
5. Fabricated-looking patterns (flag only, NEVER blocking, never a
   reason to delete a record): absolute/superlative wording ("first
   ever", "only", "largest ever", "historic", "record ...", "world
   record", "unprecedented"); precise casualty figures (a number next
   to killed/died/deaths); high-precision numbers (4+ significant
   digits, e.g. 174,054 or 3.71%) in an answer/explanation; round
   money figures ($X billion/million); vague attribution
   ("reportedly"/"allegedly"/"claimed"/"sources say"); uncertainty
   hedges ("may/might/could have"). Every flag needs a human re-check
   against the cited source; the tool cannot tell a true precise figure
   from an invented one.

Verdict: FAIL if any blocking issue exists (same-type duplicate pair,
duplicate id, missing/invalid source, thin/empty explanation or
key_facts, invalid/missing verification status, L3 record). Warnings
and pattern flags alone never fail the gate.
"""
import argparse
import collections
import itertools
import json
import pathlib
import re
import sys
from urllib.parse import urlparse

VALID_STATUS = {"L1_OFFICIAL", "L2_MULTI_SOURCE", "L3_NEEDS_REVIEW"}
LEGACY_STATUS = {"verified", "to-verify", "unverified", "original"}
SHINGLE_N = 3
DEFAULT_THRESHOLD = 0.80
MIN_EXPLANATION_WORDS = {"article": 50, "one-liner": 10, "mcq": 10}
BORDERLINE_EXPLANATION_WORDS = {"article": 70, "one-liner": 15, "mcq": 15}
MIN_KEY_FACTS = 3
MIN_KEY_FACT_WORDS = 5
DATE_LIKE = re.compile(
    r"^\d{1,2}\s+(january|february|march|april|may|june|july|august|"
    r"september|october|november|december)\s+\d{4}$")

# Generic landing / bulletin / database / date-archive URL shapes: the
# URL does not identify one specific story, so the citation cannot be
# checked without hunting through the page.
GENERIC_SOURCE_HINTS = (
    "crisiswatch/database",
    "learnuppakistan.com/encyclopedia/current-affairs/",
    "/latest-news/20",
    "/pakistan/20",
)

PATTERNS = {
    "absolute_or_superlative": re.compile(
        r"\b(first ever|largest ever|only|historic|unprecedented|"
        r"world record|record[\s-](breaking|extending|high|low))\b", re.I),
    "precise_casualty_figure": re.compile(
        r"\b(killed|died|deaths?|fatalities)\b[^.]{0,40}\b\d[\d,]*\b"
        r"|\b\d[\d,]*\b[^.]{0,40}\b(killed|died|deaths?|fatalities)\b", re.I),
    "high_precision_number": re.compile(
        r"\b\d{1,3}(,\d{3})+\b|\b\d+\.\d{2,}\s*(percent|%)?", re.I),
    "round_money_figure": re.compile(
        r"\$\s*\d+(\.\d+)?\s*(billion|million|trillion)\b", re.I),
    "vague_attribution": re.compile(
        r"\b(reportedly|allegedly|claimed|sources say|it is said)\b", re.I),
    "uncertainty_hedge": re.compile(
        r"\b(may have|might have|could have)\b", re.I),
}


def normalise(text):
    """Lowercase, strip punctuation, collapse whitespace."""
    t = re.sub(r"[^a-z0-9 ]", " ", str(text or "").lower())
    return re.sub(r"\s+", " ", t).strip()


def word_count(text):
    return len(str(text or "").split())


def shingles(text, n=SHINGLE_N):
    words = normalise(text).split()
    if len(words) < n:
        return {tuple(words)} if words else set()
    return {tuple(words[i:i + n]) for i in range(len(words) - n + 1)}


def jaccard(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def display_text(rec):
    return rec.get("headline") or rec.get("question") or rec.get("title") or ""


def answer_text(rec):
    if rec.get("record_type") == "mcq":
        return str(rec.get("correct_answer") or "")
    if rec.get("record_type") == "one-liner":
        return str(rec.get("answer") or "")
    return str(rec.get("headline") or "")


def load_records(path):
    doc = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    if isinstance(doc, list):
        return doc
    if isinstance(doc, dict):
        records = []
        for key in ("articles", "one_liners", "mcqs", "items", "records"):
            records.extend(doc.get(key) or [])
        return records
    raise ValueError("batch JSON must be an object or a list")


def is_valid_url(value):
    try:
        parsed = urlparse(str(value or ""))
    except ValueError:
        return False
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def is_generic_source(url):
    return any(hint in str(url or "") for hint in GENERIC_SOURCE_HINTS)


def check_batch(records, threshold):
    """Returns a structured report dict (JSON-serialisable)."""
    report = {
        "records_checked": len(records),
        "by_type": dict(collections.Counter(
            r.get("record_type") or "?" for r in records)),
        "duplicate_pairs": [],       # blocking: same record_type
        "companion_pairs": [],       # cross-type OL<->MCQ, review only
        "weak_event_answer_pairs": [],  # date-only answers, not duplicates
        "duplicate_ids": [],
        "thin_records": [],
        "borderline_records": [],
        "missing_sources": [],
        "invalid_sources": [],
        "generic_sources": [],
        "verification": {"valid": 0, "legacy": 0, "invalid": 0,
                         "missing": 0, "l3_needs_review": 0,
                         "by_value": dict(collections.Counter(
                             str(r.get("verification_status"))
                             for r in records))},
        "pattern_flags": [],
        "blocking_issues": 0,
    }

    # --- duplicate ids -------------------------------------------------
    seen_ids = {}
    for rec in records:
        rid = rec.get("id")
        if not rid:
            continue
        if rid in seen_ids:
            report["duplicate_ids"].append(
                {"id": rid, "also_in": seen_ids[rid]})
        else:
            seen_ids[rid] = rid

    # --- text similarity (shingle Jaccard + exact text) -----------------
    norm_text = [normalise(display_text(r)) for r in records]
    shingle_sets = [shingles(display_text(r)) for r in records]
    norm_answer = [normalise(answer_text(r)) for r in records]
    for i, j in itertools.combinations(range(len(records)), 2):
        ri, rj = records[i], records[j]
        sim = jaccard(shingle_sets[i], shingle_sets[j])
        exact = bool(norm_text[i] and norm_text[i] == norm_text[j])
        if exact or sim >= threshold:
            entry = {
                "id_a": ri.get("id"), "id_b": rj.get("id"),
                "type_a": ri.get("record_type"),
                "type_b": rj.get("record_type"),
                "shingle_jaccard": round(sim, 2),
                "exact_text": exact,
                "text_a": display_text(ri)[:120],
                "text_b": display_text(rj)[:120],
            }
            if ri.get("record_type") == rj.get("record_type"):
                report["duplicate_pairs"].append(entry)
            else:
                report["companion_pairs"].append(entry)
        # --- same event_date + same answer, same type only -------------
        if (ri.get("record_type") == rj.get("record_type")
                and ri.get("event_date") and ri.get("event_date") == rj.get("event_date")
                and norm_answer[i] and norm_answer[i] == norm_answer[j]):
            entry = {
                "id_a": ri.get("id"), "id_b": rj.get("id"),
                "record_type": ri.get("record_type"),
                "event_date": ri.get("event_date"),
                "answer": norm_answer[i],
                "text_a": display_text(ri)[:120],
                "text_b": display_text(rj)[:120],
            }
            if DATE_LIKE.match(norm_answer[i]):
                # A bare date as the answer collides across unrelated
                # same-day events; not evidence of duplication.
                report["weak_event_answer_pairs"].append(entry)
            else:
                report["duplicate_pairs"].append(
                    dict(entry, reason="same_event_answer"))

    # --- per-record checks ----------------------------------------------
    for rec in records:
        rid = rec.get("id") or "?"
        rtype = rec.get("record_type") or "?"
        expl = rec.get("explanation") or ""
        expl_words = word_count(expl)
        floor = MIN_EXPLANATION_WORDS.get(rtype, 10)
        borderline = BORDERLINE_EXPLANATION_WORDS.get(rtype, 15)

        if not str(expl).strip():
            report["thin_records"].append(
                {"id": rid, "record_type": rtype, "reason": "empty explanation",
                 "explanation_words": 0})
        elif expl_words < floor:
            report["thin_records"].append(
                {"id": rid, "record_type": rtype,
                 "reason": f"explanation {expl_words} words < floor {floor}",
                 "explanation_words": expl_words})
        elif expl_words < borderline:
            report["borderline_records"].append(
                {"id": rid, "record_type": rtype,
                 "reason": f"explanation {expl_words} words (borderline)",
                 "explanation_words": expl_words})

        if rtype == "article":
            facts = rec.get("key_facts") or []
            if len(facts) < MIN_KEY_FACTS:
                report["thin_records"].append(
                    {"id": rid, "record_type": rtype,
                     "reason": f"only {len(facts)} key_facts < {MIN_KEY_FACTS}",
                     "explanation_words": expl_words})
            else:
                short = [f for f in facts if word_count(f) < MIN_KEY_FACT_WORDS]
                if short:
                    report["thin_records"].append(
                        {"id": rid, "record_type": rtype,
                         "reason": f"{len(short)} key_fact(s) under "
                                   f"{MIN_KEY_FACT_WORDS} words",
                         "explanation_words": expl_words})
            if not rec.get("sections"):
                report["thin_records"].append(
                    {"id": rid, "record_type": rtype,
                     "reason": "no sections", "explanation_words": expl_words})

        # --- sources ----------------------------------------------------
        url = rec.get("source_url")
        if not str(url or "").strip():
            report["missing_sources"].append(
                {"id": rid, "record_type": rtype, "reason": "missing source_url"})
        elif not is_valid_url(url):
            report["invalid_sources"].append(
                {"id": rid, "record_type": rtype, "source_url": str(url)})
        elif is_generic_source(url):
            report["generic_sources"].append(
                {"id": rid, "record_type": rtype, "source_url": str(url)})
        if rtype == "article":
            links = rec.get("source_links") or []
            if not links:
                report["missing_sources"].append(
                    {"id": rid, "record_type": rtype,
                     "reason": "missing source_links"})
            else:
                for link in links:
                    link_url = link.get("url") if isinstance(link, dict) else link
                    if not is_valid_url(link_url):
                        report["invalid_sources"].append(
                            {"id": rid, "record_type": rtype,
                             "source_url": str(link_url)})

        # --- verification status ----------------------------------------
        status = rec.get("verification_status")
        if status in VALID_STATUS:
            report["verification"]["valid"] += 1
            if status == "L3_NEEDS_REVIEW":
                report["verification"]["l3_needs_review"] += 1
        elif status in LEGACY_STATUS:
            report["verification"]["legacy"] += 1
        elif status in (None, ""):
            report["verification"]["missing"] += 1
        else:
            report["verification"]["invalid"] += 1

        # --- fabricated-looking patterns (flag only) --------------------
        haystack = " ".join([
            display_text(rec), str(expl),
            " ".join(str(f) for f in (rec.get("key_facts") or [])),
            str(answer_text(rec)),
        ])
        for name, pattern in PATTERNS.items():
            match = pattern.search(haystack)
            if match:
                report["pattern_flags"].append(
                    {"id": rid, "record_type": rtype, "pattern": name,
                     "match": match.group(0)[:80]})

    blocking = (
        len(report["duplicate_pairs"])
        + len(report["duplicate_ids"])
        + len(report["thin_records"])
        + len(report["missing_sources"])
        + len(report["invalid_sources"])
        + report["verification"]["legacy"]
        + report["verification"]["invalid"]
        + report["verification"]["missing"]
        + report["verification"]["l3_needs_review"]
    )
    report["blocking_issues"] = blocking
    report["verdict"] = "FAIL" if blocking else "PASS"
    return report


def print_report(report, path):
    print(f"QA gate: {path}")
    print(f"records checked: {report['records_checked']} {report['by_type']}")
    print(f"duplicate pairs (same type, blocking): {len(report['duplicate_pairs'])}")
    for pair in report["duplicate_pairs"]:
        print(f"  DUP {pair['id_a']} ~ {pair['id_b']} "
              f"(jaccard={pair.get('shingle_jaccard')}, "
              f"exact={pair.get('exact_text')}, "
              f"reason={pair.get('reason', 'similar_text')})")
    print(f"companion pairs (OL<->MCQ same fact, review only): "
          f"{len(report['companion_pairs'])}")
    for pair in report["companion_pairs"][:25]:
        print(f"  COMPANION {pair['id_a']} ~ {pair['id_b']} "
              f"(jaccard={pair['shingle_jaccard']}, exact={pair['exact_text']})")
    if len(report["companion_pairs"]) > 25:
        print(f"  ... and {len(report['companion_pairs']) - 25} more")
    print(f"weak same-date+answer signals (date-only answers, not duplicates): "
          f"{len(report['weak_event_answer_pairs'])}")
    for pair in report["weak_event_answer_pairs"]:
        print(f"  WEAK {pair['id_a']} ~ {pair['id_b']} "
              f"({pair['event_date']}, answer={pair['answer']!r})")
    print(f"duplicate ids: {len(report['duplicate_ids'])}")
    print(f"thin records (blocking): {len(report['thin_records'])}")
    for rec in report["thin_records"]:
        print(f"  THIN {rec['id']} ({rec['record_type']}): {rec['reason']}")
    print(f"borderline explanations (warning): {len(report['borderline_records'])}")
    print(f"missing sources (blocking): {len(report['missing_sources'])}")
    for rec in report["missing_sources"]:
        print(f"  MISSING-SOURCE {rec['id']}: {rec['reason']}")
    print(f"invalid sources (blocking): {len(report['invalid_sources'])}")
    for rec in report["invalid_sources"]:
        print(f"  INVALID-SOURCE {rec['id']}: {rec['source_url']}")
    print(f"generic landing/bulletin sources (warning): "
          f"{len(report['generic_sources'])}")
    ver = report["verification"]
    print(f"verification: valid L1/L2/L3={ver['valid']} legacy={ver['legacy']} "
          f"invalid={ver['invalid']} missing={ver['missing']} "
          f"L3={ver['l3_needs_review']} by_value={ver['by_value']}")
    flags = collections.Counter(f["pattern"] for f in report["pattern_flags"])
    print(f"fabricated-pattern flags (flag only, never blocking): "
          f"{len(report['pattern_flags'])} {dict(flags)}")
    for flag in report["pattern_flags"]:
        print(f"  FLAG {flag['id']} [{flag['pattern']}]: {flag['match']!r}")
    print(f"blocking issues: {report['blocking_issues']}")
    print(f"VERDICT: {report['verdict']}")


def main(argv):
    parser = argparse.ArgumentParser(
        description="AdSense safety QA gate for a CA batch JSON file.")
    parser.add_argument("batch", help="path to the batch JSON file")
    parser.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD,
                        help="word-shingle Jaccard threshold for near-duplicates "
                             f"(default {DEFAULT_THRESHOLD})")
    parser.add_argument("--json", dest="json_out", default=None,
                        help="also write the full structured report as JSON")
    args = parser.parse_args(argv)
    if not 0 < args.threshold <= 1:
        print("error: --threshold must be in (0, 1]", file=sys.stderr)
        return 2
    try:
        records = load_records(args.batch)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: cannot load {args.batch}: {exc}", file=sys.stderr)
        return 2
    report = check_batch(records, args.threshold)
    report["batch"] = str(args.batch)
    report["threshold"] = args.threshold
    print_report(report, args.batch)
    if args.json_out:
        out = pathlib.Path(args.json_out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n",
                       encoding="utf-8")
        print(f"structured report written to {out}")
    return 0 if report["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
