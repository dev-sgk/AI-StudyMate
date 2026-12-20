"""AI StudyMate — Phase 1 Obsidian + Acid Lime Streamlit UI views.

No demo or placeholder data is seeded anywhere. Every view shows only real
user-uploaded/session records or clean empty states until backend phases
(PyMuPDF, ChromaDB, Gemini, SQLite) are connected.
"""

from collections import defaultdict
from datetime import date
import hashlib
import html

import streamlit as st

from ui.styles import (
    SVG_ARROW_DOWN_DARK,
    SVG_ARROW_LONG_WHITE,
    SVG_ARROW_RIGHT_DARK,
    SVG_ASTERISK_DARK,
    SVG_ASTERISK_LIME,
    SVG_SPARKLE_WHITE,
    SVG_STAR_OUTLINE,
    load_image_b64,
    render_citations,
    render_empty_state,
    render_html,
    render_kpi_card,
    render_page_hero,
    render_phase_note,
    render_pill,
)

REFUSAL_MESSAGE = "This information is not available in the uploaded document."


def _go_to(page_name: str) -> None:
    """Programmatically switch the active sidebar page."""
    st.session_state.nav_page = page_name
    st.rerun()


def _format_size(num_bytes: int) -> str:
    """Format a real uploaded file size cleanly in KB or MB."""
    if num_bytes < 1024 * 1024:
        return f"{max(1, round(num_bytes / 1024))} KB"
    return f"{num_bytes / (1024 * 1024):.2f} MB"


def _compute_progress_summary(
    results: list[dict],
) -> tuple[int, int, str, dict[str, dict[str, int]], list[str]]:
    """Compute real accuracy metrics, per-topic stats, and weak areas from quiz records."""
    total_q = len(results)
    correct_q = sum(1 for r in results if r.get("is_correct"))
    acc_label = f"{round(correct_q / total_q * 100)}%" if total_q else "—"
    topic_stats: dict[str, dict[str, int]] = defaultdict(lambda: {"correct": 0, "total": 0})
    for r in results:
        topic_name = (r.get("topic") or "General").strip() or "General"
        topic_stats[topic_name]["total"] += 1
        if r.get("is_correct"):
            topic_stats[topic_name]["correct"] += 1
    weak_topics = [
        topic
        for topic, stats in topic_stats.items()
        if stats["total"] >= 2 and (stats["correct"] / stats["total"]) < 0.6
    ]
    return total_q, correct_q, acc_label, topic_stats, weak_topics


def render_home_view() -> None:
    """Landing Bento Overview displaying only real session counters."""
    think_uri = load_image_b64("mascot_think.png")
    cheer_uri = load_image_b64("mascot_cheer.png")
    conf_uri = load_image_b64("mascot_confident.png")

    think_img = f'<img src="{think_uri}" style="max-height:235px;" alt="Thinking StudyMate mascot" />' if think_uri else ""
    cheer_img = f'<img src="{cheer_uri}" style="max-height:235px;" alt="Cheering StudyMate mascot" />' if cheer_uri else ""
    conf_img = f'<img src="{conf_uri}" style="max-height:260px;" alt="Confident StudyMate mascot" />' if conf_uri else ""

    c_left, c_right = st.columns(2, gap="large")
    with c_left:
        render_html(
            f"""
            <div class="sm-bento sm-bento-grid-bg sm-bento-tall">
                <div>
                    <div class="sm-bento-kicker">
                        <span>GROUNDED RAG &nbsp;•&nbsp; GEMINI</span>
                        <span>{SVG_ASTERISK_LIME}</span>
                    </div>
                    <div class="sm-how-row">
                        <div style="font-family:'JetBrains Mono',monospace;font-size:0.72rem;color:#C4FF30;margin-top:0.2rem;">
                            EASY CITATIONS
                        </div>
                        <div class="sm-display-xl" style="text-align:right;">
                            <span class="sm-lime">How</span><br/>it works
                        </div>
                    </div>
                </div>
                <div class="sm-mascot-wrap">{think_img}</div>
                <div class="sm-bento-footer">
                    <span class="sm-card-footer" style="margin:0;">ai-studymate.local</span>
                    <span class="sm-arrow-pill" style="margin:0;">{SVG_ARROW_LONG_WHITE}</span>
                </div>
            </div>
            """
        )
        if st.button("Open Ask Q&A →", key="home_qa", width="stretch"):
            _go_to("Ask Q&A")

    with c_right:
        render_html(
            f"""
            <div class="sm-bento sm-bento-grid-bg sm-bento-tall">
                <div>
                    <div class="sm-bento-kicker">
                        <span>SIMPLE STUDY COMPANION</span>
                        <span>{SVG_STAR_OUTLINE}</span>
                    </div>
                    <div class="sm-display-xl sm-display-start">
                        Start <span class="sm-lime">studying</span><br/>
                        <span style="display:inline-block;width:100%;text-align:right;">today</span>
                    </div>
                </div>
                <div class="sm-mascot-wrap">{cheer_img}</div>
                <div class="sm-bento-footer">
                    <span class="sm-card-footer" style="margin:0;">pdf → ask → learn → ace</span>
                    <span class="sm-pill sm-pill-lime" style="margin:0;">PHASE 1</span>
                </div>
            </div>
            """
        )
        if st.button("Upload a PDF →", key="home_upload", type="primary", width="stretch"):
            _go_to("Upload & Library")

    render_html("<div style='height:0.9rem;'></div>")

    render_html(
        f"""
        <div class="sm-bento sm-bento-grid-bg sm-bento-wide">
            <div class="sm-bento-wide-inner">
                <div class="sm-bento-wide-copy">
                    <div class="sm-bento-kicker sm-bento-kicker-lime" style="justify-content:flex-start;gap:0.5rem;">
                        {SVG_SPARKLE_WHITE} ZERO GUESSING • 100% SOURCE-BACKED
                    </div>
                    <div class="sm-display-xl sm-display-why">
                        Why choose<br/><span class="sm-lime">StudyMate</span>
                    </div>
                    <div class="sm-pill-cluster">
                        <span class="sm-cap sm-cap-lime sm-cap-icon">{SVG_ARROW_RIGHT_DARK}</span>
                        <span class="sm-cap sm-cap-white">Learn</span>
                        <span class="sm-cap sm-cap-white">Faster</span>
                        <span class="sm-cap sm-cap-white">The</span>
                        <span class="sm-cap sm-cap-lime sm-cap-icon">{SVG_ARROW_DOWN_DARK}</span>
                        <span class="sm-cap sm-cap-white">Grounded</span>
                        <span class="sm-cap sm-cap-white">Way</span>
                        <span class="sm-cap sm-cap-lime sm-cap-icon">{SVG_ASTERISK_DARK}</span>
                    </div>
                    <p class="sm-hero-lead">
                        Turn your own textbooks, notes, and slides into cited Q&A, concise summaries,
                        practice quizzes, flashcards, and weak-topic insights — powered by Google Gemini.
                    </p>
                </div>
                <div class="sm-bento-wide-art">
                    <div class="sm-mascot-wrap">{conf_img}</div>
                </div>
            </div>
        </div>
        """
    )

    render_html("<div style='height:0.55rem;'></div>")
    b1, b2, b3 = st.columns(3)
    if b1.button("Explore Summaries →", key="home_learn", width="stretch"):
        _go_to("Learn (Summaries)")
    if b2.button("Open Practice →", key="home_practice", width="stretch"):
        _go_to("Practice (Quizzes)")
    if b3.button("View Weak Topics →", key="home_progress", width="stretch"):
        _go_to("Progress Dashboard")

    render_html("<div style='height:0.9rem;'></div>")

    # Real session counts only — no seeded numbers
    total_q, _correct_q, acc_label, _topic_stats, weak_topics = _compute_progress_summary(
        st.session_state.quiz_results
    )

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("PDFs Uploaded", str(len(st.session_state.documents)))
    with k2:
        render_kpi_card("Questions Answered", str(total_q))
    with k3:
        render_kpi_card("Accuracy Score", acc_label, highlight=True)
    with k4:
        render_kpi_card("Weak Areas", str(len(weak_topics)))


def render_library_view() -> None:
    """View 1: PDF Upload & Document Library (wired to PyMuPDF + ChromaDB in Phases 2–3)."""
    render_page_hero(
        "BACKEND IN PHASES 2–3",
        "Upload &",
        "Library",
        "Manage the study PDFs powering your grounded Q&A, summaries, quizzes, and flashcards.",
        badge="No Fake Data • Real Uploads Only",
        mascot_file="mascot_cheer.png",
    )
    render_phase_note(
        "Uploaded PDFs are hashed and listed with real file metadata only. Text extraction "
        "(PyMuPDF), chunking (≤ 256 tokens), and ChromaDB indexing connect in Phases 2–3."
    )

    # Surface any upload validation/status messages from the previous rerun
    for level, msg in st.session_state.get("library_notices", []):
        if level == "success":
            st.success(msg)
        elif level == "warning":
            st.warning(msg)
        else:
            st.error(msg)
    st.session_state.library_notices = []

    uploaded_files = st.file_uploader(
        "Drop study PDF(s) here",
        type=["pdf"],
        accept_multiple_files=True,
        help="Supported in v1: born-digital text PDFs. Scanned PDFs will show a warning in Phase 2.",
    )
    if uploaded_files:
        if st.button("Add Selected PDF(s)", type="primary"):
            existing_hashes = {d["file_hash"] for d in st.session_state.documents}
            notices: list[tuple[str, str]] = []
            added = 0
            for uf in uploaded_files:
                raw_bytes = uf.getvalue()
                if not raw_bytes:
                    notices.append(("error", f"Skipped empty file: {uf.name}"))
                    continue
                if raw_bytes[:5] != b"%PDF-":
                    notices.append(("error", f"Skipped invalid PDF (missing %PDF- header): {uf.name}"))
                    continue
                file_hash = hashlib.sha256(raw_bytes).hexdigest()[:12]
                if file_hash in existing_hashes:
                    notices.append(("warning", f"Duplicate skipped (SHA-256 match): {uf.name}"))
                    continue
                st.session_state.documents.append(
                    {
                        "doc_id": file_hash,
                        "file_hash": file_hash,
                        "file_name": uf.name,
                        "size_label": _format_size(len(raw_bytes)),
                        "pages": None,
                        "chunks": None,
                        "uploaded_at": str(date.today()),
                        "status": "Awaiting Phase 2",
                    }
                )
                existing_hashes.add(file_hash)
                added += 1
            if added:
                notices.insert(0, ("success", f"Added {added} PDF(s) with real file metadata."))
            st.session_state.library_notices = notices
            st.rerun()

    st.markdown("### Your Documents")
    docs = st.session_state.documents
    if not docs:
        render_empty_state(
            "EMPTY LIBRARY",
            "No PDFs uploaded yet",
            "Drop one or more PDF textbooks, lecture notes, or slides above to add them to your library.",
            mascot_file="mascot_cheer.png",
        )
        return

    for doc in docs:
        with st.container(border=True):
            col1, col2, col3, col4 = st.columns([4.2, 1.3, 1.2, 1.5])
            with col1:
                render_html(f"<strong>{html.escape(doc['file_name'])}</strong>")
                render_html(
                    render_pill(f"SHA {doc['doc_id']}", "dark")
                    + render_pill(doc["uploaded_at"], "dark")
                )
            with col2:
                st.caption("SIZE")
                st.markdown(f"**{doc['size_label']}**")
            with col3:
                st.caption("PAGES / CHUNKS")
                pages_txt = str(doc["pages"]) if doc["pages"] is not None else "—"
                chunks_txt = str(doc["chunks"]) if doc["chunks"] is not None else "—"
                st.markdown(f"**{pages_txt} / {chunks_txt}**")
            with col4:
                variant = "lime" if doc["status"] == "Indexed" else "warn"
                render_html(render_pill(doc["status"], variant))
                if st.button("Remove", key=f"del_{doc['doc_id']}"):
                    st.session_state.documents = [
                        d for d in st.session_state.documents if d["doc_id"] != doc["doc_id"]
                    ]
                    st.rerun()


def render_qa_view() -> None:
    """View 2: Source-Backed Q&A (wired to ChromaDB + Gemini in Phases 3–4)."""
    render_page_hero(
        "GEMINI RAG IN PHASE 4",
        "Ask",
        "StudyMate",
        "Every answer stays grounded in your uploaded PDFs with verified file & page citations.",
        badge="gemini-2.5-flash • Code-Resolved [S#] Citations",
        mascot_file="mascot_think.png",
    )

    docs = st.session_state.documents
    if not docs:
        render_empty_state(
            "NO SOURCES INDEXED",
            "Upload a PDF before asking questions",
            "AI StudyMate answers strictly from your uploaded documents and never guesses. "
            "Add your first study PDF in Upload & Library.",
            mascot_file="mascot_think.png",
        )
        if st.button("Go to Upload & Library →", type="primary"):
            _go_to("Upload & Library")
        return

    render_phase_note(
        "Gemini Q&A and ChromaDB retrieval connect in Phases 3–4. No canned or fake answers "
        "will be generated before real document indexing is active."
    )

    doc_names = ["All uploaded PDFs"] + [d["file_name"] for d in docs]
    col_scope, col_k = st.columns([3, 1.2])
    with col_scope:
        scope = st.selectbox("Search scope", doc_names)
    with col_k:
        st.slider(
            "Top-k chunks",
            min_value=2,
            max_value=10,
            value=5,
            disabled=True,
            help="Controls ChromaDB retrieval depth starting Phase 3–4.",
        )

    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
            if msg["role"] == "assistant" and msg.get("citations"):
                render_citations(msg["citations"])

    st.chat_input(
        f"Search scope: {scope} — available once Phase 4 (Gemini RAG) is connected...",
        disabled=True,
    )


def render_learn_view() -> None:
    """View 3: Explanations, Topic Summaries & Revision Notes (wired in Phase 5)."""
    render_page_hero(
        "GEMINI GENERATION IN PHASE 5",
        "Learn",
        "Faster",
        "Simple-language concept explanations, topic-wise summaries, and quick revision notes.",
        badge="Broad Chunk Coverage • Labelled Analogies",
        mascot_file="mascot_think.png",
    )

    docs = st.session_state.documents
    if not docs:
        render_empty_state(
            "NOTHING TO SUMMARIZE YET",
            "Upload a PDF to unlock summaries & notes",
            "Once your study PDF is indexed and Phase 5 (Gemini generation) is connected, "
            "topic-wise summaries, simple explanations, and revision notes appear here.",
            mascot_file="mascot_think.png",
        )
        if st.button("Go to Upload & Library →", type="primary"):
            _go_to("Upload & Library")
        return

    render_phase_note(
        "No generated study content yet. Explanations, topic summaries, and revision notes "
        "will be generated live from your PDF chunks in Phase 5."
    )

    col_doc, col_level = st.columns([3, 1.5])
    with col_doc:
        selected_doc = st.selectbox("Select document", [d["file_name"] for d in docs])
    with col_level:
        level = st.selectbox("Explanation level", ["School (Simple)", "College (Detailed)"])

    tab_explain, tab_summary, tab_notes = st.tabs(
        ["Simple Explanation", "Topic-Wise Summary", "Quick Revision Notes"]
    )
    with tab_explain:
        render_empty_state(
            "PHASE 5 • PENDING",
            f"Ready for {selected_doc}",
            f"Grounded explanations ({level}) with separately labelled illustrative analogies "
            "will be generated here once Gemini is wired.",
        )
    with tab_summary:
        render_empty_state(
            "PHASE 5 • PENDING",
            "No summary generated yet",
            "Summaries will cover all chunks or selected page ranges — not a narrow top-k search.",
        )
    with tab_notes:
        render_empty_state(
            "PHASE 5 • PENDING",
            "No revision notes generated yet",
            "Quick bullet-point revision notes extracted strictly from your PDF will appear here.",
        )


def render_practice_view() -> None:
    """View 4: Quizzes & Flashcards (wired in Phases 5–6)."""
    render_page_hero(
        "QUIZZES & CARDS IN PHASES 5–6",
        "Practice",
        "Smarter",
        "Auto-generated MCQs, short-answer prompts, and flip-style revision flashcards.",
        badge="Pydantic JSON Schema • SQLite Scoring",
        mascot_file="mascot_cheer.png",
    )

    docs = st.session_state.documents
    if not docs:
        render_empty_state(
            "NO QUIZZES OR CARDS YET",
            "Upload a PDF to generate practice sets",
            "MCQs, short-answer questions, and flashcards are always generated directly from "
            "your own study PDFs — never hardcoded sample questions.",
            mascot_file="mascot_cheer.png",
        )
        if st.button("Go to Upload & Library →", type="primary"):
            _go_to("Upload & Library")
        return

    render_phase_note(
        "Gemini structured-JSON generation (MCQs, short answers, flashcards) connects in Phase 5. "
        "Submitted scores will persist to SQLite in Phase 6."
    )

    tab_mcq, tab_short, tab_cards = st.tabs(["MCQ Quiz", "Short Answer", "Flashcards"])

    with tab_mcq:
        render_empty_state(
            "PHASE 5 • PENDING",
            "No MCQ quiz generated yet",
            "Select a PDF and topic after Phase 5 is connected to generate grounded MCQs with explanations.",
        )

    with tab_short:
        render_empty_state(
            "PHASE 5 • PENDING",
            "No short-answer prompts yet",
            "Short-answer practice prompts and source-backed grading will be enabled in Phase 5.",
        )

    with tab_cards:
        cards = st.session_state.flashcards
        if not cards:
            render_empty_state(
                "PHASE 5 • PENDING",
                "No flashcards created yet",
                "Revision flashcards generated from your uploaded PDFs will appear here.",
            )
            return

        idx = st.session_state.flashcard_index % len(cards)
        card = cards[idx]
        show_back = st.session_state.flashcard_flipped

        render_html(
            render_pill(f"Card {idx + 1} / {len(cards)}", "dark")
            + render_pill(card["topic"], "outline")
        )
        css_class = "sm-flashcard sm-flashcard-answer" if show_back else "sm-flashcard"
        side_label = "ANSWER" if show_back else "PROMPT"
        text = card["back"] if show_back else card["front"]
        render_html(
            f"""
            <div class="{css_class}">
                <div class="sm-flashcard-label">{html.escape(side_label)}</div>
                <div class="sm-flashcard-text">{html.escape(text)}</div>
            </div>
            """
        )

        c1, c2, c3 = st.columns([1, 1.4, 1])
        if c1.button("← Previous", width="stretch"):
            st.session_state.flashcard_index = (idx - 1) % len(cards)
            st.session_state.flashcard_flipped = False
            st.rerun()
        flip_label = "Show Prompt" if show_back else "Flip Card"
        if c2.button(flip_label, type="primary", width="stretch"):
            st.session_state.flashcard_flipped = not show_back
            st.rerun()
        if c3.button("Next →", width="stretch"):
            st.session_state.flashcard_index = (idx + 1) % len(cards)
            st.session_state.flashcard_flipped = False
            st.rerun()


def render_progress_view() -> None:
    """View 5: Learning Progress & Weak-Topic Report (wired to SQLite in Phase 6)."""
    render_page_hero(
        "SQLITE PERSISTENCE IN PHASE 6",
        "Progress",
        "Dashboard",
        "Track real quiz accuracy, review mistakes by topic, and target your weak areas first.",
        badge="Weak Area: < 60% accuracy with ≥ 2 attempts",
        mascot_file="mascot_confident.png",
    )

    results = st.session_state.quiz_results
    total_q, _correct_q, avg_acc_label, topic_stats, weak_topics = _compute_progress_summary(
        results
    )

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Questions Answered", str(total_q))
    with k2:
        render_kpi_card("Overall Accuracy", avg_acc_label, highlight=True)
    with k3:
        render_kpi_card("Topics Practised", str(len(topic_stats)))
    with k4:
        render_kpi_card("Weak Areas", str(len(weak_topics)))

    if not results:
        render_empty_state(
            "NO ATTEMPTS RECORDED",
            "Complete a real quiz to track progress",
            "Once quizzes are generated and submitted (Phases 5–6), real scores, topic mastery bars, "
            "and mistake reviews will persist in SQLite and appear here.",
            mascot_file="mascot_confident.png",
        )
        return

    st.markdown("### Topic Mastery")
    for topic, stats in sorted(
        topic_stats.items(), key=lambda kv: kv[1]["correct"] / kv[1]["total"]
    ):
        pct = round(stats["correct"] / stats["total"] * 100)
        is_weak = topic in weak_topics
        badge = render_pill("Weak Area", "red") if is_weak else render_pill("On Track", "lime")
        with st.container(border=True):
            c_left, c_right = st.columns([3.5, 1])
            with c_left:
                render_html(f"<strong>{html.escape(topic)}</strong> &nbsp;{badge}")
                st.progress(pct / 100)
            with c_right:
                render_html(
                    f'<div style="text-align:right;font-family:\'JetBrains Mono\',monospace;'
                    f'font-size:1.05rem;font-weight:700;color:#C4FF30;padding-top:0.2rem;">'
                    f"{stats['correct']}/{stats['total']} ({pct}%)</div>"
                )

    st.markdown("### Mistake Review")
    mistakes = [r for r in results if not r.get("is_correct")]
    if not mistakes:
        st.success("No mistakes recorded yet.")
        return

    filter_topics = ["All missed topics"] + sorted(
        {(m.get("topic") or "General").strip() or "General" for m in mistakes}
    )
    chosen = st.selectbox("Filter mistakes by topic", filter_topics)
    filtered = (
        mistakes
        if chosen == filter_topics[0]
        else [m for m in mistakes if ((m.get("topic") or "General").strip() or "General") == chosen]
    )

    st.dataframe(
        [
            {
                "Date": m.get("date", "—"),
                "Topic": (m.get("topic") or "General").strip() or "General",
                "Document": m.get("doc", "—"),
                "Question": m.get("question", "—"),
                "Your Answer": m.get("user_answer", "—"),
                "Correct Answer": m.get("correct_answer", "—"),
            }
            for m in filtered
        ],
        hide_index=True,
        width="stretch",
    )


def render_history_view() -> None:
    """Dedicated History view showing real uploads, Q&A, and quiz activity only."""
    render_page_hero(
        "ACTIVITY LOG",
        "Your",
        "History",
        "Review your uploaded PDFs, Q&A conversations, and recorded quiz attempts in one place.",
        mascot_file="mascot_confident.png",
    )

    docs = st.session_state.documents
    chats = st.session_state.chat_history
    results = st.session_state.quiz_results

    k1, k2, k3 = st.columns(3)
    with k1:
        render_kpi_card("PDFs Uploaded", str(len(docs)))
    with k2:
        render_kpi_card("Q&A Messages", str(len(chats)))
    with k3:
        render_kpi_card("Quiz Records", str(len(results)), highlight=True)

    tab_uploads, tab_qa, tab_quizzes = st.tabs(["Uploads", "Q&A Sessions", "Quiz Attempts"])

    with tab_uploads:
        if not docs:
            render_empty_state(
                "NO UPLOADS",
                "No PDF upload history yet",
                "Uploaded PDFs will appear here with their real file name, hash ID, size, and date.",
                mascot_file="mascot_cheer.png",
            )
            if st.button("Go to Upload & Library →", key="hist_upload", type="primary"):
                _go_to("Upload & Library")
        else:
            st.dataframe(
                [
                    {
                        "Date": d["uploaded_at"],
                        "File": d["file_name"],
                        "Size": d["size_label"],
                        "SHA-256": d["doc_id"],
                        "Status": d["status"],
                    }
                    for d in docs
                ],
                hide_index=True,
                width="stretch",
            )

    with tab_qa:
        if not chats:
            render_empty_state(
                "NO CONVERSATIONS",
                "No Q&A history yet",
                "Questions you ask and their source-backed Gemini answers will be logged here.",
                mascot_file="mascot_think.png",
            )
        else:
            for msg in chats:
                with st.chat_message(msg["role"]):
                    st.write(msg["content"])
                    if msg["role"] == "assistant" and msg.get("citations"):
                        render_citations(msg["citations"])

    with tab_quizzes:
        if not results:
            render_empty_state(
                "NO QUIZ ATTEMPTS",
                "No quiz history yet",
                "Completed quiz attempts and answers will persist in SQLite and show up here.",
                mascot_file="mascot_confident.png",
            )
        else:
            st.dataframe(
                [
                    {
                        "Date": r.get("date", "—"),
                        "Topic": (r.get("topic") or "General").strip() or "General",
                        "Document": r.get("doc", "—"),
                        "Question": r.get("question", "—"),
                        "Your Answer": r.get("user_answer", "—"),
                        "Correct Answer": r.get("correct_answer", "—"),
                        "Result": "Correct" if r.get("is_correct") else "Incorrect",
                    }
                    for r in results
                ],
                hide_index=True,
                width="stretch",
            )


@st.dialog("Ask StudyMate AI", width="large")
def open_ai_assistant_dialog() -> None:
    """Floating popup assistant for asking doubts about uploaded PDFs."""
    mascot_uri = load_image_b64("mascot_think.png")
    mascot_html = (
        f'<img class="sm-dialog-mascot" src="{mascot_uri}" '
        f'style="width:56px;height:56px;object-fit:contain;flex-shrink:0;" '
        f'alt="StudyMate mascot" />'
        if mascot_uri
        else ""
    )
    render_html(
        f"""
        <div style="display:flex;flex-wrap:wrap;align-items:center;gap:0.85rem;margin-bottom:0.85rem;">
            {mascot_html}
            <div style="flex:1 1 200px;min-width:0;">
                <div style="font-size:1.15rem;font-weight:700;color:#F2FDE0;letter-spacing:-0.02em;">
                    PDF Doubt <span class="sm-lime">Assistant</span>
                </div>
                <div style="font-size:0.84rem;color:#9BA398;">
                    Answers stay strictly grounded in your uploaded PDFs with verified page citations.
                </div>
            </div>
        </div>
        """
    )

    docs = st.session_state.documents
    if not docs:
        render_empty_state(
            "NO PDFs UPLOADED",
            "Upload a PDF to start asking doubts",
            "Add your textbook, notes, or slides first so StudyMate AI can answer strictly from your sources.",
            mascot_file="mascot_think.png",
        )
        if st.button("Go to Upload & Library →", key="fab_go_upload", type="primary", width="stretch"):
            st.session_state.nav_page = "Upload & Library"
            st.rerun()
        return

    render_phase_note(
        "Live Gemini RAG answers connect in Phases 3–4 (ChromaDB + gemini-2.5-flash). "
        "No demo or guessed answers are shown."
    )

    scope = st.selectbox(
        "Search within",
        ["All uploaded PDFs"] + [d["file_name"] for d in docs],
        key="fab_doc_scope",
    )

    chats = st.session_state.chat_history
    if chats:
        with st.container(border=True):
            for msg in chats[-6:]:
                with st.chat_message(msg["role"]):
                    st.write(msg["content"])
                    if msg["role"] == "assistant" and msg.get("citations"):
                        render_citations(msg["citations"])
    else:
        st.caption(f"Ready for doubts across: {scope}")

    st.text_input(
        "Ask a doubt",
        placeholder="Available once Phase 4 (Gemini RAG) is connected...",
        disabled=True,
        key="fab_question_input",
    )

    if st.button("Open Full Ask Q&A Page →", key="fab_open_full", type="primary", width="stretch"):
        st.session_state.nav_page = "Ask Q&A"
        st.rerun()
