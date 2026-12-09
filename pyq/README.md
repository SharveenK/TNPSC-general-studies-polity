# PYQ Database – Intake Rules

**Status: empty on purpose.** No question paper has been supplied yet, so no PYQ is recorded. Nothing here is invented.

## When you provide papers
1. Place the paper PDFs in `pyq/source_papers/` (not committed if copyrighted – add to `.gitignore`).
2. Each polity question is recorded in `pyq/verified_pyqs/<exam>_<year>.json` using the schema below.
3. A question goes into `verified_pyqs/` **only** if it comes from a supplied paper and the answer is checked against the official answer key. Otherwise it stays in `question_bank/` as a model question.
4. Update `topic_wise_analysis/` and `frequency_analysis/` from the verified records only.
5. Then revise the topic notes to cover any gaps the analysis shows.

## Record schema
```json
{
  "id": "CTSE503-2019-Q042",
  "exam_name": "Combined Technical Services Examination",
  "exam_year": 2019,
  "question": "…",
  "options": {"A": "…", "B": "…", "C": "…", "D": "…"},
  "correct_answer": "B",
  "explanation": "…",
  "topic": "09_union_executive",
  "article_reference": "Art 61",
  "difficulty": "easy|medium|hard",
  "source_reference": "paper name, question number, answer-key source"
}
```
`topic` must match a note file name in `study_materials/topic_wise_notes/`. `tests/check_content.py` rejects any verified record without `source_reference`.

## Model questions
Model (practice) questions go in `pyq/question_bank/` and `mcq/` and must carry `"type": "model"`. They are never labelled with an exam year.
