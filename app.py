import streamlit as st
import re
from pipeline import run_research_pipeline, extract_score

# ── Page config ───────────────────────────────────────────────────────────────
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

  html, body, [data-testid="stAppViewContainer"] {
    background: #0a0c10 !important;
    color: #c9d1d9 !important;
    font-family: 'Inter', sans-serif;
  }
  [data-testid="stHeader"], [data-testid="stToolbar"] { display: none; }
  [data-testid="stMainBlockContainer"] { padding: 2.5rem 3rem 4rem; max-width: 1100px; margin: 0 auto; }

  /* ── Hero ── */
  .hero-label {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.72rem; letter-spacing: 0.18em;
    color: #58a6ff; text-transform: uppercase; margin-bottom: 0.5rem;
  }
  .hero-title {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 2.6rem; font-weight: 600;
    color: #e6edf3; line-height: 1.15; margin-bottom: 0.5rem;
  }
  .hero-title span { color: #58a6ff; }
  .hero-sub { font-size: 0.95rem; color: #8b949e; margin-bottom: 2.5rem; font-weight: 300; }

  /* ── Input ── */
  [data-testid="stTextInput"] input {
    background: #161b22 !important; border: 1px solid #30363d !important;
    border-radius: 6px !important; color: #e6edf3 !important;
    font-family: 'Inter', sans-serif !important; font-size: 1rem !important;
    padding: 0.75rem 1rem !important;
  }
  [data-testid="stTextInput"] input:focus {
    border-color: #58a6ff !important;
    box-shadow: 0 0 0 3px rgba(88,166,255,0.12) !important;
  }
  [data-testid="stTextInput"] label {
    color: #8b949e !important; font-size: 0.82rem !important;
    font-family: 'IBM Plex Mono', monospace !important; letter-spacing: 0.04em !important;
  }

  /* ── Button ── */
  [data-testid="stButton"] > button {
    background: #58a6ff !important; color: #0a0c10 !important;
    border: none !important; border-radius: 6px !important;
    font-weight: 600 !important; font-size: 0.9rem !important;
    padding: 0.65rem 2rem !important; letter-spacing: 0.02em !important;
    transition: background 0.15s ease !important; width: 100% !important;
  }
  [data-testid="stButton"] > button:hover { background: #79b8ff !important; }

  /* ── Step cards ── */
  .step-card {
    background: #161b22; border: 1px solid #21262d; border-radius: 8px;
    padding: 1.1rem 1.4rem; margin-bottom: 0.6rem;
    display: flex; align-items: flex-start; gap: 1rem;
  }
  .step-card.active  { border-color: #58a6ff; }
  .step-card.done    { border-color: #3fb950; }
  .step-card.pending { opacity: 0.4; }

  .step-badge {
    font-family: 'IBM Plex Mono', monospace; font-size: 0.68rem;
    font-weight: 600; letter-spacing: 0.1em; padding: 0.22rem 0.5rem;
    border-radius: 4px; white-space: nowrap; flex-shrink: 0; margin-top: 2px;
  }
  .badge-active  { background: rgba(88,166,255,0.15); color: #58a6ff; }
  .badge-done    { background: rgba(63,185,80,0.15);  color: #3fb950; }
  .badge-pending { background: #21262d; color: #484f58; }

  .step-text h4 { font-size: 0.88rem; font-weight: 600; color: #e6edf3; margin: 0 0 0.18rem; }
  .step-text p  { font-size: 0.78rem; color: #8b949e; margin: 0; }

  /* ── Iteration loop sub-row ── */
  .iter-row {
    background: #161b22; border: 1px solid #21262d; border-radius: 8px;
    padding: 0.9rem 1.2rem; margin-bottom: 0.5rem;
    display: flex; align-items: center; gap: 0.9rem;
  }
  .iter-row.iter-active { border-color: #ffa657; }
  .iter-row.iter-done   { border-color: #3fb950; }
  .iter-row.iter-skip   { opacity: 0.35; }

  .iter-badge {
    font-family: 'IBM Plex Mono', monospace; font-size: 0.68rem;
    font-weight: 600; letter-spacing: 0.08em; padding: 0.2rem 0.48rem;
    border-radius: 4px; white-space: nowrap; flex-shrink: 0;
  }
  .ibadge-active { background: rgba(255,166,87,0.15); color: #ffa657; }
  .ibadge-done   { background: rgba(63,185,80,0.15);  color: #3fb950; }
  .ibadge-skip   { background: #21262d; color: #484f58; }

  .iter-label { font-size: 0.82rem; color: #c9d1d9; flex: 1; }
  .score-pill {
    font-family: 'IBM Plex Mono', monospace; font-size: 0.75rem; font-weight: 600;
    padding: 0.18rem 0.55rem; border-radius: 20px;
    background: rgba(88,166,255,0.12); color: #58a6ff;
  }
  .score-pill.good { background: rgba(63,185,80,0.15); color: #3fb950; }

  /* ── Result panels ── */
  .result-panel {
    background: #161b22; border: 1px solid #21262d;
    border-radius: 8px; margin-bottom: 1.25rem; overflow: hidden;
  }
  .result-panel-header {
    display: flex; align-items: center; gap: 0.6rem;
    padding: 0.85rem 1.2rem; border-bottom: 1px solid #21262d;
  }
  .result-panel-icon { font-size: 1rem; }
  .result-panel-title {
    font-family: 'IBM Plex Mono', monospace; font-size: 0.78rem;
    font-weight: 600; letter-spacing: 0.06em; text-transform: uppercase; color: #8b949e;
  }
  .result-panel-body {
    padding: 1.1rem 1.2rem; font-size: 0.875rem; line-height: 1.75;
    color: #c9d1d9; white-space: pre-wrap; word-break: break-word;
    font-family: 'Inter', sans-serif;
  }

  .panel-final    .result-panel-header { border-left: 3px solid #58a6ff; }
  .panel-feedback .result-panel-header { border-left: 3px solid #d2a8ff; }
  .panel-search   .result-panel-header { border-left: 3px solid #ffa657; }
  .panel-scraped  .result-panel-header { border-left: 3px solid #3fb950; }

  /* ── Feedback history accordion ── */
  .fb-item {
    background: #0d1117; border: 1px solid #21262d; border-radius: 6px;
    padding: 0.9rem 1.1rem; margin-bottom: 0.6rem;
  }
  .fb-item-header {
    display: flex; align-items: center; gap: 0.6rem;
    font-family: 'IBM Plex Mono', monospace; font-size: 0.75rem;
    color: #8b949e; margin-bottom: 0.5rem;
  }
  .fb-item-body {
    font-size: 0.83rem; line-height: 1.65; color: #c9d1d9;
    white-space: pre-wrap; word-break: break-word;
  }

  /* ── Status bar ── */
  .status-bar {
    background: #161b22; border: 1px solid #30363d; border-radius: 6px;
    padding: 0.65rem 1rem; font-family: 'IBM Plex Mono', monospace;
    font-size: 0.78rem; color: #58a6ff; margin-bottom: 1.5rem;
    display: flex; align-items: center; gap: 0.6rem;
  }
  .pulse {
    display: inline-block; width: 8px; height: 8px; border-radius: 50%;
    background: #58a6ff; flex-shrink: 0;
    animation: pulse 1.2s ease-in-out infinite;
  }
  @keyframes pulse {
    0%, 100% { opacity: 1; transform: scale(1); }
    50%       { opacity: 0.35; transform: scale(0.7); }
  }

  /* ── Misc ── */
  .section-divider { border: none; border-top: 1px solid #21262d; margin: 2rem 0; }
  .error-box {
    background: rgba(248,81,73,0.08); border: 1px solid rgba(248,81,73,0.35);
    border-radius: 6px; padding: 1rem 1.2rem;
    color: #f85149; font-size: 0.875rem; margin-top: 1rem;
  }
  [data-testid="stSpinner"] { display: none; }
</style>
""", unsafe_allow_html=True)

# ── Pipeline step definitions (4 top-level steps) ─────────────────────────────
STEPS = [
    ("🔍", "Search",          "Running raw_search — fetching recent web results"),
    ("📄", "Scrape",          "Scraping all discovered URLs for deep content"),
    ("✍️",  "Writer",          "Synthesising scraped content into a structured report"),
    ("🔁", "Critic & Revise", "Iterative critic scoring + revision loop (up to 3×)"),
]

# ── HTML helpers ──────────────────────────────────────────────────────────────
def step_card(idx: int, current: int) -> str:
    icon, title, desc = STEPS[idx]
    if idx < current:
        state, bcls, btxt = "done",    "badge-done",    "✓ DONE"
    elif idx == current:
        state, bcls, btxt = "active",  "badge-active",  "● RUNNING"
    else:
        state, bcls, btxt = "pending", "badge-pending", "PENDING"
    return f"""
    <div class="step-card {state}">
      <span class="step-badge {bcls}">{btxt}</span>
      <div class="step-text"><h4>{icon} {title}</h4><p>{desc}</p></div>
    </div>"""

def iter_row(i: int, current_iter: int, score: float | None = None) -> str:
    label = f"Iteration {i + 1} — critic review"
    if i < current_iter:
        score_html = f'<span class="score-pill{"  good" if score and score >= 8 else ""}">{score}/10</span>' if score is not None else ""
        return f"""<div class="iter-row iter-done">
          <span class="iter-badge ibadge-done">✓ DONE</span>
          <span class="iter-label">{label}</span>
          {score_html}
        </div>"""
    elif i == current_iter:
        return f"""<div class="iter-row iter-active">
          <span class="iter-badge ibadge-active">● RUNNING</span>
          <span class="iter-label">{label}</span>
        </div>"""
    else:
        return f"""<div class="iter-row iter-skip">
          <span class="iter-badge ibadge-skip">PENDING</span>
          <span class="iter-label">{label}</span>
        </div>"""

def result_panel(cls: str, icon: str, title: str, body: str) -> str:
    return f"""
    <div class="result-panel {cls}">
      <div class="result-panel-header">
        <span class="result-panel-icon">{icon}</span>
        <span class="result-panel-title">{title}</span>
      </div>
      <div class="result-panel-body">{body}</div>
    </div>"""

def status_bar(msg: str, color: str = "#58a6ff") -> str:
    return (
        f'<div class="status-bar" style="color:{color};border-color:{color}20;">'
        f'<span class="pulse" style="background:{color};"></span>{msg}</div>'
    )

def done_bar(msg: str) -> str:
    return (
        '<div class="status-bar" style="color:#3fb950;border-color:#3fb950;">'
        '<span style="display:inline-block;width:8px;height:8px;border-radius:50%;'
        'background:#3fb950;flex-shrink:0;"></span>' + msg + '</div>'
    )

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-label">Multi-Agent Research System</div>
<div class="hero-title">Research<span>Mesh</span></div>
<div class="hero-sub">
  Four pipeline stages — search · scrape · write · critique+revise —
  working in sequence to produce a rigorous, iteratively refined report on any topic.
</div>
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
        st.markdown('<div class="error-box">⚠ Please enter a research topic before running.</div>',
                    unsafe_allow_html=True)
        st.stop()

    pipeline_ph = st.empty()   # step cards
    iter_ph     = st.empty()   # iteration rows (only visible during step 3)
    status_ph   = st.empty()   # status bar
    results_ph  = st.empty()   # final result panels

    state_results: dict = {}
    scores: list[float] = []

    def render(current_step: int, msg: str, current_iter: int = -1, color: str = "#58a6ff"):
        cards = "".join(step_card(i, current_step) for i in range(4))
        pipeline_ph.markdown(cards, unsafe_allow_html=True)
        status_ph.markdown(status_bar(msg, color), unsafe_allow_html=True)
        if current_step == 3 and current_iter >= 0:
            rows = "".join(
                iter_row(i, current_iter, scores[i] if i < len(scores) else None)
                for i in range(3)
            )
            iter_ph.markdown(rows, unsafe_allow_html=True)
        else:
            iter_ph.empty()

    try:
        # ── Step 0 · Search ───────────────────────────────────────────────────
        render(0, "Search — fetching web results for the topic…")

        from tools import raw_search
        search_result = raw_search(topic)
        state_results["search_results"] = search_result

        urls = [r["url"] for r in search_result.get("results", [])]

        # ── Step 1 · Scrape ───────────────────────────────────────────────────
        render(1, f"Scraping {len(urls)} URL(s) found by the search…")

        from tools import scrape_url
        all_content = []
        for url in urls:
            content = scrape_url.invoke({"url": url})
            all_content.append(f"\n\nSOURCE: {url}\n\n{content}")
        state_results["scraped_content"] = "\n".join(all_content)

        # ── Step 2 · Writer ───────────────────────────────────────────────────
        render(2, "Writer — synthesising scraped content into a draft report…")

        from agents import writer_chain
        state_results["report"] = writer_chain.invoke({
            "topic": topic,
            "research": state_results["scraped_content"],
        })

        # ── Step 3 · Critic + Revision loop ──────────────────────────────────
        from agents import critic_chain, revision_chain

        report   = state_results["report"]
        feedback_history: list[str] = []
        final_feedback = ""

        for i in range(3):
            render(3, f"Critic — reviewing report (iteration {i + 1}/3)…", current_iter=i)

            feedback = critic_chain.invoke({"report": report})
            feedback_history.append(feedback)
            final_feedback = feedback

            score = extract_score(feedback)
            scores.append(score)

            # re-render so the completed iteration shows its score
            render(3, f"Critic — iteration {i + 1} scored {score}/10", current_iter=i + 1)

            if score >= 8:
                break

            if i < 2:   # don't revise after the last allowed iteration
                render(3, f"Revising report after score {score}/10…", current_iter=i + 1)
                report = revision_chain.invoke({
                    "topic": topic,
                    "report": report,
                    "feedback": feedback,
                })

        state_results["final_report"]      = report
        state_results["feedback"]          = final_feedback
        state_results["feedback_history"]  = feedback_history

        # ── Done ──────────────────────────────────────────────────────────────
        render(4, "All stages complete.", current_iter=-1)   # 4 → all cards green
        iter_ph.empty()
        status_ph.markdown(done_bar("Pipeline finished — final report ready below."),
                           unsafe_allow_html=True)

        # ── Build feedback history HTML ────────────────────────────────────────
        fb_html = ""
        for idx, fb in enumerate(feedback_history):
            s = extract_score(fb)
            pill = f'<span class="score-pill{"  good" if s >= 8 else ""}">{s}/10</span>'
            fb_html += f"""
            <div class="fb-item">
              <div class="fb-item-header">ITERATION {idx + 1} {pill}</div>
              <div class="fb-item-body">{fb}</div>
            </div>"""

        # ── Render result panels ───────────────────────────────────────────────
        search_display = "\n".join(
            f"• {r.get('url','')}" for r in state_results["search_results"].get("results", [])
        ) or str(state_results["search_results"])

        panels = (
            result_panel("panel-final",    "📑", "Final Revised Report",   state_results.get("final_report", "—")) +
            result_panel("panel-feedback", "🧐", "Critic Feedback History", fb_html or "—") +
            result_panel("panel-search",   "🔍", "URLs Discovered",         search_display) +
            result_panel("panel-scraped",  "📄", "Scraped Content (preview)",
                         state_results.get("scraped_content", "—")[:3000] + "\n\n[truncated…]")
        )
        results_ph.markdown(panels, unsafe_allow_html=True)

    except Exception as e:
        import traceback
        status_ph.empty()
        pipeline_ph.empty()
        iter_ph.empty()
        results_ph.markdown(
            f'<div class="error-box">❌ Pipeline error: {e}<br><pre style="margin-top:0.5rem;font-size:0.75rem;">'
            f'{traceback.format_exc()}</pre></div>',
            unsafe_allow_html=True,
        )

else:
    # Idle — all steps pending
    cards = "".join(step_card(i, -1) for i in range(4))
    st.markdown(cards, unsafe_allow_html=True)