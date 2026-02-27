import streamlit as st
import json
import time
import re
import requests
from final_genai_project.build_states import create_workflow, AgentState
from final_genai_project.neo4j_graphdb import KnowledgeGraph

# ──────────────────────────────────────────────────────────────
# PAGE CONFIG
# ──────────────────────────────────────────────────────────────
st.set_page_config(page_title="COURSE_STUDIO // Terminal", page_icon="⬢", layout="wide")

# ──────────────────────────────────────────────────────────────
# NEON TERMINAL THEME — Full CSS Injection
# ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:ital,wght@0,300;0,400;0,500;0,600;0,700;1,400&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

    /* ── ROOT VARIABLES ── */
    :root {
        --bg-primary: #0a0e14;
        --bg-secondary: #0d1117;
        --bg-elevated: #111820;
        --border: #1a2030;
        --border-bright: #243040;
        --text-primary: #c5cdd9;
        --text-secondary: #6b7b8d;
        --text-muted: #3d4a5c;
        --neon-green: #39d353;
        --neon-green-dim: #1a6b2a;
        --neon-cyan: #00bcd4;
        --neon-red: #f85149;
        --neon-amber: #d29922;
        --neon-purple: #bc8cff;
        --glow-green: 0 0 10px rgba(57, 211, 83, 0.3);
        --glow-cyan: 0 0 10px rgba(0, 188, 212, 0.3);
        --font-mono: 'IBM Plex Mono', 'JetBrains Mono', 'Fira Code', monospace;
    }

    /* ── GLOBAL OVERRIDES ── */
    .stApp, .main, [data-testid="stAppViewContainer"] {
        background-color: var(--bg-primary) !important;
        color: var(--text-primary) !important;
        font-family: var(--font-mono) !important;
    }

    header[data-testid="stHeader"] {
        background-color: var(--bg-primary) !important;
        border-bottom: 1px solid var(--border) !important;
    }

    /* ── SIDEBAR ── */
    section[data-testid="stSidebar"] {
        background-color: var(--bg-secondary) !important;
        border-right: 1px solid var(--border) !important;
        font-family: var(--font-mono) !important;
    }

    section[data-testid="stSidebar"] .stMarkdown p,
    section[data-testid="stSidebar"] .stMarkdown span,
    section[data-testid="stSidebar"] .stMarkdown li,
    section[data-testid="stSidebar"] h1, section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        color: var(--text-primary) !important;
        font-family: var(--font-mono) !important;
    }

    section[data-testid="stSidebar"] [data-testid="stExpander"] {
        background-color: var(--bg-elevated) !important;
        border: 1px solid var(--border) !important;
        border-radius: 6px !important;
        margin-bottom: 6px !important;
    }

    section[data-testid="stSidebar"] [data-testid="stExpander"] summary {
        color: var(--neon-cyan) !important;
        font-family: var(--font-mono) !important;
        font-size: 13px !important;
    }

    section[data-testid="stSidebar"] .stButton > button {
        background-color: transparent !important;
        color: var(--text-secondary) !important;
        border: none !important;
        border-left: 2px solid transparent !important;
        border-radius: 0 4px 4px 0 !important;
        font-family: var(--font-mono) !important;
        font-size: 12px !important;
        text-align: left !important;
        padding: 6px 10px 6px 16px !important;
        width: 100% !important;
        transition: all 0.15s ease !important;
    }

    section[data-testid="stSidebar"] .stButton > button:hover {
        color: var(--neon-green) !important;
        border-left-color: var(--neon-green) !important;
        background-color: rgba(57, 211, 83, 0.05) !important;
    }

    /* ── TEXT INPUT ── */
    .stTextInput > div > div > input {
        background-color: var(--bg-secondary) !important;
        color: var(--neon-green) !important;
        border: 1px solid var(--border) !important;
        border-radius: 6px !important;
        font-family: var(--font-mono) !important;
        font-size: 14px !important;
        caret-color: var(--neon-green) !important;
    }

    .stTextInput > div > div > input:focus {
        border-color: var(--neon-green) !important;
        box-shadow: var(--glow-green) !important;
    }

    .stTextInput > div > div > input::placeholder {
        color: var(--text-muted) !important;
    }

    .stTextInput > label {
        color: var(--text-secondary) !important;
        font-family: var(--font-mono) !important;
        font-size: 12px !important;
        letter-spacing: 1px !important;
    }

    /* ── BUTTONS ── */
    .main .stButton > button {
        background-color: var(--neon-green) !important;
        color: var(--bg-primary) !important;
        border: none !important;
        border-radius: 6px !important;
        font-family: var(--font-mono) !important;
        font-weight: 700 !important;
        font-size: 13px !important;
        letter-spacing: 1px !important;
        transition: all 0.2s ease !important;
    }

    .main .stButton > button:hover {
        box-shadow: var(--glow-green) !important;
        filter: brightness(1.1) !important;
    }

    /* ── STATUS / SPINNER ── */
    [data-testid="stStatusWidget"] {
        background-color: var(--bg-secondary) !important;
        border: 1px solid var(--border) !important;
        border-radius: 8px !important;
        font-family: var(--font-mono) !important;
    }

    [data-testid="stStatusWidget"] p {
        color: var(--text-primary) !important;
        font-family: var(--font-mono) !important;
    }

    /* ── TABS ── */
    .stTabs [data-baseweb="tab-list"] {
        background-color: transparent !important;
        border-bottom: 1px solid var(--border) !important;
        gap: 0 !important;
    }

    .stTabs [data-baseweb="tab"] {
        background-color: transparent !important;
        color: var(--text-muted) !important;
        font-family: var(--font-mono) !important;
        font-size: 12px !important;
        border-bottom: 2px solid transparent !important;
        padding: 10px 16px !important;
    }

    .stTabs [aria-selected="true"] {
        color: var(--neon-green) !important;
        border-bottom-color: var(--neon-green) !important;
        background-color: transparent !important;
    }

    .stTabs [data-baseweb="tab-highlight"] {
        background-color: var(--neon-green) !important;
    }

    .stTabs [data-baseweb="tab-border"] {
        background-color: var(--border) !important;
    }

    /* ── EXPANDERS (main area) ── */
    .main [data-testid="stExpander"] {
        background-color: var(--bg-secondary) !important;
        border: 1px solid var(--border) !important;
        border-radius: 6px !important;
    }

    .main [data-testid="stExpander"] summary {
        color: var(--neon-cyan) !important;
        font-family: var(--font-mono) !important;
    }

    /* ── MARKDOWN ── */
    .main .stMarkdown p, .main .stMarkdown li, .main .stMarkdown span {
        color: var(--text-primary) !important;
        font-family: var(--font-mono) !important;
    }

    .main .stMarkdown h1 {
        color: var(--neon-green) !important;
        font-family: var(--font-mono) !important;
        font-weight: 700 !important;
        text-shadow: var(--glow-green) !important;
    }

    .main .stMarkdown h2 {
        color: var(--neon-cyan) !important;
        font-family: var(--font-mono) !important;
    }

    .main .stMarkdown h3 {
        color: var(--neon-purple) !important;
        font-family: var(--font-mono) !important;
    }

    .main .stMarkdown code {
        background-color: var(--bg-elevated) !important;
        color: var(--neon-green) !important;
        padding: 2px 6px !important;
        border-radius: 4px !important;
    }

    /* ── ALERTS / INFO / SUCCESS / ERROR ── */
    [data-testid="stAlert"] {
        background-color: var(--bg-secondary) !important;
        border: 1px solid var(--border) !important;
        border-radius: 6px !important;
        font-family: var(--font-mono) !important;
    }

    div[data-testid="stAlert"] p {
        font-family: var(--font-mono) !important;
    }

    /* success */
    div[data-baseweb="notification"][kind="positive"],
    .element-container .stSuccess {
        border-left-color: var(--neon-green) !important;
    }

    /* error */
    .element-container .stError {
        border-left-color: var(--neon-red) !important;
    }

    /* ── RADIO BUTTONS (for quiz) ── */
    .stRadio > label {
        color: var(--text-secondary) !important;
        font-family: var(--font-mono) !important;
        font-size: 12px !important;
    }

    .stRadio [data-testid="stMarkdownContainer"] p {
        color: var(--text-primary) !important;
        font-family: var(--font-mono) !important;
        font-size: 13px !important;
    }

    /* ── PROGRESS BAR ── */
    .stProgress > div > div > div {
        background-color: var(--neon-green) !important;
        box-shadow: var(--glow-green) !important;
    }

    .stProgress > div > div {
        background-color: var(--border) !important;
    }

    /* ── METRICS ── */
    [data-testid="stMetric"] {
        background-color: var(--bg-secondary) !important;
        border: 1px solid var(--border) !important;
        border-radius: 8px !important;
        padding: 16px !important;
    }

    [data-testid="stMetricValue"] {
        color: var(--neon-green) !important;
        font-family: var(--font-mono) !important;
    }

    [data-testid="stMetricLabel"] {
        color: var(--text-secondary) !important;
        font-family: var(--font-mono) !important;
    }

    /* ── DIVIDER ── */
    hr {
        border-color: var(--border) !important;
    }

    /* ── SCROLLBAR ── */
    ::-webkit-scrollbar { width: 6px; height: 6px; }
    ::-webkit-scrollbar-track { background: var(--bg-primary); }
    ::-webkit-scrollbar-thumb { background: var(--border-bright); border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: var(--text-muted); }

    /* ── CUSTOM CLASSES ── */
    .terminal-header {
        font-family: var(--font-mono);
        font-size: 11px;
        letter-spacing: 2px;
        color: var(--text-muted);
        text-transform: uppercase;
        margin-bottom: 4px;
    }

    .neon-badge {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 4px;
        font-family: var(--font-mono);
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 1px;
    }

    .badge-green {
        background: rgba(57, 211, 83, 0.12);
        color: #39d353;
        border: 1px solid rgba(57, 211, 83, 0.25);
    }

    .badge-cyan {
        background: rgba(0, 188, 212, 0.12);
        color: #00bcd4;
        border: 1px solid rgba(0, 188, 212, 0.25);
    }

    .badge-amber {
        background: rgba(210, 153, 34, 0.12);
        color: #d29922;
        border: 1px solid rgba(210, 153, 34, 0.25);
    }

    .badge-red {
        background: rgba(248, 81, 73, 0.12);
        color: #f85149;
        border: 1px solid rgba(248, 81, 73, 0.25);
    }

    .badge-purple {
        background: rgba(188, 140, 255, 0.12);
        color: #bc8cff;
        border: 1px solid rgba(188, 140, 255, 0.25);
    }

    .agent-line {
        font-family: var(--font-mono);
        font-size: 12px;
        padding: 6px 0;
        display: flex;
        align-items: center;
        gap: 8px;
    }

    .agent-dot {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        display: inline-block;
    }

    .dot-idle { background: var(--text-muted); }
    .dot-running { background: var(--neon-amber); box-shadow: 0 0 6px rgba(210,153,34,0.5); }
    .dot-done { background: var(--neon-green); box-shadow: 0 0 6px rgba(57,211,83,0.5); }
    .dot-error { background: var(--neon-red); box-shadow: 0 0 6px rgba(248,81,73,0.5); }

    .module-header {
        background: var(--bg-elevated);
        border: 1px solid var(--border);
        border-radius: 6px;
        padding: 10px 14px;
        margin-bottom: 6px;
        font-family: var(--font-mono);
        font-size: 13px;
        font-weight: 600;
        color: var(--neon-cyan);
        display: flex;
        align-items: center;
        gap: 8px;
    }

    .tree-prefix {
        color: var(--text-muted);
        font-size: 12px;
        user-select: none;
    }

    .quiz-option {
        background: var(--bg-secondary);
        border: 1px solid var(--border);
        border-radius: 6px;
        padding: 12px 16px;
        margin-bottom: 6px;
        cursor: pointer;
        font-family: var(--font-mono);
        font-size: 13px;
        color: var(--text-primary);
        transition: all 0.15s ease;
    }

    .quiz-option:hover {
        border-color: var(--neon-cyan);
        background: rgba(0, 188, 212, 0.04);
    }

    .quiz-correct {
        border-color: var(--neon-green) !important;
        background: rgba(57, 211, 83, 0.06) !important;
        color: var(--neon-green) !important;
    }

    .quiz-wrong {
        border-color: var(--neon-red) !important;
        background: rgba(248, 81, 73, 0.06) !important;
        color: var(--neon-red) !important;
    }

    .content-card {
        background: var(--bg-secondary);
        border: 1px solid var(--border);
        border-radius: 8px;
        padding: 24px;
        margin-bottom: 16px;
    }

    .progress-card {
        background: var(--bg-secondary);
        border: 1px solid var(--border);
        border-radius: 8px;
        padding: 16px 20px;
    }

    .hero-ascii {
        font-family: var(--font-mono);
        font-size: 10px;
        line-height: 1.4;
        color: var(--neon-green);
        opacity: 0.5;
        text-align: center;
        white-space: pre;
    }

    /* Hide default streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stDeployButton {display: none;}
</style>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────
# SESSION STATE INIT
# ──────────────────────────────────────────────────────────────
if "selected_course" not in st.session_state:
    st.session_state.selected_course = None
if "selected_module" not in st.session_state:
    st.session_state.selected_module = None
if "selected_lesson" not in st.session_state:
    st.session_state.selected_lesson = None
if "workspace_courses" not in st.session_state:
    st.session_state.workspace_courses = []
if "quiz_scores" not in st.session_state:
    st.session_state.quiz_scores = {}  # { "lesson_title": {"score": X, "total": Y} }
if "quiz_answers" not in st.session_state:
    st.session_state.quiz_answers = {}  # { "lesson_title::q_idx": selected_option }
if "quiz_submitted" not in st.session_state:
    st.session_state.quiz_submitted = {}  # { "lesson_title": True/False }
if "completed_lessons" not in st.session_state:
    st.session_state.completed_lessons = set()
if "agent_status" not in st.session_state:
    st.session_state.agent_status = {"deconstructor": "idle", "librarian": "idle", "professor": "idle"}


# ──────────────────────────────────────────────────────────────
# HELPER: Parse quiz from generated markdown content
# ──────────────────────────────────────────────────────────────
def parse_quiz(generated_content: str):
    """
    Extract quiz questions from the Professor's markdown output.
    Handles the strict format:
        1. Question?
        A) Option ...
        B) Option ...
        C) Option ...
        D) Option ...
        Correct answer: B
    Also tolerates common LLM variations (bold, dashes, periods, extra whitespace).
    Returns list of dicts: [{question, options: [str], correct_index: int}, ...]
    """
    if not generated_content:
        return []

    # ── Isolate the ### Quiz section ──
    quiz_parts = re.split(r'###\s*Quiz', generated_content, flags=re.IGNORECASE)
    if len(quiz_parts) < 2:
        return []
    quiz_section = quiz_parts[1]

    questions = []

    # ── Split into per-question blocks using lookahead on "N." or "N)" ──
    q_blocks = re.split(r'\n(?=\s*\d+[\.\)]\s)', quiz_section)
    q_blocks = [b.strip() for b in q_blocks if b.strip()]

    for block in q_blocks:
        lines = block.strip().split('\n')
        if not lines:
            continue

        # Extract question text — strip leading "1. " / "2) " etc.
        question_text = re.sub(r'^\s*\d+[\.\)]\s*', '', lines[0]).strip()
        # Also strip bold markers like **...**
        question_text = question_text.strip('*').strip()
        if not question_text:
            continue

        options = []
        correct_idx = 0

        for line in lines[1:]:
            line = line.strip()
            if not line:
                continue
            # Match: "A) ...", "A. ...", "a) ...", "- A) ...", "**A)** ...", "A: ..."
            # Now supports A through E (5 options)
            opt_match = re.match(
                r'^[-\s]*\**([A-Ea-e])[\.\)\]\:]\**\s*(.*)', line
            )
            if opt_match:
                opt_text = opt_match.group(2).strip().strip('*').strip()
                if opt_text:
                    options.append(opt_text)

        # ── Find correct answer ──
        # Patterns: "Correct answer: A", "Correct: B", "Answer: C", "**Correct answer: E**"
        correct_match = re.search(
            r'(?:correct(?:\s+answer)?|answer)\s*[:\-]\s*\**\s*([A-Ea-e])',
            block, re.IGNORECASE
        )
        if correct_match:
            letter = correct_match.group(1).upper()
            idx = ord(letter) - ord('A')
            if 0 <= idx < len(options):
                correct_idx = idx

        # Only accept questions with at least 2 options
        if question_text and len(options) >= 2:
            questions.append({
                "question": question_text,
                "options": options,
                "correct_index": correct_idx,
            })

    return questions[:5]


# ──────────────────────────────────────────────────────────────
# HELPER: Calculate course progress
# ──────────────────────────────────────────────────────────────
def get_course_progress(course_topic, db):
    """
    Returns (completed, total) lesson counts for a course.
    A lesson counts as completed if it appears in completed_lessons
    (which happens on quiz submission or manual mark).
    """
    lessons = db.get_all_lessons(course_topic)
    total = len(lessons)
    completed = sum(
        1 for l in lessons
        if l["title"] in st.session_state.completed_lessons
    )
    return completed, total


def get_course_quiz_stats(course_topic, db):
    """Returns aggregate quiz stats: (total_score, total_questions, quizzes_taken)."""
    lessons = db.get_all_lessons(course_topic)
    total_score = 0
    total_questions = 0
    quizzes_taken = 0
    for l in lessons:
        score_data = st.session_state.quiz_scores.get(l["title"])
        if score_data:
            total_score += score_data["score"]
            total_questions += score_data["total"]
            quizzes_taken += 1
    return total_score, total_questions, quizzes_taken


# ──────────────────────────────────────────────────────────────
# SIDEBAR — COURSE LIBRARY
# ──────────────────────────────────────────────────────────────
db = KnowledgeGraph()

try:
    st.sidebar.markdown("""
    <div style="display:flex; align-items:center; gap:10px; margin-bottom:6px; padding: 4px 0;">
        <div style="width:10px; height:10px; border-radius:50%; background:#39d353; box-shadow: 0 0 8px #39d353;"></div>
        <span style="font-family: 'IBM Plex Mono', monospace; font-size:14px; font-weight:600; color:#39d353; letter-spacing:1px;">COURSE_STUDIO</span>
        <span style="font-family: 'IBM Plex Mono', monospace; font-size:10px; color:#3d4a5c; margin-left:auto;">v2.0</span>
    </div>
    """, unsafe_allow_html=True)

    st.sidebar.markdown("""
    <div style="height:1px; background:#1a2030; margin: 8px 0 16px 0;"></div>
    """, unsafe_allow_html=True)

    # Course list
    workspace_courses = [c.strip() for c in st.session_state.workspace_courses]
    db_courses = [c.strip() for c in db.get_all_courses()]
    courses = sorted(set(db_courses + workspace_courses))

    if not courses:
        st.sidebar.markdown("""
        <div style="font-family: 'IBM Plex Mono', monospace; font-size:12px; color:#3d4a5c; 
                    padding:16px; text-align:center; border:1px dashed #1a2030; border-radius:6px;">
            // no courses found<br/>
            <span style="color:#6b7b8d;">$ generate a course to begin</span>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.sidebar.markdown(f"""
        <div class="terminal-header" style="padding-left:4px; margin-bottom:12px;">
            // {len(courses)} course{'s' if len(courses)!=1 else ''} in library
        </div>
        """, unsafe_allow_html=True)

        for course_topic in courses:
            # Progress bar for each course
            completed, total = get_course_progress(course_topic, db)
            pct = int((completed / total) * 100) if total > 0 else 0

            with st.sidebar.expander(f"📂 {course_topic}", expanded=(st.session_state.get("selected_course") == course_topic)):
                # Progress indicator
                st.markdown(f"""
                <div style="display:flex; justify-content:space-between; font-size:10px; color:#6b7b8d; margin-bottom:4px; font-family: 'IBM Plex Mono', monospace;">
                    <span>progress</span>
                    <span style="color:{'#39d353' if pct == 100 else '#d29922'}">{completed}/{total} lessons [{pct}%]</span>
                </div>
                <div style="background:#1a2030; border-radius:3px; height:3px; margin-bottom:12px; overflow:hidden;">
                    <div style="background:{'#39d353' if pct==100 else '#d29922'}; height:100%; width:{pct}%; border-radius:3px; 
                                box-shadow: 0 0 4px {'#39d353' if pct==100 else '#d29922'};"></div>
                </div>
                """, unsafe_allow_html=True)

                structure = db.get_course_structure(course_topic)
                for mi, (module_title, lessons) in enumerate(structure.items()):
                    st.markdown(f"""
                    <div style="font-size:12px; color:#00bcd4; padding:4px 0 2px 0; font-family: 'IBM Plex Mono', monospace; 
                                display:flex; align-items:center; gap:6px;">
                        <span style="color:#3d4a5c;">├──</span> {module_title}
                    </div>
                    """, unsafe_allow_html=True)

                    for li, lesson in enumerate(lessons):
                        is_completed = lesson["title"] in st.session_state.completed_lessons
                        prefix = "└──" if li == len(lessons) - 1 else "├──"
                        status_icon = "✓" if is_completed else "○"
                        status_color = "#39d353" if is_completed else "#3d4a5c"

                        key = f"btn::{course_topic}::{module_title}::{lesson['title']}"
                        if st.button(f"{prefix} {status_icon} {lesson['title']}", key=key, help=lesson.get("description", "")):
                            st.session_state.selected_course = course_topic
                            st.session_state.selected_module = module_title
                            st.session_state.selected_lesson = lesson["title"]
                            st.rerun()

    # ──────────────────────────────────────────────────────────────
    # MAIN AREA
    # ──────────────────────────────────────────────────────────────

    # ── HERO / INPUT SECTION ──
    topic = ""
    input_val = ""

    st.markdown("""
    <div style="text-align:center; padding: 40px 0 20px 0;">
        <h1 style="font-family: 'IBM Plex Mono', monospace; font-size: 26px; color: #c5cdd9; font-weight: 600; letter-spacing: 2px; margin: 0;">
            <span style="color: #39d353;">></span> AI COURSE ARCHITECT<span style="color: #39d353; animation: blink 1s step-end infinite;">_</span>
        </h1>
        <p style="font-family: 'IBM Plex Mono', monospace; font-size: 12px; color: #6b7b8d; letter-spacing: 1px; margin-top: 8px;">
            // MULTI-AGENT LEARNING SYSTEM
        </p>
    </div>
    <style>
        @keyframes blink { 50% { opacity: 0; } }
    </style>
    """, unsafe_allow_html=True)

    col_left, col_mid, col_right = st.columns([1, 3, 1])
    with col_mid:
        input_val = st.text_input(
            "$ enter_topic --generate",
            placeholder="reinforcement_learning",
            label_visibility="visible",
        )

        if st.button("▶ RUN", use_container_width=True):
            if input_val:
                # Keep the text log but remove the visual pipeline dots
                agent_log = st.empty()

                with st.status("⚡ Compiling course...", expanded=True) as status:
                    app = create_workflow()
                    initial_state = AgentState(
                        input=input_val,
                        topic=topic,
                        current_phase="started",
                        messages=[],
                        errors=[],
                        course_structure_json="",
                        current_lesson_index=0,
                        total_lessons=0,
                        lessons=[],
                        is_cached=False,
                    )

                    output = None
                    for event in app.stream(initial_state):
                        if "Deconstructor" in event:
                            agent_log.markdown("""
                            <div style="font-family: 'IBM Plex Mono', monospace; font-size:12px; color:#6b7b8d; padding:4px 0;">
                                → Deconstructor finished. Librarian gathering sources...
                            </div>
                            """, unsafe_allow_html=True)
                        elif "Librarian" in event:
                            agent_log.markdown("""
                            <div style="font-family: 'IBM Plex Mono', monospace; font-size:12px; color:#6b7b8d; padding:4px 0;">
                                → Librarian finished. Professor generating content...
                            </div>
                            """, unsafe_allow_html=True)
                        elif "Professor" in event:
                            output = event["Professor"]
                            agent_log.markdown("""
                            <div style="font-family: 'IBM Plex Mono', monospace; font-size:12px; color:#39d353; padding:4px 0;">
                                → All agents completed. Course ready. ✓
                            </div>
                            """, unsafe_allow_html=True)

                    if output:
                        topic = output.get("topic")

                    status.update(label="✓ Compilation complete", state="complete", expanded=False)

                if output and output.get("errors"):
                    # Log errors to console but don't show in UI
                    for e in output["errors"]:
                        print(f"[Pipeline Error] {e}")
                
                # Always show success and proceed
                if output:
                    st.markdown(f"""
                    <div class="content-card" style="border-color: rgba(57,211,83,0.3);">
                        <span class="neon-badge badge-green">SUCCESS</span>
                        <span style="font-family: 'IBM Plex Mono', monospace; font-size:13px; color:#c5cdd9; margin-left:10px;">
                            Course "{topic}" compiled and stored.
                        </span>
                    </div>
                    """, unsafe_allow_html=True)

                    if topic:
                        norm_topic = topic.strip()
                        existing = [c.strip() for c in st.session_state.workspace_courses]
                        if norm_topic and norm_topic not in existing:
                            st.session_state.workspace_courses.append(norm_topic)

                    st.session_state.selected_course = topic
                    st.session_state.selected_module = None
                    st.session_state.selected_lesson = None
                    
                    # ── Added st.rerun() here to instantly update the sidebar ──
                    st.rerun()
            else:
                st.markdown("""
                <div style="font-family: 'IBM Plex Mono', monospace; font-size:12px; color:#f85149;">
                    ✗ Error: no topic provided. Usage: $ enter_topic &lt;your_topic&gt; --generate
                </div>
                """, unsafe_allow_html=True)


    st.markdown("""<div style="height:1px; background:#1a2030; margin:24px 0;"></div>""", unsafe_allow_html=True)

    # ──────────────────────────────────────────────────────────────
    # LESSON VIEW
    # ──────────────────────────────────────────────────────────────
    if st.session_state.selected_lesson:
        sel_course = st.session_state.selected_course
        sel_module = st.session_state.selected_module
        sel_lesson = st.session_state.selected_lesson

        # ── PERSISTENT COURSE HEADER + PROGRESS (always visible) ──
        all_course_lessons = db.get_all_lessons(sel_course)
        completed_count = sum(1 for l in all_course_lessons if l["title"] in st.session_state.completed_lessons)
        total_count = len(all_course_lessons)
        progress_pct = int((completed_count / total_count) * 100) if total_count > 0 else 0

        st.markdown(f"""
        <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:8px;">
            <div style="display:flex; align-items:center; gap:10px;">
                <span class="neon-badge badge-green">COURSE</span>
                <span style="font-family:'IBM Plex Mono',monospace; font-size:16px; font-weight:700; color:#39d353; text-shadow: 0 0 10px rgba(57,211,83,0.3);">
                    {sel_course}
                </span>
            </div>
            <div style="font-family:'IBM Plex Mono',monospace; font-size:12px; color:{'#39d353' if progress_pct==100 else '#d29922'};">
                {completed_count}/{total_count} lessons [{progress_pct}%]
            </div>
        </div>
        <div style="background:#1a2030; border-radius:3px; height:4px; margin-bottom:20px; overflow:hidden;">
            <div style="background:{'#39d353' if progress_pct==100 else '#d29922'}; height:100%; width:{progress_pct}%; border-radius:3px; 
                        box-shadow: 0 0 6px {'#39d353' if progress_pct==100 else '#d29922'}; transition: width 0.3s ease;"></div>
        </div>
        """, unsafe_allow_html=True)

        # Breadcrumb
        st.markdown(f"""
        <div style="font-family: 'IBM Plex Mono', monospace; font-size:11px; color:#3d4a5c; margin-bottom:16px; display:flex; align-items:center; gap:6px;">
            <span style="color:#6b7b8d;">{sel_course}</span>
            <span>/</span>
            <span style="color:#00bcd4;">{sel_module}</span>
            <span>/</span>
            <span style="color:#39d353;">{sel_lesson}</span>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div style="margin-bottom:4px;">
            <span class="neon-badge badge-cyan">LESSON</span>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"# {sel_lesson}")

        try:
            structure = db.get_course_structure(sel_course)
            lesson_found = None
            for m_title, lessons_list in structure.items():
                if m_title == sel_module:
                    for l in lessons_list:
                        if l["title"] == sel_lesson:
                            lesson_found = l
                            break

            if lesson_found:
                # TABS: content / quiz / raw research
                tab_content, tab_quiz = st.tabs(["📖 Explanation", "✏️ Quiz"])

                with tab_content:
                    if lesson_found.get("generated_content"):
                        # Extract only the explanation part (before quiz)
                        content = lesson_found["generated_content"]
                        explanation = content.split("### Quiz")[0] if "### Quiz" in content else content

                        st.markdown(f"""<div class="content-card">""", unsafe_allow_html=True)
                        st.markdown(explanation)
                        st.markdown("""</div>""", unsafe_allow_html=True)
                    else:
                        st.markdown("""
                        <div style="font-family: 'IBM Plex Mono', monospace; font-size:12px; color:#d29922;">
                            ⏳ Content pending generation...
                        </div>
                        """, unsafe_allow_html=True)

                with tab_quiz:
                    if lesson_found.get("generated_content"):
                        questions = parse_quiz(lesson_found["generated_content"])

                        if questions:
                            quiz_key = sel_lesson
                            is_submitted = st.session_state.quiz_submitted.get(quiz_key, False)

                            st.markdown(f"""
                            <div class="terminal-header">// {len(questions)} questions</div>
                            """, unsafe_allow_html=True)

                            for qi, q in enumerate(questions):
                                ans_key = f"{quiz_key}::q{qi}"

                                st.markdown(f"""
                                <div style="font-family: 'IBM Plex Mono', monospace; font-size:13px; color:#c5cdd9; 
                                            padding:12px 0 8px 0; font-weight:600;">
                                    <span style="color:#00bcd4;">[{qi+1}]</span> {q['question']}
                                </div>
                                """, unsafe_allow_html=True)

                                # Options as radio
                                options_labeled = [f"{chr(65+oi)}. {opt}" for oi, opt in enumerate(q["options"])]

                                if not is_submitted:
                                    selected = st.radio(
                                        f"Select answer for Q{qi+1}",
                                        options_labeled,
                                        key=f"radio_{ans_key}",
                                        label_visibility="collapsed",
                                    )
                                    st.session_state.quiz_answers[ans_key] = options_labeled.index(selected) if selected else 0
                                else:
                                    # Show results
                                    user_answer = st.session_state.quiz_answers.get(ans_key, 0)
                                    correct = q["correct_index"]

                                    for oi, opt in enumerate(options_labeled):
                                        if oi == correct:
                                            st.markdown(f"""
                                            <div class="quiz-option quiz-correct">✓ {opt}</div>
                                            """, unsafe_allow_html=True)
                                        elif oi == user_answer and user_answer != correct:
                                            st.markdown(f"""
                                            <div class="quiz-option quiz-wrong">✗ {opt}</div>
                                            """, unsafe_allow_html=True)
                                        else:
                                            st.markdown(f"""
                                            <div class="quiz-option">{opt}</div>
                                            """, unsafe_allow_html=True)

                            # Submit / Score
                            if not is_submitted:
                                if st.button("⚡ SUBMIT ANSWERS", key=f"submit_{quiz_key}", use_container_width=True):
                                    score = 0
                                    for qi, q in enumerate(questions):
                                        ans_key = f"{quiz_key}::q{qi}"
                                        user_ans = st.session_state.quiz_answers.get(ans_key, 0)
                                        if user_ans == q["correct_index"]:
                                            score += 1

                                    st.session_state.quiz_scores[quiz_key] = {
                                        "score": score, "total": len(questions)
                                    }
                                    st.session_state.quiz_submitted[quiz_key] = True
                                    # Auto-complete lesson on quiz submit
                                    st.session_state.completed_lessons.add(sel_lesson)
                                    st.rerun()
                            else:
                                score_data = st.session_state.quiz_scores.get(quiz_key, {})
                                score = score_data.get("score", 0)
                                total = score_data.get("total", 0)
                                pct = int((score / total) * 100) if total > 0 else 0

                                color = "#39d353" if pct >= 80 else "#d29922" if pct >= 50 else "#f85149"

                                st.markdown(f"""
                                <div class="content-card" style="text-align:center; border-color:{color}40; margin-top:16px;">
                                    <div style="font-size:36px; font-weight:700; color:{color}; font-family: 'IBM Plex Mono', monospace;
                                                text-shadow: 0 0 10px {color}40;">
                                        {score}/{total}
                                    </div>
                                    <div style="font-size:12px; color:#6b7b8d; margin-top:4px; font-family: 'IBM Plex Mono', monospace;">
                                        {"EXCELLENT" if pct >= 80 else "GOOD EFFORT" if pct >= 50 else "NEEDS REVIEW"} — {pct}%
                                    </div>
                                </div>
                                """, unsafe_allow_html=True)

                                # Retake
                                if st.button("↻ RETAKE QUIZ", key=f"retake_{quiz_key}"):
                                    st.session_state.quiz_submitted[quiz_key] = False
                                    for qi in range(len(questions)):
                                        ans_key = f"{quiz_key}::q{qi}"
                                        if ans_key in st.session_state.quiz_answers:
                                            del st.session_state.quiz_answers[ans_key]
                                    st.rerun()
                        else:
                            st.markdown("""
                            <div style="font-family: 'IBM Plex Mono', monospace; font-size:12px; color:#6b7b8d;">
                                // no quiz questions could be parsed from the generated content
                            </div>
                            """, unsafe_allow_html=True)
                    else:
                        st.markdown("""
                        <div style="font-family: 'IBM Plex Mono', monospace; font-size:12px; color:#d29922;">
                            ⏳ Quiz pending content generation...
                        </div>
                        """, unsafe_allow_html=True)

                # ── MARK AS DONE BUTTON (outside tabs, always visible at bottom) ──
                st.markdown("""<div style="height:1px; background:#1a2030; margin:24px 0;"></div>""", unsafe_allow_html=True)

                quiz_score = st.session_state.quiz_scores.get(sel_lesson)
                is_done = sel_lesson in st.session_state.completed_lessons

                if is_done:
                    # Show completion status with quiz score if available
                    score_text = ""
                    if quiz_score:
                        s = quiz_score["score"]
                        t = quiz_score["total"]
                        score_text = f" — Quiz: {s}/{t}"
                    st.markdown(f"""
                    <div class="content-card" style="border-color: rgba(57,211,83,0.3); text-align:center;">
                        <span style="font-family:'IBM Plex Mono',monospace; font-size:14px; color:#39d353; font-weight:600;">
                            ✓ LESSON COMPLETED{score_text}
                        </span>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.button("✓ MARK LESSON AS COMPLETED", key=f"complete_main_{sel_lesson}", use_container_width=True,
                              on_click=lambda l=sel_lesson: st.session_state.completed_lessons.add(l))

            else:
                st.markdown("""
                <div style="font-family: 'IBM Plex Mono', monospace; font-size:12px; color:#f85149;">
                    ✗ Error: lesson not found in database
                </div>
                """, unsafe_allow_html=True)
        except Exception as e:
            print(f"[UI Error] Lesson view: {str(e)}")

    # ──────────────────────────────────────────────────────────────
    # COURSE OVERVIEW (when course is selected but no lesson)
    # ──────────────────────────────────────────────────────────────
    elif st.session_state.selected_course and not st.session_state.selected_lesson:
        sel_course = st.session_state.selected_course

        st.markdown(f"""
        <div style="margin-bottom:4px;">
            <span class="neon-badge badge-green">COURSE</span>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"# {sel_course}")

        try:
            structure = db.get_course_structure(sel_course)
            if not structure:
                st.markdown("""
                <div style="font-family: 'IBM Plex Mono', monospace; font-size:12px; color:#6b7b8d;">
                    // no structure found. generate the course above.
                </div>
                """, unsafe_allow_html=True)
            else:
                # Overall progress
                all_lessons = db.get_all_lessons(sel_course)
                completed = sum(1 for l in all_lessons if l["title"] in st.session_state.completed_lessons)
                total = len(all_lessons)
                pct = int((completed / total) * 100) if total > 0 else 0

                # Quiz stats
                q_score, q_total, q_taken = get_course_quiz_stats(sel_course, db)
                q_pct = int((q_score / q_total) * 100) if q_total > 0 else 0

                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Modules", len(structure))
                with col2:
                    st.metric("Lessons", total)
                with col3:
                    st.metric("Progress", f"{pct}%")
                with col4:
                    st.metric("Quiz Avg", f"{q_pct}%" if q_taken > 0 else "—")

                st.progress(pct / 100)

                st.markdown("""<div style="height:16px;"></div>""", unsafe_allow_html=True)

                for module_title, lessons_list in structure.items():
                    st.markdown(f"""
                    <div class="module-header">
                        <span style="color:#3d4a5c;">├──</span>
                        {module_title}
                    </div>
                    """, unsafe_allow_html=True)

                    for lesson in lessons_list:
                        is_done = lesson["title"] in st.session_state.completed_lessons
                        quiz_score = st.session_state.quiz_scores.get(lesson["title"])
                        score_label = ""
                        if quiz_score:
                            s = quiz_score['score']
                            t = quiz_score['total']
                            score_label = f" [{s}/{t}]"

                        with st.expander(f"{'✓' if is_done else '○'} {lesson['title']}{score_label} — {lesson.get('description', '')}"):
                            tab1 = st.tabs(["📖 Explanation"])[0]
                            with tab1:
                                if lesson.get("generated_content"):
                                    content = lesson["generated_content"]
                                    explanation = content.split("### Quiz")[0] if "### Quiz" in content else content
                                    st.markdown(explanation)
                                else:
                                    st.markdown("""<span style="color:#d29922;">⏳ Pending...</span>""", unsafe_allow_html=True)

                            # Show quiz score or prompt to take quiz
                            if quiz_score:
                                s = quiz_score['score']
                                t = quiz_score['total']
                                pct_q = int((s / t) * 100) if t > 0 else 0
                                color = "#39d353" if pct_q >= 80 else "#d29922" if pct_q >= 50 else "#f85149"
                                st.markdown(f"""
                                <div style="font-family: 'IBM Plex Mono', monospace; font-size:11px; color:{color}; padding:4px 0;">
                                    Quiz score: {s}/{t} ({pct_q}%) {"✓ PASSED" if pct_q >= 50 else "✗ NEEDS REVIEW"}
                                </div>
                                """, unsafe_allow_html=True)
                            elif lesson.get("generated_content"):
                                st.markdown(f"""
                                <div style="font-family: 'IBM Plex Mono', monospace; font-size:11px; color:#6b7b8d; padding:4px 0;">
                                    ▸ Select this lesson from the sidebar to take the interactive quiz
                                </div>
                                """, unsafe_allow_html=True)
        except Exception as e:
            print(f"[UI Error] Course overview: {str(e)}")

    elif topic and not st.session_state.selected_course:
        # Fallback: show the just-generated course
        st.session_state.selected_course = topic
        st.rerun()

finally:
    db.close()
