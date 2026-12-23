# AI-Assisted Code Review System

An educational Python prototype for assisted code reviews. A Streamlit interface accepts a code snippet and language, and a LangGraph workflow calls Google Gemini for feedback, suggested revisions, comparisons, and an illustrative rating.

## What it demonstrates
- Iterative LLM feedback and code refinement (bounded by an iteration limit).
- A state-based workflow with reviewer, developer, optimization, and final review stages.
- Original and suggested code shown separately for human review.
- Configurable model and credential settings rather than secrets in source.

## Run locally

Use Python 3.10+ and a virtual environment. Install the project's dependencies:

```bash
python -m venv .venv
# activate the virtual environment for your shell
python -m pip install streamlit langgraph langchain-google-genai
```

Set GOOGLE_API_KEY to a newly generated API key and GEMINI_MODEL to a model ID enabled for your Google project. Set both in the shell or in the hosting platform's secure environment configuration, not source control.

```bash
streamlit run app.py
```

## Important limitations

This is a learning prototype, not a static-analysis engine or a guaranteed code-quality assessment. Model output may be incorrect, non-deterministic, or incomplete. Review and test suggested code before use. A model score is only illustrative. No live model run was performed for this documentation update.

Only submit code that you are authorized to share with the configured model provider. Do not include confidential source, credentials, or personal data. API calls may incur provider charges.

## Stack
Python, Streamlit, LangGraph, LangChain, Google Gemini.
