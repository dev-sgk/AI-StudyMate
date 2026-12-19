# AI StudyMate 📚

### AI-Powered Document Q&A and Learning Companion

AI StudyMate transforms uploaded study PDFs into an interactive learning experience. Students can ask questions, understand difficult concepts, generate quizzes and flashcards, and track their learning progress — all powered by AI and grounded in their own study materials.

**Developed for:** DevNest.code GEN AI Internship  
**First Review:** December 19, 2026

---

## 📌 Overview

Students often study using PDF textbooks, lecture notes, and presentations. However, these documents are passive learning resources that do not provide interactive explanations, personalized practice, or performance tracking.

**AI StudyMate** solves this problem by turning static PDF documents into an intelligent learning companion.

The application allows students to:

- Ask questions and receive answers based strictly on uploaded documents.
- Get accurate answers with source file names and page number citations.
- Understand complex concepts through simple explanations and examples.
- Generate topic-wise summaries and revision notes.
- Practise using AI-generated MCQs and short-answer questions.
- Create flashcards for effective revision.
- Track quiz performance and identify weak topics.

## Features

### 1. PDF Document Processing
- Upload PDF textbooks, notes, and study materials.
- Extract text using PyMuPDF.
- Preserve page numbers and document metadata.
- Split extracted text into meaningful chunks.
- Generate embeddings for semantic search.

### 2. Source-Backed Question Answering
- Ask questions directly from uploaded PDFs.
- Retrieve relevant document passages using vector similarity search.
- Generate context-aware answers using an LLM.
- Display source file names and exact page numbers.
- Avoid unsupported or fabricated answers.

### 3. AI Explanations and Summaries
- Explain difficult concepts in simple language.
- Generate topic-wise summaries.
- Provide practical examples.
- Create concise revision notes.

### 4. AI Quizzes and Flashcards
- Generate multiple-choice questions (MCQs).
- Generate short-answer questions.
- Provide correct answers with explanations.
- Create flashcards for quick revision.
- Support interactive learning and self-assessment.

### 5. Learning Progress Tracking
- Store quiz scores using SQLite.
- Track quiz performance over time.
- Identify incorrectly answered questions.
- Map mistakes to relevant topics.
- Highlight weak areas that require additional revision.

### 6. Grounded AI Responses
All generated answers must be based on the uploaded study materials.

If the required information is not available in the retrieved document content, the application responds:

> This information is not available in the uploaded document.

This helps minimize hallucinations and keeps the learning experience reliable.

---

## Technology Stack

| Technology | Purpose | Reason for Choice |
|---|---|---|
| Python | Core programming language | Extensive AI and ML ecosystem |
| Streamlit | Web application interface | Simple and fast development |
| Gemini / OpenAI API | AI-powered generation | Answers, explanations, summaries, and quizzes |
| Sentence Transformers | Text embeddings | Free local embedding generation |
| all-MiniLM-L6-v2 | Embedding model | Good balance between speed and quality |
| ChromaDB | Vector database | Persistent vector storage and similarity search |
| PyMuPDF | PDF processing | Fast extraction with page-level information |
| SQLite | Progress database | Lightweight database with no additional server |
| python-dotenv | Environment configuration | Secure API key management |

---

##  System Architecture

The application follows a Retrieval-Augmented Generation (RAG) architecture.

```text
                  ┌──────────────────────┐
                  │   Streamlit UI       │
                  │  (User Interface)    │
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │    PDF Upload        │
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │ PDF Text Extraction  │
                  │      PyMuPDF         │
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │   Text Chunking      │
                  │  ~500 words/chunk    │
                  │  15% overlap         │
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │ Embedding Generation │
                  │ Sentence Transformers│
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │     ChromaDB         │
                  │   Vector Storage     │
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │   User Question      │
                  │   Similarity Search  │
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │ Relevant Context     │
                  │   Retrieval (Top-K)  │
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │      LLM API         │
                  │ Grounded Generation  │
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │ Answer + Citations   │
                  │    File and Page     │
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │ Learning Features    │
                  │ Summaries / Quizzes  │
                  │ Flashcards           │
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │ SQLite Progress DB   │
                  │ Scores / Weak Topics │
                  └──────────────────────┘
```

### Grounding Strategy

AI StudyMate uses Retrieval-Augmented Generation (RAG) to ensure that responses are supported by the uploaded documents.

The process:

1. Convert the user's question into an embedding.
2. Search ChromaDB for the most relevant document chunks.
3. Retrieve the top-K matching passages.
4. Pass the retrieved context to the LLM.
5. Generate an answer using only the provided context.
6. Display the answer with supporting file and page citations.

**Important:** The LLM is instructed not to use external knowledge when answering document-based questions. If the retrieved context does not contain the required information, it must clearly state that the information is unavailable.

---

## 🚀 Getting Started

Follow these steps to run AI StudyMate locally.

### Prerequisites

- Python 3.10 or higher
- Git
- Gemini API key or OpenAI API key

### 1. Clone the Repository

```bash
git clone https://github.com/cybermonkstudioz/AI-StudyMate.git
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

Create a `.env` file in the project root directory.

```env
GEMINI_API_KEY=your_api_key_here
```

Or, if using OpenAI:

```env
OPENAI_API_KEY=your_api_key_here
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

##  Testing Plan

The following tests will be performed to evaluate application reliability and functionality.

| Test Case | Testing Method | Success Criteria |
|---|---|---|
| Answer Accuracy | Ask 20 questions with known answers from test PDFs | At least 90% correct |
| Page Citations | Manually verify cited pages | Every cited page supports its answer |
| Response Grounding | Ask questions unrelated to uploaded documents | Application clearly states that information is unavailable |
| Quiz Quality | Manually review generated questions | Questions are relevant, accurate, and clearly explained |
| Progress Tracking | Complete quizzes with intentional mistakes | Scores and mistakes are correctly recorded |
| PDF Processing | Upload multiple test PDFs | Text and page numbers are extracted correctly |

---

##  Security

Security and API key protection are important parts of the project.

- Store API keys in a `.env` file.
- Exclude `.env` from Git using `.gitignore`.
- Never commit API keys or sensitive credentials.
- Use environment variables to access API credentials.
- Avoid exposing sensitive information in application logs.

Example `.gitignore`:

```gitignore
.env
__pycache__/
*.py[cod]
venv/
.venv/
chroma_db/
*.db
.streamlit/secrets.toml
```

---

## 🎯 Project Goals

The main goal of AI StudyMate is to make self-learning more interactive, accessible, and effective.

By combining document retrieval, generative AI, and learning analytics, the project aims to provide students with a personalized study environment where they can:

- Learn concepts at their own pace.
- Get answers directly from their study materials.
- Practise and evaluate their understanding.
- Identify knowledge gaps.
- Improve their academic preparation.

---

##  Future Improvements

Potential enhancements include:

- Support for DOCX and PPTX document uploads.
- Multi-language document understanding.
- Voice-based question answering.
- Personalized learning recommendations.
- Advanced analytics and performance dashboards.
- Exportable notes and quiz reports.
- Support for multiple subjects and document collections.

---

##  Project Information

**Project Name:** AI StudyMate  
**Project Type:** Generative AI / RAG-Based Learning Application  
**Internship:** DevNest.code GEN AI Internship  
**First Review Date:** December 19, 2026

**GitHub Repository:**  
https://github.com/cybermonkstudioz/AI-StudyMate

---

## License

This project is developed as part of the DevNest.code GEN AI Internship.

License information will be added when finalized.

---

 **AI StudyMate — Learn Smarter, Practice Better, and Grow with AI!**
