"""Phase 2: PyMuPDF extraction, text cleaning, scanned-PDF checks, and token-safe chunking."""

from collections import Counter
from dataclasses import dataclass
import hashlib
import math
from pathlib import Path
import re

import pymupdf

from core.config import (
    CHUNK_MAX_WORDS,
    CHUNK_OVERLAP_RATIO,
    CHUNK_TARGET_WORDS,
    MAX_PDF_SIZE_MB,
    MIN_CHARS_PER_PAGE_FOR_TEXT,
    SCANNED_PAGE_WARNING_RATIO,
    UPLOAD_DIR,
    ensure_data_dirs,
)

# Conservative WordPiece multiplier so chunks stay strictly <= 256 tokens
# for sentence-transformers/all-MiniLM-L6-v2.
EST_TOKENS_PER_WORD = 1.35
SAFE_MAX_EST_TOKENS = 245

_LIGATURE_MAP = str.maketrans(
    {
        "\ufb00": "ff",
        "\ufb01": "fi",
        "\ufb02": "fl",
        "\ufb03": "ffi",
        "\ufb04": "ffl",
        "\u00a0": " ",
        "\u200b": "",
        "\ufeff": "",
    }
)

_ABBREV_PATTERN = re.compile(
    r"\b(?:Mr|Mrs|Ms|Dr|Prof|St|vs|etc|e\.g|i\.e|Fig|fig|No|no|Vol|pp|p|Ch|Sec)\.$"
)

_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")


class PDFProcessingError(ValueError):
    """Raised when an uploaded file cannot be safely parsed as a PDF."""


@dataclass(frozen=True)
class PageText:
    """Extracted and cleaned text for a single 1-indexed PDF page."""

    page_number: int
    text: str
    char_count: int
    is_low_text: bool


@dataclass(frozen=True)
class TextChunk:
    """Token-safe text chunk carrying exact source file & page-range metadata."""

    chunk_id: str
    doc_id: str
    file_name: str
    chunk_index: int
    text: str
    page_start: int
    page_end: int
    word_count: int
    est_tokens: int

    def page_label(self) -> str:
        """Human-friendly page range string (e.g., '4' or '4–5')."""
        if self.page_start == self.page_end:
            return str(self.page_start)
        return f"{self.page_start}–{self.page_end}"

    def to_chroma_metadata(self) -> dict[str, str | int]:
        """Return metadata dict matching the ChromaDB contract in PLAN.md."""
        return {
            "doc_id": self.doc_id,
            "file_name": self.file_name,
            "page_start": self.page_start,
            "page_end": self.page_end,
            "chunk_index": self.chunk_index,
            "word_count": self.word_count,
        }


@dataclass(frozen=True)
class ProcessedPDF:
    """Complete result of ingesting and chunking a single PDF."""

    doc_id: str
    file_hash: str
    file_name: str
    saved_path: str
    file_size_bytes: int
    page_count: int
    low_text_pages: list[int]
    total_words: int
    max_chunk_tokens: int
    chunks: list[TextChunk]
    warning: str | None = None


def compute_file_hash(raw_bytes: bytes) -> str:
    """Return full SHA-256 hex digest of uploaded PDF bytes."""
    return hashlib.sha256(raw_bytes).hexdigest()


def estimate_tokens(text: str) -> int:
    """Conservatively estimate WordPiece token count for a chunk."""
    words = text.split()
    if not words:
        return 0
    # Account for both word count and punctuation/subword splits
    punct_bonus = len(re.findall(r"[^\w\s]", text)) * 0.25
    return math.ceil(len(words) * EST_TOKENS_PER_WORD + punct_bonus)


def validate_pdf_bytes(raw_bytes: bytes, file_name: str) -> None:
    """Validate non-empty size, file-size ceiling, and %PDF- magic header."""
    if not raw_bytes:
        raise PDFProcessingError(f"'{file_name}' is empty (0 bytes).")
    max_bytes = MAX_PDF_SIZE_MB * 1024 * 1024
    if len(raw_bytes) > max_bytes:
        raise PDFProcessingError(
            f"'{file_name}' exceeds the {MAX_PDF_SIZE_MB} MB upload limit."
        )
    if raw_bytes[:5] != b"%PDF-":
        raise PDFProcessingError(
            f"'{file_name}' is not a valid PDF file (missing %PDF- header)."
        )


def _normalize_edge_line(line: str) -> str:
    """Normalize a page header/footer candidate for repetition detection."""
    cleaned = re.sub(r"\s+", " ", line.strip().lower())
    return re.sub(r"\d+", "#", cleaned)


def _strip_repeated_headers_footers(raw_pages: list[str]) -> list[str]:
    """Strip short header/footer lines repeated on >= 60% of pages (4+ page PDFs)."""
    if len(raw_pages) < 4:
        return raw_pages

    first_counts: Counter[str] = Counter()
    last_counts: Counter[str] = Counter()

    split_pages: list[list[str]] = []
    for text in raw_pages:
        lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
        split_pages.append(lines)
        if lines:
            first_counts[_normalize_edge_line(lines[0])] += 1
            if len(lines) > 1:
                last_counts[_normalize_edge_line(lines[-1])] += 1

    threshold = math.ceil(len(raw_pages) * 0.6)
    repeated_headers = {
        k for k, v in first_counts.items() if v >= threshold and 0 < len(k) <= 90
    }
    repeated_footers = {
        k for k, v in last_counts.items() if v >= threshold and 0 < len(k) <= 90
    }

    cleaned_pages: list[str] = []
    for lines in split_pages:
        if lines and _normalize_edge_line(lines[0]) in repeated_headers:
            lines = lines[1:]
        if lines and _normalize_edge_line(lines[-1]) in repeated_footers:
            lines = lines[:-1]
        cleaned_pages.append("\n".join(lines))
    return cleaned_pages


def clean_extracted_text(text: str) -> str:
    """Normalize ligatures, broken hyphenations, and excess whitespace."""
    if not text:
        return ""
    text = text.translate(_LIGATURE_MAP)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    # Rejoin lowercase words split across line breaks with a trailing hyphen
    text = re.sub(r"([A-Za-z])-\n([a-z])", r"\1\2", text)
    # Normalize blank lines to paragraph markers
    text = re.sub(r"\n[ \t]*\n+", "\n\n", text)
    paragraphs = []
    for para in text.split("\n\n"):
        joined = re.sub(r"[ \t\n]+", " ", para).strip()
        if joined:
            paragraphs.append(joined)
    return "\n\n".join(paragraphs)


def extract_pages(raw_bytes: bytes, file_name: str) -> list[PageText]:
    """Extract cleaned text per page using PyMuPDF, preserving 1-indexed PDF pages."""
    validate_pdf_bytes(raw_bytes, file_name)
    try:
        doc = pymupdf.open(stream=raw_bytes, filetype="pdf")
    except Exception as exc:
        raise PDFProcessingError(
            f"Could not open '{file_name}' — the file may be corrupted ({exc})."
        ) from exc

    try:
        if doc.is_encrypted:
            raise PDFProcessingError(
                f"'{file_name}' is password-protected. Please upload an unlocked PDF."
            )
        if doc.page_count == 0:
            raise PDFProcessingError(f"'{file_name}' contains 0 pages.")

        raw_pages = [page.get_text("text") or "" for page in doc]
    finally:
        doc.close()

    stripped_pages = _strip_repeated_headers_footers(raw_pages)
    results: list[PageText] = []
    for idx, page_raw in enumerate(stripped_pages, start=1):
        cleaned = clean_extracted_text(page_raw)
        char_count = len(cleaned)
        results.append(
            PageText(
                page_number=idx,
                text=cleaned,
                char_count=char_count,
                is_low_text=char_count < MIN_CHARS_PER_PAGE_FOR_TEXT,
            )
        )
    return results


def _split_into_sentences(text: str) -> list[str]:
    """Split text into sentence-like units while respecting common abbreviations."""
    if not text:
        return []
    sentences: list[str] = []
    for paragraph in text.split("\n\n"):
        parts = _SENTENCE_SPLIT_RE.split(paragraph.strip())
        merged = ""
        for part in parts:
            piece = part.strip()
            if not piece:
                continue
            if merged and _ABBREV_PATTERN.search(merged):
                merged = f"{merged} {piece}"
            else:
                if merged:
                    sentences.append(merged)
                merged = piece
        if merged:
            sentences.append(merged)
    return sentences


def _split_oversized_sentence(sentence: str, page_number: int, max_words: int) -> list[tuple[int, str]]:
    """Split a single run-on sentence so no unit exceeds word or token limits."""
    words = sentence.split()
    pieces: list[tuple[int, str]] = []
    start = 0
    while start < len(words):
        end = min(len(words), start + max_words)
        candidate = " ".join(words[start:end])
        while end > start + 1 and estimate_tokens(candidate) > SAFE_MAX_EST_TOKENS:
            end -= 1
            candidate = " ".join(words[start:end])
        pieces.append((page_number, candidate))
        start = end
    return pieces


def chunk_pages(
    pages: list[PageText],
    doc_id: str,
    file_name: str,
    target_words: int = CHUNK_TARGET_WORDS,
    max_words: int = CHUNK_MAX_WORDS,
    overlap_ratio: float = CHUNK_OVERLAP_RATIO,
) -> list[TextChunk]:
    """Build sentence-aware overlapping chunks that respect the 256-token budget."""
    units: list[tuple[int, str]] = []
    for page in pages:
        if not page.text.strip():
            continue
        for sent in _split_into_sentences(page.text):
            if len(sent.split()) > max_words or estimate_tokens(sent) > SAFE_MAX_EST_TOKENS:
                units.extend(_split_oversized_sentence(sent, page.page_number, max_words))
            else:
                units.append((page.page_number, sent))

    if not units:
        return []

    overlap_word_budget = max(1, round(target_words * overlap_ratio))
    chunks: list[TextChunk] = []
    cursor = 0
    chunk_index = 0

    while cursor < len(units):
        current: list[tuple[int, str]] = []
        current_words = 0
        start_cursor = cursor

        while cursor < len(units):
            page_no, sent = units[cursor]
            sent_words = len(sent.split())
            candidate_text = " ".join(s for _, s in (*current, (page_no, sent)))
            candidate_tokens = estimate_tokens(candidate_text)

            would_exceed_words = current_words + sent_words > max_words
            would_exceed_tokens = candidate_tokens > SAFE_MAX_EST_TOKENS
            if current and (would_exceed_words or would_exceed_tokens):
                break

            current.append((page_no, sent))
            current_words += sent_words
            cursor += 1

            # Prefer finishing near target_words at a natural sentence boundary
            if current_words >= target_words:
                break

        chunk_text = " ".join(s for _, s in current).strip()
        if chunk_text:
            chunks.append(
                TextChunk(
                    chunk_id=f"{doc_id}_c{chunk_index}",
                    doc_id=doc_id,
                    file_name=file_name,
                    chunk_index=chunk_index,
                    text=chunk_text,
                    page_start=min(p for p, _ in current),
                    page_end=max(p for p, _ in current),
                    word_count=len(chunk_text.split()),
                    est_tokens=estimate_tokens(chunk_text),
                )
            )
            chunk_index += 1

        if cursor >= len(units):
            break

        # Walk back for sentence-aware overlap, guaranteeing forward progress.
        # Ensure at least one moderate sentence carries over across chunk boundaries
        # even if it slightly exceeds the word target ratio.
        back_words = 0
        next_cursor = cursor
        max_single_overlap = overlap_word_budget * 2
        while next_cursor > start_cursor + 1:
            prev_words = len(units[next_cursor - 1][1].split())
            if back_words > 0 and back_words + prev_words > overlap_word_budget:
                break
            if back_words == 0 and prev_words > max_single_overlap:
                break
            next_cursor -= 1
            back_words += prev_words
        cursor = max(start_cursor + 1, next_cursor)

    return chunks


def _sanitize_filename(file_name: str) -> str:
    """Keep only a safe basename for writing uploads to disk."""
    base = Path(file_name).name
    safe = re.sub(r"[^A-Za-z0-9._-]+", "_", base).strip("._")
    return safe or "document.pdf"


def save_uploaded_pdf(raw_bytes: bytes, doc_id: str, file_name: str) -> Path:
    """Persist an uploaded PDF inside git-ignored data/uploads/."""
    ensure_data_dirs()
    safe_name = _sanitize_filename(file_name)
    if not safe_name.lower().endswith(".pdf"):
        safe_name = f"{safe_name}.pdf"
    target = UPLOAD_DIR / f"{doc_id}_{safe_name}"
    target.write_bytes(raw_bytes)
    return target


def delete_saved_pdf(saved_path: str | None) -> None:
    """Remove a previously saved PDF file from data/uploads/ safely."""
    if not saved_path:
        return
    try:
        path = Path(saved_path).resolve()
        upload_root = UPLOAD_DIR.resolve()
        if path.is_file() and upload_root in path.parents:
            path.unlink()
    except OSError:
        pass


def process_pdf(raw_bytes: bytes, file_name: str) -> ProcessedPDF:
    """Validate, save, extract, clean, detect scanned pages, and chunk a PDF."""
    pages = extract_pages(raw_bytes, file_name)
    file_hash = compute_file_hash(raw_bytes)
    doc_id = file_hash[:12]
    saved_path = save_uploaded_pdf(raw_bytes, doc_id, file_name)

    chunks = chunk_pages(pages, doc_id=doc_id, file_name=file_name)
    low_text_pages = [p.page_number for p in pages if p.is_low_text]
    total_words = sum(len(p.text.split()) for p in pages)
    max_chunk_tokens = max((c.est_tokens for c in chunks), default=0)

    warning: str | None = None
    if not chunks:
        warning = (
            "No extractable text found. This appears to be a scanned or image-only PDF "
            "(OCR is not supported in v1)."
        )
    elif len(low_text_pages) / len(pages) >= SCANNED_PAGE_WARNING_RATIO:
        warning = (
            f"{len(low_text_pages)} of {len(pages)} pages contain very little text — "
            "parts of this PDF may be scanned images."
        )

    return ProcessedPDF(
        doc_id=doc_id,
        file_hash=file_hash,
        file_name=file_name,
        saved_path=str(saved_path),
        file_size_bytes=len(raw_bytes),
        page_count=len(pages),
        low_text_pages=low_text_pages,
        total_words=total_words,
        max_chunk_tokens=max_chunk_tokens,
        chunks=chunks,
        warning=warning,
    )
