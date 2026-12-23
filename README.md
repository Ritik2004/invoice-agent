# Invoice Copilot

An AI agent that reads invoices, answers questions about them, and drafts payment reminders,
with a human approving anything it sends. Built with LangChain, LangGraph, FastAPI and Groq.

## Setup

```bash
uv sync
cp .env.example .env        # then add your GROQ_API_KEY
uv run python scripts/generate_samples.py
uv run pytest -q
```

## Day 1: structured extraction (done)

```bash
uv run python -m app.extract data/samples/acme_hosting.pdf
```

| File | What it does |
|---|---|
| `app/schemas.py` | Pydantic `Invoice` model. Field descriptions guide the LLM; a validator rejects totals that don't add up. |
| `app/pdf_utils.py` | PDF to plain text with pypdf. |
| `app/extract.py` | Prompt + `ChatGroq` + `with_structured_output(Invoice)`. |
| `scripts/generate_samples.py` | Fake invoices plus `expected.json` answers. One PDF hides a prompt injection in white text. |

**Concepts:** prompt templates, LCEL (`prompt | llm`), structured output, validation, treating documents as untrusted.

**Try:** remove a field description and see what changes; extract every sample and compare with `expected.json`;
make the LLM retry when validation fails (that's the start of Day 3).

## Roadmap

| Day | Goal |
|---|---|
| 1 | ✅ Extract invoice fields into a Pydantic model |
| 2 | SQLite/Postgres storage + tools (save, query totals), first tool-calling agent |
| 3 | LangGraph pipeline: ingest → extract → validate → store, with retry |
| 4 | RAG over invoice text with citations |
| 5 | Router agent (SQL / RAG / email drafter) + conversation memory |
| 6 | FastAPI endpoints, streaming, human approval before sending email |
| 7 | Security: prompt injection defence, read-only SQL, tool allowlist, PII redaction, auth, rate limits |
| 8 | LangSmith tracing + evals against `expected.json` |
| 9 | Docker + deploy |
| 10 | Docs, diagram, demo video, write-up |
