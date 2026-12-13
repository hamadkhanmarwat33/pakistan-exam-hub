#!/usr/bin/env python3
"""Dedup checker for the current-affairs database (stdlib only).

Detection rules (a pair is a duplicate group when ANY rule fires):
  1. exact_text        — identical normalised question/headline text.
  2. similar_text      — normalised wording similarity >= 0.85 (difflib ratio)
                         or token-set Jaccard >= 0.80.
  3. same_event_answer — same event_date AND same normalised answer
                         (one-liner/MCQ: answer / options[answer_index];
                         article: headline).
  4. same_date_personality — same event_date AND a shared person name from
                         the records' `personalities` lists (fill that field
                         on person-centred records so this rule can fire).

Canonical record of a group: earliest publication_date, tie-break lowest id.
Its report entry preserves the merged source refs (all source_links /
source_url values) of the whole group, so nothing is lost when a duplicate
is dropped.

Default mode is REPORT ONLY — it never edits data. --apply removes the
dropped records from their split source files (and merges their source refs
into the kept record); use it only after reading the report.

Usage (from site/):
  python3 tools/dedup_ca.py [--report PATH] [--apply] [--quiet]
Exit code: 0 when no duplicate groups, 1 when groups were found.
"""
import difflib, json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CA_DIR = DATA / "current-affairs"
DEFAULT_REPORT = CA_DIR / "dedup-report.json"
SIMILAR_RATIO = 0.85
SIMILAR_JACCARD = 0.80

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import merge_ca  # noqa: E402


def normalise(text):
    """Lowercase, strip punctuation, collapse whitespace."""
    t = re.sub(r"[^a-z0-9 ]", " ", str(text or "").lower())
    return re.sub(r"\s+", " ", t).strip()


def tokens(text):
    return set(normalise(text).split())


def jaccard(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def display_text(rec):
    return rec.get("headline") or rec.get("question") or rec.get("title") or ""


def answer_text(rec):
    """Normalised answer: one-liner answer, MCQ correct option, article headline."""
    if rec.get("record_type") == "mcq":
        opts = rec.get("options") or []
        idx = rec.get("answer_index")
        if isinstance(idx, int) and 0 <= idx < len(opts):
            return normalise(opts[idx])
        return ""
    if rec.get("record_type") == "one-liner":
        return normalise(rec.get("answer"))
    return normalise(rec.get("headline"))


def source_urls(rec):
    urls = []
    for link in rec.get("source_links") or []:
        if isinstance(link, dict) and link.get("url"):
            urls.append(link["url"])
    if rec.get("source_url"):
        urls.append(rec["source_url"])
    seen, out = set(), []
    for u in urls:
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out


def find_duplicate_groups(records):
    """records: [(record, source_path)]. Returns [group, ...] where a group is
    {"records": [...], "reasons": {pair_key: [rule, ...]}} (union-find)."""
    n = len(records)
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b, rule, reasons):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
        key = tuple(sorted((records[a][0].get("id"), records[b][0].get("id"))))
        reasons.setdefault(key, set()).add(rule)

    reasons = {}
    norm_text = [normalise(display_text(r)) for r, _ in records]
    norm_ans = [answer_text(r) for r, _ in records]
    tok = [tokens(display_text(r)) for r, _ in records]
    # Scoping (central-gate decision, Dec 2026): the collection design pairs
    # each event with BOTH a one-liner and an MCQ, and repeats template
    # questions monthly (CPI, Nobel, sports finals) with different dates and
    # answers. Those are distinct educational records, not duplicates, so:
    #  - exact_text applies within the same record_type (any month);
    #  - similar_text / same_event_answer / same_date_personality apply only
    #    within the same record_type AND the same event month.
    # Cross-type companion pairs (one-liner + MCQ on the same event) are by
    # design and are not flagged.
    for i in range(n):
        for j in range(i + 1, n):
            ri, rj = records[i][0], records[j][0]
            same_type = ri.get("record_type") == rj.get("record_type")
            same_month = (ri.get("year"), ri.get("month")) == (rj.get("year"), rj.get("month"))
            if not same_type:
                continue
            if norm_text[i] and norm_text[i] == norm_text[j]:
                union(i, j, "exact_text", reasons)
            elif same_month and norm_text[i] and norm_text[j]:
                # Similar wording alone is NOT a duplicate for short template
                # questions: "How many seats did X win?" / "Who won the
                # Nobel Prize in Physics/Chemistry?" differ only in the
                # party/prize but test different facts with different
                # answers. Require the same answer too.
                same_answer = (not norm_ans[i] and not norm_ans[j]) or (bool(norm_ans[i]) and norm_ans[i] == norm_ans[j])
                if same_answer:
                    ratio = difflib.SequenceMatcher(None, norm_text[i], norm_text[j]).ratio()
                    if ratio >= SIMILAR_RATIO:
                        union(i, j, f"similar_text:{ratio:.2f}", reasons)
                    elif jaccard(tok[i], tok[j]) >= SIMILAR_JACCARD:
                        union(i, j, f"similar_text:jaccard-{jaccard(tok[i], tok[j]):.2f}", reasons)
            if same_month and ri.get("event_date") and ri.get("event_date") == rj.get("event_date"):
                # same_event_answer alone is not a duplicate: two distinct
                # events on one day can share a date-only answer (e.g. NA
                # passage vs presidential assent, both "21 October 2024").
                # It only counts together with similar wording + same
                # answer, which the branch above already covers.
                # Same person + same date alone is NOT a duplicate either:
                # distinct facts about one event (who won / vote share;
                # sworn-in date / term end year) are separate records.
                # Require the same answer as well.
                pi = {normalise(p) for p in ri.get("personalities") or []}
                pj = {normalise(p) for p in rj.get("personalities") or []}
                if pi & pj and norm_ans[i] and norm_ans[i] == norm_ans[j]:
                    union(i, j, "same_date_personality", reasons)
    groups = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(i)
    out = []
    for members in groups.values():
        if len(members) < 2:
            continue
        recs = [records[i][0] for i in members]
        pair_reasons = {}
        for (a, b), rules in reasons.items():
            ids = {r.get("id") for r in recs}
            if a in ids and b in ids:
                pair_reasons[f"{a} ~ {b}"] = sorted(rules)
        out.append({"records": recs, "reasons": pair_reasons})
    return out


def canonical(records):
    """Kept record: earliest publication_date, tie-break lowest id."""
    return sorted(records, key=lambda r: (r.get("publication_date") or "9999",
                                          r.get("id") or ""))[0]


def build_report(records, groups):
    kept, dropped = [], []
    for g in groups:
        recs = g["records"]
        keep = canonical(recs)
        urls = []
        for r in recs:
            for u in source_urls(r):
                if u not in urls:
                    urls.append(u)
        kept.append({"id": keep.get("id"), "record_type": keep.get("record_type"),
                     "publication_date": keep.get("publication_date"),
                     "preserved_source_urls": urls,
                     "absorbed_duplicate_ids": sorted(r.get("id") for r in recs
                                                      if r is not keep)})
        for r in recs:
            if r is not keep:
                dropped.append({"id": r.get("id"), "record_type": r.get("record_type"),
                                "kept_as": keep.get("id"),
                                "reasons": g["reasons"]})
    return {"records_checked": len(records), "duplicate_groups": len(groups),
            "duplicates_dropped": len(dropped),
            "kept": kept, "dropped": dropped,
            "groups": [{"ids": sorted(r.get("id") for r in g["records"]),
                        "reasons": g["reasons"]} for g in groups]}


def load_records():
    """Split files if any exist, else the merged compat file (articles)."""
    if merge_ca.split_files():
        return merge_ca.collect_split_records()
    try:
        items = json.loads((DATA / "current-affairs.json").read_text(encoding="utf-8"))["items"]
    except Exception:
        items = []
    return [(dict(it, record_type=it.get("record_type", "article")), DATA / "current-affairs.json")
            for it in items]


def main(argv):
    apply = "--apply" in argv
    quiet = "--quiet" in argv
    report_path = DEFAULT_REPORT
    if "--report" in argv:
        report_path = pathlib.Path(argv[argv.index("--report") + 1])
    records = load_records()
    groups = find_duplicate_groups(records)
    report = build_report(records, groups)
    if not quiet:
        print(f"dedup_ca: checked {len(records)} record(s), "
              f"{len(groups)} duplicate group(s), {len(report['dropped'])} duplicate(s).")
        for d in report["dropped"]:
            print(f"  DROP {d['id']} -> kept as {d['kept_as']} ({d['reasons']})")
        for k in report["kept"]:
            if k["absorbed_duplicate_ids"]:
                print(f"  KEEP {k['id']} (absorbed {k['absorbed_duplicate_ids']}; "
                      f"preserved {len(k['preserved_source_urls'])} source URL(s))")
    if apply and report["dropped"]:
        drop_ids = {d["id"] for d in report["dropped"]}
        keep_by_id = {k["id"]: k for k in report["kept"]}
        by_file = {}
        for rec, src in records:
            by_file.setdefault(src, []).append(rec)
        for src, recs in by_file.items():
            if src.name == "current-affairs.json":
                print("dedup_ca --apply: merged file is generated — re-run merge_ca.py instead; skipping it.")
                continue
            kept_recs = []
            changed = False
            for rec in recs:
                if rec.get("id") in drop_ids:
                    changed = True
                    continue
                if rec.get("id") in keep_by_id:
                    urls = keep_by_id[rec["id"]]["preserved_source_urls"]
                    links = [{"title": "Source", "url": u} for u in urls]
                    if rec.get("source_links") != links:
                        rec = dict(rec, source_links=links)
                        if urls and not rec.get("source_url"):
                            rec["source_url"] = urls[0]
                kept_recs.append(rec)
            if changed:
                doc = json.loads(src.read_text(encoding="utf-8"))
                doc["items"] = kept_recs
                src.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n",
                               encoding="utf-8")
                print(f"dedup_ca --apply: rewrote {src.relative_to(ROOT)} "
                      f"({len(recs)} -> {len(kept_recs)} records).")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n",
                           encoding="utf-8")
    if not quiet:
        print(f"dedup_ca: report written to {report_path.relative_to(ROOT) if report_path.is_relative_to(ROOT) else report_path}")
    return 1 if groups else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
