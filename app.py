import streamlit as st

from ui.styles import inject_styles, render_html
from ui.views import (
    open_ai_assistant_dialog,
    render_history_view,
    render_home_view,
    render_learn_view,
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

        render_html(
            f"""
            <div class="sm-side-status">
                <div class="sm-side-line">
                    <strong>LLM:</strong> Gemini<br/>
                    <strong>PDFs Uploaded:</strong> {len(st.session_state.documents)}
                </div>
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
