# Support Triage Agent

Paste in a support ticket. It classifies it, finds the answer in your knowledge base, and drafts a reply with citations. Refunds and urgent tickets go straight to a human. Nothing auto-sends.

**Live demo:** https://support-triage-agent-ecru.vercel.app
**API docs:** https://support-triage-agent.fastapicloud.dev/docs
**Eval accuracy: 90.6% (29/32 tickets passed)**

Built with FastAPI, LangGraph, Groq, Kreuzberg, Qdrant Cloud, Neon PostgreSQL, and React + Vite.

> **Note:** The entire frontend was made with AI.

---

## Try it in 30 seconds

1. Open the [live demo](https://support-triage-agent-ecru.vercel.app).
2. Click a sample ticket, or paste in your own.
3. Hit submit. You will see the classification, the KB answer it retrieved, and the draft reply — or an escalation to a human if the ticket is a refund, urgent, or low-confidence.

### Sample tickets

**Billing — duplicate charge**
> I was charged twice for my subscription this month, can you refund the duplicate charge?

**Refund — damaged item**
> I bought this 30 days ago and want a full refund, the item arrived damaged.

**Technical — can't log in** *(already in the demo)*
> I can't log in, it says my password is wrong even after I reset it.

**Account — change email**
> How do I change the email address on my account?

**Product question** *(already in the demo)*
> Does this work with my phone, or do I need the app?

**Urgent — order not arrived**
> My order hasn't arrived and I need it by tomorrow, please help urgently.

---

## How it works

1. **Classify** — A Groq LLM classifies the ticket (`category`, `priority`, `confidence`) with strict Pydantic schema validation and retry logic. Safe fallback: `general`.
2. **Retrieve** — The knowledge base is ingested with Kreuzberg (`.md`, `.pdf`, `.docx`) into Qdrant Cloud. The agent retrieves the relevant KB passages for the ticket.
3. **Decide** — A decision node picks one of three paths: auto-draft, review, or escalate.
   - High-confidence, KB-covered tickets → draft a reply.
   - Refunds → escalate to a human, always.
   - Urgent tickets → escalate to a human, always.
   - Low confidence, or weak retrieval → escalate to a human.
4. **Draft** — A grounded draft reply is generated from the retrieved KB passages, with citations. A human reviews it before anything is sent.

State is managed with LangGraph (`TriageState`: `ticket_id`, `subject`, `body`, `classification`, `results`, `decision`, `draft`, `approved`). Tickets and audit logs are stored in Neon PostgreSQL.

## Architecture

```mermaid
flowchart LR
    User([User Browser]) --> FE[React + Vite Frontend<br/>Vercel<br/>support-triage-agent-ecru.vercel.app]

    FE -->|REST JSON / CORS<br/>VITE_API_URL| API[FastAPI Backend<br/>FastAPI Cloud<br/>support-triage-agent.fastapicloud.dev]

    subgraph Backend [FastAPI Application]
        direction TB
        API --> Routes["/health & /tickets"]
        Routes --> CRUD[Async SQLAlchemy CRUD<br/>tickets & audit_logs]
        Routes --> LG[LangGraph Triage Pipeline<br/>TriageState]

        subgraph Pipeline [Agent Workflow]
            direction LR
            C[Classify Ticket<br/>Groq LLM + Pydantic<br/>Retry Validation] --> R[RAG Retrieval<br/>Qdrant Vector Search]
            R --> D[Decision Node<br/>Auto / Review / Escalate]
            D --> DR[Draft Reply<br/>Grounded Response]
        end

        LG --> C
    end

    CRUD <--> DB[(Neon PostgreSQL<br/>tickets & audit_logs)]
    R <--> QD[(Qdrant Cloud<br/>Knowledge Base Vectors)]
    KB[Data / Docs<br/>PDF, MD, DOCX] --> KZ[Kreuzberg Ingestion<br/>rag/] --> QD
```

## Eval results

Ran on a 32-ticket golden set (`evals/golden_tickets.jsonl`, runner in `evals/run_evals.py`, full results in `evals/results.json`).

| | |
| --- | --- |
| **Total tickets** | 32 |
| **Passed** | 29 |
| **Failed** | 3 |
| **Accuracy** | **90.6%** |

### Breakdown by type

| Type | Tickets | Passed |
| --- | --- | --- |
| Easy | 13 | 11 |
| Refund | 5 | 5 |
| Urgent | 3 | 3 |
| Uncovered (not in KB) | 4 | 4 |
| Spam | 3 | 3 |
| Vague | 1 | 1 |
| Wording | 2 | 1 |
| Mixed | 1 | 1 |

### The 3 failures — all safe failures

| Ticket | What happened | Why it matters |
| --- | --- | --- |
| t08 | Retrieval score was too low, so it escalated to a human instead of drafting. Expected: draft. | It refused to guess when it couldn't find a good KB answer. |
| t27 | Urgent subscription ticket escalated to a human. Expected: draft. | Over-escalation on an urgent ticket — safe, just slower. |
| t32 | Urgent technical ticket escalated to a human. Expected: draft. | Same as t27 — safe over-escalation. |

No failure in the eval set sent a wrong answer, approved a refund, or invented a policy. When the agent is unsure, it escalates. That is the design, not an accident.

## Where the loop starts and ends

This is a live triage + draft engine, not yet a full automated support system. A ticket comes in through the demo or the `POST /tickets` API — not from an email inbox — the agent classifies it, retrieves the KB answer, and drafts a reply (or escalates it to a human). After human approval, the reply is not yet sent back to the customer automatically. Gmail / Zendesk ingest and send-after-approval are the next steps, not shipped yet.

## What it does NOT do

- **No auto-send.** Every draft waits for human review. Nothing is sent to a customer without approval.
- **No auto-refunds.** Refund tickets always go to a human.
- **No invented policy.** If the KB doesn't cover the question, it escalates instead of making up an answer.
- **No Gmail ingest (yet).** Tickets come in through the demo / `POST /tickets` API. Gmail ingest is on the roadmap, not shipped.

## API

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/health` | Service health check |
| `POST` | `/tickets` | Submit a support ticket through the triage pipeline and store it |
| `GET` | `/tickets` | Retrieve stored tickets |

Interactive docs: https://support-triage-agent.fastapicloud.dev/docs

## Tech stack

| Layer | Technologies |
| ----- | ----- |
| **Frontend** | React, TypeScript, Vite, Vercel |
| **Backend** | Python, FastAPI (`fastapi[standard]`), Pydantic, FastAPI Cloud |
| **AI & Orchestration** | LangGraph, Groq LLM |
| **RAG & Vector DB** | Kreuzberg (document extraction), Qdrant Cloud |
| **Database** | Neon PostgreSQL, Async SQLAlchemy 2.0, Alembic |

## Project structure

```
Support_Triage_Agent/
├── app/
│   ├── __init__.py          # Package marker for FastAPI Cloud
│   ├── app.py               # FastAPI entrypoint, CORS middleware & routes
│   ├── classify.py          # LLM classification with Pydantic validation & retries
│   ├── pipeline.py          # LangGraph TriageState workflow
│   └── schemas.py           # Pydantic request, response & LLM output schemas
├── database/                # Async SQLAlchemy models, engine & CRUD helpers
├── rag/                     # Kreuzberg ingestion & Qdrant vector retrieval
├── data/                    # Source support knowledge base documents
├── evals/
│   ├── golden_tickets.jsonl # 32-ticket golden eval set
│   ├── run_evals.py         # Eval runner
│   └── results.json         # Full eval results (29/32 passed)
├── frontend/
│   └── src/
│       ├── api.ts           # API client reading VITE_API_URL
│       └── vite-env.d.ts    # Vite client TypeScript definitions
└── requirements.txt         # Backend dependencies (includes fastapi[standard])
```

## Run it locally

### 1. Clone

```
git clone https://github.com/AbdulHai564/Support_Triage_Agent.git
cd Support_Triage_Agent
```

### 2. Backend

```
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
fastapi dev app/app.py
```

The API will run at `http://127.0.0.1:8000`.

### 3. Frontend

```
cd frontend
npm install
npm run dev
```

The frontend will run at `http://localhost:5173`. Set `VITE_API_URL=http://127.0.0.1:8000` in `frontend/.env` for local API calls.

## Environment variables

### Backend (`.env` / FastAPI Cloud)

| Variable | Purpose |
| ----- | ----- |
| `DATABASE_URL` | Neon PostgreSQL connection string |
| `GROQ_API_KEY` | API key for Groq LLM inference |
| `QDRANT_URL` | Qdrant Cloud cluster URL |
| `QDRANT_API_KEY` | Qdrant Cloud API key |

### Frontend (`frontend/.env` / Vercel)

| Variable | Value |
| ----- | ----- |
| `VITE_API_URL` | `https://support-triage-agent.fastapicloud.dev` *(no trailing slash)* |

## Deployment notes

- **Backend (FastAPI Cloud):** Requires `fastapi[standard]` in `requirements.txt` and `app/__init__.py` so imports resolve `app` as a package. `CORSMiddleware` explicitly allows `https://support-triage-agent-ecru.vercel.app` (and `http://localhost:5173` for local development).
- **Frontend (Vercel):** Set `VITE_API_URL` in **Project Settings → Environment Variables** (Config, Production) and redeploy whenever it changes so Vite bakes the URL into the production bundle.

## Roadmap

- Gmail ingest (tickets in from a real inbox, send only after human approval)
- Order / customer lookup
- Cost per ticket + latency tracking in evals
- More KB coverage, based on the tickets that escalate most

## Open to work

I'm open to small paid trials and contract work building support / RAG agents like this one. Reach me via [GitHub](https://github.com/AbdulHai564).
