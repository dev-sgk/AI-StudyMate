"""Obsidian + Acid Lime editorial bento design system for AI StudyMate."""

import base64
from functools import lru_cache
import html
from pathlib import Path

import streamlit as st

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"

# --- Crisp inline SVG pixel accents (zero external glyph risk) ---
SVG_STAR_OUTLINE = """
<svg width="26" height="26" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" style="vertical-align:middle;">
  <path d="M11 2h2v4h2v2h2v2h4v2h-4v2h-2v2h-2v4h-2v-4H9v-2H7v-2H3v-2h4V8h2V6h2V2z" stroke="#C4FF30" stroke-width="1.6" stroke-linejoin="miter"/>
</svg>
"""

SVG_SPARKLE_WHITE = """
<svg width="18" height="18" viewBox="0 0 16 16" fill="none" xmlns="http://www.w3.org/2000/svg" style="vertical-align:middle;">
  <path d="M7 1h2v4h4v2H9v4H7V7H3V5h4V1z" fill="#F2FDE0"/>
</svg>
"""

SVG_ASTERISK_LIME = """
<svg width="22" height="22" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" style="vertical-align:middle;">
  <path d="M12 2v20M2 12h20M4.9 4.9l14.2 14.2M19.1 4.9L4.9 19.1" stroke="#C4FF30" stroke-width="2.1" stroke-linecap="square"/>
</svg>
"""

SVG_ASTERISK_DARK = """
<svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" style="vertical-align:middle;">
  <path d="M12 2v20M2 12h20M4.9 4.9l14.2 14.2M19.1 4.9L4.9 19.1" stroke="#0E0E0E" stroke-width="2.3" stroke-linecap="square"/>
</svg>
"""

SVG_ARROW_RIGHT_DARK = """
<svg width="20" height="18" viewBox="0 0 24 20" fill="none" xmlns="http://www.w3.org/2000/svg" style="vertical-align:middle;">
  <path d="M2 10h17M14 4l6 6-6 6" stroke="#0E0E0E" stroke-width="2.4" stroke-linecap="square" stroke-linejoin="miter"/>
</svg>
"""

SVG_ARROW_DOWN_DARK = """
<svg width="18" height="20" viewBox="0 0 20 24" fill="none" xmlns="http://www.w3.org/2000/svg" style="vertical-align:middle;">
  <path d="M10 2v17M4 14l6 6 6-6" stroke="#0E0E0E" stroke-width="2.4" stroke-linecap="square" stroke-linejoin="miter"/>
</svg>
"""

SVG_ARROW_LONG_WHITE = """
<svg width="46" height="16" viewBox="0 0 46 16" fill="none" xmlns="http://www.w3.org/2000/svg" style="vertical-align:middle;">
  <path d="M1 8h42M37 2l6 6-6 6" stroke="#F2FDE0" stroke-width="1.8" stroke-linecap="square"/>
</svg>
"""

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root {
    --bg-obsidian: #0D0D0D;
    --bg-card: #141414;
    --bg-card-alt: #181818;
    --border-subtle: #2A2A2A;
    --border-bright: #3F3F3F;
    --lime: #C4FF30;
    --lime-dim: #95CC1C;
    --lime-soft: rgba(196, 255, 48, 0.12);
    --ink-light: #F2FDE0;
    --ink-white: #FFFFFF;
    --ink-muted: #9BA398;
    --ink-dark: #0D0D0D;
    --danger: #FF5C5C;
    --warn: #FFD24C;
}

/* Global obsidian canvas with subtle architectural grid */
.stApp {
    background-color: var(--bg-obsidian) !important;
    background-image:
        linear-gradient(rgba(255, 255, 255, 0.032) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255, 255, 255, 0.032) 1px, transparent 1px);
    background-size: 56px 56px;
    font-family: 'Space Grotesk', sans-serif !important;
    color: var(--ink-light);
    overflow-x: hidden;
}

header[data-testid="stHeader"] {
    background: transparent !important;
}

.block-container {
    padding-top: 1.4rem;
    padding-bottom: 5.8rem;
    max-width: 1220px;
}

h1, h2, h3, h4, p, span, div, label, li, button, input, textarea {
    font-family: 'Space Grotesk', sans-serif;
}

code, pre {
    font-family: 'JetBrains Mono', monospace !important;
}

/* --- Sidebar styling --- */
section[data-testid="stSidebar"] {
    background: #101010 !important;
    border-right: 1px solid var(--border-subtle) !important;
}
section[data-testid="stSidebar"] .block-container {
    padding-top: 1.4rem;
}

/* Brand mark inside sidebar */
.sm-brand {
    display: flex;
    align-items: center;
    gap: 0.65rem;
    margin-bottom: 0.35rem;
}
.sm-brand-dot {
    width: 34px;
    height: 34px;
    border-radius: 10px;
    background: var(--lime);
    color: var(--ink-dark);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-weight: 700;
    font-size: 1.05rem;
    flex-shrink: 0;
}
.sm-brand-name {
    font-size: 1.25rem;
    font-weight: 700;
    letter-spacing: -0.03em;
    color: var(--ink-light);
    line-height: 1;
}
.sm-brand-sub {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.68rem;
    color: var(--ink-muted);
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-top: 0.25rem;
}

/* Sidebar radio turned into sleek pill navigation */
section[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 0.42rem;
}
section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: #151515;
    border: 1px solid #262626;
    border-radius: 999px;
    padding: 0.56rem 0.95rem !important;
    transition: all 0.16s ease;
    cursor: pointer;
    margin: 0 !important;
}
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    border-color: var(--lime);
    background: #1A1F10;
}
section[data-testid="stSidebar"] div[role="radiogroup"] label[data-selected="true"],
section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
    background: var(--lime) !important;
    border-color: var(--lime) !important;
}
section[data-testid="stSidebar"] div[role="radiogroup"] label[data-selected="true"] p,
section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) p {
    color: var(--ink-dark) !important;
    font-weight: 700 !important;
}
section[data-testid="stSidebar"] div[role="radiogroup"] label p {
    color: var(--ink-light) !important;
    font-size: 0.9rem !important;
    font-weight: 500 !important;
}
/* Hide default radio circle in Streamlit 1.4x–1.68+ (React Aria DOM) */
section[data-testid="stSidebar"] label[data-testid="stRadioOption"] > div > div:not([data-testid="stMarkdownContainer"]),
section[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child:not(:has(p)),
section[data-testid="stSidebar"] div[role="radiogroup"] label > div:not(:has(p)),
section[data-testid="stSidebar"] div[role="radiogroup"] input[type="radio"],
section[data-testid="stSidebar"] div[role="radiogroup"] label span:has(input),
section[data-testid="stSidebar"] div[role="radiogroup"] label svg {
    display: none !important;
}

/* Status card in sidebar */
.sm-side-status {
    background: #141414;
    border: 1px solid #2A2A2A;
    border-radius: 16px;
    padding: 0.85rem 0.95rem;
    margin-top: 0.5rem;
}
.sm-side-line {
    font-size: 0.8rem;
    color: var(--ink-muted);
    line-height: 1.5;
}
.sm-side-line strong {
    color: var(--ink-light);
}

/* --- Bento Editorial Cards --- */
.sm-bento {
    box-sizing: border-box;
    background: var(--bg-card);
    border: 1px solid var(--border-subtle);
    border-radius: 24px;
    padding: 1.55rem 1.65rem;
    position: relative;
    overflow: hidden;
    overflow-wrap: anywhere;
    height: 100%;
    transition: border-color 0.18s ease, transform 0.18s ease;
}
.sm-bento-tall {
    min-height: 460px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}
.sm-bento-wide {
    padding: 1.9rem 2.1rem;
}
.sm-bento-wide-inner {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 1.5rem;
}
.sm-bento-wide-copy {
    flex: 1.45 1 260px;
    min-width: 0;
}
.sm-bento-wide-art {
    flex: 0.85 1 180px;
    min-width: 0;
    text-align: center;
}
.sm-how-row {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: flex-start;
    gap: 0.5rem;
}
.sm-bento-footer {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 0.5rem;
}
.sm-bento:hover {
    border-color: rgba(196, 255, 48, 0.55);
}
.sm-bento-grid-bg {
    background-image:
        linear-gradient(rgba(196, 255, 48, 0.035) 1px, transparent 1px),
        linear-gradient(90deg, rgba(196, 255, 48, 0.035) 1px, transparent 1px);
    background-size: 38px 38px;
}
.sm-bento-kicker {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: var(--ink-light);
    opacity: 0.85;
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 0.75rem;
}
.sm-bento-kicker-lime {
    color: var(--lime);
}
.sm-display-xl {
    font-size: clamp(2.05rem, 3.8vw, 3.1rem);
    font-weight: 700;
    line-height: 0.98;
    letter-spacing: -0.045em;
    color: var(--ink-light);
    margin: 0;
}
.sm-display-start {
    font-size: clamp(1.95rem, 3.5vw, 2.85rem);
}
.sm-display-why {
    font-size: clamp(2.0rem, 3.6vw, 2.95rem);
}
.sm-lime {
    color: var(--lime) !important;
}
.sm-hero-lead {
    font-size: 0.96rem;
    color: var(--ink-muted);
    line-height: 1.5;
    margin-top: 0.85rem;
    max-width: 440px;
}
.sm-arrow-pill {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    border: 1px solid rgba(242, 253, 224, 0.55);
    border-radius: 999px;
    padding: 0.42rem 0.95rem;
    margin-top: 0.75rem;
}
.sm-card-footer {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.74rem;
    color: var(--ink-muted);
    margin-top: 0.85rem;
}
.sm-mascot-wrap {
    text-align: center;
    margin-top: 0.4rem;
}
.sm-mascot-wrap img {
    max-width: 100%;
    height: auto;
    border-radius: 14px;
    animation: sm-card-float 4.2s ease-in-out infinite;
    transform-origin: center bottom;
    transition: transform 0.22s ease;
}
.sm-bento:hover .sm-mascot-wrap img {
    transform: translateY(-4px) scale(1.04) rotate(-2deg);
}
.sm-page-hero-mascot img {
    animation: sm-card-float 3.8s ease-in-out infinite;
    transform-origin: center bottom;
}

/* Signature pill word cluster (Upload / Ask / Learn / Ace) */
.sm-pill-cluster {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    align-items: center;
    margin-top: 1rem;
}
.sm-cap {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    border-radius: 999px;
    font-size: 1.05rem;
    font-weight: 600;
    letter-spacing: -0.02em;
    padding: 0.5rem 1.25rem;
    color: var(--ink-dark);
    line-height: 1;
}
.sm-cap-white {
    background: #F4FBE8;
}
.sm-cap-lime {
    background: var(--lime);
}
.sm-cap-icon {
    padding: 0.5rem 0.78rem;
}

/* --- Subpage Hero Header --- */
.sm-page-hero {
    box-sizing: border-box;
    background: var(--bg-card);
    border: 1px solid var(--border-subtle);
    border-radius: 22px;
    padding: 1.25rem 1.55rem;
    margin-bottom: 1rem;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 1.2rem;
    background-image:
        linear-gradient(rgba(196, 255, 48, 0.028) 1px, transparent 1px),
        linear-gradient(90deg, rgba(196, 255, 48, 0.028) 1px, transparent 1px);
    background-size: 40px 40px;
}
.sm-page-hero-copy {
    flex: 1 1 240px;
    min-width: 0;
}
.sm-page-hero-title {
    font-size: clamp(1.55rem, 2.8vw, 2.0rem);
    font-weight: 700;
    letter-spacing: -0.04em;
    color: var(--ink-light);
    line-height: 1.08;
    margin: 0.15rem 0 0.35rem 0;
    overflow-wrap: anywhere;
}
.sm-page-hero-sub {
    font-size: 0.92rem;
    color: var(--ink-muted);
    margin: 0;
}
.sm-page-hero-mascot img {
    width: 96px;
    height: 96px;
    object-fit: contain;
    border-radius: 14px;
}

/* Subtle phase pill */
.sm-pill {
    display: inline-flex;
    align-items: center;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.69rem;
    font-weight: 600;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    padding: 0.22rem 0.68rem;
    border-radius: 999px;
    margin-right: 0.35rem;
    margin-top: 0.28rem;
}
.sm-pill-lime {
    background: var(--lime);
    color: var(--ink-dark);
}
.sm-pill-dark {
    background: #202020;
    color: var(--ink-light);
    border: 1px solid #333333;
}
.sm-pill-outline {
    background: transparent;
    color: var(--lime);
    border: 1px solid rgba(196, 255, 48, 0.45);
}
.sm-pill-warn {
    background: rgba(255, 210, 76, 0.14);
    color: var(--warn);
    border: 1px solid rgba(255, 210, 76, 0.4);
}
.sm-pill-red {
    background: rgba(255, 92, 92, 0.14);
    color: #FF8A8A;
    border: 1px solid rgba(255, 92, 92, 0.42);
}

/* Phase info strip */
.sm-phase-note {
    background: #171A10;
    border: 1px solid rgba(196, 255, 48, 0.28);
    border-radius: 14px;
    padding: 0.65rem 1rem;
    font-size: 0.84rem;
    color: #DCE8B8;
    margin-bottom: 1.1rem;
}

/* Citation chips */
.sm-cite-row {
    margin-top: 0.55rem;
}
.sm-cite {
    display: inline-block;
    font-family: 'JetBrains Mono', monospace !important;
    background: #161D0A;
    color: var(--lime);
    border: 1px solid rgba(196, 255, 48, 0.42);
    border-radius: 999px;
    padding: 0.2rem 0.7rem;
    font-size: 0.74rem;
    margin-right: 0.4rem;
    margin-top: 0.25rem;
}

/* Flashcard presentation */
.sm-flashcard {
    background: var(--bg-card);
    border: 1.5px solid #2E2E2E;
    border-radius: 24px;
    padding: 2.8rem 2.2rem;
    text-align: center;
    margin: 0.75rem 0 1.1rem 0;
    min-height: 220px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    background-image:
        linear-gradient(rgba(255, 255, 255, 0.025) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255, 255, 255, 0.025) 1px, transparent 1px);
    background-size: 36px 36px;
}
.sm-flashcard-answer {
    background: #16200A;
    border-color: var(--lime);
}
.sm-flashcard-label {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: var(--lime);
    margin-bottom: 0.85rem;
}
.sm-flashcard-text {
    font-size: 1.38rem;
    font-weight: 600;
    letter-spacing: -0.02em;
    color: var(--ink-light);
    line-height: 1.4;
}

/* KPI stat card */
.sm-kpi {
    background: var(--bg-card);
    border: 1px solid var(--border-subtle);
    border-radius: 20px;
    padding: 1.05rem 1.25rem;
    margin-bottom: 0.8rem;
}
.sm-kpi-lime {
    background: var(--lime);
    border-color: var(--lime);
}
.sm-kpi-label {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.7rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--ink-muted);
    margin-bottom: 0.35rem;
}
.sm-kpi-lime .sm-kpi-label {
    color: #2A3800;
}
.sm-kpi-value {
    font-size: 2.05rem;
    font-weight: 700;
    letter-spacing: -0.04em;
    color: var(--ink-light);
    line-height: 1;
}
.sm-kpi-lime .sm-kpi-value {
    color: var(--ink-dark);
}

/* Native Streamlit button overrides -> crisp pill buttons */
div.stButton > button,
div.stFormSubmitButton > button {
    border-radius: 999px !important;
    font-weight: 600 !important;
    font-size: 0.88rem !important;
    padding: 0.48rem 1.15rem !important;
    border: 1px solid #353535 !important;
    background: #171717 !important;
    color: var(--ink-light) !important;
    transition: all 0.16s ease !important;
}
div.stButton > button:not(:disabled):hover,
div.stFormSubmitButton > button:not(:disabled):hover {
    border-color: var(--lime) !important;
    color: var(--lime) !important;
    background: #1B220F !important;
}
div.stButton > button[kind="primary"],
div.stFormSubmitButton > button[kind="primary"] {
    background: var(--lime) !important;
    color: var(--ink-dark) !important;
    border-color: var(--lime) !important;
}
div.stButton > button[kind="primary"]:not(:disabled):hover,
div.stFormSubmitButton > button[kind="primary"]:not(:disabled):hover {
    background: #D4FF66 !important;
    color: var(--ink-dark) !important;
}
div.stButton > button:disabled,
div.stButton > button[kind="primary"]:disabled,
div.stButton > button:disabled:hover,
div.stButton > button[kind="primary"]:disabled:hover,
div.stFormSubmitButton > button:disabled,
div.stFormSubmitButton > button[kind="primary"]:disabled {
    opacity: 0.45 !important;
    background: #232A18 !important;
    color: #9FB082 !important;
    border-color: #384426 !important;
    cursor: not-allowed !important;
}

/* Desktop-only spacer to align primary action buttons beside labelled selectboxes */
.sm-btn-align-spacer {
    height: 1.72rem;
}

/* Bordered containers -> obsidian bento cards */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--bg-card) !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: 20px !important;
    padding: 1.05rem 1.15rem !important;
}

/* File uploader */
section[data-testid="stFileUploaderDropzone"] {
    background: #141414 !important;
    border: 1.5px dashed rgba(196, 255, 48, 0.45) !important;
    border-radius: 20px !important;
    padding: 1.4rem !important;
}
section[data-testid="stSidebar"] section[data-testid="stFileUploaderDropzone"] {
    border-radius: 14px !important;
    padding: 0.65rem 0.7rem !important;
}
section[data-testid="stSidebar"] .sm-side-status .sm-pill {
    font-size: 0.62rem !important;
    padding: 0.14rem 0.48rem !important;
    margin: 0 !important;
    flex-shrink: 0;
}

/* Tabs */
button[data-baseweb="tab"] {
    font-weight: 600 !important;
    color: var(--ink-muted) !important;
}
button[data-baseweb="tab"][aria-selected="true"] {
    color: var(--lime) !important;
}
div[data-baseweb="tab-highlight"] {
    background-color: var(--lime) !important;
}

/* Chat bubbles */
div[data-testid="stChatMessage"] {
    background: #141414 !important;
    border: 1px solid #262626 !important;
    border-radius: 18px !important;
    padding: 0.9rem 1.05rem !important;
    margin-bottom: 0.65rem !important;
}

/* Progress bar -> acid lime fill */
div[data-testid="stProgress"] > div > div > div > div {
    background: var(--lime) !important;
}
div[data-testid="stProgress"] > div > div {
    background: #242424 !important;
    border-radius: 999px !important;
}

/* Inputs */
div[data-baseweb="select"] > div,
textarea,
input[type="text"] {
    background-color: #161616 !important;
    border-color: #2E2E2E !important;
    border-radius: 12px !important;
    color: var(--ink-light) !important;
}

/* Divider */
hr {
    border-color: #242424 !important;
}

/* Overflow-safe pills, citations, cards, and tabs */
.sm-cite, .sm-pill {
    overflow-wrap: anywhere;
    max-width: 100%;
}
.sm-kpi, .sm-flashcard {
    box-sizing: border-box;
}
div[data-baseweb="tab-list"] {
    overflow-x: auto !important;
    flex-wrap: nowrap !important;
    scrollbar-width: thin;
}
div[data-baseweb="tab-list"] button {
    white-space: nowrap !important;
}

/* --- Tablet breakpoint (<= 960px) --- */
@media (max-width: 960px) {
    .block-container {
        padding-left: 1.1rem;
        padding-right: 1.1rem;
    }
    div[data-testid="stHorizontalBlock"] {
        flex-wrap: wrap !important;
        gap: 0.85rem !important;
    }
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {
        flex: 1 1 100% !important;
        min-width: 100% !important;
        width: 100% !important;
    }
    .sm-bento-tall {
        min-height: auto;
        gap: 0.9rem;
    }
    .sm-bento-wide {
        padding: 1.5rem 1.4rem;
    }
    .sm-btn-align-spacer {
        display: none;
    }
    .sm-mascot-wrap img {
        max-height: 205px !important;
    }
}

/* --- Mobile breakpoint (<= 640px) --- */
@media (max-width: 640px) {
    .block-container {
        padding-top: 1.0rem;
        padding-left: 0.85rem;
        padding-right: 0.85rem;
        padding-bottom: 5.5rem;
    }
    .sm-bento {
        border-radius: 18px;
        padding: 1.15rem 1.1rem;
    }
    .sm-bento-tall {
        min-height: auto;
        gap: 0.9rem;
    }
    .sm-bento-wide {
        padding: 1.25rem 1.1rem;
    }
    .sm-bento-wide-copy,
    .sm-bento-wide-art {
        flex: 1 1 100%;
    }
    .sm-page-hero {
        border-radius: 18px;
        padding: 1.05rem 1.1rem;
        gap: 0.75rem;
    }
    .sm-page-hero-mascot {
        width: 100%;
        text-align: center;
    }
    .sm-page-hero-mascot img {
        width: 76px;
        height: 76px;
    }
    .sm-mascot-wrap img {
        max-height: 170px !important;
    }
    .sm-cap {
        font-size: 0.88rem;
        padding: 0.4rem 0.9rem;
    }
    .sm-cap-icon {
        padding: 0.4rem 0.65rem;
    }
    .sm-kpi {
        border-radius: 16px;
        padding: 0.9rem 1rem;
    }
    .sm-kpi-value {
        font-size: 1.65rem;
    }
    .sm-flashcard {
        border-radius: 18px;
        padding: 1.7rem 1.1rem;
        min-height: 170px;
    }
    .sm-flashcard-text {
        font-size: 1.12rem;
    }
    div.stButton > button,
    div.stFormSubmitButton > button {
        min-height: 42px !important;
        padding: 0.55rem 1rem !important;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label {
        min-height: 42px;
        display: flex;
        align-items: center;
    }
    section[data-testid="stFileUploaderDropzone"] {
        padding: 1rem !important;
    }
}
/* --- Mascot Motion & Emotion Keyframes --- */
@keyframes sm-card-float {
    0%, 100% { transform: translateY(0) rotate(0deg); }
    25% { transform: translateY(-5px) rotate(-1.5deg); }
    75% { transform: translateY(-3px) rotate(1.5deg); }
}
@keyframes sm-fab-float {
    0%, 100% { transform: translateY(0) rotate(0deg); }
    22% { transform: translateY(-6px) rotate(-4deg); }
    50% { transform: translateY(-2px) rotate(0deg); }
    78% { transform: translateY(-7px) rotate(4deg); }
}
@keyframes sm-fab-wiggle {
    0% { transform: scale(1.0) rotate(0deg); }
    20% { transform: translateY(-7px) scale(1.12) rotate(-10deg); }
    45% { transform: translateY(-9px) scale(1.14) rotate(10deg); }
    70% { transform: translateY(-6px) scale(1.11) rotate(-6deg); }
    100% { transform: translateY(-5px) scale(1.1) rotate(0deg); }
}
@keyframes sm-fab-pulse {
    0% { transform: scale(0.95); opacity: 0.65; }
    70% { transform: scale(1.42); opacity: 0; }
    100% { transform: scale(1.42); opacity: 0; }
}
@keyframes sm-dialog-wave {
    0%, 100% { transform: rotate(0deg) translateY(0); }
    25% { transform: rotate(-6deg) translateY(-3px); }
    75% { transform: rotate(6deg) translateY(-3px); }
}
.sm-dialog-mascot {
    animation: sm-dialog-wave 2.6s ease-in-out infinite;
    transform-origin: center bottom;
}

/* --- Popup AI Dialog styling --- */
div[role="dialog"],
div[data-testid="stDialog"] > div > div {
    background: #141414 !important;
    border: 1.5px solid rgba(196, 255, 48, 0.45) !important;
    border-radius: 24px !important;
    color: var(--ink-light) !important;
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.72) !important;
}
div[role="dialog"] h2,
div[role="dialog"] p,
div[role="dialog"] label {
    color: var(--ink-light) !important;
}

/* --- Floating Circle AI Mascot Button (no clipping + mood animations) --- */
div.st-key-sm_fab_btn {
    position: fixed !important;
    bottom: 24px !important;
    right: 24px !important;
    width: 72px !important;
    height: 72px !important;
    z-index: 99 !important;
    margin: 0 !important;
    overflow: visible !important;
}
div.st-key-sm_fab_btn > div {
    width: 72px !important;
    height: 72px !important;
}
/* Expanding acid-lime breathing ring behind button */
div.st-key-sm_fab_btn::before {
    content: "";
    position: absolute;
    inset: 0;
    border-radius: 50%;
    border: 2px solid var(--lime);
    pointer-events: none;
    z-index: -1;
    animation: sm-fab-pulse 3s ease-out infinite;
}
/* Friendly speech-bubble prompt popping out on hover */
div.st-key-sm_fab_btn::after {
    position: absolute;
    right: 84px;
    top: 50%;
    transform: translateY(-50%) translateX(10px) scale(0.94);
    background: var(--lime);
    color: var(--ink-dark);
    font-family: 'Space Grotesk', sans-serif;
    font-size: 0.82rem;
    font-weight: 700;
    white-space: nowrap;
    padding: 0.48rem 0.9rem;
    border-radius: 999px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.55);
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.2s ease, transform 0.22s ease;
}
div.st-key-sm_fab_btn:hover::after,
div.st-key-sm_fab_btn:has(button:focus-visible)::after {
    opacity: 1;
    transform: translateY(-50%) translateX(0) scale(1);
}
div.st-key-sm_fab_btn div.stButton > button,
div.st-key-sm_fab_btn button {
    box-sizing: border-box !important;
    width: 72px !important;
    height: 72px !important;
    min-width: 72px !important;
    min-height: 72px !important;
    padding: 9px !important;
    border-radius: 50% !important;
    border: 2.5px solid var(--lime) !important;
    background-color: #141414 !important;
    background-origin: content-box !important;
    background-clip: padding-box !important;
    background-size: contain !important;
    background-position: center center !important;
    background-repeat: no-repeat !important;
    color: transparent !important;
    font-size: 0 !important;
    box-shadow: 0 8px 26px rgba(196, 255, 48, 0.34), 0 4px 14px rgba(0, 0, 0, 0.72) !important;
    animation: sm-fab-float 3.4s ease-in-out infinite !important;
    transition: background-color 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease !important;
}
div.st-key-sm_fab_btn div.stButton > button:hover,
div.st-key-sm_fab_btn button:hover {
    background-color: #1D260F !important;
    border-color: #E0FF85 !important;
    box-shadow: 0 12px 34px rgba(196, 255, 48, 0.56), 0 6px 18px rgba(0, 0, 0, 0.75) !important;
    animation: sm-fab-wiggle 0.65s ease-out forwards !important;
    color: transparent !important;
}
div.st-key-sm_fab_btn div.stButton > button:active,
div.st-key-sm_fab_btn button:active {
    transform: scale(0.92) !important;
    animation: none !important;
}
div.st-key-sm_fab_btn div.stButton > button:focus-visible,
div.st-key-sm_fab_btn button:focus-visible {
    outline: 2px solid var(--lime) !important;
    outline-offset: 3px !important;
}
div.st-key-sm_fab_btn div.stButton > button:focus:not(:focus-visible),
div.st-key-sm_fab_btn button:focus:not(:focus-visible) {
    outline: none !important;
}
@media (max-width: 640px) {
    div.st-key-sm_fab_btn,
    div.st-key-sm_fab_btn > div {
        width: 60px !important;
        height: 60px !important;
    }
    div.st-key-sm_fab_btn {
        bottom: 16px !important;
        right: 16px !important;
    }
    div.st-key-sm_fab_btn div.stButton > button,
    div.st-key-sm_fab_btn button {
        width: 60px !important;
        height: 60px !important;
        min-width: 60px !important;
        min-height: 60px !important;
        padding: 7px !important;
    }
    div.st-key-sm_fab_btn::after {
        display: none;
    }
}
@media (prefers-reduced-motion: reduce) {
    .sm-mascot-wrap img,
    .sm-page-hero-mascot img,
    .sm-dialog-mascot,
    div.st-key-sm_fab_btn::before,
    div.st-key-sm_fab_btn div.stButton > button,
    div.st-key-sm_fab_btn button {
        animation: none !important;
    }
}
</style>
"""


# Mood map: (idle mascot PNG, contextual hover speech bubble)
FAB_MOODS = {
    "Overview": ("mascot_confident.png", "Got a doubt? Ask me!"),
    "Upload & Library": ("mascot_cheer.png", "Upload a PDF & ask!"),
    "Ask Q&A": ("mascot_think.png", "Quick doubt? Pop me open!"),
    "Learn (Summaries)": ("mascot_think.png", "Need a simpler version?"),
    "Practice (Quizzes)": ("mascot_cheer.png", "Stuck on a question?"),
    "Progress Dashboard": ("mascot_confident.png", "Let's fix weak areas!"),
    "History": ("mascot_confident.png", "Ask about past PDFs!"),
}


def inject_styles(page_name: str = "Overview") -> None:
    """Inject global obsidian + acid lime CSS and reactive mascot FAB emotions."""
    cleaned = "\n".join(line.rstrip() for line in CUSTOM_CSS.splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)

    idle_file, bubble_text = FAB_MOODS.get(page_name, ("mascot_think.png", "Got a doubt? Ask me!"))
    idle_uri = load_image_b64(idle_file)
    hover_uri = load_image_b64("mascot_cheer.png") or idle_uri
    safe_bubble = bubble_text.replace("\\", "\\\\").replace('"', '\\"')

    if idle_uri and hover_uri:
        hover_bg_rule = (
            f'div.st-key-sm_fab_btn div.stButton > button:hover, '
            f'div.st-key-sm_fab_btn button:hover {{ background-image: url("{hover_uri}") !important; }}'
            if hover_uri != idle_uri
            else ""
        )
        fab_css = (
            f'<style>'
            f'div.st-key-sm_fab_btn::after {{ content: "{safe_bubble}"; }}'
            f'div.st-key-sm_fab_btn div.stButton > button, '
            f'div.st-key-sm_fab_btn button {{ background-image: url("{idle_uri}") !important; }}'
            f'{hover_bg_rule}'
            f'</style>'
        )
    else:
        fab_css = (
            f'<style>'
            f'div.st-key-sm_fab_btn::after {{ content: "{safe_bubble}"; }}'
            f'div.st-key-sm_fab_btn div.stButton > button, '
            f'div.st-key-sm_fab_btn button {{ color: #C4FF30 !important; font-size: 1.5rem !important; }}'
            f'</style>'
        )
    st.markdown(fab_css, unsafe_allow_html=True)


@lru_cache(maxsize=8)
def load_image_b64(filename: str) -> str | None:
    """Return a cached data URI for a local asset image, or None if unavailable."""
    path = ASSETS_DIR / filename
    if not path.exists():
        return None
    try:
        data = base64.b64encode(path.read_bytes()).decode("ascii")
    except OSError:
        return None
    mime = "image/jpeg" if path.suffix.lower() in {".jpg", ".jpeg"} else "image/png"
    return f"data:{mime};base64,{data}"


def render_html(markup: str) -> None:
    """Render raw HTML safely without Markdown treating indented lines as code blocks."""
    cleaned = "\n".join(line.strip() for line in markup.splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


def render_page_hero(
    kicker: str,
    title_white: str,
    title_lime: str,
    subtitle: str,
    badge: str | None = None,
    mascot_file: str | None = None,
) -> None:
    """Render an editorial two-tone dark header banner with optional mascot."""
    badge_html = (
        f'<div style="margin-top:0.5rem;"><span class="sm-pill sm-pill-outline">'
        f"{html.escape(badge)}</span></div>"
        if badge
        else ""
    )
    mascot_uri = load_image_b64(mascot_file) if mascot_file else None
    mascot_html = (
        f'<div class="sm-page-hero-mascot"><img src="{mascot_uri}" alt="StudyMate mascot" /></div>'
        if mascot_uri
        else SVG_STAR_OUTLINE
    )
    render_html(
        f"""
        <div class="sm-page-hero">
        <div class="sm-page-hero-copy">
        <div class="sm-bento-kicker sm-bento-kicker-lime" style="margin-bottom:0.2rem;justify-content:flex-start;gap:0.45rem;">
        {SVG_SPARKLE_WHITE} {html.escape(kicker)}
        </div>
        <div class="sm-page-hero-title">
        {html.escape(title_white)} <span class="sm-lime">{html.escape(title_lime)}</span>
        </div>
        <p class="sm-page-hero-sub">{html.escape(subtitle)}</p>
        {badge_html}
        </div>
        {mascot_html}
        </div>
        """
    )


def render_phase_note(message: str) -> None:
    """Render a compact dark-olive phase status note."""
    render_html(f'<div class="sm-phase-note"><strong>STATUS //</strong> {html.escape(message)}</div>')


def render_citations(citations: list[dict]) -> None:
    """Render monospace neon-lime citation pills below grounded answers."""
    if not citations:
        return
    pills = "".join(
        f'<span class="sm-cite">[{html.escape(str(c.get("id", "?")))}] '
        f'{html.escape(str(c.get("file_name", "Unknown")))} • p.{html.escape(str(c.get("pages", "—")))}</span>'
        for c in citations
    )
    render_html(f'<div class="sm-cite-row">{pills}</div>')


def render_pill(label: str, variant: str = "dark") -> str:
    """Return safe HTML markup for a capsule badge."""
    return f'<span class="sm-pill sm-pill-{variant}">{html.escape(label)}</span>'


def render_kpi_card(label: str, value: str, highlight: bool = False) -> None:
    """Render a crisp dark or acid-lime KPI bento tile."""
    cls = "sm-kpi sm-kpi-lime" if highlight else "sm-kpi"
    render_html(
        f"""
        <div class="{cls}">
        <div class="sm-kpi-label">{html.escape(label)}</div>
        <div class="sm-kpi-value">{html.escape(value)}</div>
        </div>
        """
    )


def render_empty_state(
    kicker: str,
    title: str,
    description: str,
    mascot_file: str | None = None,
) -> None:
    """Render a clean obsidian empty-state card with zero fake/placeholder records."""
    mascot_uri = load_image_b64(mascot_file) if mascot_file else None
    mascot_html = (
        f'<div class="sm-mascot-wrap" style="margin-bottom:0.85rem;">'
        f'<img src="{mascot_uri}" style="max-height:145px;" alt="StudyMate mascot" /></div>'
        if mascot_uri
        else ""
    )
    render_html(
        f"""
        <div class="sm-bento sm-bento-grid-bg" style="text-align:center;padding:2.3rem 1.8rem;margin:0.5rem 0 1rem 0;">
        {mascot_html}
        <div class="sm-bento-kicker sm-bento-kicker-lime" style="justify-content:center;gap:0.45rem;margin-bottom:0.35rem;">
        {SVG_SPARKLE_WHITE} {html.escape(kicker)}
        </div>
        <div style="font-size:1.45rem;font-weight:700;letter-spacing:-0.03em;color:#F2FDE0;margin-bottom:0.4rem;">
        {html.escape(title)}
        </div>
        <p style="font-size:0.92rem;color:#9BA398;max-width:520px;margin:0 auto;line-height:1.5;">
        {html.escape(description)}
        </p>
        </div>
        """
    )
