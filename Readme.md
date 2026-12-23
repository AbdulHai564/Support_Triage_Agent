# Support Triage Agent

An end-to-end AI customer support ticket triage and automated reply system built with **FastAPI**, **LangGraph**, **RAG (Qdrant + Kreuzberg)**, **PostgreSQL (Neon)**, and a **React + Vite** frontend.

> **Note:** The frontend was built entirely with AI.

## Live Demo

* **App:** [https://support-triage-agent-ecru.vercel.app](https://support-triage-agent-ecru.vercel.app/)

* **API Docs (Swagger):** <https://support-triage-agent.fastapicloud.dev/docs>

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

## Features

* **Structured Ticket Classification:** Uses Groq LLM with strict Pydantic schema validation (`category`, `priority`, `confidence`) and retry logic with a safe fallback (`general`).

* **Stateful Agent Pipeline:** Orchestrated with LangGraph using a typed `TriageState` (`ticket_id`, `subject`, `body`, `classification`, `results`, `decision`, `draft`, `approved`).

* **Knowledge Base RAG:** Ingests support documents (`.md`, `.pdf`, `.docx`) via Kreuzberg into Qdrant Cloud for grounded reply generation.

* **Persistent Ticket & Audit Tracking:** Async SQLAlchemy 2.0 ORM backed by Neon PostgreSQL with `tickets` and `audit_logs` tables linked by `ticket_id`.

* **Full-Stack Deployment:** Separate production deployments on Vercel (frontend) and FastAPI Cloud (backend) with strict CORS configuration.

## Tech Stack

| Layer | Technologies | 
| ----- | ----- | 
| **Frontend** | React, TypeScript, Vite, Vercel | 
| **Backend** | Python, FastAPI (`fastapi[standard]`), Pydantic, FastAPI Cloud | 
| **AI & Orchestration** | LangGraph, Groq LLM | 
| **RAG & Vector DB** | Kreuzberg (document extraction), Qdrant Cloud | 
| **Database** | Neon PostgreSQL, Async SQLAlchemy 2.0, Alembic | 

## Project Structure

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
├── frontend/
│   └── src/
│       ├── api.ts           # API client reading VITE_API_URL
│       └── vite-env.d.ts    # Vite client TypeScript definitions
└── requirements.txt         # Backend dependencies (includes fastapi[standard])

```

## Key API Endpoints

| Method | Endpoint | Description | 
| ----- | ----- | ----- | 
| `GET` | `/health` | Service health check | 
| `POST` | `/tickets` | Submit a support ticket through the triage pipeline and store it | 
| `GET` | `/tickets` | Retrieve stored tickets | 

Interactive API docs are available at <https://support-triage-agent.fastapicloud.dev/docs>.

## Environment Variables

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

## Local Development

### 1. Clone the repository

```
git clone https://github.com/AbdulHai564/Support_Triage_Agent.git
cd Support_Triage_Agent

```

### 2. Run the Backend

```
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
fastapi dev app/app.py

```

The API will run at `http://127.0.0.1:8000`.

### 3. Run the Frontend

```
cd frontend
npm install
npm run dev

```

The frontend will run at `http://localhost:5173`. Set `VITE_API_URL=http://127.0.0.1:8000` in `frontend/.env` for local API calls.

## Deployment Notes

* **Backend (FastAPI Cloud):** Requires `fastapi[standard]` in `requirements.txt` and `app/__init__.py` so imports resolve `app` as a package. `CORSMiddleware` explicitly allows `https://support-triage-agent-ecru.vercel.app` (and `http://localhost:5173` for local development).

* **Frontend (Vercel):** Set `VITE_API_URL` in **Project Settings → Environment Variables** (Config, Production) and redeploy whenever it changes so Vite bakes the URL into the production bundle.