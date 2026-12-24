import html

import streamlit as st

from ui.styles import inject_styles, render_html, render_pill
from ui.views import (
    ingest_uploaded_files,
    open_ai_assistant_dialog,
    render_history_view,
    render_home_view,
    render_learn_view,
    render_library_notices,
    render_library_view,
    render_practice_view,
    render_progress_view,
    render_qa_view,
)

NAV_PAGES = {
    "Overview": render_home_view,
    "Upload & Library": render_library_view,
    "Ask Q&A": render_qa_view,
    "Learn (Summaries)": render_learn_view,
    "Practice (Quizzes)": render_practice_view,
    "Progress Dashboard": render_progress_view,
}

ALL_PAGES = {**NAV_PAGES, "History": render_history_view}


def init_session_state() -> None:
    """Initialize empty real-only session containers (no demo data)."""
    if "documents" not in st.session_state:
        st.session_state.documents = []
    if "chunks_by_doc" not in st.session_state:
        st.session_state.chunks_by_doc = {}
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "quiz_results" not in st.session_state:
        st.session_state.quiz_results = []
    if "flashcards" not in st.session_state:
        st.session_state.flashcards = []
    if "flashcard_index" not in st.session_state:
        st.session_state.flashcard_index = 0
    if "flashcard_flipped" not in st.session_state:
        st.session_state.flashcard_flipped = False
    if "nav_page" not in st.session_state or st.session_state.nav_page not in ALL_PAGES:
        st.session_state.nav_page = "Overview"
    if "library_notices" not in st.session_state:
        st.session_state.library_notices = []
    if "uploader_nonce" not in st.session_state:
        st.session_state.uploader_nonce = 0


def main() -> None:
    st.set_page_config(
        page_title="AI StudyMate",
        page_icon="✳",
        layout="wide",
        initial_sidebar_state="auto",
    )
    init_session_state()
    inject_styles(st.session_state.nav_page)

    with st.sidebar:
        render_html(
            """
            <div class="sm-brand">
                <span class="sm-brand-dot">✳</span>
                <div>
                    <div class="sm-brand-name">StudyMate</div>
                    <div class="sm-brand-sub">AI Document Companion</div>
                </div>
            </div>
            """
        )
        render_html("<div style='height:0.65rem;'></div>")

        page_names = list(NAV_PAGES.keys())
        current_idx = (
            page_names.index(st.session_state.nav_page)
            if st.session_state.nav_page in page_names
            else None
        )
        selected = st.radio(
            "Navigate",
            page_names,
            index=current_idx,
            label_visibility="collapsed",
        )
        if selected is not None and selected != st.session_state.nav_page:
            st.session_state.nav_page = selected
            st.rerun()

        sb_files = st.file_uploader(
            "Upload PDF",
            type=["pdf"],
            accept_multiple_files=True,
            key=f"sb_pdf_uploader_{st.session_state.get('uploader_nonce', 0)}",
            help="Upload digital study PDFs (up to 50 MB each).",
        )
        if st.button(
            "Process PDF(s)",
            key="sb_process_pdf",
            type="primary",
            disabled=not sb_files,
            width="stretch",
        ):
            ingest_uploaded_files(sb_files)

        # Show upload alerts inside sidebar when user is on another page
        if st.session_state.nav_page != "Upload & Library" and st.session_state.library_notices:
            render_library_notices()

        # Uploaded file name status indicator
        docs = st.session_state.documents
        if docs:
            status_rows = "".join(
                f"<div style='display:flex;justify-content:space-between;align-items:center;"
                f"gap:0.4rem;margin-top:0.3rem;font-size:0.78rem;color:#F2FDE0;'>"
                f"<span style='flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;' "
                f"title='{html.escape(d.get('file_name', 'Untitled'))}'>{html.escape(d.get('file_name', 'Untitled'))}</span>"
                f"{render_pill(d.get('status', 'Ready'), 'lime' if d.get('status') == 'Ready' else 'warn')}"
                f"</div>"
                for d in docs[-3:]
            )
            extra = (
                f"<div style='font-size:0.73rem;color:#9BA398;margin-top:0.25rem;'>"
                f"+ {len(docs) - 3} more in Library</div>"
                if len(docs) > 3
                else ""
            )
            files_html = f"<div style='margin-top:0.35rem;'>{status_rows}{extra}</div>"
        else:
            files_html = (
                "<div style='font-size:0.78rem;color:#9BA398;margin-top:0.25rem;'>"
                "No PDF uploaded yet</div>"
            )

        render_html(
            f"""
            <div class="sm-side-status">
                <div class="sm-side-line">
                    <strong>LLM:</strong> Gemini<br/>
                    <strong>PDFs Uploaded:</strong> {len(docs)}
                </div>
                {files_html}
            </div>
            """
        )
        render_html("<div style='height:0.45rem;'></div>")
        history_active = st.session_state.nav_page == "History"
        if st.button(
            "History",
            key="sidebar_history",
            type="primary" if history_active else "secondary",
            width="stretch",
        ):
            st.session_state.nav_page = "History"
            st.rerun()

    ALL_PAGES[st.session_state.nav_page]()

    # Floating circular StudyMate mascot button available on every page
    if st.button("✳", key="sm_fab_btn", help="Ask StudyMate AI about your uploaded PDFs"):
        open_ai_assistant_dialog()


if __name__ == "__main__":
    main()
