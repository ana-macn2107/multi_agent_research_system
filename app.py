import streamlit as st
from src.agents.agents import build_search_agent, build_reader_agent, writer_chain, critic_chain

st.set_page_config(
    page_title="Multi-Agent Research System",
    page_icon="🤖",
    layout="wide",
)

# --- Robotic / cyber theme via custom CSS ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Inter:wght@400;600&display=swap');

:root {
    --bg-primary: #0a0e17;
    --bg-card: #111827;
    --bg-card-hover: #1a2332;
    --accent-cyan: #00e5ff;
    --accent-green: #39ff14;
    --accent-orange: #ff9100;
    --accent-red: #ff1744;
    --text-primary: #e0e6ed;
    --text-muted: #7b8a9e;
    --border: #1e2d3d;
}

.stApp {
    background-color: var(--bg-primary);
    color: var(--text-primary);
}

/* Header area */
.app-header {
    text-align: center;
    padding: 2rem 0 1rem;
}
.app-header h1 {
    font-family: 'Share Tech Mono', monospace;
    color: var(--accent-cyan);
    font-size: 2.4rem;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    margin-bottom: 0.25rem;
    text-shadow: 0 0 20px rgba(0, 229, 255, 0.3);
}
.app-header p {
    color: var(--text-muted);
    font-family: 'Inter', sans-serif;
    font-size: 0.95rem;
}

/* Pipeline step cards */
.step-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 1.25rem 1.5rem;
    margin-bottom: 0.75rem;
    transition: border-color 0.3s;
}
.step-card.active {
    border-color: var(--accent-cyan);
    box-shadow: 0 0 12px rgba(0, 229, 255, 0.15);
}
.step-card.done {
    border-color: var(--accent-green);
}
.step-card.error {
    border-color: var(--accent-red);
}

.step-label {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.8rem;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-bottom: 0.3rem;
}
.step-label.active { color: var(--accent-cyan); }
.step-label.done   { color: var(--accent-green); }
.step-label.idle   { color: var(--text-muted); }

.step-title {
    font-family: 'Inter', sans-serif;
    font-weight: 600;
    font-size: 1.05rem;
    color: var(--text-primary);
}

/* Progress bar */
.progress-track {
    width: 100%;
    height: 6px;
    background: var(--border);
    border-radius: 3px;
    margin: 1.5rem 0;
    overflow: hidden;
}
.progress-fill {
    height: 100%;
    border-radius: 3px;
    background: linear-gradient(90deg, var(--accent-cyan), var(--accent-green));
    transition: width 0.6s ease;
}

/* Result sections inside expanders */
div[data-testid="stExpander"] {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 8px;
}

/* Text input */
div[data-testid="stTextInput"] input {
    background: var(--bg-card) !important;
    color: var(--text-primary) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    font-family: 'Inter', sans-serif !important;
    padding: 0.75rem 1rem !important;
}
div[data-testid="stTextInput"] input:focus {
    border-color: var(--accent-cyan) !important;
    box-shadow: 0 0 8px rgba(0, 229, 255, 0.2) !important;
}
div[data-testid="stTextInput"] input::placeholder {
    color: var(--text-muted) !important;
}

/* Button styling */
.stButton > button {
    font-family: 'Share Tech Mono', monospace !important;
    text-transform: uppercase !important;
    letter-spacing: 0.1em !important;
    background: linear-gradient(135deg, #00e5ff22, #39ff1422) !important;
    border: 1px solid var(--accent-cyan) !important;
    color: var(--accent-cyan) !important;
    transition: all 0.3s !important;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #00e5ff44, #39ff1444) !important;
    box-shadow: 0 0 16px rgba(0, 229, 255, 0.3) !important;
    color: #ffffff !important;
}
.stButton > button:disabled {
    background: var(--bg-card) !important;
    border-color: var(--border) !important;
    color: var(--text-muted) !important;
    opacity: 0.6 !important;
}

/* Hide Streamlit header/footer chrome */
header[data-testid="stHeader"] {
    background: var(--bg-primary) !important;
}
div[data-testid="stDecoration"] {
    display: none !important;
}
</style>
""", unsafe_allow_html=True)

# --- Header ---
st.markdown("""
<div class="app-header">
    <h1>// Multi-Agent Research System</h1>
    <p>Enter a topic. The agents will search, read, write, and critique a report.</p>
</div>
""", unsafe_allow_html=True)

STEPS = [
    {"key": "search",  "icon": "🔍", "agent": "Search Agent",  "desc": "Finding sources across the web"},
    {"key": "reader",  "icon": "📖", "agent": "Reader Agent",  "desc": "Scraping the most relevant source"},
    {"key": "writer",  "icon": "✍️", "agent": "Writer Chain",  "desc": "Drafting the research report"},
    {"key": "critic",  "icon": "🧐", "agent": "Critic Chain",  "desc": "Reviewing and scoring the report"},
]

# --- Input ---
topic = st.text_input(
    "Research topic",
    placeholder="e.g. The impact of AI on the job market in 2026",
    label_visibility="collapsed",
)

col_l, col_c, col_r = st.columns([1, 1, 1])
with col_c:
    run_clicked = st.button("▶  Launch Pipeline", use_container_width=True, disabled=not topic)


def render_progress(current_step: int, total: int):
    pct = int((current_step / total) * 100)
    st.markdown(f"""
    <div class="progress-track">
        <div class="progress-fill" style="width:{pct}%"></div>
    </div>
    """, unsafe_allow_html=True)


def render_step_cards(current_step: int):
    cols = st.columns(len(STEPS))
    for i, (col, step) in enumerate(zip(cols, STEPS)):
        if i < current_step:
            state_cls, label_cls, label_text = "done", "done", "complete"
        elif i == current_step:
            state_cls, label_cls, label_text = "active", "active", "running"
        else:
            state_cls, label_cls, label_text = "", "idle", "pending"
        with col:
            st.markdown(f"""
            <div class="step-card {state_cls}">
                <div class="step-label {label_cls}">{label_text}</div>
                <div class="step-title">{step['icon']} {step['agent']}</div>
            </div>
            """, unsafe_allow_html=True)


# --- Pipeline execution ---
if run_clicked:
    state = {}
    progress_slot = st.empty()
    cards_slot = st.empty()
    status_text = st.empty()
    result_container = st.container()

    # --- Step 1: Search ---
    with cards_slot.container():
        render_step_cards(0)
    with progress_slot.container():
        render_progress(0, 4)
    status_text.markdown("⏳ **Search Agent** is querying the web...")

    try:
        search_agent = build_search_agent()
        search_result = search_agent.invoke({
            "messages": [("user", f"Find recent, reliable and detailed information about: {topic}")]
        })
        state["search_results"] = search_result["messages"][-1].content
    except Exception as e:
        status_text.error(f"Search Agent failed: {e}")
        st.stop()

    # --- Step 2: Reader ---
    with cards_slot.container():
        render_step_cards(1)
    with progress_slot.container():
        render_progress(1, 4)
    status_text.markdown("⏳ **Reader Agent** is scraping the top source...")

    try:
        reader_agent = build_reader_agent()
        reader_result = reader_agent.invoke({
            "messages": [("user",
                          f"Based on the following search results about: '{topic}', "
                          f"pick the most relevant URL and scrape it for deeper content.\n\n"
                          f"Search Results:\n{state['search_results'][:800]}")]
        })
        state["scraped_content"] = reader_result["messages"][-1].content
    except Exception as e:
        status_text.error(f"Reader Agent failed: {e}")
        st.stop()

    # --- Step 3: Writer ---
    with cards_slot.container():
        render_step_cards(2)
    with progress_slot.container():
        render_progress(2, 4)
    status_text.markdown("⏳ **Writer Chain** is drafting the report...")

    try:
        research_combined = (
            f"SEARCH RESULTS:\n{state['search_results']}\n\n"
            f"DETAILED SCRAPED CONTENT:\n{state['scraped_content']}"
        )
        state["report"] = writer_chain.invoke({"topic": topic, "research": research_combined})
    except Exception as e:
        status_text.error(f"Writer Chain failed: {e}")
        st.stop()

    # --- Step 4: Critic ---
    with cards_slot.container():
        render_step_cards(3)
    with progress_slot.container():
        render_progress(3, 4)
    status_text.markdown("⏳ **Critic Chain** is reviewing the report...")

    try:
        state["feedback"] = critic_chain.invoke({"report": state["report"]})
    except Exception as e:
        status_text.error(f"Critic Chain failed: {e}")
        st.stop()

    # --- Done ---
    with cards_slot.container():
        render_step_cards(4)
    with progress_slot.container():
        render_progress(4, 4)
    status_text.markdown("✅ **Pipeline complete.** Expand any section below to inspect the output.")

    # --- Collapsible results ---
    with result_container:
        st.divider()

        with st.expander("🔍 Search Results", expanded=False):
            st.markdown(state["search_results"])

        with st.expander("📖 Scraped Content", expanded=False):
            st.markdown(state["scraped_content"])

        with st.expander("✍️ Research Report", expanded=True):
            st.markdown(state["report"])

        with st.expander("🧐 Critic Feedback", expanded=True):
            st.markdown(state["feedback"])
