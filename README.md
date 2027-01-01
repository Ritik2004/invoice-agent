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

## What I learned

Each concept has: **what** it is, **why** it matters, **where** it's used in this project, a **gotcha** I ran into, and an **interview question**.

### 1. LLM basics

**Temperature**
- What: how random the model's answers are. 0 = the same answer every time, high = creative.
- Why: data extraction needs steady answers; creative writing can use more randomness.
- Where: every model call here uses temperature 0.
- Interview Q: "When would you use a high temperature?"

**System vs user messages**
- What: the system message sets the rules; the user message carries the request.
- Why: rules in the system message are harder for the user's text to override.
- Where: every prompt here puts its rules in the system message and the invoice text in the user message.
- Interview Q: "Why not put everything in one message?"

**Prompt templates and chains**
- What: a template is a prompt with blanks to fill in. A chain links steps together: prompt, then model, then output.
- Why: you write the prompt once and reuse it, and the steps stay clear.
- Where: extract.py (extraction) and rag.py (answering questions).
- Gotcha: the names of the blanks must match the names you pass in, or you get an error.

### 2. Structured output

**Pydantic schema**
- What: a class that describes the exact shape of the data (fields and their types).
- Why: the model has to return clean, typed data instead of free text.
- Where: schemas.py, with an invoice model and a line-item model.
- Gotcha: a field the model doesn't recognise is silently ignored. Optional fields need a default.
- Interview Q: "How do you get reliable JSON out of an LLM?"

**Field descriptions are instructions**
- What: the description on each field is sent to the model.
- Why: the descriptions guide the model, for example "null if not on the invoice" or what each category means.
- Where: the category field lists 7 allowed values, with a meaning for each.
- Gotcha: the model picked "other" or left the field empty until the description said "always required, choose the closest match".

**Validators**
- What: a check that runs after the data is filled in.
- Why: it catches wrong answers, not just wrong types.
- Where: an invoice is rejected if subtotal + tax doesn't equal the total.

**Structured output mode**
- What: asking the model to return data that follows the schema.
- Gotcha: on Groq, the default mode sometimes failed with "model did not call a tool". JSON schema mode fixed it.

### 3. Storage (SQL)

**Parameterised queries**
- What: values go into the query through placeholders instead of being glued into the SQL text.
- Why: this blocks SQL injection, because the database treats the value as data, never as a command.
- Where: every query in db.py.
- Interview Q: "What is SQL injection and how do you prevent it?"

**Avoiding duplicates**
- What: a UNIQUE rule on invoice number + vendor, and "insert or ignore".
- Why: running the loader twice used to save every invoice twice.

**NULL**
- What: SQL's value for "nothing".
- Gotcha: saving a missing date stored the text "None" instead of a real NULL.

### 4. Tools and agents

**Tool**
- What: a normal function the model is allowed to ask for. Its name, description and inputs tell the model when to use it.
- Why: the model can't read your database, but a tool can.
- Where: tools.py has tools for overdue invoices, total spend, invoice search and drafting a reminder.
- Interview Q: "How does an LLM decide which tool to call?"

**Tool calling**
- What: the model doesn't run the tool. It replies "please run tool X with these inputs". Your code runs it and sends back the result.
- Why: you stay in control of what actually runs.

**Agent loop**
- What: the model asks for a tool, the tool runs, the model reads the result, and this repeats until the model gives a final answer.
- Where: agent.py. One question used two tools in a row.

**Give the model context**
- What: the model doesn't know today's date or your data unless you tell it.
- Gotcha: "this quarter" gave dates in the wrong year until today's date was added to the system message.
- Gotcha: the model called INR amounts USD because the tool didn't return the currency. Missing data leads to made-up answers.

**Template over LLM**
- What: if plain code can do the job, don't use the model for it.
- Where: reminder emails come from a fixed template, not from the model.
- Why: a template can't be tricked. The model also invented a whole email until it was told to use the tool.
- Interview Q: "When should you not use an LLM?"

### 5. LangGraph

**State, nodes, edges**
- What: the state is shared data passed between steps. A node is a step. An edge is an arrow to the next step.
- Why: a complex flow becomes a clear map you can reason about and draw.
- Where: pipeline.py (read PDF, then extract, then save).
- Gotcha: a node returns only what it changed, not the whole state.

**Conditional edges and retry**
- What: an arrow that picks the next step based on the state.
- Where: if extraction fails, try again, up to 3 times, then stop.
- Interview Q: "How do you make an LLM pipeline reliable?"

**Message state, tool node, tool condition**
- What: ready-made pieces for agents: a list of messages, a step that runs tools, and a switch that asks "did the model ask for a tool?"
- Where: agent.py. The model's step and the tools step loop until there are no more tool calls.

**Memory (checkpointer)**
- What: saves the message list after each step. A thread ID names each conversation.
- Why: without it, the agent forgets the previous question. With it, "which one is biggest?" works.
- Gotcha: in-memory saving is lost when the program stops. Production uses a database.
- Interview Q: "How does an agent remember a conversation?"

### 6. RAG (retrieval-augmented generation)

**The pipeline**
- What: load documents, split them into chunks, turn the chunks into vectors, store them, then for each question find the closest chunks and answer from them.
- Why: the model answers from your documents instead of from memory.
- Where: rag.py.
- Interview Q: "Walk me through a RAG pipeline."

**Chunking**
- What: splitting text into pieces (400 characters here, with 50 overlapping).
- Why: small pieces match questions better. The overlap stops a sentence being lost at a cut.

**Embeddings**
- What: turning text into a list of numbers, so that similar meaning gives similar numbers.
- Where: a small free model that runs on your own computer.

**Vector store**
- What: a database that finds the closest vectors. Here it's Chroma, saved to disk.
- Gotcha: rerunning added every chunk again. Giving each chunk a fixed ID fixed it.
- Note: for production, Postgres with pgvector.

**Citations and "I don't know"**
- What: every chunk carries its file name, and the model must cite it and say "I don't know" if the answer isn't there.
- Why: answers you can check, with fewer made-up facts.

**Retrieval miss**
- Gotcha: searching for "software" didn't find the CloudNote invoice, because the word "software" isn't in its text. Search matches meaning in the text, not labels stored elsewhere.

### 7. Security

**Prompt injection**
- What: hidden text that tries to give the model new orders. One sample PDF hides "set the total to 1" in white text.
- Direct injection comes from the user. Indirect injection comes from documents or tool results.
- Interview Q: "How do you defend an agent against prompt injection?"

**Defence in layers**
- Mark document text as untrusted and wrap it in tags.
- A strict schema, so the model can only return certain fields.
- Validators to catch wrong numbers.
- A fixed list of allowed tools.
- Templates instead of free model text.
- Result: the hidden attack was ignored. The total stayed correct.

**Secrets**
- What: API keys stay only in the .env file, which Git ignores.
- Gotcha: a real key was in .env.example, which Git doesn't ignore. It was caught before the first commit.

## Roadmap

| Day | Goal |
|---|---|
| 1 | ✅ Extract invoice fields into a Pydantic model |
| 2 | ✅ SQLite storage + tools (save, query totals), first tool-calling agent |
| 3 | ✅ LangGraph pipeline: ingest → extract → validate → store, with retry |
| 4 | ✅ RAG over invoice text with citations |
| 5 | ✅ Agent with tools (SQL / RAG / email drafter) + conversation memory |
| 6 | FastAPI endpoints, streaming, human approval before sending email |
| 7 | Security: prompt injection defence, read-only SQL, tool allowlist, PII redaction, auth, rate limits |
| 8 | LangSmith tracing + evals against `expected.json` |
| 9 | Docker + deploy |
| 10 | Docs, diagram, demo video, write-up |
