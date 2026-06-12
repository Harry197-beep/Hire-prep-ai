import streamlit as st
from interview_engine import InterviewSession
from config import ROLES

# Voice mode: only enabled if voice_handler.py exists
try:
    from voice_handler import VoiceHandler
    VOICE_AVAILABLE = True
except ImportError:
    VOICE_AVAILABLE = False
    class VoiceHandler:  # dummy fallback
        def __init__(self): pass
        def speak(self, *a, **k): return b""
        def transcribe(self, *a, **k): return ""

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="HirePrep AI",
    page_icon="🎯",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:wght@300;400;500&display=swap');
* { box-sizing: border-box; }
html, body, [class*="css"] { font-family: 'DM Mono', monospace; background-color: #0a0a0f; color: #e8e8f0; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 2rem 1rem 4rem 1rem; max-width: 760px; }
.hero-title {
    font-family: 'Syne', sans-serif; font-size: 3.2rem; font-weight: 800;
    letter-spacing: -2px; line-height: 1;
    background: linear-gradient(135deg, #fff 30%, #7b6ff0 70%, #ff6b6b 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 0.2rem;
}
.hero-sub { font-size: 0.78rem; letter-spacing: 4px; text-transform: uppercase; color: #7b6ff0; margin-bottom: 2.5rem; }
.msg-ai {
    background: #12121e; border-left: 3px solid #7b6ff0;
    padding: 1rem 1.2rem; border-radius: 0 8px 8px 0;
    margin: 0.8rem 0; font-size: 0.88rem; line-height: 1.7; color: #d0d0e8;
}
.msg-user {
    background: #0f1a0f; border-left: 3px solid #4ade80;
    padding: 1rem 1.2rem; border-radius: 0 8px 8px 0;
    margin: 0.8rem 0; font-size: 0.88rem; line-height: 1.7; color: #d0e8d0;
}
.msg-label { font-size: 0.65rem; letter-spacing: 3px; text-transform: uppercase; margin-bottom: 0.4rem; opacity: 0.5; }
.voice-box {
    background: #0d0d1a; border: 1px dashed #3a3a60;
    border-radius: 8px; padding: 1.2rem; margin: 1rem 0; text-align: center;
}
.voice-status { font-size: 0.72rem; letter-spacing: 2px; text-transform: uppercase; color: #7b6ff0; margin-bottom: 0.5rem; }
.transcript-box {
    background: #0f1a0f; border: 1px solid #2a4a2a; border-radius: 6px;
    padding: 0.9rem 1.1rem; margin: 0.6rem 0; font-size: 0.85rem; color: #a0e0a0; line-height: 1.6;
}
.score-card { background: #12121e; border: 1px solid #2a2a40; border-radius: 8px; padding: 1.2rem; text-align: center; }
.score-num { font-family: 'Syne', sans-serif; font-size: 2.4rem; font-weight: 800; line-height: 1; margin-bottom: 0.3rem; }
.score-label { font-size: 0.65rem; letter-spacing: 2px; text-transform: uppercase; opacity: 0.5; }
.score-high { color: #4ade80; } .score-mid { color: #facc15; } .score-low { color: #ff6b6b; }
.progress-bar { background: #1a1a2e; border-radius: 2px; height: 4px; margin: 1rem 0; overflow: hidden; }
.progress-fill { height: 100%; background: linear-gradient(90deg, #7b6ff0, #ff6b6b); border-radius: 2px; }
.divider { border: none; border-top: 1px solid #1e1e30; margin: 1.5rem 0; }
.badge { display: inline-block; font-size: 0.65rem; letter-spacing: 2px; text-transform: uppercase; padding: 0.3rem 0.8rem; border-radius: 2px; background: #1a1a30; border: 1px solid #7b6ff0; color: #7b6ff0; margin-bottom: 1.5rem; }
@keyframes fadeUp { from { opacity:0; transform:translateY(12px); } to { opacity:1; transform:translateY(0); } }
.animate { animation: fadeUp 0.4s ease forwards; }
</style>
""", unsafe_allow_html=True)


# ── Session state init ────────────────────────────────────────────────────────
def init_state():
    defaults = {
        "stage": "setup",
        "session": None,
        "messages": [],
        "scores": [],
        "selected_role": None,
        "candidate_name": "",
        "voice_mode": False,
        "pending_transcript": "",
        "voice_handler": None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()


# ── Helpers (defined BEFORE stage logic) ─────────────────────────────────────

def play_tts(text: str):
    """Generate and autoplay TTS. Only runs in voice mode."""
    if not st.session_state.voice_mode:
        return
    vh = st.session_state.voice_handler
    if vh is None:
        return
    mp3_bytes = vh.speak(text, lang="en")
    if mp3_bytes:
        st.audio(mp3_bytes, format="audio/mp3", autoplay=True)


def submit_answer(session: InterviewSession, answer: str):
    """Shared submit logic for both text and voice modes."""
    with st.spinner("Evaluating your answer..."):
        result = session.submit_answer(answer)

    st.session_state.messages.append({"role": "user", "content": answer})
    st.session_state.scores.append(result["scores"])

    if session.is_finished():
        st.session_state.messages.append({
            "role": "ai",
            "content": "Interview complete! Generating your full performance report..."
        })
        st.session_state.stage = "results"
    else:
        feedback_msg = (
            f"<em style='opacity:0.7;font-size:0.82rem;'>{result['feedback']}</em>"
            f"<br><br>{result['next_question']}"
        )
        st.session_state.messages.append({"role": "ai", "content": feedback_msg})

    st.session_state.pending_transcript = ""
    st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# STAGE 1 — Setup
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state.stage == "setup":
    st.markdown('<div class="hero-title">HirePrep</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-sub">AI Interview Simulator</div>', unsafe_allow_html=True)
    st.markdown('<div class="badge">● POWERED BY GROQ · WHISPER · LLaMA3</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([2, 1])
    with col1:
        name = st.text_input("Your name", placeholder="e.g. Andi Pratama")
    with col2:
        difficulty = st.selectbox("Difficulty", ["Junior", "Mid-level", "Senior"])

    voice_on = st.toggle(
        "🎤 Enable Voice Mode  (AI speaks questions + you speak answers)",
        value=False,
        disabled=not VOICE_AVAILABLE,
        help="Uses Groq Whisper for STT and Google TTS for AI voice." if VOICE_AVAILABLE else "voice_handler.py not found — voice mode unavailable."
    )
    if not VOICE_AVAILABLE:
        st.caption("⚠️ Voice mode unavailable — voice_handler.py missing. Text mode works fine.")

    mode_label = "🎤 VOICE MODE — two-way conversation" if voice_on else "⌨ TEXT MODE — type your answers"
    mode_color = "#ff6b6b" if voice_on else "#4ade80"
    mode_bg    = "#1a0d2e" if voice_on else "#0d1a0d"
    st.markdown(
        f'<span style="display:inline-block;font-size:0.65rem;letter-spacing:2px;text-transform:uppercase;'
        f'padding:0.25rem 0.7rem;border-radius:2px;background:{mode_bg};border:1px solid {mode_color};'
        f'color:{mode_color};">{mode_label}</span>',
        unsafe_allow_html=True
    )

    st.markdown('<hr class="divider">', unsafe_allow_html=True)
    st.markdown("**What role are you interviewing for?**")

    # Free-text input
    custom_role = st.text_input(
        "Role",
        placeholder="e.g. Instagram Manager, Data Scientist, Barista...",
        label_visibility="collapsed",
        value=st.session_state.get("selected_role", "") if st.session_state.get("selected_role", "") not in ROLES else ""
    )

    # Quick-pick chips for common roles
    st.markdown('<div style="font-size:0.68rem;letter-spacing:2px;text-transform:uppercase;opacity:0.5;margin:0.6rem 0 0.4rem;">or pick a common role:</div>', unsafe_allow_html=True)
    chip_cols = st.columns(len(ROLES))
    for i, (role_key, role_data) in enumerate(ROLES.items()):
        with chip_cols[i]:
            btn_type = "primary" if st.session_state.get("selected_role") == role_key else "secondary"
            if st.button(f"{role_data['emoji']} {role_key}", use_container_width=True, type=btn_type, key=f"chip_{role_key}"):
                st.session_state.selected_role = role_key
                st.rerun()

    # Determine active role: custom text takes priority over chip selection
    custom_role = custom_role or ""
    active_role = custom_role.strip() if custom_role.strip() else st.session_state.get("selected_role", "")

    # Role preview
    if active_role:
        # Check if it's a preset role (show description) or custom (show generic note)
        if active_role in ROLES:
            ri = ROLES[active_role]
            desc = ri["description"]
            role_display = f"{ri['emoji']} {active_role}"
        else:
            desc = f"AI will generate tailored interview questions specifically for a <strong>{active_role}</strong> position."
            role_display = f"✨ {active_role}"

        voice_hint = "🎤 AI will speak each question" if voice_on else "⌨ Type your answers"
        st.markdown(f"""
        <div class="msg-ai animate">
            <div class="msg-label">Role Preview</div>
            <strong>{role_display}</strong><br>
            {desc}<br><br>
            <span style="opacity:0.6;font-size:0.78rem;">5 questions · Clarity · Technical Depth · Confidence · {voice_hint}</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    can_start = bool(name.strip() and active_role)
    if st.button("▶  Start Interview", type="primary", disabled=not can_start, use_container_width=True):
        st.session_state.candidate_name = name.strip()
        st.session_state.voice_mode = voice_on
        st.session_state.selected_role = active_role   # save final role
        if voice_on:
            st.session_state.voice_handler = VoiceHandler()

        st.session_state.session = InterviewSession(
            role=active_role,
            difficulty=difficulty,
            candidate_name=name.strip()
        )
        first_q = st.session_state.session.get_next_question()
        st.session_state.messages = [{"role": "ai", "content": first_q}]
        st.session_state.stage = "interview"
        st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# STAGE 2 — Interview
# ══════════════════════════════════════════════════════════════════════════════
elif st.session_state.stage == "interview":
    session: InterviewSession = st.session_state.session
    total_q   = session.total_questions
    current_q = session.current_question_num

    st.markdown('<div class="hero-title" style="font-size:1.8rem;">Interview</div>', unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    c1.metric("Role", st.session_state.selected_role)
    c2.metric("Question", f"{min(current_q, total_q)} / {total_q}")
    c3.metric("Mode", "🎤 Voice" if st.session_state.voice_mode else "⌨ Text")

    pct = min((current_q - 1) / total_q * 100, 100)
    st.markdown(f'<div class="progress-bar"><div class="progress-fill" style="width:{pct}%"></div></div>',
                unsafe_allow_html=True)

    # Chat history
    for msg in st.session_state.messages:
        if msg["role"] == "ai":
            st.markdown(f'<div class="msg-ai animate"><div class="msg-label">🤖 HirePrep AI</div>{msg["content"]}</div>',
                        unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="msg-user animate"><div class="msg-label">👤 {st.session_state.candidate_name}</div>{msg["content"]}</div>',
                        unsafe_allow_html=True)

    # Auto-play AI question as TTS
    if (st.session_state.voice_mode
            and st.session_state.messages
            and st.session_state.messages[-1]["role"] == "ai"
            and not session.is_finished()):
        play_tts(st.session_state.messages[-1]["content"])

    # Input
    if not session.is_finished():

        # ── VOICE MODE ────────────────────────────────────────────────────
        if st.session_state.voice_mode:
            st.markdown("""
            <div class="voice-box">
                <div class="voice-status">🎤 Voice Mode Active</div>
                <div style="font-size:0.78rem;opacity:0.6;margin-bottom:0.8rem;">
                    Click the mic, speak your answer, then click Stop.
                </div>
            </div>
            """, unsafe_allow_html=True)

            audio_data = st.audio_input(
                "Record",
                label_visibility="collapsed",
                key=f"audio_q{current_q}"
            )

            if audio_data is not None:
                # getvalue() ensures we read all bytes regardless of pointer position
                audio_bytes = audio_data.getvalue()
                with st.spinner("🎙 Transcribing..."):
                    vh: VoiceHandler = st.session_state.voice_handler
                    transcript = vh.transcribe(audio_bytes)

                if transcript and not transcript.startswith("[Error"):
                    st.markdown(f"""
                    <div class="transcript-box animate">
                        <div style="font-size:0.65rem;letter-spacing:2px;text-transform:uppercase;opacity:0.5;margin-bottom:0.4rem;">📝 You said</div>
                        {transcript}
                    </div>
                    """, unsafe_allow_html=True)

                    col_ok, col_redo = st.columns([3, 1])
                    with col_ok:
                        if st.button("✅ Submit this answer", type="primary", use_container_width=True):
                            submit_answer(session, transcript)
                    with col_redo:
                        if st.button("🔄 Re-record", use_container_width=True):
                            st.rerun()
                else:
                    st.error(f"Transcription failed: {transcript or 'empty audio — please speak louder or check mic permissions'}. Try again or use text mode below.")
                    # Fallback text input
                    with st.form("fallback_form", clear_on_submit=True):
                        fallback = st.text_area("Or type your answer instead:", height=100, label_visibility="visible")
                        if st.form_submit_button("Submit Text Answer →", use_container_width=True):
                            if fallback.strip():
                                submit_answer(session, fallback.strip())

        # ── TEXT MODE ─────────────────────────────────────────────────────
        else:
            with st.form("answer_form", clear_on_submit=True):
                answer = st.text_area(
                    "answer", placeholder="Type your answer here... (be specific, use examples)",
                    height=120, label_visibility="collapsed"
                )
                if st.form_submit_button("Submit Answer →", use_container_width=True, type="primary"):
                    if answer.strip():
                        submit_answer(session, answer.strip())

    else:
        st.session_state.stage = "results"
        st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# STAGE 3 — Results
# ══════════════════════════════════════════════════════════════════════════════
elif st.session_state.stage == "results":
    session: InterviewSession = st.session_state.session

    st.markdown('<div class="hero-title" style="font-size:2rem;">Results</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="hero-sub">Performance Report — {st.session_state.candidate_name}</div>',
                unsafe_allow_html=True)

    with st.spinner("Generating final analysis..."):
        final = session.generate_final_report(st.session_state.scores)

    # TTS verdict
    if st.session_state.voice_mode:
        play_tts(
            f"Interview complete. Your overall score is {final['overall_score']} percent. "
            f"Verdict: {final['verdict'].replace('✦','')}. Here is your full breakdown."
        )

    overall = final["overall_score"]
    sc = "score-high" if overall >= 75 else "score-mid" if overall >= 50 else "score-low"
    vc = "#4ade80" if overall >= 75 else "#facc15" if overall >= 50 else "#ff6b6b"

    st.markdown(f"""
    <div style="text-align:center;padding:2rem 0;border:1px solid #2a2a40;border-radius:8px;margin-bottom:1.5rem;background:#12121e;">
        <div class="score-num {sc}" style="font-size:4rem;">{overall}<span style="font-size:1.5rem;opacity:0.5;">%</span></div>
        <div style="font-size:0.7rem;letter-spacing:3px;text-transform:uppercase;color:{vc};margin-top:0.5rem;">{final['verdict']}</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("**Score Breakdown**")
    avg = final["avg_scores"]
    for col, (label, val) in zip(st.columns(3), [
        ("Clarity", avg.get("clarity", 0)),
        ("Tech Depth", avg.get("technical_depth", 0)),
        ("Confidence", avg.get("confidence", 0)),
    ]):
        s = "score-high" if val >= 75 else "score-mid" if val >= 50 else "score-low"
        with col:
            st.markdown(f'<div class="score-card"><div class="score-num {s}">{val}</div><div class="score-label">{label}</div></div>',
                        unsafe_allow_html=True)

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**✅ Strengths**")
        for s in final["strengths"]:
            st.markdown(f'<div class="msg-ai" style="border-color:#4ade80;margin:0.4rem 0;font-size:0.82rem;">• {s}</div>',
                        unsafe_allow_html=True)
    with c2:
        st.markdown("**🔧 Areas to Improve**")
        for imp in final["improvements"]:
            st.markdown(f'<div class="msg-ai" style="border-color:#ff6b6b;margin:0.4rem 0;font-size:0.82rem;">• {imp}</div>',
                        unsafe_allow_html=True)

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    risk = final["ai_risk"]
    rc = "#4ade80" if risk < 30 else "#facc15" if risk < 60 else "#ff6b6b"
    st.markdown("**🤖 AI Displacement Risk**")
    st.markdown(f"""
    <div style="background:#12121e;border:1px solid #2a2a40;border-radius:8px;padding:1.2rem;">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.8rem;">
            <span style="font-size:0.75rem;letter-spacing:2px;text-transform:uppercase;opacity:0.6;">Risk Level</span>
            <span style="color:{rc};font-family:'Syne',sans-serif;font-size:1.5rem;font-weight:800;">{risk}%</span>
        </div>
        <div class="progress-bar"><div class="progress-fill" style="width:{risk}%;background:linear-gradient(90deg,#4ade80,{rc});"></div></div>
        <div style="font-size:0.8rem;margin-top:0.8rem;opacity:0.75;line-height:1.6;">{final['ai_risk_note']}</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    st.markdown("**📍 30-Day Improvement Roadmap**")
    for w in final["roadmap"]:
        with st.expander(f"Week {w['week']}: {w['focus']}"):
            for task in w["tasks"]:
                st.markdown(f"- {task}")

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    if st.button("🔄  Start New Interview", use_container_width=True):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()