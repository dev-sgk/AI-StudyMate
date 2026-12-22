"""Shared configuration, storage paths, and chunking/RAG defaults."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Git-ignored local runtime directories/files
DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
CHROMA_PERSIST_DIR = DATA_DIR / "chroma_db"
SQLITE_DB_PATH = DATA_DIR / "studymate.db"

# Phase 2: PDF ingestion & token-safe chunking defaults
# Target ~150-180 words (~195-240 WordPiece tokens) so every chunk stays
# strictly inside all-MiniLM-L6-v2's 256-token maximum sequence length.
CHUNK_TARGET_WORDS = 160
CHUNK_MAX_WORDS = 180
CHUNK_OVERLAP_RATIO = 0.15
MIN_CHARS_PER_PAGE_FOR_TEXT = 25
MAX_PDF_SIZE_MB = 50

# Phase 2-4: Upload & RAG contracts
SCANNED_PAGE_WARNING_RATIO = 0.5
REFUSAL_MESSAGE = "This information is not available in the uploaded document."
DEFAULT_GEMINI_MODEL = "gemini-2.5-flash"
TOP_K_DEFAULT = 5
MIN_SIMILARITY_THRESHOLD = 0.35


def ensure_data_dirs() -> None:
    """Create local runtime directories if they do not exist yet."""
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    CHROMA_PERSIST_DIR.mkdir(parents=True, exist_ok=True)
