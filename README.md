# AI StudyMate

### AI-Powered Document Q&A and Learning Companion

AI StudyMate transforms uploaded study PDFs into an interactive learning experience. Students can ask questions, understand difficult concepts, generate quizzes and flashcards, and track their learning progress — all powered by **Google Gemini** and grounded in their own study materials.

**Developed for:** DevNest.code GEN AI Internship  
**First Review:** December 19, 2026  
**Status:** Phase 1 — Planning & Streamlit Frontend Shell (no demo data; see [PLAN.md](PLAN.md) for the Dec 20 – Jan 13 roadmap)

---

## Overview

Students often study using PDF textbooks, lecture notes, and presentations. However, these documents are passive learning resources that do not provide interactive explanations, personalized practice, or performance tracking.

**AI StudyMate** solves this problem by turning static PDF documents into an intelligent learning companion.

The application allows students to:

- Ask questions and receive answers based strictly on their uploaded PDFs.
- Get accurate answers with source file names and PDF page number(s).
- Understand complex concepts through simple explanations and topic-wise summaries.
- Generate concise revision notes and flashcards for quick review.
- Practise using AI-generated MCQs and short-answer questions.
- Track quiz performance and identify weak topics.

---

## Features

### 1. PDF Document Processing
- Upload one or more PDF textbooks, notes, and study materials.
- Extract text using PyMuPDF (`pymupdf` / `fitz`), preserving exact PDF page numbers and file metadata.
- Split text using sentence-aware overlapping chunks (`~150–180 words`, ~`200–240 tokens`, `15%` overlap) so every chunk fits within `all-MiniLM-L6-v2`'s 256-token limit without truncation.
- Track `page_start` and `page_end` for chunks that cross page boundaries.
- Generate local vector embeddings and prevent duplicate ingestion via document hashes/IDs.

### 2. Source-Backed Question Answering
- Ask questions directly across uploaded PDFs (with optional single-document filtering).
- Retrieve relevant passages using vector similarity search (`top-k` + relevance threshold).
- Generate context-aware answers using the **Gemini API**.
- Display source file names and exact PDF page number(s) mapped in code from retrieved chunk metadata.
- Refuse unsupported questions instead of guessing.

### 3. AI Explanations and Summaries
- Explain difficult concepts in simple language.
- Generate topic-wise summaries and concise revision notes using broad chunk coverage (map-reduce / selected page range) rather than a single narrow `top-k` search.
- Label any illustrative analogies that go beyond the source PDF so grounded facts stay clearly separated.

### 4. AI Quizzes and Flashcards
- Generate multiple-choice questions (MCQs) and short-answer questions as validated JSON (with answers, explanations, and topic tags).
- Generate revision flashcards from uploaded documents.
- Sample across document sections/topics to avoid repeating the same narrow passage.

### 5. Learning Progress Tracking
- Store quiz attempts, scores, topics, and wrong answers in SQLite.
- Map mistakes to topics and track improvement over multiple attempts.
- Highlight weak areas that require additional revision.

### 6. Grounded AI Responses (Strict Rule)
All document-based answers must come only from the uploaded PDFs.

If the retrieved context does not contain the required information (or similarity falls below the relevance threshold), the application responds:

> This information is not available in the uploaded document.

---

## Technology Stack

| Technology | Purpose | Reason for Choice |
|---|---|---|
| Python (3.10–3.12) | Core programming language | Extensive AI and ML ecosystem with broad package compatibility |
| Streamlit | Web application interface | Fast development of interactive data/AI apps |
| Gemini API (`google-genai`) | AI generation (default: `gemini-2.5-flash`, configurable) | Strong instruction-following and reliable structured JSON output |
| Sentence Transformers (`all-MiniLM-L6-v2`) | Local text embeddings | Free, runs locally, strong speed-to-quality ratio (256-token max length) |
| ChromaDB | Vector database | Persistent local storage (`PersistentClient`), cosine similarity, metadata filtering |
| PyMuPDF (`pymupdf`) | PDF text extraction | Fast extraction that preserves exact PDF page numbers for citations |
| SQLite | Progress database | Built into Python, zero setup, persistent local storage |
| python-dotenv + `.gitignore` | Environment & secret safety | Keeps `GEMINI_API_KEY` and local data out of Git |

---

## System Architecture

![AI StudyMate Architecture Diagram](Architecture%20Diagram.png)

The application separates **PDF ingestion** from **interactive Q&A, learning tools, and progress tracking**:

```text
1. Ingestion Flow
   Streamlit UI --(PDF file)--> PyMuPDF Extraction --(text + page no.)-->
   Chunking (~150-180 words, 15% overlap, file/page metadata) --(chunks)-->
   Embeddings (all-MiniLM-L6-v2) --(vectors + text + metadata)--> ChromaDB

2. Query, Learning & Progress Flow
   Streamlit UI --(question)--> Retrieval (similarity search + threshold)
                                  ^
                                  | top-k chunks
                               ChromaDB
   Retrieval --(retrieved chunks)--> Gemini API --(answer + verified citations)--> Streamlit UI
   Retrieval --(chunks / page range)--> Learning Features <--> Gemini API
                                        (summaries, quizzes, flashcards)
   Streamlit UI --(quiz scores & mistakes)--> SQLite Progress DB
   SQLite Progress DB --(weak-topic report)--> Streamlit UI
```

### Grounding Strategy

1. Embed the student's question with the same `all-MiniLM-L6-v2` model.
2. Search ChromaDB for the `top-k` most similar chunks (cosine similarity).
3. Filter out weak matches using a similarity threshold; if none qualify, refuse immediately without guessing.
4. Pass only the retrieved chunks (tagged `[S1]`, `[S2]`, ...) and the user's question to **Gemini** with low temperature (`0.0–0.2`) and strict grounding instructions.
5. Resolve cited chunk IDs back to ChromaDB metadata (`file_name`, `page_start`/`page_end`) in Python so page numbers cannot be hallucinated.
6. If the context does not contain the answer, respond: *"This information is not available in the uploaded document."*

---

## Getting Started

> **Note:** Phase 1 UI is ready to run (`app.py`, `ui/`, `assets/`) with clean empty states and real PDF metadata uploads only — no demo or placeholder records. Backend modules (PyMuPDF, ChromaDB, Gemini API, SQLite) will be wired incrementally following [PLAN.md](PLAN.md).

### Prerequisites

- Python 3.10–3.12
- Git
- Google Gemini API key

### 1. Clone the Repository

```bash
git clone https://github.com/dev-sgk/AI-StudyMate.git
```

### 2. Navigate to the Project Directory

```bash
cd AI-StudyMate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory (never commit it):

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

### 5. Run the Application

```bash
streamlit run app.py
```

The application will be available at:

```text
http://localhost:8501
```

---

## Data & Testing Plan

### Sample Study Materials
2–3 core PDFs covering both long documents and short notes:
- A textbook / NCERT chapter
- Lecture notes
- A Wikipedia "Download as PDF" export (also tests noisy layout/references cleanup)

Plus targeted edge-case checks (multi-PDF queries, scanned/image-only PDF warning).

### Testing Checks

| Test Case | Testing Method | Success Criteria |
|---|---|---|
| PDF Processing | Upload multiple test PDFs (short & long) | Text and PDF page numbers extracted accurately; duplicate uploads handled |
| Chunking Quality | Inspect sample chunks and token lengths | All chunks fit within 256 tokens; overlap preserves sentence context |
| Answer Accuracy | Ask 20 known-answer questions across test PDFs (factual, conceptual, multi-page) | At least 90% correct |
| Page Citations | Manually verify cited PDF pages for every answer | Cited page(s) contain supporting evidence |
| Response Grounding | Ask off-topic and adjacent-topic unsupported questions + verify valid questions aren't falsely refused | Unsupported questions return `"This information is not available in the uploaded document."` |
| Summaries & Explanations | Manually review topic summaries, revision notes, and simple explanations | Covers key concepts accurately without hallucinated facts |
| Quiz & Flashcard Quality | Review generated MCQs, short answers, and flashcards | Valid JSON, unambiguous options, grounded answers, clear explanations |
| Progress Tracking | Complete multiple quizzes with intentional mistakes and restart the app | Scores persist in SQLite; mistakes map to topics; weak areas update accurately |

---

## Known Risks & Mitigations

| Risk | Mitigation |
|---|---|
| Hallucination / unsupported answers | Strict grounding prompt + similarity threshold + low temperature (`0.0–0.2`) |
| Wrong page numbers | Code-resolved `[S#]` chunk citations mapped to `file_name`, `page_start`/`page_end` (labelled as PDF page numbers) |
| Chunk truncation in `all-MiniLM-L6-v2` | Keep chunks at `~150–180` words (`≤ 256` tokens) or upgrade to a 512+-token embedding model |
| Incomplete summaries from narrow `top-k` retrieval | Use full-chunk / map-reduce or page-range summarization instead of Q&A retrieval |
| Poor retrieval quality | Use cosine similarity, tune chunk size/overlap/`top-k`, and filter by PDF when needed |
| Gemini API limits / malformed JSON | Pydantic/JSON schema validation, retry logic, and graceful rate-limit error messages |
| Scanned / image-only or formula-heavy PDFs | Detect empty/low-text pages and warn the user (OCR out of v1 scope) |
| Duplicate uploads or stale vectors | Deduplicate by file hash and delete old chunks cleanly when a PDF is removed |

---

## Security

- Store `GEMINI_API_KEY` in a `.env` file (or `.streamlit/secrets.toml` if deployed).
- Exclude secrets and local runtime data (`chroma_db/`, `*.db`, `*.sqlite*`, `uploads/`, `data/`) via `.gitignore`.
- Never commit API keys, local databases, or uploaded student PDFs.
- Avoid logging API keys or raw sensitive document contents.

---

## Project Goals

The main goal of AI StudyMate is to make self-learning more interactive, accessible, and effective by helping students:

- Learn concepts at their own pace.
- Get answers grounded directly in their study materials.
- Practise and evaluate their understanding.
- Identify knowledge gaps and revise weak topics.

---

## Future Improvements

- Support for DOCX and PPTX document uploads.
- OCR support for scanned/image-only PDFs.
- Multi-language document understanding and multilingual embeddings.
- Spaced-repetition scheduling for flashcards.
- Voice-based question answering.
- Exportable notes and quiz reports.
- Support for multiple subjects and document collections.

---

## Project Information

**Project Name:** AI StudyMate  
**Project Type:** Generative AI / RAG-Based Learning Application  
**LLM Provider:** Google Gemini (`google-genai`)  
**Internship:** DevNest.code GEN AI Internship  
**First Review Date:** December 19, 2026  

**GitHub Repository:**  
https://github.com/dev-sgk/AI-StudyMate

---

## License

This project is developed as part of the DevNest.code GEN AI Internship.

License information will be added when finalized.

---

**AI StudyMate — Learn Smarter, Practise Better, and Grow with AI!**
