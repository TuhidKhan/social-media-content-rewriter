import math
import re
from pathlib import Path
import streamlit as st
from utils.rewriter import generate_all_content

st.set_page_config(page_title="Social Media Content Rewriter", layout="wide")

SAMPLE_PATH = Path(__file__).resolve().parent / "examples" / "sample_article.txt"

st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        :root {
            --primary: #2563EB;
            --primary-dark: #1D4ED8;
            --accent: #0EA5E9;
            --navy: #0F172A;
            --bg: #EEF4FF;
            --card: #FFFFFF;
            --border: #DBE4F3;
            --text: #1E293B;
            --muted: #64748B;
        }

        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            color: var(--text);
        }
        .stApp {
            background: linear-gradient(180deg, #EEF4FF 0%, #F8FAFC 45%, #F8FAFC 100%);
        }
        #MainMenu, footer, [data-testid="stToolbar"] {
            visibility: hidden;
        }
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
            max-width: 1120px;
        }

        /* Sidebar */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0F172A 0%, #1E293B 100%);
        }
        [data-testid="stSidebar"] * {
            color: #E2E8F0;
        }
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] p {
            color: #CBD5E1;
        }

        /* Header */
        .header-banner {
            background: linear-gradient(120deg, #1D4ED8 0%, #2563EB 50%, #0EA5E9 100%);
            border: none;
            border-radius: 12px;
            padding: 1.75rem 2rem;
            margin-bottom: 1.5rem;
            box-shadow: 0 8px 24px rgba(37, 99, 235, 0.25);
        }
        .header-title {
            font-size: 1.85rem;
            font-weight: 700;
            color: #FFFFFF;
            margin: 0 0 0.35rem 0;
            line-height: 1.25;
        }
        .header-subtitle {
            font-size: 0.97rem;
            color: #DBEAFE;
            margin: 0;
        }

        /* Cards */
        [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: var(--card);
            border: 1px solid var(--border) !important;
            border-top: 3px solid var(--primary) !important;
            border-radius: 12px !important;
            box-shadow: 0 4px 14px rgba(37, 99, 235, 0.08);
            padding: 0.35rem;
        }

        /* Inputs */
        textarea, input, div[data-baseweb="select"] > div {
            border-radius: 8px !important;
            border-color: var(--border) !important;
            background-color: #FFFFFF !important;
        }
        textarea:focus, input:focus {
            border-color: var(--primary) !important;
            box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.15) !important;
        }

        /* Tabs */
        button[data-baseweb="tab"] {
            font-weight: 500;
            color: var(--muted);
        }
        button[data-baseweb="tab"][aria-selected="true"] {
            color: var(--primary);
            font-weight: 600;
        }
        div[data-baseweb="tab-highlight"] {
            background-color: var(--primary) !important;
            height: 3px;
        }

        /* Buttons */
        div[data-testid="stButton"] > button[kind="primary"] {
            background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%);
            border: none;
            color: #FFFFFF;
            border-radius: 8px;
            font-weight: 600;
            padding: 0.55rem 1.4rem;
            box-shadow: 0 4px 10px rgba(37, 99, 235, 0.3);
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }
        div[data-testid="stButton"] > button[kind="primary"]:hover {
            background: linear-gradient(135deg, #1D4ED8 0%, #1E40AF 100%);
            transform: translateY(-1px);
            box-shadow: 0 6px 14px rgba(37, 99, 235, 0.4);
        }
        div[data-testid="stButton"] > button[kind="secondary"],
        div[data-testid="stDownloadButton"] > button {
            border-radius: 8px;
            border: 1px solid var(--border);
            color: var(--text);
            background-color: #FFFFFF;
            font-weight: 500;
        }
        div[data-testid="stButton"] > button[kind="secondary"]:hover,
        div[data-testid="stDownloadButton"] > button:hover {
            border-color: var(--primary);
            color: var(--primary);
            background-color: #EFF6FF;
        }

        /* Meta and counters */
        .meta-bar {
            font-size: 0.85rem;
            color: var(--muted);
            margin-top: 0.25rem;
            margin-bottom: 0.75rem;
        }
        .tweet-counter {
            font-size: 0.82rem;
            color: #1D4ED8;
            padding: 0.35rem 0.65rem;
            background-color: #EFF6FF;
            border: 1px solid #BFDBFE;
            border-radius: 6px;
            margin-bottom: 0.4rem;
        }
        .tweet-counter-warn {
            color: #B91C1C;
            border-color: #FECACA;
            background-color: #FEF2F2;
        }

        /* Footer */
        .app-footer {
            text-align: center;
            font-size: 0.82rem;
            color: var(--muted);
            margin-top: 3rem;
            padding-top: 1.25rem;
            border-top: 1px solid var(--border);
        }
        .app-footer a {
            color: var(--primary);
            font-weight: 500;
            text-decoration: none;
        }
        .app-footer a:hover {
            color: var(--primary-dark);
            text-decoration: underline;
        }

        @media (max-width: 768px) {
            .block-container { padding-top: 1rem; padding-left: 1rem; padding-right: 1rem; }
            .header-banner { padding: 1.15rem 1.25rem; }
            .header-title { font-size: 1.4rem; }
        }
    
        [data-testid="stMetric"], [data-testid="stForm"], [data-testid="stVerticalBlockBorderWrapper"] {
            border-radius:16px;box-shadow:0 3px 12px #14254408;
        }
        .stButton button, .stDownloadButton button {border-radius:10px;font-weight:600}
        [data-testid="stMainBlockContainer"] {max-width:1200px}
        h1,h2,h3 {letter-spacing:-.025em}
        :is(button,a):focus-visible {outline:3px solid #345BEB;outline-offset:3px}
    </style>
    """,
    unsafe_allow_html=True,
)
def run_generation(article_text: str, provider_name: str, selected_tone: str, temp: float) -> None:
    """Run the summarization and platform rewriting pipeline with automatic 429 fallback."""
    if not article_text.strip():
        st.warning("Please enter an article before generating content.")
        return
    try:
        with st.spinner(f"Generating content using {provider_name}..."):
            results, used_provider, fell_back = generate_all_content(
                article=article_text,
                tone=selected_tone,
                temperature=temp,
                provider=provider_name,
            )
            st.session_state.results = results
            st.session_state.draft_context = (article_text, provider_name, selected_tone, temp)
        if fell_back:
            st.info(f"Groq rate limit reached (429). Automatically switched to {used_provider}.")
        st.success(f"Content generated successfully using {used_provider}.")
    except Exception as e:
        st.error("The provider could not generate drafts. Try a shorter article or switch providers.")


def split_tweets(thread_text: str) -> list[str]:
    """Split a generated thread into individual tweets for character counting."""
    parts = re.split(r"\n(?=\d+[./)])", thread_text.strip())
    if len(parts) <= 1:
        parts = [p.strip() for p in thread_text.strip().split("\n\n") if p.strip()]
    return [p.strip() for p in parts if p.strip()]


if "results" not in st.session_state:
    st.session_state.results = None
if "article_input" not in st.session_state:
    st.session_state.article_input = ""

# Header banner
st.markdown(
    """
    <div class="header-banner">
        <div class="header-title">Social Media Content Rewriter</div>
        <div class="header-subtitle">Turn one source article into platform-ready posts while keeping the core message consistent.</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Sidebar configuration
with st.sidebar:
    st.subheader("Settings")
    provider = st.selectbox("LLM Provider", ["Groq", "Gemini"])
    tone = st.selectbox("Tone", ["Professional", "Friendly", "Witty", "Persuasive"])
    temperature = st.slider("Creativity (Temperature)", 0.0, 1.0, 0.7, 0.1)
    st.divider()
    regenerate_clicked = st.button("Regenerate", type="primary", use_container_width=True)

# Source article input card
with st.container(border=True):
    col_head, col_sample = st.columns([3, 1])
    with col_head:
        st.subheader("Source Article")
    with col_sample:
        if st.button("Load example article", use_container_width=True):
            if SAMPLE_PATH.exists():
                st.session_state.article_input = SAMPLE_PATH.read_text(encoding="utf-8")
            else:
                st.warning("Example article file not found.")

    article = st.text_area(
        "Paste your article or blog post",
        key="article_input",
        placeholder="Paste your article or blog post here...",
        height=210,
        label_visibility="collapsed",
    )

    word_count = len(article.split()) if article.strip() else 0
    read_time = max(1, math.ceil(word_count / 200)) if word_count > 0 else 0
    st.markdown(
        f'<div class="meta-bar">Word count: {word_count} &nbsp;|&nbsp; Estimated reading time: {read_time} min</div>',
        unsafe_allow_html=True,
    )

    generate_clicked = st.button("Generate Content", type="primary")

if generate_clicked or regenerate_clicked:
    run_generation(article, provider, tone, temperature)

# Output section in three tabs
if st.session_state.results:
    res = st.session_state.results
    if st.session_state.get("draft_context") != (article, provider, tone, temperature):
        st.warning("These drafts use the previous inputs. Generate again to apply your changes.")
    with st.expander("Compare draft lengths"):
        for column, key, label in zip(st.columns(3), ("twitter", "linkedin", "newsletter"), ("X thread", "LinkedIn", "Newsletter")):
            column.metric(label + " · words", len(res[key].split()))
    st.download_button("Download all drafts", "\n\n".join(res[k] for k in ("twitter", "linkedin", "newsletter")), "drafts.txt", "text/plain")
    with st.expander("Extracted Core Summary", expanded=False):
        st.write(res["summary"])

    tab_x, tab_li, tab_email = st.tabs(["Twitter / X Thread", "LinkedIn Post", "Email Newsletter"])

    with tab_x:
        with st.container(border=True):
            st.subheader("Twitter / X Thread")
            st.code(res["twitter"], language=None)
            st.download_button(
                "Download Twitter / X Thread",
                data=res["twitter"],
                file_name="twitter_thread.txt",
                mime="text/plain",
            )
            tweets = split_tweets(res["twitter"])
            if tweets:
                st.markdown("**Character Count per Tweet (Limit: 280)**")
                for idx, tweet in enumerate(tweets, start=1):
                    count = len(tweet)
                    warn_cls = " tweet-counter-warn" if count > 280 else ""
                    st.markdown(
                        f'<div class="tweet-counter{warn_cls}">Tweet {idx}: {count} / 280 characters</div>',
                        unsafe_allow_html=True,
                    )

    with tab_li:
        with st.container(border=True):
            st.subheader("LinkedIn Post")
            st.code(res["linkedin"], language=None)
            st.download_button(
                "Download LinkedIn Post",
                data=res["linkedin"],
                file_name="linkedin_post.txt",
                mime="text/plain",
            )

    with tab_email:
        with st.container(border=True):
            st.subheader("Email Newsletter")
            st.code(res["newsletter"], language=None)
            st.download_button(
                "Download Email Newsletter",
                data=res["newsletter"],
                file_name="email_newsletter.txt",
                mime="text/plain",
            )

# Footer
st.markdown(
    """
    <div class="app-footer">
        Developed by Tuhid Khan |
        <a href="https://tuhidkhan.github.io/portfolio/" target="_blank" rel="noopener noreferrer">Back to portfolio</a> &nbsp;|&nbsp; <a href="https://github.com/TuhidKhan/social-media-content-rewriter" target="_blank" rel="noopener noreferrer">GitHub</a> |
        <a href="https://www.linkedin.com/in/tuhid-khan/" target="_blank" rel="noopener noreferrer">LinkedIn</a>
    </div>
    """,
    unsafe_allow_html=True,
)
