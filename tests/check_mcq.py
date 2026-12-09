"""MCQ validation and scoring tests. Run: python tests/check_mcq.py"""
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from mcq_lib import load_all, make_mock, score, shuffled  # noqa: E402

errors = []
qs = load_all()
topics = {p.stem for p in (ROOT / "study_materials" / "topic_wise_notes").glob("*.md")}

ids = [q["id"] for q in qs]
if len(ids) != len(set(ids)):
    errors.append("duplicate ids")
for q in qs:
    i = q["id"]
    if q.get("type") != "model":
        errors.append(f"{i}: type must be 'model'")
    if q["topic"] not in topics:
        errors.append(f"{i}: unknown topic")
    if len(q["options"]) != 4 or len(set(q["options"])) != 4:
        errors.append(f"{i}: need 4 distinct options")
    if q["answer"] not in (0, 1, 2, 3):
        errors.append(f"{i}: bad answer index")
    if not q.get("explanation"):
        errors.append(f"{i}: missing explanation")
    if q.get("difficulty") not in ("easy", "medium", "hard"):
        errors.append(f"{i}: bad difficulty")
    if "exam_year" in q or "exam_name" in q:
        errors.append(f"{i}: model question must not carry exam fields")
if topics - {q["topic"] for q in qs}:
    errors.append(f"topics without MCQs: {sorted(topics - {q['topic'] for q in qs})}")

# shuffling keeps the correct option
rng = random.Random(7)
for q in qs:
    s = shuffled(q, rng)
    if s["options"][s["answer"]] != q["options"][q["answer"]]:
        errors.append(f"{q['id']}: shuffle broke the answer")

# scoring
sample = make_mock(qs, 15, seed=1)
perfect = score(sample, [q["answer"] for q in sample])
if perfect != {"correct": 15, "wrong": 0, "skipped": 0, "score": 15.0}:
    errors.append(f"perfect score wrong: {perfect}")
mixed = score(sample, [sample[0]["answer"], (sample[1]["answer"] + 1) % 4, None] + [None] * 12)
if (mixed["correct"], mixed["wrong"], mixed["skipped"], mixed["score"]) != (1, 1, 13, round(1 - 1 / 3, 4)):
    errors.append(f"mixed score wrong: {mixed}")

print(f"{len(qs)} questions; answer position counts (raw): {dict(sorted(Counter(q['answer'] for q in qs).items()))}")
print(f"difficulty: {dict(Counter(q['difficulty'] for q in qs))}")
if errors:
    print("FAIL\n" + "\n".join(errors))
    sys.exit(1)
print("OK")
