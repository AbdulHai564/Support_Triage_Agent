import uuid
from contextlib import asynccontextmanager
from typing import Any, Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.types import Command
from pydantic import BaseModel

from app.pipeline import build_graph
from config import DB_URL

graph_app: Any = None


def get_graph():
    if graph_app is None:
        raise HTTPException(status_code=503, detail="Graph not initialized")
    return graph_app


@asynccontextmanager
async def lifespan(app: FastAPI):
    global graph_app
    pg_url = DB_URL.replace("+psycopg", "")
    with PostgresSaver.from_conn_string(pg_url) as checkpointer:
        checkpointer.setup()
        graph_app = build_graph(checkpointer)
        yield


app = FastAPI(title="Support Triage Agent", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://support-triage-agent-ecru.vercel.app",
    ],
    allow_origin_regex=r"https://support-triage-agent-.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TicketRequest(BaseModel):
    subject: str
    body: str


class ReviewRequest(BaseModel):
    decision: Literal["approve", "edit", "reject"]
    reply: str | None = None
    note: str | None = None


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/tickets")
def submit_ticket(req: TicketRequest):
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}

    result = get_graph().invoke(
        {"subject": req.subject, "body": req.body},
        config=config,
    )

    interrupted = "__interrupt__" in result
    review_request = (
        result["__interrupt__"][0].value if interrupted else None
    )

    return {
        "thread_id": thread_id,
        "ticket_id": result.get("ticket_id"),
        "action": result.get("action"),
        "reason": result.get("reason"),
        "awaiting_human": interrupted,
        "review_request": review_request,
    }


@app.get("/tickets/{thread_id}")
def get_ticket_state(thread_id: str):
    config = {"configurable": {"thread_id": thread_id}}
    state = get_graph().get_state(config)

    if not state.values:
        raise HTTPException(status_code=404, detail="Ticket thread not found")

    return {
        "thread_id": thread_id,
        "ticket_id": state.values.get("ticket_id"),
        "action": state.values.get("action"),
        "reason": state.values.get("reason"),
        "next": list(state.next),
    }


@app.post("/tickets/{thread_id}/review")
def review_ticket(thread_id: str, req: ReviewRequest):
    if req.decision == "edit" and not req.reply:
        raise HTTPException(
            status_code=400,
            detail="An edited decision requires a reply",
        )

    config = {"configurable": {"thread_id": thread_id}}
    state = get_graph().get_state(config)

    if not state.values:
        raise HTTPException(status_code=404, detail="Ticket thread not found")
    if "human_review" not in state.next:
        raise HTTPException(
            status_code=400,
            detail="This ticket is not awaiting human review",
        )

    resume_payload = {
        "decision": req.decision,
        "reply": req.reply,
        "note": req.note,
    }

    result = get_graph().invoke(Command(resume=resume_payload), config=config)

    return {
        "thread_id": thread_id,
        "ticket_id": result.get("ticket_id"),
        "decision": req.decision,
        "status": "resolved" if req.decision in ("approve", "edit") else "rejected",
    }
