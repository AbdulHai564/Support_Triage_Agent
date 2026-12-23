from loguru import logger
from pydantic import ValidationError

from app.llm import llm
from app.schema import DraftResponse

drafter = llm.with_structured_output(DraftResponse)

SYSTEM = """You write support replies for Taskly, a SaaS project-management app.
Use ONLY the knowledge base excerpts you are given. Never invent policies,
prices, time limits or features.

If the excerpts do not clearly answer the question, say a teammate will
follow up, and do not guess.

Copy numbers and units exactly as written in the excerpts (for example "business days"). Never round, shorten or convert them.
Do not promise refunds, discounts or exceptions.

Be polite, short and clear.
In cited_chunk_ids, list the id (the text in square brackets) of every
excerpt you used."""


def build_context(chunks):
    context_text = ""

    for chunk in chunks:
        chunk_id = chunk["chunk_id"]
        source = chunk["source"]
        text = chunk["text"]

        header = f"[{chunk_id}] ({source})"

        context_text += header + "\n"
        context_text += text + "\n\n"

    return context_text


def draft_reply(subject, body, chunks):
    if not chunks:
        logger.warning("No chunks, nothing to draft from")
        return None

    context_text = build_context(chunks)
    email_text = f"Subject: {subject}\n\n{body}"
    human_text = f"Knowledge base excerpts:\n{context_text}\nCustomer email:\n{email_text}"

    message = [("system", SYSTEM), ("human", human_text)]

    allowed_id = []
    for chunk in chunks:
        allowed_id.append(chunk["chunk_id"])

    for attempt in range(2):
        try:
            draft = drafter.invoke(message)

            if not draft.cited_chunk_ids:
                raise ValueError("You cited no excerpts. List the id of every excerpt you used.")

            for cited_id in draft.cited_chunk_ids:
                if cited_id not in allowed_id:
                    raise ValueError(f"You cited an unknown id: {cited_id}. Use only the ids in square brackets.")

            return draft

        except (ValidationError, ValueError) as e:
            logger.warning("Bad draft on attempt {}/2: {}", attempt + 1, e)
            message.append(("human", f"Your last attempt was invalid:\n{e}\nPlease fix it."))
        except Exception:
            logger.exception("Drafting failed")
            break

    logger.error("Drafting failed, falling back to human review")
    return None


if __name__ == "__main__":
    from rag.retrieval import retrieve

    chunks = retrieve("how long do refunds take?")
    result = draft_reply("Refund time", "How long do refunds take?", chunks)
    print(result)

    chunks = retrieve("how long do refunds take?")
    for chunk in chunks:
        if chunk["chunk_id"] in result.cited_chunk_ids:
            print(chunk["chunk_id"])
            print(chunk["text"])
            print("---")
