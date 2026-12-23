from config import *

ACTION_IGNORE='ignore_spam'
ACTION_HUMAN='SEND TO HUMAN'
ACTION_DRAFT='PREPARE DRAFT'

def decide(classification,chunks,draft):

    if classification.category=="spam":
        return (ACTION_IGNORE,"IDENTIFED AS SPAM")

    if classification.urgency=="urgent":
        return (ACTION_HUMAN,"URGENT TICKETS ARE ALWAYS SENT TO HUMANS")

    if classification.confidence<=CONFIDENCE_THRESHOLD:
        return (ACTION_HUMAN,"LOW CONFIDENCE GETS SENT TO HUMANS")

    if classification.category=="refund":
        return (ACTION_HUMAN,"REFUNDS ARE ESCALTED DIRECTLY TO A HUMAN")


    if not chunks:
        return (ACTION_HUMAN,"No CHUNKS ARE FOUND IN THE KNOWLEDGE BASE")

    best_score=chunks[0]["score"]
    if best_score<=RETRIEVAL_SCORE_THRESHOLD:
        return (ACTION_HUMAN,"RETRIEVAL SCORE IS TOO LOW THEREFORE ESCALATING TO HUMAN ")

    if draft is None:
        return (ACTION_HUMAN,"DRAFTING FAILED")
    return (ACTION_DRAFT,"ALL DRAFT CHECKS PASSED ")


if __name__ == "__main__":
    from types import SimpleNamespace

    ticket = SimpleNamespace(category="account", urgency="medium", confidence=0.95)
    spam_ticket = SimpleNamespace(category="spam", urgency="low", confidence=0.95)
    unsure_ticket = SimpleNamespace(category="account", urgency="medium", confidence=0.4)
    refund_ticket = SimpleNamespace(category="refund", urgency="medium", confidence=0.95)


    print(decide(ticket, [{"score": 0.7}], draft="fake draft"))
    print(decide(ticket, [{"score": 0.1}], draft="fake draft"))
    print(decide(ticket, [], draft="fake draft"))
    print(decide(ticket, [{"score": 0.7}], draft=None))
    print(decide(spam_ticket, [{"score": 0.7}], draft="fake draft"))
    print(decide(unsure_ticket, [{"score": 0.7}], draft="fake draft"))
    print(decide(refund_ticket, [{"score": 0.7}], draft="fake draft"))
