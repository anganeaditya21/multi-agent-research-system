import streamlit as st
import time
from pipeline import run_research_pipeline

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ResearchMesh",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Global styles ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=Inter:wght@300;400;500;600&display=swap');

  /* Base */
  html, body, [data-testid="stAppViewContainer"] {
    background: #0a0c10 !important;
    color: #c9d1d9 !important;
    font-family: 'Inter', sans-serif;
  }
  [data-testid="stHeader"], [data-testid="stToolbar"] { display: none; }
  [data-testid="stMainBlockContainer"] { padding: 2.5rem 3rem 4rem; max-width: 1100px; margin: 0 auto; }

  /* Hero */
  .hero-label {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.72rem;
    letter-spacing: 0.18em;
    color: #58a6ff;
    text-transform: uppercase;
    margin-bottom: 0.5rem;
  }
  .hero-title {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 2.6rem;
    font-weight: 600;
    color: #e6edf3;
    line-height: 1.15;
    margin-bottom: 0.5rem;
  }
  .hero-title span { color: #58a6ff; }
  .hero-sub {
    font-size: 0.95rem;
    color: #8b949e;
    margin-bottom: 2.5rem;
    font-weight: 300;
  }

  /* Input box */
  [data-testid="stTextInput"] input {
    background: #161b22 !important;
    border: 1px solid #30363d !important;
    border-radius: 6px !important;
    color: #e6edf3 !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 1rem !important;
    padding: 0.75rem 1rem !important;
  }
  [data-testid="stTextInput"] input:focus {
    border-color: #58a6ff !important;
    box-shadow: 0 0 0 3px rgba(88,166,255,0.12) !important;
  }
  [data-testid="stTextInput"] label {
    color: #8b949e !important;
    font-size: 0.82rem !important;
    font-family: 'IBM Plex Mono', monospace !important;
    letter-spacing: 0.04em !important;
  }

  /* Primary button */
  [data-testid="stButton"] > button {
    background: #58a6ff !important;
    color: #0a0c10 !important;
    border: none !important;
    border-radius: 6px !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    padding: 0.65rem 2rem !important;
    letter-spacing: 0.02em !important;
    transition: background 0.15s ease !important;
    width: 100% !important;
  }
  [data-testid="stButton"] > button:hover {
    background: #79b8ff !important;
  }

  /* Pipeline step cards */
  .step-card {
    background: #161b22;
    border: 1px solid #21262d;
    border-radius: 8px;
    padding: 1.2rem 1.4rem;
    margin-bottom: 0.75rem;
    display: flex;
    align-items: flex-start;
    gap: 1rem;
    transition: border-color 0.2s;
  }
  .step-card.active  { border-color: #58a6ff; }
  .step-card.done    { border-color: #3fb950; }
  .step-card.pending { opacity: 0.45; }

  .step-badge {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    padding: 0.25rem 0.55rem;
    border-radius: 4px;
    white-space: nowrap;
    flex-shrink: 0;
    margin-top: 2px;
  }
  .badge-active  { background: rgba(88,166,255,0.15); color: #58a6ff; }
  .badge-done    { background: rgba(63,185,80,0.15);  color: #3fb950; }
  .badge-pending { background: #21262d; color: #484f58; }

  .step-text h4 {
    font-size: 0.9rem;
    font-weight: 600;
    color: #e6edf3;
    margin: 0 0 0.2rem;
  }
  .step-text p {
    font-size: 0.8rem;
    color: #8b949e;
    margin: 0;
  }

  /* Result panels */
  .result-panel {
    background: #161b22;
    border: 1px solid #21262d;
    border-radius: 8px;
    margin-bottom: 1.25rem;
    overflow: hidden;
  }
  .result-panel-header {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    padding: 0.85rem 1.2rem;
    border-bottom: 1px solid #21262d;
  }
  .result-panel-icon { font-size: 1rem; }
  .result-panel-title {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #8b949e;
  }
  .result-panel-body {
    padding: 1.1rem 1.2rem;
    font-size: 0.875rem;
    line-height: 1.7;
    color: #c9d1d9;
    white-space: pre-wrap;
    word-break: break-word;
    font-family: 'Inter', sans-serif;
  }

  /* Final report panel accent */
  .panel-report .result-panel-header { border-left: 3px solid #58a6ff; }
  .panel-feedback .result-panel-header { border-left: 3px solid #d2a8ff; }
  .panel-search .result-panel-header  { border-left: 3px solid #ffa657; }
  .panel-scraped .result-panel-header { border-left: 3px solid #3fb950; }

  /* Divider */
  .section-divider {
    border: none;
    border-top: 1px solid #21262d;
    margin: 2rem 0;
  }

  /* Status bar */
  .status-bar {
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 6px;
    padding: 0.65rem 1rem;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.78rem;
    color: #58a6ff;
    margin-bottom: 1.5rem;
    display: flex;
    align-items: center;
    gap: 0.6rem;
  }
  .pulse {
    display: inline-block;
    width: 8px; height: 8px;
    border-radius: 50%;
    background: #58a6ff;
    animation: pulse 1.2s ease-in-out infinite;
    flex-shrink: 0;
  }
  @keyframes pulse {
    0%, 100% { opacity: 1; transform: scale(1); }
    50%       { opacity: 0.35; transform: scale(0.7); }
  }

  /* Error */
  .error-box {
    background: rgba(248,81,73,0.08);
    border: 1px solid rgba(248,81,73,0.35);
    border-radius: 6px;
    padding: 1rem 1.2rem;
    color: #f85149;
    font-size: 0.875rem;
    margin-top: 1rem;
  }

  /* Streamlit spinner override */
  [data-testid="stSpinner"] { display: none; }
</style>
""", unsafe_allow_html=True)

# ── Helpers ───────────────────────────────────────────────────────────────────
STEPS = [
    ("🔍", "Search Agent",   "Querying the web for recent, reliable sources"),
    ("📄", "Reader Agent",   "Scraping the most relevant URL for deep content"),
    ("✍️",  "Writer Chain",   "Synthesising findings into a structured report"),
    ("🧐", "Critic Chain",   "Reviewing the report and surfacing improvements"),
]

def step_card(idx: int, current: int):
    icon, title, desc = STEPS[idx]
    if idx < current:
        state, badge_cls, badge_txt = "done",    "badge-done",    "✓ DONE"
    elif idx == current:
        state, badge_cls, badge_txt = "active",  "badge-active",  "● RUNNING"
    else:
        state, badge_cls, badge_txt = "pending", "badge-pending", "PENDING"

    return f"""
    <div class="step-card {state}">
      <span class="step-badge {badge_cls}">{badge_txt}</span>
      <div class="step-text">
        <h4>{icon} {title}</h4>
        <p>{desc}</p>
      </div>
    </div>"""

def result_panel(panel_cls: str, icon: str, title: str, body: str):
    return f"""
    <div class="result-panel {panel_cls}">
      <div class="result-panel-header">
        <span class="result-panel-icon">{icon}</span>
        <span class="result-panel-title">{title}</span>
      </div>
      <div class="result-panel-body">{body}</div>
    </div>"""

# ── Layout ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-label">Multi-Agent Research System</div>
<div class="hero-title">Research<span>Mesh</span></div>
<div class="hero-sub">Four specialised agents — search · read · write · critique — working in sequence to produce a rigorous research report on any topic.</div>
""", unsafe_allow_html=True)

col_input, col_btn = st.columns([5, 1], vertical_alignment="bottom")
with col_input:
    topic = st.text_input(
        "RESEARCH TOPIC",
        placeholder="e.g. Advances in quantum error correction 2024",
        label_visibility="visible",
    )
with col_btn:
    run = st.button("Run →")

st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

# ── Pipeline execution ────────────────────────────────────────────────────────
if run:
    if not topic.strip():
        st.markdown('<div class="error-box">⚠ Please enter a research topic before running the pipeline.</div>', unsafe_allow_html=True)
        st.stop()

    pipeline_placeholder = st.empty()
    status_placeholder   = st.empty()
    results_placeholder  = st.empty()

    state_results = {}

    # Simulate step progression visually while the pipeline runs
    # We run each logical step and update the UI after each phase

    def render_steps(current_step: int, status_msg: str):
        cards = "".join(step_card(i, current_step) for i in range(4))
        pipeline_placeholder.markdown(cards, unsafe_allow_html=True)
        status_placeholder.markdown(
            f'<div class="status-bar"><span class="pulse"></span>{status_msg}</div>',
            unsafe_allow_html=True,
        )

    try:
        # ── Step 0: Search ────────────────────────────────────────────────────
        render_steps(0, "Search Agent is querying for recent information…")

        from agents import build_search_agent
        search_agent = build_search_agent()
        search_result = search_agent.invoke({
            "messages": [("user", f"Find recent, reliable and detailed information about: {topic}")]
        })
        state_results["search_results"] = search_result["messages"][-1].content

        # ── Step 1: Reader ────────────────────────────────────────────────────
        render_steps(1, "Reader Agent is scraping the top resource…")

        from agents import build_reader_agent
        reader_agent = build_reader_agent()
        reader_result = reader_agent.invoke({
            "messages": [("user",
                f"Based on the following search results about '{topic}', "
                f"pick the most relevant URL and scrape it for deeper content.\n\n"
                f"Search Results:\n{state_results['search_results'][:800]}"
            )]
        })
        state_results["scraped_content"] = reader_result["messages"][-1].content

        # ── Step 2: Writer ────────────────────────────────────────────────────
        render_steps(2, "Writer is drafting a structured report…")

        from agents import writer_chain
        research_combined = (
            f"SEARCH RESULTS:\n{state_results['search_results']}\n\n"
            f"DETAILED SCRAPED CONTENT:\n{state_results['scraped_content']}"
        )
        state_results["report"] = writer_chain.invoke({
            "topic": topic,
            "research": research_combined,
        })

        # ── Step 3: Critic ────────────────────────────────────────────────────
        render_steps(3, "Critic is reviewing and scoring the report…")

        from agents import critic_chain
        state_results["feedback"] = critic_chain.invoke({
            "report": state_results["report"]
        })

        # ── Done ──────────────────────────────────────────────────────────────
        render_steps(4, "Pipeline complete.")  # 4 → all steps show "done"
        status_placeholder.markdown(
            '<div class="status-bar" style="color:#3fb950;border-color:#3fb950;">'
            '<span style="display:inline-block;width:8px;height:8px;border-radius:50%;'
            'background:#3fb950;flex-shrink:0;"></span>'
            'All four agents finished successfully.'
            '</div>',
            unsafe_allow_html=True,
        )

        # ── Render results ────────────────────────────────────────────────────
        panels = (
            result_panel("panel-report",   "📑", "Final Report",         state_results.get("report",          "—")) +
            result_panel("panel-feedback", "🧐", "Critic Feedback",      state_results.get("feedback",        "—")) +
            result_panel("panel-search",   "🔍", "Raw Search Results",   state_results.get("search_results",  "—")) +
            result_panel("panel-scraped",  "📄", "Scraped Page Content", state_results.get("scraped_content", "—"))
        )
        results_placeholder.markdown(panels, unsafe_allow_html=True)

    except Exception as e:
        status_placeholder.empty()
        pipeline_placeholder.empty()
        results_placeholder.markdown(
            f'<div class="error-box">❌ Pipeline error: {e}</div>',
            unsafe_allow_html=True,
        )

else:
    # Idle state — show all steps as pending
    cards = "".join(step_card(i, -1) for i in range(4))
    st.markdown(cards, unsafe_allow_html=True)