# AI StudyMate — Phased Implementation Plan

**Start Date:** December 20, 2026  
**Final Submission Deadline:** January 13, 2027 (24 days)  
**LLM:** Google Gemini (`google-genai`, default `gemini-2.5-flash`)  
**Approach:** Build incrementally, one phase at a time — commit and review each milestone before starting the next.

---

## Timeline Overview

| Phase | Dates | Scope | Milestone / Exit Criteria |
|---|---|---|---|
| **Phase 0: Planning & Setup** | Dec 20 (Today) | Architecture, folder layout, schemas, `PLAN.md`, `.env.example`, `requirements.txt` | Clean repo structure and agreed design |
| **Phase 1: Frontend (UI Shell)** | Dec 20 (Today) | Streamlit multi-view UI with obsidian + acid lime theme and clean empty states (no demo data) | Runnable `streamlit run app.py` ready for real backend wiring |
| **Phase 2: PDF Ingestion & Chunking** | Dec 22 – Dec 25 | PyMuPDF extraction, text cleaning, sentence-aware chunking (`~150–180` words, `15%` overlap, `≤ 256` tokens), `page_start`/`page_end`, duplicate hash check, scanned-PDF warning | Upload real PDFs and inspect extracted chunks & token counts |
| **Phase 3: Embeddings & Vector Store** | Dec 26 – Dec 29 | Local `all-MiniLM-L6-v2` embeddings, ChromaDB `PersistentClient` (cosine), `top-k` + similarity threshold, document filter, delete cleanup | Real semantic search returning scored chunks with metadata |
| **Phase 4: Grounded Q&A (Gemini)** | Dec 30 – Jan 2 | `google-genai` client, strict grounding prompt, temp `0.0–0.2`, code-resolved `[S#]` citations, exact refusal message | End-to-end cited Q&A wired into Ask Q&A view |
| **Phase 5: Learn & Practice Features** | Jan 3 – Jan 7 | Topic/range summarization (broad chunk coverage), simple explanations with labelled analogies, Pydantic-validated JSON for MCQs, short-answer Qs, and flashcards | Wire Learn + Practice views to live Gemini generation |
| **Phase 6: SQLite Progress Tracking** | Jan 8 – Jan 9 | SQLite persistence, attempt history, mistake-to-topic mapping, weak-topic rule, persistence across restarts | Wire Progress Dashboard to real SQLite data |
| **Phase 7: Testing, Polish & Submission** | Jan 10 – Jan 13 | Full test plan execution (20+ Q&A, citations, adjacent-topic grounding, false-refusal check, quiz/chunk checks), bug fixes, updated PDF report, demo video, final README | Final submission ready by Jan 13, 2027 |

---

## Target Folder Structure

```text
AI-StudyMate/
├── app.py                   # Phase 1: Streamlit entry point & navigation
├── ui/
│   ├── __init__.py
│   ├── styles.py            # Phase 1: Custom CSS, bento components & empty-state helpers
│   └── views.py             # Phase 1: The 6 Streamlit views (real data / empty states only)
├── assets/                  # Custom StudyMate mascot PNG assets
├── .streamlit/config.toml   # Obsidian + acid lime Streamlit theme config
├── core/                    # Planned backend modules (Phases 2–6)
│   ├── config.py            # Env vars, model defaults, paths, thresholds
│   ├── pdf_processor.py     # Phase 2: PyMuPDF extraction, cleaning, chunking
│   ├── vector_store.py      # Phase 3: Embeddings + ChromaDB PersistentClient
│   ├── llm_client.py        # Phase 4–5: Gemini API wrapper + Pydantic JSON validation
│   ├── rag_qa.py            # Phase 4: Retrieval threshold + [S#] citation resolver
│   ├── study_tools.py       # Phase 5: Summaries, explanations, quizzes, flashcards
│   └── database.py          # Phase 6: SQLite schema, CRUD, weak-topic analytics
├── tests/                   # Phase 7: Automated unit & grounding evaluation scripts
├── data/                    # Git-ignored runtime folder (uploads/, chroma_db/, studymate.db)
├── .env.example             # Safe template for GEMINI_API_KEY
├── requirements.txt         # Phase-grouped dependencies
├── PLAN.md                  # This roadmap
├── README.md
└── Architecture Diagram.png
```

> `core/` and `tests/` will be created **one module at a time** starting in Phase 2 — keeping each commit small, readable, and easy to review.

---

## Planned Data Schemas

### 1. ChromaDB Collection (`study_chunks`, cosine distance)
Each chunk stores:
- **id:** `{doc_hash[:12]}_c{chunk_index}` (prevents duplicates on re-upload)
- **document:** cleaned chunk text (`≤ 256` tokens for `all-MiniLM-L6-v2`)
- **metadata:**
  - `doc_id` (SHA-256 hash prefix)
  - `file_name` (string)
  - `page_start` (int, 1-indexed PDF page)
  - `page_end` (int, 1-indexed PDF page)
  - `chunk_index` (int)
  - `word_count` (int)
  - `topic` (optional string, populated when detected/assigned)

### 2. SQLite Database (`data/studymate.db`)
- **`documents`:** `doc_id` (PK), `file_name`, `page_count`, `chunk_count`, `file_hash` (UNIQUE), `status`, `uploaded_at`
- **`quiz_attempts`:** `attempt_id` (PK), `doc_id` (FK → `documents`), `quiz_type` (`mcq` | `short`), `score`, `total_questions`, `created_at`
- **`question_results`:** `result_id` (PK), `attempt_id` (FK → `quiz_attempts`), `topic`, `question_text`, `user_answer`, `correct_answer`, `is_correct` (0/1), `explanation`
- **`flashcard_sets` (optional, Phase 5/6):** `set_id` (PK), `doc_id` (FK), `topic`, `cards_json`, `created_at`

### 3. Weak-Topic Rule
A topic is flagged as a **Weak Area** when:
- accuracy `< 60%`, **and**
- total answered questions on that topic `≥ 2` (prevents flagging a topic from a single lucky/unlucky miss).

### 4. Grounding & Citation Contract
- Exact refusal string when context lacks the answer (or top similarity `< threshold`):
  > `This information is not available in the uploaded document.`
- Gemini receives context blocks labelled `[S1]`, `[S2]`, ... and cites only those labels.
- Python maps each cited `[S#]` back to ChromaDB metadata (`file_name`, `page_start`/`page_end`) — page numbers are **never** invented by the model.
- Labelled analogies in the **Learn** tab are clearly tagged as illustrative rather than quoted PDF facts.

---

## Today's Deliverable Checklist (Dec 20, 2026)

- [x] Phase 0: `PLAN.md`, `.env.example`, `requirements.txt`
- [x] Phase 1: Modular Streamlit UI (`app.py`, `ui/`, `assets/`) — real data / clean empty states only
- [ ] Review UI layout locally (`streamlit run app.py`)
- [ ] Commit Phase 0 + Phase 1 milestone before starting Phase 2 on Dec 22

---

## Suggested Git Commit Milestones

1. `docs: add repo review fixes, Gemini updates, and clean architecture diagram`
2. `feat(phase-1): add phased plan, config templates, and Streamlit UI shell`
3. `feat(phase-2): implement PyMuPDF extraction, cleaning, and token-safe chunking`
4. `feat(phase-3): add all-MiniLM-L6-v2 embeddings and ChromaDB cosine retrieval`
5. `feat(phase-4): integrate Gemini grounded Q&A with code-verified citations`
6. `feat(phase-5): add summaries, explanations, quizzes, and flashcards`
7. `feat(phase-6): persist quiz progress and weak-topic analytics in SQLite`
8. `test(phase-7): complete evaluation suite, polish docs, and prepare submission`
