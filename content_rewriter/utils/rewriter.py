from pathlib import Path
from langchain_core.prompts import ChatPromptTemplate
from utils.llm_client import get_llm

PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"


def is_rate_limit_error(exc: Exception) -> bool:
    """Return True if the exception represents an HTTP 429 rate limit error."""
    status_code = getattr(exc, "status_code", None)
    if status_code == 429:
        return True
    msg = str(exc).lower()
    return "429" in msg or "rate_limit" in msg or "rate limit" in msg


def load_prompt(filename: str) -> str:
    """Read a prompt template file from the prompts/ folder."""
    return (PROMPTS_DIR / filename).read_text(encoding="utf-8")


def summarize_article(llm, article: str) -> str:
    """Step 1 of chain: extract core message so all 3 versions stay consistent."""
    prompt = ChatPromptTemplate.from_template(
        "Extract the main message and 3-5 key points from this article in simple bullets:\n\n{article}"
    )
    chain = prompt | llm
    return chain.invoke({"article": article}).content


def rewrite_content(llm, platform_file: str, summary: str, article: str, tone: str) -> str:
    """Step 2 of chain: rewrite using the platform template, summary, and tone."""
    template_text = load_prompt(platform_file)
    prompt = ChatPromptTemplate.from_template(template_text)
    chain = prompt | llm
    return chain.invoke({"summary": summary, "article": article, "tone": tone}).content


def generate_all_content(
    article: str,
    tone: str,
    temperature: float,
    provider: str = "Groq",
) -> tuple[dict[str, str], str, bool]:
    """Generate summary and all 3 platform posts, falling back from Groq 429 to Gemini."""
    active_provider = provider
    fell_back = False
    llm = get_llm(provider=active_provider, temperature=temperature)

    def run_step(fn, *args):
        nonlocal active_provider, fell_back, llm
        try:
            return fn(llm, *args)
        except Exception as exc:
            if active_provider.lower() == "groq" and is_rate_limit_error(exc):
                active_provider = "Gemini"
                fell_back = True
                try:
                    llm = get_llm(provider="Gemini", temperature=temperature)
                    return fn(llm, *args)
                except Exception as gemini_exc:
                    raise RuntimeError(
                        f"Groq returned a 429 rate limit error, and Gemini fallback also failed: {gemini_exc}"
                    ) from gemini_exc
            raise

    summary = run_step(summarize_article, article)
    results = {
        "summary": summary,
        "twitter": run_step(rewrite_content, "twitter_prompt.txt", summary, article, tone),
        "linkedin": run_step(rewrite_content, "linkedin_prompt.txt", summary, article, tone),
        "newsletter": run_step(rewrite_content, "newsletter_prompt.txt", summary, article, tone),
    }
    return results, active_provider, fell_back
