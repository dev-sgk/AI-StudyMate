"""AI StudyMate — Phase 1 Obsidian + Acid Lime Streamlit UI views.

No demo or placeholder data is seeded anywhere. Every view shows only real
user-uploaded/session records or clean empty states until backend phases
(PyMuPDF, ChromaDB, Gemini, SQLite) are connected.
"""

from collections import defaultdict
from datetime import date
import html

import streamlit as st

from core.pdf_processor import (
    PDFProcessingError,
    compute_file_hash,
    delete_saved_pdf,
    process_pdf,
)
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
                    <span class="sm-pill sm-pill-lime" style="margin:0;">GEMINI AI</span>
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


def ingest_uploaded_files(uploaded_files: list) -> None:
    """Validate, deduplicate, process, and store real uploaded PDFs in session state."""
    existing_ids = {d["doc_id"] for d in st.session_state.documents}
    notices: list[tuple[str, str]] = []
    added = 0
    with st.spinner("Reading your PDF(s)..."):
        for uf in uploaded_files:
            raw_bytes = uf.getvalue()
            if not raw_bytes:
                notices.append(("error", f"Skipped empty file: {uf.name}"))
                continue
            candidate_id = compute_file_hash(raw_bytes)[:12]
            if candidate_id in existing_ids:
                notices.append(("warning", f"Already in your library: {uf.name}"))
                continue
            try:
                processed = process_pdf(raw_bytes, uf.name)
            except PDFProcessingError as exc:
                notices.append(("error", str(exc)))
                continue

            status = "Needs Text" if processed.warning else "Ready"
            st.session_state.documents.append(
                {
                    "doc_id": processed.doc_id,
                    "file_hash": processed.file_hash,
                    "file_name": processed.file_name,
                    "saved_path": processed.saved_path,
                    "size_label": _format_size(processed.file_size_bytes),
                    "pages": processed.page_count,
                    "chunks": len(processed.chunks),
                    "total_words": processed.total_words,
                    "max_chunk_tokens": processed.max_chunk_tokens,
                    "low_text_pages": processed.low_text_pages,
                    "warning": processed.warning,
                    "uploaded_at": str(date.today()),
                    "status": status,
                }
            )
            st.session_state.chunks_by_doc[processed.doc_id] = processed.chunks
            existing_ids.add(processed.doc_id)
            added += 1
            if processed.warning:
                notices.append(("warning", f"{processed.file_name}: {processed.warning}"))

    if added:
        label = "PDF" if added == 1 else "PDFs"
        notices.insert(0, ("success", f"Added {added} {label} to your library."))
        st.session_state.uploader_nonce = st.session_state.get("uploader_nonce", 0) + 1
    st.session_state.library_notices = notices
    st.rerun()


def render_library_notices() -> None:
    """Display and clear queued upload validation/status alerts."""
    for level, msg in st.session_state.get("library_notices", []):
        if level == "success":
            st.success(msg)
        elif level == "warning":
            st.warning(msg)
        else:
            st.error(msg)
    st.session_state.library_notices = []


def render_library_view() -> None:
    """View 1: Clean student-facing PDF Upload & Library."""
    render_page_hero(
        "STUDY LIBRARY",
        "Upload &",
        "Library",
        "Add your PDF textbooks, lecture notes, or slides to start asking questions and revising.",
        mascot_file="mascot_cheer.png",
    )
    render_library_notices()

    uploaded_files = st.file_uploader(
        "Drop study PDF(s) here",
        type=["pdf"],
        accept_multiple_files=True,
        key=f"pdf_uploader_{st.session_state.get('uploader_nonce', 0)}",
        help="Upload digital PDF textbooks, notes, or slides (up to 50 MB each).",
    )
    if uploaded_files and st.button("Add PDF(s)", key="lib_add_pdfs", type="primary"):
        ingest_uploaded_files(uploaded_files)

    st.markdown("### Your Documents")
    docs = st.session_state.documents
    if not docs:
        render_empty_state(
            "EMPTY LIBRARY",
            "No PDFs uploaded yet",
            "Drop one or more PDF textbooks, lecture notes, or slides above to get started.",
            mascot_file="mascot_cheer.png",
        )
        return

    for doc in docs:
        with st.container(border=True):
            col1, col2, col3, col4 = st.columns([4.4, 1.1, 1.2, 1.5])
            with col1:
                render_html(f"<strong>{html.escape(doc.get('file_name', 'Untitled'))}</strong>")
                render_html(render_pill(doc.get("uploaded_at", "—"), "dark"))
            with col2:
                st.caption("PAGES")
                pages_val = doc.get("pages")
                pages_txt = str(pages_val) if pages_val is not None else "—"
                st.markdown(f"**{pages_txt}**")
            with col3:
                st.caption("SIZE")
                st.markdown(f"**{doc.get('size_label', '—')}**")
            with col4:
                status_label = doc.get("status", "Pending")
                variant = "lime" if status_label in {"Ready", "Indexed"} else "warn"
                render_html(render_pill(status_label, variant))
                if st.button("Remove", key=f"del_{doc['doc_id']}"):
                    delete_saved_pdf(doc.get("saved_path"))
                    st.session_state.chunks_by_doc.pop(doc["doc_id"], None)
                    st.session_state.documents = [
                        d for d in st.session_state.documents if d["doc_id"] != doc["doc_id"]
                    ]
                    st.rerun()

            if doc.get("warning"):
                st.warning(doc["warning"])


def render_qa_view() -> None:
    """View 2: Source-backed Q&A with a dedicated source page citation panel."""
    render_page_hero(
        "SOURCE-BACKED Q&A",
        "Ask",
        "StudyMate",
        "Every answer stays grounded in your uploaded PDFs with verified file & page citations.",
        mascot_file="mascot_think.png",
    )

    docs = st.session_state.documents
    doc_names = ["All uploaded PDFs"] + [d["file_name"] for d in docs]

    col_chat, col_sources = st.columns([2.8, 1.3], gap="large")

    with col_chat:
        scope = st.selectbox(
            "Search scope",
            doc_names,
            disabled=not docs,
            key="qa_scope_select",
        )
        chats = st.session_state.chat_history
        if chats:
            for msg in chats:
                with st.chat_message(msg["role"]):
                    st.write(msg["content"])
                    if msg["role"] == "assistant" and msg.get("citations"):
                        render_citations(msg["citations"])
        else:
            render_empty_state(
                "READY FOR QUESTIONS" if docs else "NO PDFs YET",
                "Ask a question from your PDF" if docs else "Upload a PDF to start asking",
                (
                    "Answers come strictly from your uploaded PDFs — if it isn't in the document, "
                    "StudyMate will tell you clearly."
                    if docs
                    else "Add a PDF using the sidebar uploader or Upload & Library to enable grounded Q&A."
                ),
                mascot_file="mascot_think.png",
            )

        if docs:
            st.chat_input(
                f"Ask a question within {scope} (coming soon)...",
                disabled=True,
                key="qa_chat_input",
            )
        else:
            st.chat_input(
                "Upload a PDF first to ask questions...",
                disabled=True,
                key="qa_chat_input_empty",
            )

    with col_sources:
        with st.container(border=True):
            render_html(
                '<div class="sm-bento-kicker sm-bento-kicker-lime" style="margin-bottom:0.4rem;">'
                "SOURCE CITATIONS</div>"
            )
            st.markdown("**Cited File & Page Number(s)**")
            last_citations: list[dict] = []
            for msg in reversed(st.session_state.chat_history):
                if msg.get("role") == "assistant" and msg.get("citations"):
                    last_citations = msg["citations"]
                    break
            if last_citations:
                render_citations(last_citations)
            else:
                st.caption(
                    "Each answer's exact supporting file name and PDF page number(s) "
                    "will appear in this panel."
                )
            st.divider()
            if docs:
                st.caption(f"ACTIVE PDFs ({len(docs)})")
                for d in docs[:5]:
                    render_html(
                        f"<div style='font-size:0.82rem;color:#F2FDE0;margin-bottom:0.25rem;overflow-wrap:anywhere;'>"
                        f"• {html.escape(d.get('file_name', 'Untitled'))} "
                        f"<span style='color:#9BA398;'>({d.get('pages', '—')}p)</span></div>"
                    )
            else:
                st.caption("No PDFs uploaded yet.")


def render_learn_view() -> None:
    """View 3: Explanations, Topic Summaries & Revision Notes with Generate button."""
    render_page_hero(
        "STUDY GUIDES",
        "Learn",
        "Faster",
        "Generate topic-wise summaries, simple explanations, and quick revision notes from your PDFs.",
        mascot_file="mascot_think.png",
    )

    docs = st.session_state.documents
    col_doc, col_mode, col_btn = st.columns([2.6, 1.5, 1.3], gap="medium")
    with col_doc:
        selected_doc = st.selectbox(
            "Select PDF",
            [d["file_name"] for d in docs] if docs else ["No PDF uploaded yet"],
            disabled=not docs,
            key="summary_doc_select",
        )
    with col_mode:
        summary_mode = st.selectbox(
            "Study guide type",
            ["Topic-Wise Summary", "Quick Revision Notes", "Simple Explanation"],
            key="summary_mode_select",
        )
    with col_btn:
        render_html("<div class='sm-btn-align-spacer'></div>")
        gen_summary_clicked = st.button(
            "Generate Summary",
            key="btn_generate_summary",
            type="primary",
            disabled=not docs,
            width="stretch",
        )

    if gen_summary_clicked and docs:
        st.session_state.summary_notice = (
            f"Summary generation for '{selected_doc}' ({summary_mode}) will activate once AI generation is connected."
        )

    if st.session_state.get("summary_notice"):
        st.info(st.session_state.summary_notice)
        st.session_state.summary_notice = ""

    tab_summary, tab_notes, tab_explain = st.tabs(
        ["Topic-Wise Summary", "Quick Revision Notes", "Simple Explanation"]
    )
    with tab_summary:
        with st.container(border=True):
            render_html(
                '<div class="sm-bento-kicker sm-bento-kicker-lime" style="margin-bottom:0.35rem;">'
                "SUMMARY OUTPUT</div>"
            )
            if not docs:
                render_empty_state(
                    "NO PDF SELECTED",
                    "Upload a PDF to generate a summary",
                    "Use the sidebar uploader or Upload & Library, then click Generate Summary.",
                    mascot_file="mascot_think.png",
                )
            else:
                render_empty_state(
                    "READY TO SUMMARIZE",
                    f"Ready for {selected_doc}",
                    "Generated topic-wise summaries covering your full PDF will display in this area.",
                )
    with tab_notes:
        with st.container(border=True):
            render_html(
                '<div class="sm-bento-kicker sm-bento-kicker-lime" style="margin-bottom:0.35rem;">'
                "REVISION NOTES</div>"
            )
            render_empty_state(
                "NO NOTES YET",
                "No revision notes generated yet",
                "Concise bullet-point revision notes from your PDF will appear here.",
            )
    with tab_explain:
        with st.container(border=True):
            render_html(
                '<div class="sm-bento-kicker sm-bento-kicker-lime" style="margin-bottom:0.35rem;">'
                "CONCEPT EXPLANATION</div>"
            )
            render_empty_state(
                "NO EXPLANATION YET",
                "No explanation generated yet",
                "Easy-to-follow explanations based directly on your PDF will appear here.",
            )


def render_practice_view() -> None:
    """View 4: Quizzes & Flashcards with Generate, Submit, and Score display layout."""
    render_page_hero(
        "ACTIVE RECALL",
        "Practice",
        "Smarter",
        "Generate MCQs, answer short questions, flip flashcards, and check your quiz score.",
        mascot_file="mascot_cheer.png",
    )

    docs = st.session_state.documents
    results = st.session_state.quiz_results
    total_q, correct_q, acc_label, _stats, _weak = _compute_progress_summary(results)

    # Top quiz controls + visible Score Display area
    tab_mcq, tab_short, tab_cards = st.tabs(["MCQ Quiz", "Short Answer", "Flashcards"])

    with tab_mcq:
        c_doc, c_cnt, c_btn = st.columns([2.6, 1.1, 1.4], gap="medium")
        with c_doc:
            quiz_doc = st.selectbox(
                "Select PDF for quiz",
                [d["file_name"] for d in docs] if docs else ["No PDF uploaded yet"],
                disabled=not docs,
                key="quiz_doc_select",
            )
        with c_cnt:
            quiz_count = st.selectbox(
                "Questions",
                [5, 10, 15],
                key="quiz_count_select",
            )
        with c_btn:
            render_html("<div class='sm-btn-align-spacer'></div>")
            gen_quiz_clicked = st.button(
                "Generate Quiz",
                key="btn_generate_quiz",
                type="primary",
                disabled=not docs,
                width="stretch",
            )

        if gen_quiz_clicked and docs:
            st.session_state.quiz_notice = (
                f"Quiz generation ({quiz_count} MCQs from '{quiz_doc}') will activate once AI generation is connected."
            )

        if st.session_state.get("quiz_notice"):
            st.info(st.session_state.quiz_notice)
            st.session_state.quiz_notice = ""

        # Dedicated Questions area + Submit button + Score display panel
        col_q, col_score = st.columns([2.8, 1.3], gap="large")
        with col_q:
            with st.container(border=True):
                render_html(
                    '<div class="sm-bento-kicker sm-bento-kicker-lime" style="margin-bottom:0.35rem;">'
                    "QUIZ QUESTIONS</div>"
                )
                if not docs:
                    render_empty_state(
                        "NO PDF SELECTED",
                        "Upload a PDF to generate a quiz",
                        "MCQs are generated directly from your uploaded study PDFs.",
                        mascot_file="mascot_cheer.png",
                    )
                else:
                    render_empty_state(
                        "READY TO GENERATE",
                        "No quiz questions generated yet",
                        "Click Generate Quiz above once AI generation is connected to display your MCQs here.",
                    )
                st.button(
                    "Submit Quiz",
                    key="btn_submit_quiz",
                    type="primary",
                    disabled=True,
                    width="stretch",
                )

        with col_score:
            render_kpi_card("Quiz Score", f"{correct_q} / {total_q}" if total_q else "— / —", highlight=True)
            render_kpi_card("Accuracy", acc_label)
            with st.container(border=True):
                render_html(
                    '<div class="sm-bento-kicker" style="margin-bottom:0.25rem;">RESULT SUMMARY</div>'
                )
                if total_q:
                    st.caption(f"Recorded answers across your attempts: {total_q}.")
                else:
                    st.caption("Your score, correct answers, and explanations appear here after submitting.")

    with tab_short:
        with st.container(border=True):
            render_html(
                '<div class="sm-bento-kicker sm-bento-kicker-lime" style="margin-bottom:0.35rem;">'
                "SHORT ANSWER</div>"
            )
            render_empty_state(
                "NO PROMPTS YET",
                "No short-answer questions yet",
                "Short-answer practice prompts and guided feedback from your PDF will appear here.",
            )

    with tab_cards:
        cards = st.session_state.flashcards
        if not cards:
            render_empty_state(
                "NO FLASHCARDS YET",
                "No flashcards created yet",
                "Revision flashcards generated from your uploaded PDFs will appear here.",
                mascot_file="mascot_cheer.png",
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
    """View 5: Learning Progress & Weak-Topic Report."""
    render_page_hero(
        "LEARNING ANALYTICS",
        "Progress",
        "Dashboard",
        "Track your quiz accuracy, review mistakes by topic, and focus on weak areas first.",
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
            "Complete a quiz to track progress",
            "Your quiz scores, topic mastery bars, and mistake reviews will appear here after you finish a quiz.",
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
                        "Date": d.get("uploaded_at", "—"),
                        "File": d.get("file_name", "—"),
                        "Pages": str(d["pages"]) if d.get("pages") is not None else "—",
                        "Size": d.get("size_label", "—"),
                        "Status": d.get("status", "—"),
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
                "Completed quiz attempts and answers will show up here.",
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
        "Your PDFs are loaded. AI doubt answering with page citations is coming soon."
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
        placeholder="Ask questions about your PDFs (coming soon)...",
        disabled=True,
        key="fab_question_input",
    )

    if st.button("Open Full Ask Q&A Page →", key="fab_open_full", type="primary", width="stretch"):
        st.session_state.nav_page = "Ask Q&A"
        st.rerun()
