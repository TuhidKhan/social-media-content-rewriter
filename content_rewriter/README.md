# BuzzReach — Social Media Content Rewriter

A Streamlit + LangChain app that turns one article into a **Twitter/X Thread**, **LinkedIn Post**, and **Email Newsletter** while keeping the core message consistent. Supports both **Groq** and **Gemini** APIs.

## Folder Structure
```text
content_rewriter/
├── app.py
├── prompts/
│   ├── twitter_prompt.txt
│   ├── linkedin_prompt.txt
│   └── newsletter_prompt.txt
├── utils/
│   ├── llm_client.py
│   └── rewriter.py
├── examples/
│   ├── sample_article.txt
│   └── sample_outputs.md
├── requirements.txt
├── .env.example
└── README.md
```

## How to Run
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Copy `.env.example` to `.env` and add your API keys:
   ```env
   GROQ_API_KEY=your_key_here
   GEMINI_API_KEY=your_key_here
   ```
3. Start the app:
   ```bash
   streamlit run app.py
   ```
