"""Generate answer-explanation sheets per topic and mixed mock tests.

Usage: python scripts/build_mock_tests.py
Outputs: mcq/answer_explanations/<topic>.md, mcq/mock_tests/mock_XX.json and .md
Mock tests have 15 questions (the Unit IV paper weight). Seeds are fixed so output is reproducible.
"""
import json
from collections import defaultdict

from mcq_lib import ROOT, load_all, make_mock

LETTERS = "ABCD"


def main():
    qs = load_all()

    by_topic = defaultdict(list)
    for q in qs:
        by_topic[q["topic"]].append(q)
    out_dir = ROOT / "mcq" / "answer_explanations"
    out_dir.mkdir(parents=True, exist_ok=True)
    for topic, items in by_topic.items():
        lines = [f"# Answers and explanations – {topic}\n", "_Model questions (not actual PYQs)._\n"]
        for i, q in enumerate(items, 1):
            lines.append(f"**{i}. {q['question']}**")
            for j, o in enumerate(q["options"]):
                lines.append(f"- ({LETTERS[j]}) {o}")
            lines.append(f"\n**Answer: ({LETTERS[q['answer']]})** – {q['explanation']} _[{q['article']}; {q['difficulty']}]_\n")
        (out_dir / f"{topic}.md").write_text("\n".join(lines), encoding="utf-8")

    mock_dir = ROOT / "mcq" / "mock_tests"
    mock_dir.mkdir(parents=True, exist_ok=True)
    for k in range(1, 6):
        mock = make_mock(qs, 15, seed=1000 + k)
        (mock_dir / f"mock_{k:02d}.json").write_text(
            json.dumps({"id": f"mock_{k:02d}", "type": "model", "questions": mock},
                       ensure_ascii=False, indent=1), encoding="utf-8")
        md = [f"# Polity Mock Test {k:02d} (model questions, 15 marks)\n"]
        key = []
        for i, q in enumerate(mock, 1):
            md.append(f"**{i}. {q['question']}**")
            md += [f"- ({LETTERS[j]}) {o}" for j, o in enumerate(q["options"])]
            md.append("")
            key.append(f"{i}-{LETTERS[q['answer']]}")
        md.append("---\n**Answer key:** " + ", ".join(key))
        (mock_dir / f"mock_{k:02d}.md").write_text("\n".join(md), encoding="utf-8")
    print(f"{len(qs)} questions; {len(by_topic)} topic sheets; 5 mock tests written")


if __name__ == "__main__":
    main()
