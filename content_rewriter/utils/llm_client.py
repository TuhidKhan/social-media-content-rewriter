import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI

ENV_PATH = Path(__file__).resolve().parent.parent / ".env"


def get_llm(provider: str = "groq", temperature: float = 0.7):
    """Return a LangChain LLM instance for Groq or Gemini."""
    load_dotenv(dotenv_path=ENV_PATH, override=True)

    if provider.lower() == "gemini":
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        if not api_key:
            raise ValueError("GEMINI_API_KEY is missing in content_rewriter/.env")
        return ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=api_key,
            temperature=temperature,
        )

    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        raise ValueError("GROQ_API_KEY is missing in content_rewriter/.env")
    return ChatGroq(
        model="openai/gpt-oss-120b",
        groq_api_key=api_key,
        temperature=temperature,
    )
