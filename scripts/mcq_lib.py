"""Shared MCQ helpers: loading, shuffling, scoring."""
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOPIC_DIR = ROOT / "mcq" / "topic_tests"
NEGATIVE_MARK = 1 / 3  # TNPSC objective papers use negative marking; edit if the notification says otherwise.


def load_all():
    qs = []
    for f in sorted(TOPIC_DIR.glob("mcq_*.json")):
        qs.extend(json.loads(f.read_text(encoding="utf-8")))
    return qs


def shuffled(q, rng):
    """Return a copy with options shuffled and the answer index updated."""
    order = list(range(4))
    rng.shuffle(order)
    out = dict(q)
    out["options"] = [q["options"][i] for i in order]
    out["answer"] = order.index(q["answer"])
    return out


def score(questions, responses, marks=1.0, negative=NEGATIVE_MARK):
    """responses: list of chosen option index or None (unanswered).
    Returns dict with correct, wrong, skipped, score."""
    correct = wrong = skipped = 0
    for q, r in zip(questions, responses):
        if r is None:
            skipped += 1
        elif r == q["answer"]:
            correct += 1
        else:
            wrong += 1
    return {"correct": correct, "wrong": wrong, "skipped": skipped,
            "score": round(correct * marks - wrong * negative, 4)}


def make_mock(questions, n, seed):
    rng = random.Random(seed)
    picked = rng.sample(questions, n)
    return [shuffled(q, rng) for q in picked]
