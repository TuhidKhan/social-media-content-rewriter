import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI

ENV_PATH = Path(__file__).resolve().parent.parent / ".env"


def _get_api_key(key_name: str) -> str:
    """Read an API key from .env / environment variables, or Streamlit Secrets."""
    value = os.getenv(key_name, "").strip()
    if value:
        return value
    try:
        import streamlit as st
        value = str(st.secrets.get(key_name, "")).strip()
        if value:
            return value
    except Exception:
        pass
    raise ValueError(
        f"{key_name} is missing. Add it to content_rewriter/.env (local) or Streamlit Cloud Secrets."
    )


def get_llm(provider: str = "groq", temperature: float = 0.7):
    """Return a LangChain LLM instance for Groq or Gemini."""
    load_dotenv(dotenv_path=ENV_PATH, override=True)

    if provider.lower() == "gemini":
        api_key = _get_api_key("GEMINI_API_KEY")
        return ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=api_key,
            temperature=temperature,
        )

    api_key = _get_api_key("GROQ_API_KEY")
    return ChatGroq(
        model="openai/gpt-oss-120b",
        groq_api_key=api_key,
        temperature=temperature,
    )
