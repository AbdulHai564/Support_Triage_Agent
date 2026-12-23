import uuid
from typing import TypedDict

from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt
from loguru import logger

from app.classifer import classification
from app.draft import draft_reply
from app.guardrails import ACTION_HUMAN, decide
from config import DB_URL
from database.crud import create_ticket, resolve_ticket
from database.db import SessionLocal
from rag.retrieval import retrieve


class TicketState(TypedDict, total=False):
    subject: str
    body: str
    ticket: object
    chunks: list
    draft: object
    action: str
    reason: str
    ticket_id: str
    human_decision: dict



def classify_node(state):
    ticket = classification(state["subject"], state["body"])
    return {"ticket": ticket}


def retrieve_node(state):
    question = f"{state['subject']}\n{state['body']}"
    chunks = retrieve(question)
    return {"chunks": chunks}


def draft_node(state):
    draft = draft_reply(state["subject"], state["body"], state["chunks"])
    return {"draft": draft}


def decide_node(state):
    action, reason = decide(
        state["ticket"],
        state.get("chunks", []),
        state.get("draft"),
    )
    logger.info("Decision: {} | {}", action, reason)
    return {"action": action, "reason": reason}


def save_node(state):
    raw_id = state.get("ticket_id")

    if raw_id is None:
        ticket_uuid = None
    else:
        ticket_uuid = uuid.UUID(raw_id)

    with SessionLocal() as db:
        ticket_row = create_ticket(
            db,
            state["subject"],
            state["body"],
            state["ticket"],
            state.get("draft"),
            state["action"],
            state["reason"],
            ticket_id=ticket_uuid,
        )
        saved_id = str(ticket_row.id)

    return {"ticket_id": saved_id}


def human_review_node(state):
    draft = state.get("draft")

    if draft is None:
        draft_text = ""
    else:
        draft_text = draft.reply

    review_request = {
        "ticket_id": state["ticket_id"],
        "subject": state["subject"],
        "body": state["body"],
        "reason": state["reason"],
        "draft_reply": draft_text,
    }

    human_decision = interrupt(review_request)
    return {"human_decision": human_decision}


def status_for_decision(decision):
    if decision in ("approve", "edit"):
        return "resolved"
    return "rejected"


def finalize_node(state):
    human_decision = state["human_decision"]
    decision = human_decision.get("decision")

    if decision == "approve":
        draft = state.get("draft")
        if draft is None:
            final_reply = None
        else:
            final_reply = draft.reply
    else:
        final_reply = human_decision.get("reply")

    if decision == "edit" and not final_reply:
        raise ValueError("An edited decision needs a reply")

    with SessionLocal() as db:
        resolve_ticket(
            db,
            uuid.UUID(state["ticket_id"]),
            status_for_decision(decision),
            final_reply,
            human_decision.get("note"),
        )

    return {}




def route_after_classify(state):
    if state["ticket"].category == "spam":
        return "decide"
    return "retrieve"


def route_after_retrieve(state):
    if state.get("chunks"):
        return "draft"
    return "decide"


def route_after_save(state):
    if state["action"] == ACTION_HUMAN:
        return "human_review"
    return END



def build_graph(checkpointer):
    graph = StateGraph(TicketState)

    graph.add_node("classify", classify_node)
    graph.add_node("retrieve", retrieve_node)
    graph.add_node("draft", draft_node)
    graph.add_node("decide", decide_node)
    graph.add_node("save", save_node)
    graph.add_node("human_review", human_review_node)
    graph.add_node("finalize", finalize_node)

    graph.add_edge(START, "classify")
    graph.add_conditional_edges("classify", route_after_classify)
    graph.add_conditional_edges("retrieve", route_after_retrieve)
    graph.add_edge("draft", "decide")
    graph.add_edge("decide", "save")
    graph.add_conditional_edges("save", route_after_save)
    graph.add_edge("human_review", "finalize")
    graph.add_edge("finalize", END)

    return graph.compile(checkpointer=checkpointer)


if __name__ == "__main__":
    pg_url = DB_URL.replace("+psycopg", "")
    with PostgresSaver.from_conn_string(pg_url) as checkpointer:
        checkpointer.setup()
        app = build_graph(checkpointer)
        print("graph built with postgres checkpointer")
