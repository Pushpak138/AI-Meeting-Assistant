import os
import re
import importlib
from datetime import datetime

import streamlit as st

from src.transcriber import transcribe_audio
from src.ai_summary import generate_meeting_summary, chat_with_meeting
from src.pdf_generator import generate_pdf
from src.history_manager import save_meeting, load_history


# =========================================================
# PAGE CONFIG
# =========================================================
st.set_page_config(
    page_title="Meeting AI | AI Meeting Assistant",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

APP_NAME = "Meeting AI"
UPLOAD_DIR = "uploads"
OUTPUT_DIR = "outputs"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)


# =========================================================
# SESSION STATE
# =========================================================
DEFAULT_STATE = {
    "transcript": None,
    "summary": None,
    "pdf_bytes": None,
    "chat_history": [],
    "current_meeting_name": None,
}
for key, value in DEFAULT_STATE.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# HELPERS
# =========================================================
def safe_filename(filename: str) -> str:
    """Return a filesystem-safe filename while retaining its extension."""
    base = os.path.basename(filename or "meeting_audio")
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", base).strip("._")
    return cleaned or "meeting_audio"


def create_pdf_bytes(summary: str, transcript: str, filename: str) -> bytes:
    """Generate a PDF with the existing project PDF generator and return bytes."""
    output_path = os.path.join(OUTPUT_DIR, filename)
    generate_pdf(summary, transcript, output_path)
    with open(output_path, "rb") as pdf_file:
        return pdf_file.read()


def get_history():
    try:
        records = load_history()
        return records if isinstance(records, list) else []
    except Exception as error:
        st.error(f"Could not load meeting history: {error}")
        return []


def render_section_heading(eyebrow: str, heading: str, description: str = ""):
    st.markdown(
        f"""
        <div class="section-heading">
            <div class="eyebrow">{eyebrow}</div>
            <h2>{heading}</h2>
            <p>{description}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# GLOBAL STYLING
# =========================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

    :root {
        --bg: #090E1B;
        --panel: #111A2B;
        --panel-2: #162238;
        --border: rgba(148, 163, 184, .16);
        --muted: #9AAAC2;
        --text: #F3F6FC;
        --accent: #8B7CFF;
        --accent-2: #5B8CFF;
        --cyan: #55D6E8;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        background:
            radial-gradient(circle at 80% 0%, rgba(91, 140, 255, .10), transparent 28%),
            radial-gradient(circle at 0% 25%, rgba(139, 124, 255, .08), transparent 24%),
            var(--bg);
        color: var(--text);
    }

    [data-testid="stHeader"] {
        background: rgba(9, 14, 27, .72);
    }

    [data-testid="stSidebar"] {
        background: #0D1525;
        border-right: 1px solid var(--border);
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.2rem;
    }

    h1, h2, h3, h4 {
        color: var(--text) !important;
        font-family: 'Space Grotesk', sans-serif !important;
        letter-spacing: -.025em;
    }

    p, label, li, [data-testid="stMarkdownContainer"] {
        color: #D1DAE8;
    }

    .block-container {
        max-width: 1440px;
        padding-top: 2.1rem;
        padding-bottom: 3rem;
    }

    .brand-lockup {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 8px 4px 20px 4px;
    }

    .brand-icon {
        width: 44px;
        height: 44px;
        display: grid;
        place-items: center;
        border-radius: 14px;
        background: linear-gradient(135deg, #6D65F5, #3C8DFF);
        box-shadow: 0 8px 26px rgba(91, 140, 255, .22);
        font-size: 22px;
    }

    .brand-name {
        color: #F8FAFF;
        font: 700 19px 'Space Grotesk', sans-serif;
        line-height: 1.1;
    }

    .brand-subtitle {
        color: #8494AE;
        font-size: 11px;
        margin-top: 4px;
    }

    .sidebar-label {
        color: #6F809B;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: .16em;
        margin: 14px 0 8px 8px;
    }

    .hero {
        position: relative;
        overflow: hidden;
        padding: 30px 32px;
        border: 1px solid rgba(165, 180, 252, .22);
        border-radius: 22px;
        background: linear-gradient(115deg, #25245D 0%, #34317C 48%, #245C91 100%);
        box-shadow: 0 18px 50px rgba(0, 0, 0, .18);
        margin: 8px 0 24px 0;
    }

    .hero:after {
        content: "";
        position: absolute;
        width: 260px;
        height: 260px;
        right: -75px;
        top: -115px;
        border-radius: 50%;
        border: 1px solid rgba(255,255,255,.13);
        box-shadow: 0 0 0 28px rgba(255,255,255,.035), 0 0 0 58px rgba(255,255,255,.025);
    }

    .hero-kicker {
        color: #C7D2FE;
        text-transform: uppercase;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: .16em;
        margin-bottom: 10px;
    }

    .hero h1 {
        color: white !important;
        font-size: clamp(27px, 3vw, 38px) !important;
        margin: 0 0 8px 0;
        line-height: 1.15;
    }

    .hero p {
        color: #DCE6FF;
        font-size: 14px;
        margin: 0;
        max-width: 690px;
    }

    .section-heading {
        margin: 8px 0 18px 0;
    }

    .section-heading .eyebrow {
        color: #8F9DB8;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: .16em;
        text-transform: uppercase;
        margin-bottom: 5px;
    }

    .section-heading h2 {
        font-size: 24px;
        margin: 0;
    }

    .section-heading p {
        color: var(--muted);
        margin: 5px 0 0 0;
        font-size: 13px;
    }

    .metric-card {
        background: linear-gradient(145deg, rgba(23, 35, 57, .96), rgba(16, 26, 44, .96));
        border: 1px solid var(--border);
        border-radius: 17px;
        padding: 17px 19px;
        min-height: 112px;
    }

    .metric-label {
        color: #9AAAC2;
        font-size: 12px;
        font-weight: 600;
    }

    .metric-value {
        color: #F8FAFF;
        font: 700 25px 'Space Grotesk', sans-serif;
        margin-top: 8px;
    }

    .metric-note {
        color: #7F91AE;
        font-size: 11px;
        margin-top: 3px;
    }

    .feature-card {
        background: linear-gradient(145deg, #142039, #101A2D);
        border: 1px solid var(--border);
        border-radius: 18px;
        padding: 20px;
        min-height: 158px;
        margin-bottom: 12px;
    }

    .feature-icon {
        width: 38px;
        height: 38px;
        display: grid;
        place-items: center;
        border-radius: 12px;
        background: rgba(139, 124, 255, .14);
        font-size: 18px;
        margin-bottom: 12px;
    }

    .feature-title {
        color: #F4F7FF;
        font: 600 15px 'Space Grotesk', sans-serif;
        margin-bottom: 6px;
    }

    .feature-copy {
        color: #9AAAC2;
        font-size: 12px;
        line-height: 1.6;
    }

    .meeting-card {
        background: #111C2F;
        border: 1px solid var(--border);
        border-radius: 15px;
        padding: 16px 18px;
        margin: 8px 0;
    }

    .meeting-date {
        color: #E8EDFA;
        font-weight: 600;
        font-size: 14px;
    }

    .meeting-meta {
        color: #8798B2;
        font-size: 11px;
        margin-top: 5px;
    }

    .upload-panel {
        background: linear-gradient(145deg, rgba(25, 37, 64, .92), rgba(17, 27, 46, .92));
        border: 1px solid rgba(139, 124, 255, .28);
        border-radius: 20px;
        padding: 22px 24px 12px 24px;
        margin: 10px 0 18px 0;
    }

    .upload-panel h3 {
        margin: 0 0 5px 0;
        font-size: 19px;
    }

    .upload-panel p {
        color: #AAB9D0;
        font-size: 13px;
        margin-bottom: 0;
    }

    [data-testid="stFileUploader"] {
        background: rgba(11, 19, 34, .72);
        border: 1px dashed rgba(139, 124, 255, .55);
        border-radius: 15px;
        padding: 12px;
    }

    [data-testid="stFileUploader"] section {
        border: 0;
    }

    .stButton > button, .stDownloadButton > button {
        border: 1px solid rgba(165, 180, 252, .22);
        border-radius: 11px;
        background: linear-gradient(100deg, #655CF2, #477FEA);
        color: white;
        font-weight: 700;
        min-height: 43px;
        transition: all .18s ease;
    }

    .stButton > button:hover, .stDownloadButton > button:hover {
        border-color: rgba(199, 210, 254, .55);
        color: white;
        filter: brightness(1.08);
        transform: translateY(-1px);
    }

    .stButton > button:focus, .stDownloadButton > button:focus {
        box-shadow: 0 0 0 2px rgba(139, 124, 255, .25);
    }

    [data-testid="stTabs"] button {
        color: #AAB8CE;
        font-weight: 600;
    }

    [data-testid="stTabs"] button[aria-selected="true"] {
        color: #C7C3FF;
    }

    [data-testid="stExpander"] {
        background: #111C2F;
        border: 1px solid var(--border);
        border-radius: 13px;
    }

    [data-testid="stMetric"] {
        background: #142039;
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 13px 16px;
    }

    [data-testid="stMetricLabel"] {
        color: #9AAAC2;
    }

    [data-testid="stMetricValue"] {
        color: #F8FAFF;
    }

    [data-testid="stChatMessage"] {
        background: #111C2F;
        border: 1px solid var(--border);
        border-radius: 14px;
    }

    .stTextInput input {
        background: #111C2F;
        color: #F8FAFF;
        border: 1px solid var(--border);
        border-radius: 10px;
    }

    hr {
        border-color: var(--border);
    }

    .status-pill {
        display: inline-block;
        padding: 5px 10px;
        border-radius: 999px;
        color: #A7F3D0;
        background: rgba(16, 185, 129, .12);
        border: 1px solid rgba(16, 185, 129, .2);
        font-size: 10px;
        font-weight: 700;
        letter-spacing: .06em;
        text-transform: uppercase;
    }

    @media (max-width: 700px) {
        .block-container { padding-left: 1rem; padding-right: 1rem; }
        .hero { padding: 23px 20px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# SIDEBAR NAVIGATION
# =========================================================
with st.sidebar:
    st.markdown(
        """
        <div class="brand-lockup">
            <div class="brand-icon">🎙️</div>
            <div>
                <div class="brand-name">Meeting AI</div>
                <div class="brand-subtitle">Your intelligent workspace</div>
            </div>
        </div>
        <div class="sidebar-label">WORKSPACE</div>
        """,
        unsafe_allow_html=True,
    )

    try:
        option_menu_module = importlib.import_module("streamlit_option_menu")
        option_menu = option_menu_module.option_menu
        selected_page = option_menu(
            menu_title=None,
            options=["Dashboard", "New Meeting", "Meeting History"],
            icons=["grid-1x2", "cloud-upload", "clock-history"],
            default_index=0,
            key="main_navigation",
            styles={
                "container": {"padding": "0!important", "background-color": "transparent"},
                "icon": {"color": "#A5B4FC", "font-size": "17px"},
                "nav-link": {
                    "color": "#AAB8CE",
                    "font-size": "14px",
                    "font-weight": "600",
                    "margin": "4px 0",
                    "border-radius": "10px",
                    "padding": "10px 12px",
                },
                "nav-link-selected": {
                    "background": "linear-gradient(100deg, #5148C9, #3D6CC7)",
                    "color": "#FFFFFF",
                },
            },
        )
    except (ImportError, AttributeError, TypeError):
        selected_page = st.radio(
            "Navigate",
            ["Dashboard", "New Meeting", "Meeting History"],
            label_visibility="collapsed",
            key="main_navigation_fallback",
        )

    st.markdown("---")
    st.markdown(
        """
        <div style="padding: 8px 8px 12px 8px;">
            <div style="color:#7F91AE;font-size:10px;font-weight:700;letter-spacing:.14em;">LOCAL AI WORKSPACE</div>
            <div style="color:#AAB8CE;font-size:12px;margin-top:7px;line-height:1.5;">
                Audio processing and AI summaries run with your local project setup.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


history = get_history()


# =========================================================
# DASHBOARD
# =========================================================
if selected_page == "Dashboard":
    st.markdown(
        """
        <div class="hero">
            <div class="hero-kicker">Your productivity workspace</div>
            <h1>Make every meeting count.</h1>
            <p>Turn recorded conversations into clear notes, useful decisions and actionable next steps — all in one workspace.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    total_meetings = len(history)
    latest_date = history[-1].get("date", "Date unavailable") if history else "No meetings yet"

    metric_cols = st.columns(3)
    metric_data = [
        ("TOTAL MEETINGS", str(total_meetings), "Saved in your meeting archive"),
        ("LATEST MEETING", latest_date, "Most recently saved recording"),
        ("AI MODEL", "Qwen3 · 4B", "Local Ollama model"),
    ]
    for col, (label, value, note) in zip(metric_cols, metric_data):
        with col:
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">{label}</div>
                    <div class="metric-value">{value}</div>
                    <div class="metric-note">{note}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)
    render_section_heading("YOUR WORKSPACE", "Everything you need for better meetings", "A simple workflow from recording to meeting insights.")

    feature_cols = st.columns(2)
    features = [
        ("🎧", "Audio transcription", "Convert MP3, WAV and M4A meeting recordings into readable text."),
        ("🧠", "AI meeting insights", "Generate summaries, key discussion points, decisions and action items."),
        ("📄", "Shareable reports", "Create PDF meeting reports and download the original transcript as TXT."),
        ("💬", "Ask your meeting", "Chat with the meeting transcript to quickly find details and answers."),
    ]
    for index, (icon, title, description) in enumerate(features):
        with feature_cols[index % 2]:
            st.markdown(
                f"""
                <div class="feature-card">
                    <div class="feature-icon">{icon}</div>
                    <div class="feature-title">{title}</div>
                    <div class="feature-copy">{description}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    render_section_heading("RECENT ACTIVITY", "Recent meetings", "Your latest analyzed recordings appear here.")
    if history:
        for meeting in reversed(history[-4:]):
            date_text = meeting.get("date", "Date unavailable")
            summary_text = meeting.get("summary", "") or "No summary available."
            transcript_text = meeting.get("transcript", "") or ""
            st.markdown(
                f"""
                <div class="meeting-card">
                    <div class="meeting-date">📅 {date_text}</div>
                    <div class="meeting-meta">{len(transcript_text.split())} transcript words · AI summary saved</div>
                    <div style="color:#B9C6D9;font-size:12px;line-height:1.55;margin-top:10px;">
                        {summary_text[:230].replace("<", "&lt;").replace(">", "&gt;")}{'…' if len(summary_text) > 230 else ''}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.info("Your meeting archive is empty. Open **New Meeting** to analyze your first recording.")


# =========================================================
# NEW MEETING
# =========================================================
elif selected_page == "New Meeting":
    render_section_heading(
        "MEETING WORKSPACE",
        "Analyze a new meeting",
        "Upload a recording to create a transcript, AI insights and a downloadable report.",
    )

    st.markdown(
        """
        <div class="upload-panel">
            <h3>🎧 Upload your meeting recording</h3>
            <p>Choose an audio file below. Supported formats: MP3, WAV and M4A.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    uploaded_file = st.file_uploader(
        "Choose audio file",
        type=["mp3", "wav", "m4a"],
        help="Select an MP3, WAV or M4A recording from your computer.",
    )

    if uploaded_file:
        st.success(f"Ready to analyze: {uploaded_file.name}")
        if st.button("✨ Analyze meeting", type="primary", use_container_width=True):
            st.session_state["transcript"] = None
            st.session_state["summary"] = None
            st.session_state["pdf_bytes"] = None
            st.session_state["chat_history"] = []
            st.session_state["current_meeting_name"] = uploaded_file.name

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            audio_name = f"{timestamp}_{safe_filename(uploaded_file.name)}"
            audio_path = os.path.join(UPLOAD_DIR, audio_name)

            try:
                with open(audio_path, "wb") as audio_file:
                    audio_file.write(uploaded_file.getbuffer())

                with st.spinner("Step 1 of 3 · Transcribing your meeting audio..."):
                    transcript = transcribe_audio(audio_path)

                if not transcript or not transcript.strip():
                    st.error("No speech was detected. Please try another audio recording.")
                else:
                    st.session_state["transcript"] = transcript

                    with st.spinner("Step 2 of 3 · Generating AI meeting insights..."):
                        summary = generate_meeting_summary(transcript)

                    if not summary or not str(summary).strip():
                        raise ValueError("The AI model returned an empty meeting summary.")

                    st.session_state["summary"] = summary
                    save_meeting(transcript, summary)

                    with st.spinner("Step 3 of 3 · Preparing your PDF report..."):
                        try:
                            pdf_name = f"meeting_report_{timestamp}.pdf"
                            st.session_state["pdf_bytes"] = create_pdf_bytes(
                                summary, transcript, pdf_name
                            )
                        except Exception as pdf_error:
                            st.session_state["pdf_bytes"] = None
                            st.warning(
                                f"Your meeting was analyzed and saved, but PDF generation failed: {pdf_error}"
                            )

                    st.success("Meeting analysis completed and saved to your history.")
            except Exception as error:
                st.error(f"Meeting analysis failed: {error}")

    if st.session_state.get("transcript") and st.session_state.get("summary"):
        st.markdown("---")
        render_section_heading(
            "YOUR RESULTS",
            "Meeting analysis",
            f"Processed recording: {st.session_state.get('current_meeting_name') or 'Meeting audio'}",
        )

        summary_tab, transcript_tab, downloads_tab = st.tabs(
            ["🧠 AI summary", "📝 Transcript", "📥 Downloads"]
        )

        with summary_tab:
            st.markdown(st.session_state["summary"])

        with transcript_tab:
            st.text_area(
                "Full meeting transcript",
                value=st.session_state["transcript"],
                height=330,
                disabled=True,
            )

        with downloads_tab:
            st.markdown("#### Download your meeting files")
            download_cols = st.columns(2)
            with download_cols[0]:
                pdf_bytes = st.session_state.get("pdf_bytes")
                if pdf_bytes:
                    st.download_button(
                        "📄 Download PDF report",
                        data=pdf_bytes,
                        file_name="meeting_report.pdf",
                        mime="application/pdf",
                        key="current_meeting_pdf_download",
                        use_container_width=True,
                    )
                else:
                    st.warning("PDF report is not available for this meeting.")
            with download_cols[1]:
                st.download_button(
                    "📝 Download transcript (TXT)",
                    data=st.session_state["transcript"].encode("utf-8"),
                    file_name="meeting_transcript.txt",
                    mime="text/plain",
                    key="current_meeting_txt_download",
                    use_container_width=True,
                )

        st.markdown("---")
        render_section_heading(
            "MEETING Q&A",
            "Chat with your meeting",
            "Ask a question and get an answer based on the current meeting transcript.",
        )

        for chat_item in st.session_state["chat_history"]:
            with st.chat_message("user"):
                st.write(chat_item["question"])
            with st.chat_message("assistant"):
                st.write(chat_item["answer"])

        question = st.chat_input("Ask something about this meeting...")
        if question:
            with st.chat_message("user"):
                st.write(question)
            try:
                with st.spinner("Searching the meeting context..."):
                    answer = chat_with_meeting(
                        st.session_state["transcript"],
                        question,
                    )
                st.session_state["chat_history"].append(
                    {"question": question, "answer": answer}
                )
                with st.chat_message("assistant"):
                    st.write(answer)
            except Exception as error:
                st.error(f"Chat error: {error}")


# =========================================================
# MEETING HISTORY
# =========================================================
elif selected_page == "Meeting History":
    render_section_heading(
        "YOUR ARCHIVE",
        "Meeting history",
        "Search, review and download previously analyzed meetings.",
    )

    if history:
        total_col, search_col = st.columns([1, 2])
        with total_col:
            st.metric("Saved meetings", len(history))
        with search_col:
            search_term = st.text_input(
                "Search meetings",
                placeholder="Search date, summary or transcript...",
                label_visibility="collapsed",
            )

        indexed_history = list(enumerate(history))
        if search_term.strip():
            query = search_term.casefold()
            indexed_history = [
                (index, meeting)
                for index, meeting in indexed_history
                if query in str(meeting.get("date", "")).casefold()
                or query in str(meeting.get("summary", "")).casefold()
                or query in str(meeting.get("transcript", "")).casefold()
            ]

        indexed_history.reverse()

        if not indexed_history:
            st.info("No meetings match your search.")
        else:
            st.caption(f"Showing {len(indexed_history)} meeting(s)")
            for display_number, (original_index, meeting) in enumerate(indexed_history, 1):
                date_text = meeting.get("date", "Date unavailable")
                summary_text = meeting.get("summary", "") or ""
                transcript_text = meeting.get("transcript", "") or ""

                with st.expander(f"📅 {date_text}  ·  Meeting {display_number}"):
                    st.markdown("#### AI meeting summary")
                    if summary_text:
                        st.markdown(summary_text)
                    else:
                        st.info("No summary was saved for this meeting.")

                    st.markdown("#### Full transcript")
                    st.text_area(
                        "Transcript",
                        value=transcript_text,
                        height=220,
                        disabled=True,
                        key=f"history_transcript_{original_index}",
                    )

                    txt_col, pdf_col = st.columns(2)
                    with txt_col:
                        st.download_button(
                            "📝 Download transcript",
                            data=transcript_text.encode("utf-8"),
                            file_name=f"meeting_{original_index + 1}_transcript.txt",
                            mime="text/plain",
                            key=f"history_txt_{original_index}",
                            use_container_width=True,
                        )

                    with pdf_col:
                        try:
                            history_pdf_bytes = create_pdf_bytes(
                                summary_text,
                                transcript_text,
                                f"history_meeting_{original_index + 1}.pdf",
                            )
                            st.download_button(
                                "📄 Download PDF report",
                                data=history_pdf_bytes,
                                file_name=f"meeting_{original_index + 1}_report.pdf",
                                mime="application/pdf",
                                key=f"history_pdf_{original_index}",
                                use_container_width=True,
                            )
                        except Exception as pdf_error:
                            st.warning(f"Could not prepare this PDF: {pdf_error}")
    else:
        st.markdown(
            """
            <div class="feature-card" style="text-align:center;padding:42px 20px;">
                <div style="font-size:34px;margin-bottom:12px;">📚</div>
                <div class="feature-title" style="font-size:19px;">No meetings saved yet</div>
                <div class="feature-copy">Your analyzed meetings will appear here. Start by uploading your first recording.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
