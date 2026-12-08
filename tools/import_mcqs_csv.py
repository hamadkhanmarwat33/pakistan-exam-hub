#!/usr/bin/env python3
"""Import MCQs from CSV into data/parts/questions-imported.json (append-safe, de-duplicated).

CSV columns (header row required):
question,option_a,option_b,option_c,option_d,correct,explanation,subject,topic,difficulty
Optional: topic_label,label,exam_categories (semicolon-separated),source_note
`correct` = A/B/C/D or 0-3. `subject`/`topic` are slugs (see data/subjects.json and topic pages).
Usage: python3 tools/import_mcqs_csv.py path/to/questions.csv [--dry-run]
Then run: python3 tools/validate.py && python3 tools/build.py
"""
import csv, json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

def main():
    if len(sys.argv) < 2:
        print(__doc__); return 2
    dry = "--dry-run" in sys.argv
    path = pathlib.Path(sys.argv[1])
    subjects = {s["slug"] for s in json.loads((DATA / "subjects.json").read_text())}
    topics = {}
    for f in sorted((DATA / "parts").glob("topics-*.json")):
        for t in json.loads(f.read_text()): topics[t["slug"]] = t
    existing, seen = [], set()
    for f in sorted((DATA / "parts").glob("questions-*.json")):
        for q in json.loads(f.read_text()):
            seen.add(re.sub(r"[^a-z0-9 ]", "", q["question"].lower()).strip())
    out_file = DATA / "parts" / "questions-imported.json"
    if out_file.exists(): existing = json.loads(out_file.read_text())
    next_id = len(existing) + 1
    added, skipped, errors = [], 0, []
    with path.open(newline="", encoding="utf-8-sig") as fh:
        for lineno, row in enumerate(csv.DictReader(fh), start=2):
            def g(k): return (row.get(k) or "").strip()
            q_text = g("question")
            opts = [g("option_a"), g("option_b"), g("option_c"), g("option_d")]
            correct = g("correct").upper()
            ans = {"A": 0, "B": 1, "C": 2, "D": 3}.get(correct)
            if ans is None and correct in "0123": ans = int(correct)
            problems = []
            if not q_text: problems.append("empty question")
            if not all(opts) or len(set(opts)) != 4: problems.append("need 4 distinct options")
            if ans is None: problems.append("correct must be A-D or 0-3")
            if not g("explanation"): problems.append("missing explanation")
            if g("subject") not in subjects: problems.append(f"unknown subject slug '{g('subject')}'")
            t = topics.get(g("topic"))
            if not t: problems.append(f"unknown topic slug '{g('topic')}'")
            elif t["subject_slug"] != g("subject"): problems.append("topic does not belong to subject")
            if problems:
                errors.append(f"line {lineno}: " + "; ".join(problems)); continue
            norm = re.sub(r"[^a-z0-9 ]", "", q_text.lower()).strip()
            if norm in seen:
                skipped += 1; continue
            seen.add(norm)
            added.append({
                "id": f"imp-{next_id:04d}", "subject_slug": g("subject"), "topic_slug": g("topic"),
                "topic": g("topic_label") or t["title"], "question": q_text, "options": opts,
                "answer_index": ans, "explanation": g("explanation"),
                "difficulty": g("difficulty") if g("difficulty") in ("Easy","Moderate","Difficult","Advanced") else "Moderate",
                "label": g("label") if g("label") in ("Practice","Editorially Prepared") else "Practice",
                "exam_categories": [c.strip() for c in g("exam_categories").split(";") if c.strip()] or ["ppsc"],
                "source_note": g("source_note") or "Original practice question — verify against standard textbooks"})
            next_id += 1
    for e in errors: print("ERROR", e)
    print(f"valid new: {len(added)}, duplicates skipped: {skipped}, errors: {len(errors)}")
    if dry:
        print("dry-run: nothing written"); return 1 if errors else 0
    if errors:
        print("Fix errors first — nothing written."); return 1
    out_file.write_text(json.dumps(existing + added, indent=1, ensure_ascii=False))
    print(f"Wrote {out_file} (total imported: {len(existing) + len(added)}). Now run validate + build.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
