from sqlalchemy import select

from database.model import AuditLog, Ticket


def status_for_action(action):
    if action == "send_draft":
        return "draft_ready"
    if action == "ignore_spam":
        return "ignored"
    return "awaiting_human"


def add_audit(db, ticket_id, event, detail=None):
    log_row = AuditLog(ticket_id=ticket_id, event=event, detail=detail)
    db.add(log_row)


def create_ticket(db, subject, body, classification, draft, action, reason, ticket_id=None):
    if draft is None:
        draft_text = None
        cited_ids = None
    else:
        draft_text = draft.reply
        cited_ids = draft.cited_chunk_ids

    ticket_row = Ticket(
        subject=subject,
        body=body,
        category=classification.category,
        urgency=classification.urgency,
        confidence=classification.confidence,
        classifier_reason=classification.reason,
        draft_reply=draft_text,
        cited_chunk_ids=cited_ids,
        action=action,
        action_reason=reason,
        status=status_for_action(action),
    )

    if ticket_id is not None:
        ticket_row.id = ticket_id

    db.add(ticket_row)
    db.flush()   # sends the insert, so ticket_row.id exists now

    add_audit(db, ticket_row.id, "ticket_received", subject)
    add_audit(db, ticket_row.id, "decided", f"{action}: {reason}")

    db.commit()
    return ticket_row


def get_ticket(db, ticket_id):
    return db.get(Ticket, ticket_id)


def list_by_status(db, status):
    query = select(Ticket).where(Ticket.status == status)
    return db.scalars(query).all()


def update_status(db, ticket_id, new_status, detail=None):
    ticket_row = db.get(Ticket, ticket_id)

    if ticket_row is None:
        raise ValueError(f"Ticket not found: {ticket_id}")

    ticket_row.status = new_status
    add_audit(db, ticket_id, f"status_{new_status}", detail)

    db.commit()
    return ticket_row


def resolve_ticket(db, ticket_id, new_status, final_reply, note):
    ticket_row = db.get(Ticket, ticket_id)

    if ticket_row is None:
        raise ValueError(f"Ticket not found: {ticket_id}")

    ticket_row.status = new_status
    ticket_row.final_reply = final_reply
    ticket_row.reviewer_note = note
    add_audit(db, ticket_id, f"human_{new_status}", note)

    db.commit()
    return ticket_row
