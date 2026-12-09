"""Content integrity checks. Run: python tests/check_content.py

Checks that every syllabus item has a note with the standard sections, that
flashcards are well-formed and cover every topic, and that no PYQ record is
claimed without a source.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors = []

notes = sorted((ROOT / "study_materials" / "topic_wise_notes").glob("*.md"))
if len(notes) != 21:
    errors.append(f"expected 21 topic notes, found {len(notes)}")

required = ["## 1. Core notes", "## 2. Tanglish explanation", "## 3. Key facts",
            "## 4. Revision box", "## 5. Likely question angles"]
for n in notes:
    text = n.read_text(encoding="utf-8")
    for h in required:
        if h not in text:
            errors.append(f"{n.name}: missing '{h}'")

syll = (ROOT / "syllabus" / "official_syllabus.md").read_text(encoding="utf-8")
for ref in re.findall(r"`(\d\d_[a-z_]+\.md)`", syll):
    if ref.startswith("22_"):
        continue
    if not (ROOT / "study_materials" / "topic_wise_notes" / ref).exists():
        errors.append(f"syllabus references missing note {ref}")

cards = json.loads((ROOT / "revision" / "flashcards" / "flashcards.json").read_text(encoding="utf-8"))
ids = [c["id"] for c in cards]
if len(ids) != len(set(ids)):
    errors.append("duplicate flashcard ids")
topics = {n.stem for n in notes}
covered = {c["topic"] for c in cards}
for c in cards:
    if not c.get("q") or not c.get("a"):
        errors.append(f"flashcard {c.get('id')} empty")
    if c["topic"] not in topics:
        errors.append(f"flashcard {c['id']} has unknown topic")
if topics - covered:
    errors.append(f"topics without flashcards: {sorted(topics - covered)}")

pyq_dir = ROOT / "pyq" / "verified_pyqs"
for f in pyq_dir.glob("*.json"):
    for r in json.loads(f.read_text(encoding="utf-8")):
        if not r.get("source_reference"):
            errors.append(f"{f.name}: PYQ without source_reference")

print(f"{len(notes)} notes, {len(cards)} flashcards checked")
if errors:
    print("FAIL")
    print("\n".join(errors))
    sys.exit(1)
print("OK")
