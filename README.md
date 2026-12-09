# TNPSC General Studies

Study materials for the TNPSC Combined Technical Services Examination (Code 503), Part B – General Studies.
Current module: **Unit IV – Indian Polity** (15 questions).

## Contents
| Folder | What it holds |
|--------|---------------|
| `syllabus/` | Official Unit IV text and the syllabus → note map |
| `study_materials/topic_wise_notes/` | 21 topic notes (English + Tanglish, key facts, revision box) |
| `study_materials/article_guide/`, `amendments/`, `current_affairs/` | Article map, amendment guide, running current-affairs file |
| `study_materials/complete_notes/` | Generated single-file master notes |
| `data/references/` | Comparison tables, landmark cases, committees |
| `revision/` | Flashcards (JSON), last-minute sheet, timelines, mnemonics, mind map |
| `mcq/` | 149 model MCQs by topic, answer sheets, 5 mock tests |
| `pyq/` | PYQ intake rules and schema (database empty until papers are supplied) |
| `docs/` | Static HTML site of all notes (publishable with GitHub Pages) |
| `pdf/` | Topic-wise PDFs and the master PDF |
| `scripts/`, `tests/` | Build and content-check scripts |

## Commands
```
python scripts/build_complete_notes.py   # regenerate master notes
python tests/check_content.py            # notes/flashcards integrity
python scripts/build_site_and_pdfs.py    # rebuild HTML site and PDFs (needs: pip install markdown pymupdf; Edge/Chrome)
python tests/check_mcq.py                # MCQ validation and scoring tests
python scripts/build_mock_tests.py       # rebuild answer sheets and mock tests
```

See `PROJECT_STATUS.md` for what is done and what is pending.
