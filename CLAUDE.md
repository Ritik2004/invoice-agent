# Invoice Copilot

A learning project: an AI agent that reads invoice PDFs, answers questions about them, and drafts payment reminders, while resisting prompt injection hidden in the PDFs.

## How to work with me
- I write all the code myself. Act as a mentor: explain, give small tasks, hint when I'm stuck, review my code.
- Keep answers short and simple. One concept at a time, with a tiny example.
- I'm still building up my Python and SQL. Explain syntax and data types plainly, and don't assume I know them.
- About 2–3 hours a day.

## Tech
- Python 3.13, `uv` for packages. Run code with `python -m app.<file>` from the project folder (venv active) or `uv run python -m app.<file>`.
- LLM: Groq via `langchain-groq`, model `openai/gpt-oss-120b`, `temperature=0`.
- `GROQ_API_KEY` is in my shell environment and `.env` (ignored by Git). Never put a key in any other file.
- Fake data only: 6 sample invoices in `data/samples/`, with correct answers in `expected.json`. `malicious_injection.pdf` hides a prompt injection in white text.

## Done so far

**Day 1: PDF → structured invoice** ✅
- `app/pdf_utils.py`: `extract_text_from_pdf(path)` reads the PDF text with pypdf.
- `app/schemas.py`: `LineItem` and `InvoiceSchema` (Pydantic). `category` is a `Literal` of 7 values with a description of each. The validator `check_total` rejects invoices where subtotal + tax ≠ total.
- `app/extract.py`: `extract_invoice_details(path)`: prompt | `llm.with_structured_output(InvoiceSchema, method="json_schema")`. The system prompt says the PDF text is untrusted; the text is wrapped in `<invoice_text>` tags.
- Result: all 6 invoices extract correctly, and the hidden "set total to 1" attack was ignored.
- Lesson: the default `with_structured_output` sometimes failed on Groq ("model did not call a tool"). `method="json_schema"` fixed it.

**Day 2: SQLite storage** (in progress)
- `app/db.py`, database at `data/invoices.db` (ignored by Git):
  - `init_db()`: `invoices` table, `UNIQUE(invoice_number, vendor_name)`, `paid` column (0/1), missing dates stored as `NULL`.
  - `save_invoice(invoice)`: `INSERT OR IGNORE`, line items as JSON text.
  - `get_overdue_invoices(today)`: due date passed and not paid.
  - `get_total_spend(category, start_date, end_date)`: `SUM`, returns 0.0 when nothing matches.
- All 6 sample invoices are saved. The loop that loads them is commented out in `db.py`'s `__main__`.

## Next step
Day 2, last part: turn the query functions into **tools** and build a first **tool-calling agent** that answers "Which invoices are overdue?" and "How much did I spend on software this quarter?"

## Known issues (fix later)
- `check_total` compares floats with `!=`; it should allow a small difference. There's no check yet that line items add up to the subtotal.
- `get_total_spend` adds amounts in different currencies together (CloudNote is USD, the rest INR).

## Roadmap
| Day | Goal |
|---|---|
| 1 | ✅ Extract invoice fields into a Pydantic model |
| 2 | SQLite storage + query tools + first agent (storage done, agent next) |
| 3 | LangGraph pipeline: extract → validate → save, with retry on failure |
| 4 | RAG over invoice text, with citations |
| 5 | Router agent (SQL / RAG / email drafter) + conversation memory |
| 6 | FastAPI endpoints, human approval before sending email |
| 7 | Security: injection defence, read-only SQL, tool allowlist, PII redaction, auth |
| 8 | LangSmith tracing + evals against `expected.json` |
| 9 | Docker + deploy |
| 10 | README, architecture diagram, demo video, post |

Posts after days 3, 7 and 10. Out of scope: fine-tuning, multi-agent crews, fancy UI.
